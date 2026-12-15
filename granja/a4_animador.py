"""AGENTE 4 · ANIMADOR
Monta el documental: para cada escena busca clips de vídeo de archivo en Pexels con las palabras clave del guionista,
los recorta a 4-8 s, los pone en 1080p y los encadena hasta cubrir lo que dura la locución. Nunca repite un clip dentro
del mismo vídeo (si se agotan, busca más con otra consulta). Cada escena empieza con un fundido corto. Después mezcla
la voz con música de fondo que se agacha cuando habla el narrador.
Necesita PEXELS_API_KEY (gratuita: pexels.com/api) o, si Pexels no da claves, PIXABAY_API_KEY (gratuita: pixabay.com/api/docs). Con GRANJA_FAKE_PEXELS=1 usa clips de prueba locales."""
import json, math, os, random, shutil, time, urllib.parse, urllib.request, urllib.error, wave, glob
import numpy as np
import comun as c

A = "4·animador"
V = c.CFG["video"]
W, H, FPS = 1920, 1080, V["fps"]
FAKE = os.environ.get("GRANJA_FAKE_PEXELS") == "1"
UA = "Mozilla/5.0 (compatible; granja-videos/1.0)"
_busquedas = {}


# ------------------------------------------------------------------ Pexels
def hay_clave():
    return bool(os.environ.get("PEXELS_API_KEY") or os.environ.get("PIXABAY_API_KEY"))


def _pixabay_get(url):
    for intento in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            return urllib.request.urlopen(req, timeout=40).read()
        except urllib.error.HTTPError as e:
            if e.code == 429:  # límite de 100 peticiones por minuto
                c.log(A, "Pixabay pide esperar (429), pauso 60 s"); time.sleep(60); continue
            raise
        except urllib.error.URLError:
            time.sleep(3 * (intento + 1))
    raise RuntimeError("Pixabay no responde")


def _buscar_pixabay(q):
    datos = json.loads(_pixabay_get("https://pixabay.com/api/videos/?" + urllib.parse.urlencode(
        {"key": os.environ["PIXABAY_API_KEY"], "q": q[:100], "per_page": 20, "safesearch": "true"})))
    r = []
    for v in datos.get("hits", []):
        fs = [f for f in (v.get("videos") or {}).values() if f.get("url") and f.get("width", 0) > f.get("height", 0)]
        ok = [f for f in fs if 1280 <= f["width"] <= 1920] or [f for f in fs if f["width"] >= 960]
        if ok and v.get("duration", 0) >= 3:
            r.append({"id": f"pb{v['id']}", "duracion": v["duration"], "url": max(ok, key=lambda f: f["width"])["url"]})
    return r


def _pexels_get(url):
    for intento in range(4):
        try:
            req = urllib.request.Request(url, headers={"Authorization": os.environ["PEXELS_API_KEY"], "User-Agent": UA})
            return urllib.request.urlopen(req, timeout=40).read()
        except urllib.error.HTTPError as e:
            if e.code == 429:  # límite de 200 peticiones por hora
                c.log(A, "Pexels pide esperar (429), pauso 60 s"); time.sleep(60); continue
            raise
        except urllib.error.URLError:
            time.sleep(3 * (intento + 1))
    raise RuntimeError("Pexels no responde")


def buscar(q):
    """Lista de clips {id, duracion, url} de Pexels para una consulta (en caché durante la ejecución)."""
    q = q.strip().lower()
    if q in _busquedas:
        return _busquedas[q]
    if FAKE:
        r = [{"id": abs(hash((q, i))) % 10**8, "duracion": 12, "url": None} for i in range(6)]
    elif not os.environ.get("PEXELS_API_KEY"):
        r = _buscar_pixabay(q)
    else:
        datos = json.loads(_pexels_get("https://api.pexels.com/videos/search?" +
                                       urllib.parse.urlencode({"query": q, "orientation": "landscape", "per_page": 15})))
        r = []
        for v in datos.get("videos", []):
            mp4 = [f for f in v.get("video_files", []) if f.get("file_type") == "video/mp4" and f.get("width")]
            ok = [f for f in mp4 if 1280 <= f["width"] <= 1920] or [f for f in mp4 if f["width"] >= 960]
            if ok and v.get("duration", 0) >= 3:
                r.append({"id": v["id"], "duracion": v["duration"], "url": max(ok, key=lambda f: f["width"])["link"]})
    _busquedas[q] = r
    return r


def descargar(clip, carpeta):
    ruta = f"{carpeta}/{clip['id']}.mp4"
    if os.path.isfile(ruta):
        return ruta
    if FAKE:
        c.run([c.ffmpeg(), "-y", "-f", "lavfi", "-i", f"testsrc2=size=1280x720:rate=25:duration={clip['duracion']}",
               "-vf", f"hue=h={clip['id'] % 360}", "-c:v", "libx264", "-preset", "ultrafast", ruta]); return ruta
    for intento in range(3):
        try:
            req = urllib.request.Request(clip["url"], headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=120) as r, open(ruta + ".part", "wb") as f:
                shutil.copyfileobj(r, f)
            os.replace(ruta + ".part", ruta); return ruta
        except Exception as e:
            c.log(A, "descarga fallida, reintento", e); time.sleep(3)
    raise RuntimeError("no se pudo descargar un clip")


def candidatos(escena, usados, tema):
    cand = []
    for q in list(escena["busquedas_visuales"]) + [tema]:
        for cl in buscar(q):
            if cl["id"] not in usados and cl["id"] not in {x["id"] for x in cand}:
                cand.append(cl)
        if len(cand) >= 6:
            break
    return cand


# ------------------------------------------------------------------ montaje
def pieza(entrada, salida, largo, fundido):
    vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps={FPS},format=yuv420p"
    if fundido:
        vf += ",fade=t=in:st=0:d=0.4"
    c.run([c.ffmpeg(), "-y", "-i", entrada, "-t", f"{largo:.3f}", "-vf", vf, "-an", "-c:v", "libx264", "-preset", "veryfast",
           "-crf", str(V["crf"]), "-g", str(FPS * 2), salida])


def escena_video(i, dur, escena, tema, usados, d, rnd):
    """Vídeo mudo de la escena con exactamente 'dur' segundos."""
    piezas, t = [], 0.0
    cand = candidatos(escena, usados, tema)
    while t < dur - 0.04:
        if not cand:  # se agotaron: otra búsqueda con el tema, y como último recurso se reutiliza un clip
            cand = [x for q in (tema, "nature landscape", "aerial view") for x in buscar(q) if x["id"] not in usados][:6]
            if not cand:
                usados.clear(); c.log(A, "sin clips nuevos: se reutilizan"); cand = buscar(tema)[:6]
        cl = cand.pop(0); usados.add(cl["id"])
        falta = dur - t
        largo = min(cl["duracion"], rnd.uniform(V["clip_min_segundos"], V["clip_max_segundos"]), falta)
        if 0 < falta - largo < 2 and cl["duracion"] >= falta:
            largo = falta  # evita un trozo final minúsculo
        p = f"{d}/p{i:03d}_{len(piezas):02d}.mp4"
        pieza(descargar(cl, f"{d}/clips"), p, largo, fundido=not piezas)
        piezas.append(p); t += largo
    lista = f"{d}/l{i:03d}.txt"
    with open(lista, "w") as f:
        f.writelines(f"file '{os.path.basename(p)}'\n" for p in piezas)
    salida = f"{d}/e{i:03d}.mp4"
    c.run([c.ffmpeg(), "-y", "-f", "concat", "-safe", "0", "-i", lista, "-c", "copy", salida])
    for p in piezas:
        os.remove(p)
    return salida


def musica(total, ruta, semilla):
    """Música de fondo: las canciones de assets/musica si las hay; si no, un colchón de acordes lentos."""
    SR = 44100; N = int(total * SR); t = np.arange(N) / SR; rng = np.random.default_rng(semilla)
    propias = sorted(glob.glob(os.path.join(c.REPO, "assets", "musica", "*.mp3")) + glob.glob(os.path.join(c.REPO, "assets", "musica", "*.m4a")))
    if propias:
        import subprocess
        crudo = subprocess.run([c.ffmpeg(), "-loglevel", "error", "-stream_loop", "-1", "-i", propias[semilla % len(propias)],
                                "-t", f"{total:.2f}", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
        m = np.frombuffer(crudo, "<i2").astype(float) / 32768; m = np.pad(m, (0, max(N - len(m), 0)))[:N]
    else:
        acordes = [(196.0, 246.94, 293.66), (174.61, 220.0, 261.63), (220.0, 261.63, 329.63), (164.81, 207.65, 246.94)]
        m = np.zeros(N); dur = 8.0
        for i in range(int(total / dur) + 2):
            a0 = int(i * dur * SR); a1 = min(int((i + 1.6) * dur * SR), N)
            if a0 >= N:
                break
            tt = np.arange(a1 - a0) / SR; env = np.sin(np.pi * np.clip(tt / ((a1 - a0) / SR), 0, 1)) ** 2; ac = acordes[i % 4]
            pad = sum(np.sin(2 * np.pi * f * tt + 0.3 * np.sin(2 * np.pi * 0.15 * tt)) + 0.5 * np.sin(2 * np.pi * f * 1.003 * tt) for f in ac)
            m[a0:a1] += env * (0.05 * pad + 0.05 * np.sin(np.pi * ac[0] * tt))
    m *= np.minimum(t / 2, 1) * np.minimum((total - t) / 4, 1)
    m = 0.20 * m / (np.max(np.abs(m)) or 1)
    with wave.open(ruta, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(m, -1, 1) * 32767).astype("<i2").tobytes())


def montar(v):
    d = c.carpeta(v); os.makedirs(f"{d}/clips", exist_ok=True); FF = c.ffmpeg()
    escenas, durs = v["guion"]["escenas"], v["duraciones"]
    semilla = sum(map(ord, v["id"])); rnd = random.Random(semilla); usados = set()
    partes = []
    for i, (e, dur) in enumerate(zip(escenas, durs)):
        partes.append(escena_video(i, dur, e, v["tema"], usados, d, rnd))
        if i % 10 == 0:
            c.log(A, f"escena {i + 1}/{len(escenas)} · {sum(durs[:i + 1]) / 60:.1f} de {sum(durs) / 60:.1f} min")
    with open(f"{d}/escenas.txt", "w") as f:
        f.writelines(f"file '{os.path.basename(p)}'\n" for p in partes)
    c.run([FF, "-y", "-f", "concat", "-safe", "0", "-i", f"{d}/escenas.txt", "-c", "copy", f"{d}/imagen.mp4"])
    with open(f"{d}/audios.txt", "w") as f:
        f.writelines(f"file 'voz{i:02d}.wav'\n" for i in range(len(escenas)))
    c.run([FF, "-y", "-f", "concat", "-safe", "0", "-i", f"{d}/audios.txt", "-c:a", "pcm_s16le", f"{d}/voz.wav"])
    total = sum(durs); musica(total, f"{d}/musica.wav", semilla)
    salida = f"{d}/video.mp4"
    c.run([FF, "-y", "-i", f"{d}/imagen.mp4", "-i", f"{d}/voz.wav", "-i", f"{d}/musica.wav", "-filter_complex",
           "[1:a]aresample=44100,asplit[v][clave];[2:a][clave]sidechaincompress=threshold=0.04:ratio=3:attack=30:release=400[m];"
           "[v][m]amix=inputs=2:normalize=0,alimiter=limit=0.95[a]",
           "-map", "0:v", "-map", "[a]", "-t", f"{total:.3f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", salida])
    for p in partes + [f"{d}/imagen.mp4", f"{d}/voz.wav", f"{d}/musica.wav"] + glob.glob(f"{d}/l[0-9]*.txt"):
        os.remove(p)
    shutil.rmtree(f"{d}/clips", ignore_errors=True)  # los clips pesan cientos de MB
    return salida


def ejecutar():
    hechos = []
    if not FAKE and not hay_clave():
        if c.en_etapa("animacion"):
            c.log(A, "falta PEXELS_API_KEY o PIXABAY_API_KEY: los vídeos esperan en la etapa de animación")
        return hechos
    for v in c.en_etapa("animacion"):
        try:
            salida = montar(v); dur = c.duracion(salida)
            c.actualizar(v, "publicar", f"vídeo de {dur / 60:.1f} min", video=salida, duracion=dur)
            c.log(A, f"→ vídeo montado: {dur / 60:.1f} min, {os.path.getsize(salida) / 1e6:.0f} MB"); hechos.append(v)
        except Exception as e:
            c.log(A, "ERROR", e); c.actualizar(v, "error", f"animador: {e}")
    return hechos


if __name__ == "__main__":
    ejecutar()
