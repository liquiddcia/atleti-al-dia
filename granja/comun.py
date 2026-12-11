"""Piezas compartidas por los 7 agentes de la granja: configuración, cola de vídeos,
llamadas a Claude y utilidades de ffmpeg."""
import json, os, re, subprocess, datetime, uuid, glob
from zoneinfo import ZoneInfo

RAIZ = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(RAIZ)
DATOS = os.environ.get("GRANJA_DATOS", os.path.join(RAIZ, "datos"))      # estado persistente (rama granja-datos)
TRABAJO = os.environ.get("GRANJA_TRABAJO", os.path.join(RAIZ, "trabajo"))  # ficheros pesados de cada vídeo
CFG = json.load(open(os.path.join(RAIZ, "config.json"), encoding="utf-8"))
TZ = ZoneInfo(CFG["zona_horaria"])
os.makedirs(DATOS, exist_ok=True)
os.makedirs(TRABAJO, exist_ok=True)


def ahora():
    return datetime.datetime.now(TZ)


DIAS_ES = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
MESES_ES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]


def fecha_es(dt=None, hora=True):
    """«viernes 11 de diciembre de 2026, 13:30» sin depender del locale del sistema."""
    dt = dt or ahora()
    t = f"{DIAS_ES[dt.weekday()]} {dt.day} de {MESES_ES[dt.month - 1]} de {dt.year}"
    return t + (f", {dt:%H:%M}" if hora else "")


def log(agente, *msg):
    print(f"[{ahora():%H:%M:%S}] [{agente}]", *msg, flush=True)


# ---------------------------------------------------------------- estado
def _ruta(nombre):
    return os.path.join(DATOS, nombre)


def leer(nombre, defecto):
    try:
        with open(_ruta(nombre), encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return defecto


def guardar(nombre, valor):
    tmp = _ruta(nombre) + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(valor, f, ensure_ascii=False, indent=2)
    os.replace(tmp, _ruta(nombre))


# Cada vídeo es un dict en videos.json. El campo "etapa" dice qué agente lo tiene:
#   guion -> voz -> animacion -> miniaturas -> publicar -> publicado -> revisado
# Más "descartado" o "error".
def videos():
    return leer("videos.json", [])


def nuevo_video(tema, **extra):
    v = {"id": ahora().strftime("%Y%m%d-%H%M") + "-" + uuid.uuid4().hex[:4], "tema": tema,
         "etapa": "guion", "creado": ahora().isoformat(), "historial": [], **extra}
    lista = videos(); lista.append(v); guardar("videos.json", lista)
    return v


def actualizar(v, etapa=None, nota=None, **campos):
    lista = videos()
    for i, x in enumerate(lista):
        if x["id"] == v["id"]:
            x.update(campos)
            if etapa:
                x["etapa"] = etapa
            if etapa or nota:
                x["historial"].append({"cuando": ahora().isoformat(), "etapa": x["etapa"], "nota": nota or ""})
            lista[i] = x; v.clear(); v.update(x)
            break
    guardar("videos.json", lista)
    return v


def en_etapa(etapa):
    return [v for v in videos() if v["etapa"] == etapa]


def carpeta(v):
    d = os.path.join(TRABAJO, v["id"]); os.makedirs(d, exist_ok=True)
    return d


def lecciones():
    return leer("lecciones.json", [])


def anotar_leccion(texto, video_id=None):
    l = lecciones(); l.append({"cuando": ahora().isoformat(), "video": video_id, "leccion": texto})
    guardar("lecciones.json", l[-40:])


# ---------------------------------------------------------------- Claude
_cliente = None


def claude():
    global _cliente
    if _cliente is None:
        import anthropic
        _cliente = anthropic.Anthropic()
    return _cliente


FALLBACK = dict(betas=["server-side-fallback-2026-07-01"], fallbacks="default")


def preguntar_json(prompt, esquema, sistema=None, imagenes=(), esfuerzo="high"):
    """Una llamada a Claude que devuelve un objeto Pydantic validado (salida estructurada)."""
    import base64
    contenido = []
    for ruta in imagenes:
        contenido.append({"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
                                                      "data": base64.b64encode(open(ruta, "rb").read()).decode()}})
    contenido.append({"type": "text", "text": prompt})
    r = claude().beta.messages.parse(
        model=CFG["modelo"], max_tokens=16000, output_format=esquema,
        output_config={"effort": esfuerzo},
        system=sistema or f"Trabajas en la redacción del canal de YouTube «{CFG['canal']}». Nicho: {CFG['nicho']}. Escribes en {CFG['idioma']}.",
        messages=[{"role": "user", "content": contenido}], **FALLBACK)
    if r.stop_reason == "refusal" or r.parsed_output is None:
        raise RuntimeError(f"Claude no devolvió una respuesta válida (stop_reason={r.stop_reason})")
    return r.parsed_output


def investigar(prompt, max_busquedas=8):
    """Claude con búsqueda web: devuelve un dossier en texto con los datos verificados."""
    mensajes = [{"role": "user", "content": prompt}]
    herramientas = [{"type": "web_search_20260318", "name": "web_search", "max_uses": max_busquedas}]
    for _ in range(5):  # la búsqueda puede pausar el turno (pause_turn); se reanuda tal cual
        with claude().beta.messages.stream(model=CFG["modelo"], max_tokens=32000, tools=herramientas,
                                           output_config={"effort": "high"}, messages=mensajes, **FALLBACK) as s:
            r = s.get_final_message()
        if r.stop_reason != "pause_turn":
            break
        mensajes.append({"role": "assistant", "content": r.content})
    return "\n".join(b.text for b in r.content if b.type == "text")


# ---------------------------------------------------------------- ffmpeg
def ffmpeg():
    if os.environ.get("FF"):
        return os.environ["FF"]
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def run(cmd):
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode:
        raise RuntimeError("ffmpeg falló:\n" + r.stderr.decode(errors="ignore")[-2000:])


def duracion(ruta):
    err = subprocess.run([ffmpeg(), "-i", ruta], capture_output=True, text=True).stderr
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", err)
    return int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3])


def fuente(negrita=True):
    nombres = ["LiberationSans-Bold.ttf", "DejaVuSans-Bold.ttf"] if negrita else ["LiberationSans-Regular.ttf", "DejaVuSans.ttf"]
    for n in nombres:
        hall = glob.glob("/usr/share/fonts/**/" + n, recursive=True)
        if hall:
            return hall[0]
    raise FileNotFoundError("No hay fuentes Liberation ni DejaVu instaladas")
