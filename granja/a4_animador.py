"""AGENTE 4 · ANIMADOR
Dibuja cada escena con su plantilla y la anima SIN REPETIRSE: cada escena recibe una entrada de
contenido, un movimiento de cámara y una transición distintos de los de la escena anterior, y no
se vuelve a usar una combinación hasta haber gastado todas. Después monta el vídeo con la voz,
música de fondo que se agacha cuando habla el narrador y un «whoosh» en cada transición."""
import glob, itertools, math, os, random, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
import comun as c

A = "4·animador"
W, H, FPS = 1920, 1080, 25
T_TRANS = 0.35  # duración de cada transición
ROJO = (203, 53, 43); BLANCO = (255, 255, 255); GRIS = (200, 204, 220); AMBAR = (240, 175, 45)
VERDE = (46, 190, 110); AZUL = (40, 90, 200); TARJETA = (255, 255, 255, 22); BORDE = (255, 255, 255, 50)
FB, FR = c.fuente(True), c.fuente(False)
B = lambda s: ImageFont.truetype(FB, int(s)); R = lambda s: ImageFont.truetype(FR, int(s))

ENTRADAS = ["abajo", "derecha", "izquierda", "arriba", "fundido"]
CAMARAS = ["acerca", "aleja", "pan_der", "pan_izq", "sube", "baja"]
TRANSICIONES = ["slideleft", "wipeup", "circleopen", "smoothleft", "fadeblack", "slideup", "radial", "dissolve", "wiperight", "smoothup"]


# ------------------------------------------------------------------ dibujo
def escudo(nombre):
    if not nombre:
        return None
    ruta = os.path.join(c.REPO, "public", "escudos", nombre + ".png")
    return Image.open(ruta).convert("RGBA") if os.path.isfile(ruta) else None


def pegar(im, e, cx, cy, tam):
    if e is None:
        return
    e = e.copy(); e.thumbnail((tam, tam)); im.alpha_composite(e, (int(cx - e.width / 2), int(cy - e.height / 2)))


def fondo_base(semilla):
    rnd = random.Random(semilla)
    y, x = np.mgrid[0:H // 4, 0:W // 4]
    k = x / (W / 4) * 0.55 + y / (H / 4) * 0.45
    g = np.stack([8 + 40 * k, 12 + 4 * k, 30 + 8 * (1 - k)], -1).astype("uint8")
    im = Image.fromarray(g).resize((W, H), Image.BILINEAR).convert("RGBA")
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    for i in range(-H, W, 120):
        d.polygon([(i, H), (i + 40, H), (i + 40 + H * 0.6, 0), (i + H * 0.6, 0)], fill=(255, 255, 255, 7) if (i // 120) % 2 else ROJO + (10,))
    im = Image.alpha_composite(im, capa)
    luz = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(luz)
    a, b = rnd.randint(-400, 300), rnd.randint(1100, 1500)  # brillos en sitio distinto cada escena
    dl.ellipse([a, -350, a + 1200, 450], fill=ROJO + (90,)); dl.ellipse([b, 500, b + 1100, 1400], fill=AZUL + (80,))
    im = Image.alpha_composite(im, luz.filter(ImageFilter.GaussianBlur(160)))
    vin = Image.new("L", (W, H), 0); ImageDraw.Draw(vin).ellipse([-W * 0.25, -H * 0.35, W * 1.25, H * 1.35], fill=255)
    return Image.composite(im, Image.new("RGBA", (W, H), (0, 0, 0, 255)), vin.filter(ImageFilter.GaussianBlur(220)))


def ajustar(d, texto, fuente_fn, tam, ancho, max_lineas=3):
    """Parte el texto en líneas y reduce el tamaño hasta que quepa. Devuelve (lineas, fuente)."""
    while tam > 18:
        f = fuente_fn(tam); lineas, actual = [], ""
        for p in texto.split():
            prueba = (actual + " " + p).strip()
            if d.textlength(prueba, font=f) <= ancho:
                actual = prueba
            else:
                lineas.append(actual); actual = p
        lineas.append(actual)
        if len(lineas) <= max_lineas and all(d.textlength(l, font=f) <= ancho for l in lineas):
            return lineas, f
        tam *= 0.92
    return [texto], fuente_fn(18)


def texto(d, xy, t, fuente_fn, tam, ancho, color=BLANCO, max_lineas=3, anchor="mm", interlinea=1.15):
    lineas, f = ajustar(d, t, fuente_fn, tam, ancho, max_lineas)
    alto = f.size * interlinea; x, y = xy
    y0 = y - alto * (len(lineas) - 1) / 2 if anchor[1] == "m" else y
    for i, l in enumerate(lineas):
        d.text((x, y0 + i * alto), l, font=f, fill=color, anchor=anchor)


def tarjeta(d, caja, radio=24):
    d.rounded_rectangle(caja, radio, fill=TARJETA, outline=BORDE, width=2)


def cabecera(im, e, n, total):
    d = ImageDraw.Draw(im, "RGBA")
    if e["titulo"] and e["plantilla"] not in ("portada", "frase"):
        d.rounded_rectangle([60, 64, 72, 150 if e["subtitulo"] else 130], 6, fill=ROJO)
        texto(d, (96, 70), e["titulo"].upper(), B, 74, 1450, max_lineas=1, anchor="la")
        if e["subtitulo"]:
            texto(d, (98, 166), e["subtitulo"], R, 36, 1450, GRIS, max_lineas=1, anchor="la")
    d.rectangle([0, H - 58, W, H], fill=(0, 0, 0, 150)); d.rectangle([0, H - 58, W, H - 55], fill=ROJO)
    d.text((90, H - 29), f"{c.CFG['canal'].upper()} · {c.CFG['web']}", font=B(26), fill=BLANCO, anchor="lm")
    # barra de progreso: da sensación de avance (ayuda a la retención)
    d.rectangle([W - 390, H - 34, W - 90, H - 24], fill=(255, 255, 255, 40))
    d.rectangle([W - 390, H - 34, W - 390 + 300 * (n + 1) / total, H - 24], fill=ROJO)
    if e["plantilla"] != "portada":
        pegar(im, escudo(e["escudo"]), W - 130, 110, 120)


def capa_contenido(e):
    """Todo lo que entra animado en la escena, sobre transparente."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im, "RGBA"); p = e["plantilla"]
    cif, pts = e["cifras"], e["puntos"]
    if p == "portada":
        esc = escudo(e["escudo"] or "escudoB")
        pegar(im, esc, W / 2, 330, 300)
        texto(d, (W / 2, 610), e["titulo"].upper(), B, 104, 1700, max_lineas=2)
        if e["subtitulo"]:
            texto(d, (W / 2, 790), e["subtitulo"], R, 50, 1500, GRIS, max_lineas=2)
    elif p == "frase":
        texto(d, (W / 2, H / 2 - 30), e["frase"] or e["titulo"], B, 120, 1650, max_lineas=3)
        d.rounded_rectangle([W / 2 - 160, H / 2 + 170, W / 2 + 160, H / 2 + 182], 6, fill=ROJO)
    elif p == "cita":
        tarjeta(d, [160, 270, 1760, 900])
        d.text((230, 250), "“", font=B(260), fill=ROJO, anchor="la")
        texto(d, (W / 2, 560), e["frase"], B, 70, 1350, max_lineas=4)
        if e["autor"]:
            d.text((W / 2, 830), "— " + e["autor"], font=R(44), fill=AMBAR, anchor="mm")
    elif p == "comparativa" and len(cif) >= 2:
        for i, (cx, col) in enumerate(((525, VERDE), (1395, ROJO))):
            tarjeta(d, [cx - 395, 290, cx + 395, 840])
            texto(d, (cx, 480), cif[i]["valor"], B, 170, 720, col, max_lineas=1)
            texto(d, (cx, 690), cif[i]["texto"], R, 44, 680, GRIS, max_lineas=2)
        d.ellipse([W / 2 - 70, 495, W / 2 + 70, 635], fill=ROJO); d.text((W / 2, 565), "VS", font=B(60), fill=BLANCO, anchor="mm")
    elif p in ("cifras", "comparativa"):
        cif = cif[:6] or [{"valor": "—", "texto": e["subtitulo"]}]
        filas = [cif[:3], cif[3:]] if len(cif) > 3 else [cif]
        alto = 300 if len(filas) == 2 else 420; y0 = 290 if len(filas) == 2 else 360
        colores = itertools.cycle([ROJO, BLANCO, AMBAR, BLANCO])
        for f, fila in enumerate(filas):
            ancho = (1660 - 60 * (len(fila) - 1)) / len(fila)
            for j, cf in enumerate(fila):
                x = 130 + j * (ancho + 60); y = y0 + f * (alto + 40)
                tarjeta(d, [x, y, x + ancho, y + alto])
                texto(d, (x + ancho / 2, y + alto * 0.42), cf["valor"], B, alto * 0.36, ancho - 40, next(colores), max_lineas=1)
                texto(d, (x + ancho / 2, y + alto * 0.80), cf["texto"], R, 32, ancho - 50, GRIS, max_lineas=2)
    elif p == "lista":
        pts = pts[:5]; h = min(150, (720 - 20 * len(pts)) / max(len(pts), 1))
        for i, pt in enumerate(pts):
            y = 270 + i * (h + 20)
            tarjeta(d, [130, y, 1790, y + h])
            d.ellipse([165, y + h / 2 - 40, 245, y + h / 2 + 40], fill=ROJO); d.text((205, y + h / 2), str(i + 1), font=B(48), fill=BLANCO, anchor="mm")
            ancho_txt = 1020 if pt["etiqueta"] else 1420
            texto(d, (290, y + h * 0.36), pt["titulo"], B, 46, ancho_txt, max_lineas=1, anchor="lm")
            texto(d, (290, y + h * 0.74), pt["texto"], R, 30, ancho_txt, GRIS, max_lineas=1, anchor="lm")
            if pt["etiqueta"]:
                col = AMBAR if "DUDA" in pt["etiqueta"].upper() else ROJO
                d.rounded_rectangle([1370, y + 30, 1750, y + h - 30], 20, fill=col)
                texto(d, (1560, y + h / 2), pt["etiqueta"].upper(), B, 34, 350, (30, 20, 10) if col == AMBAR else BLANCO, max_lineas=1)
    elif p == "cronologia":
        pts = pts[:5]; paso = 1600 / max(len(pts), 1)
        d.rounded_rectangle([160, 520, 1760, 532], 6, fill=(255, 255, 255, 90))
        for i, pt in enumerate(pts):
            cx = 160 + paso * (i + 0.5)
            d.ellipse([cx - 26, 500, cx + 26, 552], fill=ROJO, outline=BLANCO, width=5)
            texto(d, (cx, 430), pt["titulo"], B, 48, paso - 30, max_lineas=2)
            texto(d, (cx, 660), pt["texto"], R, 32, paso - 40, GRIS, max_lineas=4)
    return im


# ------------------------------------------------------------------ animación sin repetirse
class SinRepetir:
    """Recorre las opciones barajadas; no repite ninguna hasta gastarlas todas ni dos veces seguidas."""
    def __init__(self, opciones, semilla):
        self.op, self.rnd, self.bolsa, self.ultima = list(opciones), random.Random(semilla), [], None

    def siguiente(self):
        if not self.bolsa:
            self.bolsa = self.op[:]; self.rnd.shuffle(self.bolsa)
            if self.bolsa[-1] == self.ultima:
                self.bolsa.insert(0, self.bolsa.pop())
        self.ultima = self.bolsa.pop()
        return self.ultima


def filtro_escena(entrada, camara, n, primera=False):
    e = 0.2 if primera else 0.55  # segundos que tarda en entrar el contenido; el gancho entra casi de golpe
    desliz = {"abajo": ("0", f"220*pow(max(0,1-t/{e}),3)"), "arriba": ("0", f"-220*pow(max(0,1-t/{e}),3)"),
              "derecha": (f"300*pow(max(0,1-t/{e}),3)", "0"), "izquierda": (f"-300*pow(max(0,1-t/{e}),3)", "0"),
              "fundido": ("0", "0")}[entrada]
    k = f"on/{n}"
    z, x, y = {"acerca": (f"1+0.10*{k}", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),
               "aleja": (f"1.10-0.10*{k}", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),
               "pan_der": ("1.08", f"(iw-iw/zoom)*{k}", "ih/2-(ih/zoom/2)"),
               "pan_izq": ("1.08", f"(iw-iw/zoom)*(1-{k})", "ih/2-(ih/zoom/2)"),
               "sube": ("1.08", "iw/2-(iw/zoom/2)", f"(ih-ih/zoom)*(1-{k})"),
               "baja": ("1.08", "iw/2-(iw/zoom/2)", f"(ih-ih/zoom)*{k}")}[camara]
    return (f"[1:v]format=rgba,fade=t=in:st=0:d={e}:alpha=1[c];"
            f"[0:v][c]overlay=x='{desliz[0]}':y='{desliz[1]}':eval=frame,scale=2400:1350,"
            f"zoompan=z='{z}':x='{x}':y='{y}':d=1:s={W}x{H}:fps={FPS},format=yuv420p[v]")


# ------------------------------------------------------------------ audio
def musica_y_whoosh(total, cortes, ruta, semilla):
    SR = 44100; N = int(total * SR); t = np.arange(N) / SR; rng = np.random.default_rng(semilla)
    propias = sorted(glob.glob(os.path.join(c.REPO, "assets", "musica", "*.mp3")) + glob.glob(os.path.join(c.REPO, "assets", "musica", "*.m4a")))
    if propias:
        import subprocess
        crudo = subprocess.run([c.ffmpeg(), "-loglevel", "error", "-stream_loop", "-1", "-i", propias[semilla % len(propias)],
                                "-t", f"{total:.2f}", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
        m = np.frombuffer(crudo, "<i2").astype(float) / 32768; m = np.pad(m, (0, max(N - len(m), 0)))[:N]
    else:  # colchón de acordes sintetizado + murmullo de grada
        acordes = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (261.63, 329.63, 392.0), (196.0, 246.94, 293.66)]
        m = np.zeros(N); dur = 6.0
        for i in range(int(total / dur) + 2):
            a0 = int(i * dur * SR); a1 = min(int((i + 1.6) * dur * SR), N)
            if a0 >= N:
                break
            tt = np.arange(a1 - a0) / SR; env = np.sin(np.pi * np.clip(tt / ((a1 - a0) / SR), 0, 1)) ** 2; ac = acordes[i % 4]
            pad = sum(np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 1.003 * tt) for f in ac)
            m[a0:a1] += env * (0.05 * pad + 0.06 * np.sin(np.pi * ac[0] * tt))
        esp = np.fft.rfft(rng.standard_normal(N)); fr = np.fft.rfftfreq(N, 1 / SR); esp[(fr < 250) | (fr > 1600)] = 0
        grada = np.fft.irfft(esp, N); m += 0.06 * grada / (np.max(np.abs(grada)) or 1)
    m *= np.minimum(t / 1.0, 1) * np.minimum((total - t) / 3, 1)
    m = 0.22 * m / (np.max(np.abs(m)) or 1)
    lw = int(0.6 * SR); xw = np.arange(lw) / lw; ruido = rng.standard_normal(lw); fil = np.zeros(lw); yv = 0.0
    for k in range(lw):
        yv += (0.02 + 0.25 * math.sin(math.pi * xw[k])) * (ruido[k] - yv); fil[k] = yv
    whoosh = fil / np.max(np.abs(fil)) * np.sin(np.pi * xw) ** 2 * 0.18
    for ct in cortes:
        a = max(int((ct - 0.3) * SR), 0); b = min(a + lw, N); m[a:b] += whoosh[:b - a]
    with wave.open(ruta, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(m, -1, 1) * 32767).astype("<i2").tobytes())


# ------------------------------------------------------------------ montaje
def cierre_canal(ruta):
    canal = os.path.join(c.REPO, "videos", "imagenes", "canal-diario-colchonero.jpg")
    if not os.path.isfile(canal):
        return False
    im = Image.open(canal).convert("RGB")
    f = im.resize((int(im.width * H / im.height), H)).crop((0, 0, W, H)).filter(ImageFilter.GaussianBlur(30))
    f = ImageEnhance.Brightness(f).enhance(0.5); im.thumbnail((W, H)); f.paste(im, ((W - im.width) // 2, (H - im.height) // 2))
    f.save(ruta); return True


def animar(v):
    d = c.carpeta(v); FF = c.ffmpeg(); escenas = v["guion"]["escenas"]; durs = list(v["duraciones"])
    semilla = sum(map(ord, v["id"]))
    ent, cam, tra = SinRepetir(ENTRADAS, semilla), SinRepetir(CAMARAS, semilla + 1), SinRepetir(TRANSICIONES, semilla + 2)
    audios = [f"{d}/voz{i:02d}.wav" for i in range(len(escenas))]
    plan, segs = [], []
    for i, e in enumerate(escenas):
        fondo = fondo_base(semilla + i); cabecera(fondo, e, i, len(escenas))
        fondo.convert("RGB").save(f"{d}/fondo{i:02d}.png"); capa_contenido(e).save(f"{d}/capa{i:02d}.png")
        Image.alpha_composite(fondo, capa_contenido(e)).convert("RGB").save(f"{d}/escena{i:02d}.jpg", quality=90)
        plan.append({"entrada": ent.siguiente(), "camara": cam.siguiente(), "transicion": tra.siguiente()})
    if cierre_canal(f"{d}/cierre.png"):  # 2,5 s finales con la portada del canal, solo música
        Image.new("RGBA", (W, H), (0, 0, 0, 0)).save(f"{d}/capa_cierre.png")
        c.run([FF, "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", "2.5", f"{d}/voz_cierre.wav"])
        audios.append(f"{d}/voz_cierre.wav"); durs.append(2.5)
        plan.append({"entrada": "fundido", "camara": "acerca", "transicion": "fadeblack"})
    for i, (p, dur) in enumerate(zip(plan, durs)):
        cierre = i == len(escenas)
        fondo, capa = (f"{d}/cierre.png", f"{d}/capa_cierre.png") if cierre else (f"{d}/fondo{i:02d}.png", f"{d}/capa{i:02d}.png")
        largo = dur + (T_TRANS if i < len(plan) - 1 else 0)  # cada clip dura un poco más para solapar la transición
        n = int(largo * FPS) + 1; seg = f"{d}/seg{i:02d}.mp4"
        c.run([FF, "-y", "-loop", "1", "-framerate", str(FPS), "-i", fondo, "-loop", "1", "-framerate", str(FPS), "-i", capa,
               "-filter_complex", filtro_escena(p["entrada"], p["camara"], n, i == 0), "-map", "[v]", "-t", f"{largo:.3f}",
               "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", seg])
        segs.append(seg); c.log(A, f"escena {i}: {p['entrada']} · {p['camara']} · {p['transicion']} · {dur:.1f}s")
    # Transiciones encadenadas: la escena k empieza a entrar justo cuando empieza su locución
    entradas = sum((["-i", s] for s in segs), [])
    fc, previo, offset, cortes = [], "[0:v]", 0.0, []
    for k in range(1, len(segs)):
        offset += durs[k - 1]; cortes.append(offset)
        sal = f"[x{k}]" if k < len(segs) - 1 else "[v]"
        fc.append(f"{previo}[{k}:v]xfade=transition={plan[k - 1]['transicion']}:duration={T_TRANS}:offset={offset:.3f}{sal}")
        previo = sal
    with open(f"{d}/audios.txt", "w") as f:
        f.writelines(f"file '{os.path.basename(a)}'\n" for a in audios)
    c.run([FF, "-y", "-f", "concat", "-safe", "0", "-i", f"{d}/audios.txt", "-c:a", "pcm_s16le", f"{d}/voz.wav"])
    c.run([FF, "-y", *entradas, "-filter_complex", ";".join(fc) if fc else "[0:v]null[v]", "-map", "[v]",
           "-c:v", "libx264", "-crf", "21", "-preset", "veryfast", "-pix_fmt", "yuv420p", f"{d}/imagen.mp4"])
    total = sum(durs)
    musica_y_whoosh(total, cortes, f"{d}/musica.wav", semilla)
    salida = f"{d}/video.mp4"
    c.run([FF, "-y", "-i", f"{d}/imagen.mp4", "-i", f"{d}/voz.wav", "-i", f"{d}/musica.wav", "-filter_complex",
           "[1:a]aresample=44100,asplit[v][clave];[2:a][clave]sidechaincompress=threshold=0.04:ratio=3:attack=30:release=400[m];"
           "[v][m]amix=inputs=2:normalize=0,alimiter=limit=0.95[a]",
           "-map", "0:v", "-map", "[a]", "-t", f"{total:.3f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
           "-movflags", "+faststart", salida])
    return salida, plan


def ejecutar():
    hechos = []
    for v in c.en_etapa("animacion"):
        try:
            salida, plan = animar(v)
            dur = c.duracion(salida)
            c.actualizar(v, "miniaturas", f"vídeo de {dur:.0f} s", video=salida, duracion=dur, plan_animacion=plan)
            c.log(A, "→ vídeo montado:", salida); hechos.append(v)
        except Exception as e:
            c.log(A, "ERROR", e); c.actualizar(v, "error", f"animador: {e}")
    return hechos


if __name__ == "__main__":
    ejecutar()
