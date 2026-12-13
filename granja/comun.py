"""Piezas compartidas por los 7 agentes de la granja: configuración, cola de vídeos,
llamadas a Claude y utilidades de ffmpeg."""
import json, os, re, subprocess, datetime, uuid, glob
from zoneinfo import ZoneInfo

RAIZ = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(RAIZ)
DATOS = os.environ.get("GRANJA_DATOS", os.path.join(RAIZ, "datos"))      # estado persistente (rama granja-datos)
TRABAJO = os.environ.get("GRANJA_TRABAJO", os.path.join(RAIZ, "trabajo"))  # ficheros pesados de cada vídeo
CFG = json.load(open(os.path.join(RAIZ, "config.json"), encoding="utf-8"))
# Modo prueba (GRANJA_PRUEBA=1): vídeo corto de ~4 min, sin esperar a tu miniatura y SIN subirlo a YouTube.
PRUEBA = os.environ.get("GRANJA_PRUEBA") == "1"
if PRUEBA:
    CFG["guion"].update(duracion_objetivo_minutos=4, minutos_por_capitulo=2, max_busquedas=1)
TZ = ZoneInfo(CFG["zona_horaria"])
MINIATURAS = os.path.join(DATOS, "miniaturas")   # aquí dejas tus miniaturas: <id>.jpg, <id>_2.jpg, <id>_3.jpg
for _d in (DATOS, TRABAJO, MINIATURAS):
    os.makedirs(_d, exist_ok=True)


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
    if PRUEBA:
        v["prueba"] = True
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
# USD por millón de tokens (entrada, salida). Solo para estimar el gasto; la búsqueda web se cobra aparte.
PRECIOS = {"claude-haiku-5-5": (0.10, 0.50), "claude-sonnet-5-5": (2.0, 10.0), "claude-opus-5-5": (4.0, 20.0),
           "claude-fable-5-2": (8.0, 40.0)}
_sesion = {"usd": 0.0, "llamadas": 0}


def claude():
    global _cliente
    if _cliente is None:
        import anthropic
        _cliente = anthropic.Anthropic()
    return _cliente


def modelo(rol):
    return CFG["modelos"][rol]


def _fallback(m):
    # Haiku 5.5 no admite fallbacks del servidor; Sonnet y Opus sí.
    return dict(betas=["server-side-fallback-2026-07-01"], fallbacks="default") if any(x in m for x in ("sonnet", "opus", "fable")) else {}


def registrar_uso(m, usage, agente):
    pe, ps = PRECIOS.get(m, (4.0, 20.0))
    ent, sal = usage.input_tokens or 0, usage.output_tokens or 0
    usd = (ent * pe + sal * ps) / 1e6
    _sesion["usd"] += usd; _sesion["llamadas"] += 1
    g = leer("gasto.json", []); g.append({"cuando": ahora().isoformat(), "agente": agente, "modelo": m, "entrada": ent, "salida": sal, "usd": round(usd, 5)})
    guardar("gasto.json", g[-1500:])


def resumen_gasto():
    g = leer("gasto.json", []); hace30 = (ahora() - datetime.timedelta(days=30)).isoformat()
    mes = sum(x["usd"] for x in g if x["cuando"] >= hace30)
    log("gasto", f"esta ejecución ≈ {_sesion['usd']:.3f} $ en {_sesion['llamadas']} llamadas · últimos 30 días ≈ {mes:.2f} $ "
                 "(estimado por tokens; la búsqueda web no está incluida)")


def preguntar_json(prompt, esquema, rol, agente, sistema=None, esfuerzo="medium"):
    """Una llamada a Claude que devuelve un objeto Pydantic validado (salida estructurada)."""
    m = modelo(rol)
    r = claude().beta.messages.parse(
        model=m, max_tokens=16000, output_format=esquema, output_config={"effort": esfuerzo},
        system=sistema or f"You work for the YouTube channel «{CFG['canal']}». Niche: {CFG['nicho']}. Language of everything the audience sees or hears: {CFG['idioma']}.",
        messages=[{"role": "user", "content": prompt}], **_fallback(m))
    registrar_uso(m, r.usage, agente)
    if r.stop_reason == "refusal" or r.parsed_output is None:
        raise RuntimeError(f"Claude no devolvió una respuesta válida (stop_reason={r.stop_reason})")
    return r.parsed_output


def investigar(prompt, rol, agente, max_busquedas=3):
    """Claude con búsqueda web: devuelve un dossier en texto con los datos verificados."""
    m = modelo(rol)
    mensajes = [{"role": "user", "content": prompt}]
    herramientas = [{"type": "web_search_20260318", "name": "web_search", "max_uses": max_busquedas}]
    for _ in range(5):  # la búsqueda puede pausar el turno (pause_turn); se reanuda tal cual
        with claude().beta.messages.stream(model=m, max_tokens=16000, tools=herramientas, output_config={"effort": "medium"},
                                           messages=mensajes, **_fallback(m)) as st:
            r = st.get_final_message()
        registrar_uso(m, r.usage, agente)
        if r.stop_reason != "pause_turn":
            break
        mensajes.append({"role": "assistant", "content": r.content})
    return "\n".join(b.text for b in r.content if b.type == "text")


# ---------------------------------------------------------------- miniaturas (las haces tú)
def miniaturas_de(v):
    """Archivos de miniatura que has dejado para este vídeo, el principal primero."""
    hall = []
    for ext in ("jpg", "jpeg", "png", "webp"):
        hall += glob.glob(os.path.join(MINIATURAS, f"{v['id']}*.{ext}"))
    return sorted(set(hall))


def preparar_miniatura(ruta, destino):
    """Recorta a 16:9, 1280x720 y comprime por debajo de los 2 MB que admite YouTube."""
    from PIL import Image
    im = Image.open(ruta).convert("RGB"); w, h = im.size
    if w / h > 16 / 9:
        nw = int(h * 16 / 9); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else:
        nh = int(w * 9 / 16); im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    im = im.resize((1280, 720), Image.LANCZOS)
    for q in (93, 85, 75, 65, 55):
        im.save(destino, quality=q)
        if os.path.getsize(destino) < 1_900_000:
            break
    return destino


def videos_ultima_semana():
    desde = (ahora() - datetime.timedelta(days=7)).isoformat()
    return [v for v in videos() if v.get("creado", "") >= desde and not v.get("origen") and not v.get("prueba") and v["etapa"] not in ("error", "descartado")]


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
