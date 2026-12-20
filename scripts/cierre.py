"""Pantalla final de los Shorts (1080x1920): el Metropolitano de fondo, el oso y «SUSCRÍBETE».

python3 scripts/cierre.py          → videos/imagenes/cierre/cierre_vertical.png (fija)
cierre.animada(destino.mp4)        → versión animada (~2,4 s): el oso ruge (fotogramas de
                                     videos/imagenes/cierre/oso_anim/, sacados de la animación del usuario),
                                     el brillo late, la mano pulsa el botón y la campana suena.
"""
import glob, math, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
from paneles import F, borde, BLANCO, R

OUT = R + "videos/imagenes/cierre/"
W, H = 1080, 1920; RJ = (220, 20, 30)
OSO_W, OSO_Y = 800, 200
BX0, BY0, BX1, BY1 = 60, 1290, 1020, 1470       # botón
CAMPANA = (BX1 - 94, 1372)
MANO = (600, 1420)

def fondo():
    f = Image.open(OUT + "metropolitano.jpg").convert("RGB")
    sc = H / f.height; f = f.resize((round(f.width * sc), H), Image.LANCZOS)
    cx = round(f.width * 0.55); f = f.crop((cx - W // 2, 0, cx + W // 2, H))
    f = ImageEnhance.Brightness(f.filter(ImageFilter.GaussianBlur(4))).enhance(0.55).convert("RGBA")
    yy, xx = np.mgrid[0:H, 0:W]; dist = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * 0.36) / H) ** 2)
    neg = Image.new("RGBA", (W, H), (5, 0, 10, 255)); neg.putalpha(Image.fromarray((np.clip(dist * 2.0 - 0.3, 0, 1) * 200).astype(np.uint8)))
    f.alpha_composite(neg)
    return f

def oso_fijo():
    ban = Image.open(R + "videos/imagenes/canal-diario-colchonero.jpg").convert("RGB")
    oso = ban.crop((150, 10, 960, 793))
    return oso.resize((OSO_W, round(oso.height * OSO_W / oso.width)), Image.LANCZOS)

def capas():
    """Devuelve las piezas por separado para poder animarlas."""
    w, h = oso_fijo().size
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).polygon([(20, 20), (w - 20, 20), (w - 20, h * 0.66), (w / 2, h - 10), (20, h * 0.66)], fill=255)
    lay = Image.new("L", (W, H), 0); lay.paste(m, ((W - w) // 2, OSO_Y))
    glow = Image.new("RGBA", (W, H), (255, 50, 40, 255)); glow.putalpha(lay.filter(ImageFilter.MaxFilter(41)).filter(ImageFilter.GaussianBlur(45)).point(lambda p: int(p * 0.9)))
    marco = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    b = Image.new("RGBA", (W, H), (255, 255, 255, 255)); b.putalpha(lay.filter(ImageFilter.MaxFilter(21))); marco.alpha_composite(b)
    b = Image.new("RGBA", (W, H), RJ + (255,)); b.putalpha(lay.filter(ImageFilter.MaxFilter(11))); marco.alpha_composite(b)
    # textos fijos
    textos = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(textos)
    borde(d, (W / 2, 1150), "DIARIO COLCHONERO", F(84), BLANCO, 9)
    borde(d, (W / 2, 1720), "CADA DÍA, LO ÚLTIMO DEL ATLETI", ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf", 58), (255, 214, 0), 7)
    # botón (sin campana) con su sombra
    boton = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([BX0 + 8, BY0 + 14, BX1 + 8, BY1 + 14], 30, fill=(0, 0, 0, 170))
    boton.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(boton)
    d.rounded_rectangle([BX0, BY0, BX1, BY1], 30, fill=RJ, outline=BLANCO, width=6)
    d.rounded_rectangle([BX1 - 180, BY0 + 8, BX1 - 8, BY1 - 8], 24, fill=(240, 240, 240))
    d.rounded_rectangle([95, 1330, 235, 1430], 30, fill=BLANCO); d.polygon([(150, 1352), (150, 1408), (198, 1380)], fill=RJ)
    t = "SUSCRÍBETE"; tam = 120
    while d.textlength(t, font=F(tam)) > 560: tam -= 2
    d.text((260 + (BX1 - 190 - 260) / 2, 1380), t, font=F(tam), fill=BLANCO, anchor="mm")
    # campana en su capa (200x200, centrada en CAMPANA)
    camp = Image.new("RGBA", (200, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(camp); cx, cy = 100, 100
    d.pieslice([cx - 48, cy - 58, cx + 48, cy + 38], 180, 360, fill=RJ); d.rectangle([cx - 48, cy - 10, cx + 48, cy + 26], fill=RJ)
    d.polygon([(cx - 64, cy + 30), (cx + 64, cy + 30), (cx + 48, cy + 12), (cx - 48, cy + 12)], fill=RJ); d.ellipse([cx - 16, cy + 30, cx + 16, cy + 58], fill=RJ)
    # mano
    fe = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
    e = Image.new("RGBA", (160, 160), (0, 0, 0, 0)); ImageDraw.Draw(e).text((10, 10), "👆", font=fe, embedded_color=True); e = e.crop(e.getbbox())
    mano = e.resize((180, round(180 * e.height / e.width)), Image.LANCZOS)
    return dict(m=m, glow=glow, marco=marco, textos=textos, boton=boton, campana=camp, mano=mano)

def componer(base, c, oso, brillo=1.0, escala=1.0, giro=0.0, sube=0):
    im = base.copy()
    g = c["glow"]
    if brillo != 1.0:
        g = g.copy(); g.putalpha(g.getchannel("A").point(lambda p: min(255, int(p * brillo))))
    im.alpha_composite(g); im.alpha_composite(c["marco"])
    o = oso.convert("RGBA"); o.putalpha(c["m"]); im.alpha_composite(o, ((W - o.width) // 2, OSO_Y))
    im.alpha_composite(c["textos"])
    bot = c["boton"].copy()
    cam = c["campana"].rotate(giro, resample=Image.BICUBIC, center=(100, 50))
    bot.alpha_composite(cam, (CAMPANA[0] - 100, CAMPANA[1] - 100))
    if escala != 1.0:      # el botón «late» desde su centro
        ccx, ccy = (BX0 + BX1) / 2, (BY0 + BY1) / 2
        bw, bh = round(W * escala), round(H * escala)
        bot = bot.resize((bw, bh), Image.BICUBIC)
        im.alpha_composite(bot, (round(ccx - ccx * escala), round(ccy - ccy * escala)))
    else:
        im.alpha_composite(bot)
    im.alpha_composite(c["mano"], (MANO[0], MANO[1] - sube))
    return im

CAPAS = OUT + "capas/"

def cierre():
    """Imagen fija y capas para la versión animada (las capas se guardan ya dibujadas porque en
    GitHub Actions no están las fuentes Inter ni la de emojis)."""
    c, base = capas(), fondo()
    componer(base, c, oso_fijo()).convert("RGB").save(OUT + "cierre_vertical.png")
    os.makedirs(CAPAS, exist_ok=True)
    base.convert("RGB").save(CAPAS + "fondo.jpg", quality=92)
    for k, v in c.items(): v.save(CAPAS + k + ".png", optimize=True)

def cargar_capas():
    c = {k: Image.open(CAPAS + k + ".png") for k in ("m", "glow", "marco", "textos", "boton", "campana", "mano")}
    for k in c: c[k] = c[k].convert("L") if k == "m" else c[k].convert("RGBA")
    return Image.open(CAPAS + "fondo.jpg").convert("RGBA"), c

def animada(destino, fps=30, ffmpeg="ffmpeg"):
    """Vídeo del cierre animado, sin audio. Duración = ida y vuelta de los fotogramas del oso (~2,4 s)."""
    fr = sorted(glob.glob(OUT + "oso_anim/*.jpg"))
    osos = [Image.open(f).convert("RGB") for f in fr]
    seq = osos + osos[-2:0:-1]            # ida y vuelta, para que el oso vuelva a su postura
    seg = len(seq) / 16.0                 # la animación original va a 16 fps
    base, c = cargar_capas()
    n = round(seg * fps)
    p = subprocess.Popen([ffmpeg, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", destino], stdin=subprocess.PIPE)
    for i in range(n):
        t = i / fps
        oso = seq[min(int(t * 16), len(seq) - 1)]
        brillo = 0.75 + 0.35 * (0.5 + 0.5 * math.sin(2 * math.pi * t / 0.8))
        sube, escala, giro = 0, 1.0, 0.0
        for t0 in (0.5, 1.4):             # dos toques de la mano al botón
            k = t - t0
            if 0 <= k < 0.3: sube = max(sube, round(40 * math.sin(math.pi * k / 0.3)))
            if 0.1 <= k < 0.4: escala = 1 + 0.05 * math.sin(math.pi * (k - 0.1) / 0.3)
            if 0.15 <= k < 0.85: giro = 18 * math.sin(2 * math.pi * (k - 0.15) * 5) * (1 - (k - 0.15) / 0.7)
        p.stdin.write(componer(base, c, oso, brillo, escala, giro, sube).convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    if p.returncode: raise RuntimeError("ffmpeg falló al hacer el cierre animado")
    return destino

if __name__ == "__main__":
    cierre()
    if len(sys.argv) > 1: animada(sys.argv[1])
