"""Previa PSV - Atlético (Champions, jornada 6, 9 dic 2026). Portada y paneles."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from paneles import F, borde, esc, ATM, ESC, REC, R, ROJO, AMARILLO, BLANCO
import estadio

OUT = R + "videos/imagenes/previa-psv/"; os.makedirs(OUT, exist_ok=True)
PSV = ESC + "psv.png"
VW, VH = 1080, 1920

def capa_glow(tam, dibujar, blur, color):
    c = Image.new("L", tam, 0); dibujar(ImageDraw.Draw(c))
    g = Image.new("RGBA", tam, color + (0,)); g.putalpha(c.filter(ImageFilter.GaussianBlur(blur))); return g

def portada():
    im = estadio.fondo(VW, VH, semilla=21, horizonte=0.6).convert("RGBA")
    im.alpha_composite(Image.new("RGBA", (VW, VH), (10, 30, 120, 120)))  # noche europea (azul)
    # focos / destellos
    rng = np.random.default_rng(5); fl = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); df = ImageDraw.Draw(fl)
    for _ in range(40):
        x, y, r = rng.integers(0, VW), rng.integers(0, 900), rng.integers(3, 9)
        df.ellipse([x - r, y - r, x + r, y + r], fill=(200, 220, 255, 200))
    im.alpha_composite(fl.filter(ImageFilter.GaussianBlur(3))); im.alpha_composite(fl.filter(ImageFilter.GaussianBlur(14)))
    # viñeta
    yy, xx = np.mgrid[0:VH, 0:VW]; dist = np.sqrt(((xx - VW / 2) / VW) ** 2 + ((yy - VH * 0.45) / VH) ** 2)
    neg = Image.new("RGBA", (VW, VH), (0, 0, 10, 255)); neg.putalpha(Image.fromarray((np.clip(dist * 2.0 - 0.3, 0, 1) * 230).astype(np.uint8))); im.alpha_composite(neg)
    # Julián
    j = Image.open(REC + "julian.png").convert("RGBA"); j = j.crop(j.getbbox())
    alto = 1250; j = j.resize((round(j.width * alto / j.height), alto), Image.LANCZOS)
    if j.width > 1000: j = j.crop(((j.width - 1000) // 2, 0, (j.width + 1000) // 2, j.height))
    a = np.asarray(j.getchannel("A"), np.float32); n = 300; a[-n:] *= np.linspace(1, 0, n)[:, None]; j.putalpha(Image.fromarray(a.astype(np.uint8)))
    x0, y0 = (VW - j.width) // 2, 380
    ak = Image.new("L", (VW, VH), 0); ak.paste(j.getchannel("A"), (x0, y0))
    for col, bl in (((60, 120, 255), 45), ((255, 50, 40), 18)):
        g = Image.new("RGBA", (VW, VH), col + (0,)); g.putalpha(ak.filter(ImageFilter.GaussianBlur(bl))); im.alpha_composite(g)
    im.alpha_composite(j, (x0, y0))
    # escudos arriba, misma altura, y VS
    d = ImageDraw.Draw(im)
    for cx in (210, VW - 210):
        im.alpha_composite(capa_glow((VW, VH), lambda dd, cx=cx: dd.ellipse([cx - 120, 60, cx + 120, 300], fill=255), 40, (255, 255, 255)))
    # misma altura exacta (sin tope de ancho: el escudo del PSV es ovalado)
    for ruta, cx in ((ATM, 210), (PSV, VW - 210)):
        e = Image.open(ruta).convert("RGBA"); e = e.crop(e.getbbox()); e = e.resize((round(e.width * 190 / e.height), 190), Image.LANCZOS)
        im.alpha_composite(e, (int(cx - e.width / 2), 180 - 95))
    d = ImageDraw.Draw(im)
    borde(d, (VW / 2, 180), "VS", F(110), (230, 235, 245), 10)
    # franja oscura para el texto
    banda = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); ImageDraw.Draw(banda).rectangle([0, 1270, VW, VH], fill=(0, 0, 0, 170))
    im.alpha_composite(banda.filter(ImageFilter.GaussianBlur(40))); d = ImageDraw.Draw(im)
    borde(d, (VW / 2, 1400), "OBLIGADOS", F(150), AMARILLO, 14)
    borde(d, (VW / 2, 1570), "A GANAR", F(175), BLANCO, 15)
    w = d.textlength("PSV vs ATLETI · 21:00", font=F(56))
    d.rounded_rectangle([VW / 2 - w / 2 - 34, 1700, VW / 2 + w / 2 + 34, 1800], 20, fill=ROJO)
    d.text((VW / 2, 1750), "PSV vs ATLETI · 21:00", font=F(56), fill=BLANCO, anchor="mm")
    im.convert("RGB").save(OUT + "00_portada.jpg", quality=93)

def portada_usuario():
    """Portada del usuario (IA) con escudos reales (PSV local a la izquierda) y Julián en lugar del jugador inventado."""
    import cv2
    from scipy import ndimage
    O = OUT + "originales/"
    src = Image.open(O + "portada_usuario.png").convert("RGB"); a = np.asarray(src).copy(); H, W = a.shape[:2]
    pm = ndimage.binary_dilation(np.asarray(Image.open(O + "portada_usuario_mascara.png")) > 60, iterations=18); pm[1250:] = False
    cm = np.zeros((H, W), np.uint8)
    cv2.rectangle(cm, (40, 35), (395, 440), 255, -1); cv2.ellipse(cm, (880, 215), (215, 165), 0, 0, 360, 255, -1)
    mask = ((pm | (cm > 0)) * 255).astype(np.uint8)
    inp = cv2.inpaint(cv2.cvtColor(cv2.resize(a, (W // 3, H // 3)), cv2.COLOR_RGB2BGR), cv2.resize(mask, (W // 3, H // 3)), 25, cv2.INPAINT_TELEA)
    inp = cv2.GaussianBlur(cv2.cvtColor(cv2.resize(inp, (W, H), interpolation=cv2.INTER_CUBIC), cv2.COLOR_BGR2RGB), (0, 0), 6)
    mf = cv2.GaussianBlur(mask.astype(np.float32) / 255, (0, 0), 8)[..., None]
    im = Image.fromarray((a * (1 - mf) + inp * mf).astype(np.uint8)).convert("RGBA")
    j = Image.open(REC + "julian.png").convert("RGBA"); j = j.crop(j.getbbox()); j = j.resize((1080, round(j.height * 1080 / j.width)), Image.LANCZOS)
    ak = Image.new("L", (W, H), 0); ak.paste(j.getchannel("A"), (0, 330))
    for col, bl in (((60, 120, 255), 40), ((255, 40, 30), 16)):
        g = Image.new("RGBA", (W, H), col + (0,)); g.putalpha(ak.filter(ImageFilter.GaussianBlur(bl))); im.alpha_composite(g)
    im.alpha_composite(j, (0, 330))
    yy = np.arange(H)[:, None]; al = np.clip((yy - 1450) / 250, 0, 1) * 235
    sh = Image.new("RGBA", (W, H), (60, 0, 10, 0)); sh.putalpha(Image.fromarray(np.repeat(al, W, 1).astype(np.uint8))); im.alpha_composite(sh)
    # escudos: local (PSV) a la izquierda, Atleti a la derecha; misma altura
    for ruta, cx in ((PSV, 225), (ATM, 875)):
        e = Image.open(ruta).convert("RGBA"); e = e.crop(e.getbbox())
        sc = min(270 / e.height, 300 / e.width)  # misma caja: el óvalo del PSV no puede verse más grande
        e = e.resize((round(e.width * sc), round(e.height * sc)), Image.LANCZOS)
        x, y = int(cx - e.width / 2), int(225 - e.height / 2)
        gl = Image.new("L", (W, H), 0); gl.paste(e.getchannel("A"), (x, y))
        g = Image.new("RGBA", (W, H), (255, 255, 255, 0)); g.putalpha(gl.filter(ImageFilter.GaussianBlur(22)).point(lambda p: int(p * 0.85))); im.alpha_composite(g)
        im.alpha_composite(e, (x, y))
    hsv = cv2.cvtColor(np.asarray(src), cv2.COLOR_RGB2HSV)
    band = np.zeros((H, W), bool); band[1240:1780, :] = True
    txt = ndimage.binary_fill_holes(ndimage.binary_closing((hsv[..., 2] < 75) & band, iterations=2)); txt[1775:] = True
    o = src.convert("RGBA"); o.putalpha(Image.fromarray((txt * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))); im.alpha_composite(o)
    # banda de abajo: el nombre del estadio en lugar de "PSV vs ATLETI · 21:00"
    banda = Image.new("RGBA", (W, H), (0, 0, 0, 0)); db = ImageDraw.Draw(banda)
    db.polygon([(100, 1762), (1015, 1745), (995, 1895), (85, 1912)], fill=(200, 20, 25, 255))
    im.alpha_composite(banda.filter(ImageFilter.GaussianBlur(1.5)))
    t = Image.new("RGBA", (W, 200), (0, 0, 0, 0)); dt = ImageDraw.Draw(t)
    dt.text((W / 2, 100), "PHILIPS STADION", font=F(84), fill=BLANCO, anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
    t = t.transform(t.size, Image.AFFINE, (1, 0.22, -22, 0, 1, 0), resample=Image.BICUBIC)  # cursiva
    im.alpha_composite(t, (0, 1728))
    im.convert("RGB").save(OUT + "00_portada.jpg", quality=94)

if __name__ == "__main__":
    # portada()  # la portada es la del usuario, retocada:
    portada_usuario()
