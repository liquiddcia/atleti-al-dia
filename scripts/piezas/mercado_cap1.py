"""Mercado de invierno · Capítulo 1: los 4 agujeros del Atleti. Portada (del usuario) y paneles."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from paneles import logo, R, F, base, borde, ajustar, REC, W, H, ROJO, AMARILLO, BLANCO, GRIS, VERDE, CARD

OUT = R + "videos/imagenes/mercado-cap1/"; os.makedirs(OUT, exist_ok=True)
VW, VH = 1080, 1920

def portada_usuario():
    """Portada del usuario (ChatGPT) con el logo del canal en el hueco de la esquina."""
    import cv2
    src = Image.open(OUT + "originales/portada_usuario.png").convert("RGB").resize((VW, VH), Image.LANCZOS)
    a = np.asarray(src).copy(); mask = np.zeros((VH, VW), np.uint8); mask[14:142, 16:148] = 255
    a = cv2.inpaint(cv2.cvtColor(a, cv2.COLOR_RGB2BGR), mask, 9, cv2.INPAINT_TELEA)
    im = Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGB)).convert("RGBA")
    logo(im, 110, 40, 140)
    im.convert("RGB").save(OUT + "00_portada.jpg", quality=94)

def chip(d, cx, y, t, tam, fondo, col=BLANCO):
    w = d.textlength(t, font=F(tam)); d.rounded_rectangle([cx - w / 2 - 36, y - tam * 0.95, cx + w / 2 + 36, y + tam * 0.95], 24, fill=fondo)
    d.text((cx, y), t, font=F(tam), fill=col, anchor="mm")

def sello(im, cx, cy, t, tam=70, ang=-12, fondo=ROJO):
    s = Image.new("RGBA", (900, 300), (0, 0, 0, 0)); ds = ImageDraw.Draw(s)
    w = ds.textlength(t, font=F(tam)); ds.rounded_rectangle([450 - w / 2 - 30, 150 - tam * 0.8, 450 + w / 2 + 30, 150 + tam * 0.8], 18, fill=fondo, outline=BLANCO, width=6)
    ds.text((450, 150), t, font=F(tam), fill=BLANCO, anchor="mm")
    s = s.rotate(ang, expand=True, resample=Image.BICUBIC); im.alpha_composite(s, (int(cx - s.width / 2), int(cy - s.height / 2)))

# posiciones de los 4 agujeros en el campo (portería del Atleti abajo)
PUESTOS = {"LI": (690, 1010, "LATERAL IZQ."), "LD": (1230, 1010, "LATERAL DER."), "MC": (960, 770, "MEDIOCENTRO"), "DC": (960, 470, "DELANTERO")}

def campo(im, marcados, x0=560, x1=1360, y0=300, y1=1240):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x0, y0, x1, y1], 20, fill=(30, 100, 55))
    for k in range(8):
        if k % 2: d.rectangle([x0, y0 + k * (y1 - y0) / 8, x1, y0 + (k + 1) * (y1 - y0) / 8], fill=(34, 110, 60))
    lc = (150, 200, 160); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    d.rectangle([x0 + 20, y0 + 20, x1 - 20, y1 - 20], outline=lc, width=4); d.line([(x0 + 20, cy), (x1 - 20, cy)], fill=lc, width=4)
    d.ellipse([cx - 90, cy - 90, cx + 90, cy + 90], outline=lc, width=4)
    for yy, s_ in ((y0 + 20, 1), (y1 - 20, -1)):
        d.rectangle([cx - 200, min(yy, yy + s_ * 150), cx + 200, max(yy, yy + s_ * 150)], outline=lc, width=4)
    # escalar posiciones al campo dibujado
    def pos(p):
        px, py, _ = PUESTOS[p]; return x0 + (px - 560) * (x1 - x0) / 800, y0 + (py - 300) * (y1 - y0) / 940
    for p in marcados:
        x, y = pos(p)
        g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([x - 95, y - 60, x + 95, y + 60], fill=(255, 60, 20, 230))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(22)))
        d = ImageDraw.Draw(im); d.ellipse([x - 75, y - 45, x + 75, y + 45], fill=(15, 5, 5), outline=(255, 90, 40), width=6)
    return pos

def paneles():
    # 01 los 4 agujeros
    im, d = base("4 AGUJEROS", "Mercado de invierno · Capítulo 1")
    pos = campo(im, ["LI", "LD", "MC", "DC"]); d = ImageDraw.Draw(im)
    for p, lado in (("LI", -1), ("LD", 1), ("MC", -1), ("DC", 1)):
        x, y = pos(p); t = PUESTOS[p][2]; tx = x + lado * 120
        w = d.textlength(t, font=F(46)); bx = tx if lado > 0 else tx - w - 50
        d.rounded_rectangle([bx, y - 40, bx + w + 50, y + 40], 18, fill=ROJO); d.text((bx + 25, y), t, font=F(46), fill=BLANCO, anchor="lm")
    im.convert("RGB").save(OUT + "01_agujeros.png")

    # 02 la prioridad: los dos laterales
    im, d = base("LA PRIORIDAD DEL CHOLO", "Lo que pide Simeone para enero")
    for k, (t, s_) in enumerate((("LATERAL IZQUIERDO", "Agujero 1"), ("LATERAL DERECHO", "Agujero 2"))):
        x = 140 + k * 860
        d.rounded_rectangle([x, 380, x + 780, 980], 36, fill=CARD, outline=ROJO, width=8)
        d.text((x + 390, 520), s_, font=F(52, False), fill=GRIS, anchor="mm")
        d.text((x + 390, 680), t.split()[0], font=F(96), fill=BLANCO, anchor="mm")
        d.text((x + 390, 800), t.split()[1], font=F(96), fill=AMARILLO, anchor="mm")
        sello(im, x + 390, 960, "PRIORIDAD", 58, -6)
    d = ImageDraw.Draw(im); chip(d, W / 2, 1150, "Los dos, antes que nada", 52, ROJO)
    im.convert("RGB").save(OUT + "02_laterales.png")

    # 03 Cardona
    im, d = base("YA SUENA UN NOMBRE", "Para el lateral izquierdo")
    sello(im, 1700, 200, "RUMOR", 54, 8, (90, 90, 110)); d = ImageDraw.Draw(im)
    borde(d, (W / 2, 560), "SERGI", F(190), BLANCO, 14)
    borde(d, (W / 2, 780), "CARDONA", F(230), AMARILLO, 16)
    chip(d, W / 2, 1040, "Lateral izquierdo · candidato para enero", 54, CARD)
    im.convert("RGB").save(OUT + "03_cardona.png")

    # 04 mediocentro
    im, d = base("AGUJERO 3: EL CENTRO", "Solo si hay salidas")
    pos = campo(im, ["MC"], 1060, 1760, 300, 1240); d = ImageDraw.Draw(im)
    borde(d, (560, 560), "MEDIOCENTRO", F(110), BLANCO, 10)
    borde(d, (560, 760), "SI HAY", F(120), AMARILLO, 10)
    borde(d, (560, 900), "SALIDAS", F(120), AMARILLO, 10)
    im.convert("RGB").save(OUT + "04_mediocentro.png")

    # 05 delantero
    im, d = base("AGUJERO 4: EL 9", "¿Y si se va Sørloth?")
    j = Image.open(REC + "sorloth.png").convert("RGBA"); j = j.crop(j.getbbox()); alto = 900
    j = j.resize((round(j.width * alto / j.height), alto), Image.LANCZOS); a = j.getchannel("A")
    j = ImageEnhance.Color(j.convert("RGB")).enhance(0.3).convert("RGBA"); j.putalpha(a)
    im.alpha_composite(j, (int(1600 - j.width / 2), H - alto)); d = ImageDraw.Draw(im)
    for k, (n, t) in enumerate((("5/16", "partidos de Liga jugados"), ("BAJA", "lesionado ahora mismo"), ("¿ENERO?", "si sale, hace falta un 9"))):
        y = 360 + k * 260
        d.rounded_rectangle([110, y, 1260, y + 220], 28, fill=CARD, outline=ROJO, width=5)
        d.text((160, y + 110), n, font=F(84), fill=AMARILLO, anchor="lm")
        d.text((620, y + 110), t, font=ajustar(d, t, 50, 610), fill=BLANCO, anchor="lm")
    im.convert("RGB").save(OUT + "05_delantero.png")

    # 06 resumen
    im, d = base("CUATRO PUESTOS", "Y solo un mes de mercado")
    campo(im, ["LI", "LD", "MC", "DC"], 1060, 1760, 300, 1240); d = ImageDraw.Draw(im)
    for k, (n, t, col) in enumerate((("1", "Lateral izquierdo", ROJO), ("2", "Lateral derecho", ROJO), ("3", "Mediocentro (si hay salidas)", AMARILLO), ("4", "Delantero (si se va Sørloth)", AMARILLO))):
        y = 340 + k * 215
        d.rounded_rectangle([110, y, 980, y + 180], 26, fill=CARD, outline=col, width=5)
        d.text((170, y + 90), n, font=F(90), fill=col, anchor="mm")
        d.text((250, y + 90), t, font=ajustar(d, t, 52, 700), fill=BLANCO, anchor="lm")
    im.convert("RGB").save(OUT + "06_resumen.png")

    # 07 pregunta
    im, d = base("¿Y TÚ QUÉ DICES?", "Déjalo en comentarios")
    borde(d, (W / 2, 420), "¿CUÁL ARREGLARÍAS", F(120), BLANCO, 10)
    borde(d, (W / 2, 570), "PRIMERO?", F(140), AMARILLO, 12)
    for k, t in enumerate(("LI", "LD", "MC", "DC")):
        x = 330 + k * 420
        d.rounded_rectangle([x - 170, 760, x + 170, 960], 30, fill=CARD, outline=ROJO, width=6)
        d.text((x, 860), t, font=F(110), fill=BLANCO, anchor="mm")
    chip(d, W / 2, 1130, "Desde mañana, un nombre cada día", 54, ROJO)
    im.convert("RGB").save(OUT + "07_pregunta.png")

if __name__ == "__main__":
    portada_usuario()
    paneles()
