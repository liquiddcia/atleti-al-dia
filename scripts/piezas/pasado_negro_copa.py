"""Noticia: el pasado negro del Atlético en Copa ante rivales inferiores (sorteo: Arosa)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from paneles import *
OUT = R + "videos/imagenes/pasado-negro-copa/"; os.makedirs(OUT, exist_ok=True)

def chip(d, cx, y, t, tam, fondo, col=BLANCO):
    w = d.textlength(t, font=F(tam))
    d.rounded_rectangle([cx - w / 2 - 36, y - tam * 0.95, cx + w / 2 + 36, y + tam * 0.95], 24, fill=fondo)
    d.text((cx, y), t, font=F(tam), fill=col, anchor="mm")

def insignia(d, cx, cy, r, letras, fondo, col=BLANCO):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fondo, outline=BLANCO, width=6)
    d.text((cx, cy), letras, font=F(int(r * 0.6)), fill=col, anchor="mm")

AROSA = ESC + "arosa.png"

def foto(im, ruta, y0, fw, ymax=1120):
    ft = Image.open(ruta).convert("RGB"); fh = round(ft.height * fw / ft.width)
    ft = ft.resize((fw, fh), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 70, 2))
    if y0 + fh > ymax:
        fh = ymax - y0; ft = ft.crop((0, (ft.height - fh) // 2, fw, (ft.height - fh) // 2 + fh))
    x0 = (W - fw) // 2; d = ImageDraw.Draw(im)
    d.rounded_rectangle([x0 - 8, y0 - 8, x0 + fw + 8, y0 + fh + 8], 20, fill=ROJO); im.paste(ft, (x0, y0))
    return ImageDraw.Draw(im)

# 01 sorteo
im, d = base("SORTEO DE COPA", "Dieciseisavos de final")
esc_halo(im, AROSA, 520, 590, 440); esc(im, ATM, 1400, 590, 420); d = ImageDraw.Draw(im)
d.text((960, 600), "VS", font=F(150), fill=AMARILLO, anchor="mm")
d.text((520, 880), "Arosa SC", font=F(64), fill=BLANCO, anchor="mm")
d.text((1400, 880), "Atlético", font=F(64), fill=BLANCO, anchor="mm")
chip(d, W / 2, 1080, "A Lomba (Vilagarcía de Arousa) · 15-17 de diciembre", 50, ROJO)
im.convert("RGB").save(OUT + "01_sorteo.png")

# 02 el rival
im, d = base("OJO AL AROSA", "Segunda Federación · el matagigantes gallego")
d = foto(im, OUT + "celebracion.jpg", 270, 1240, 1060)
chip(d, W / 2, 1150, "Eliminó al Celta con un gol en el 94'", 56, (0, 0, 0))
im.convert("RGB").save(OUT + "02_arosa.png")

# 025 A Lomba
im, d = base("ASÍ ES A LOMBA", "Un campo pequeño, con la grada encima")
d = foto(im, OUT + "lomba.jpg", 270, 1300, 1060)
chip(d, W / 2, 1150, "Unos 5.000 asientos", 60, ROJO)
im.convert("RGB").save(OUT + "025_lomba.png")

# 03 el pasado negro
im, d = base("EL PASADO NEGRO", "Eliminado por equipos de categoría inferior")
for k, (an, riv, cat, res, e_) in enumerate((("2011", "Albacete", "Segunda B", "2-1 y 0-1", "albacete"),
                                             ("2020", "Cultural Leonesa", "Segunda B", "2-1 en la prórroga", "cultural-leonesa"),
                                             ("2021", "Cornellà", "Segunda B", "1-0 siendo líder", "cornella"))):
    y = 320 + k * 300
    d.rounded_rectangle([110, y, 1810, y + 260], 30, fill=CARD, outline=(200, 50, 50), width=6)
    d.text((240, y + 130), an, font=F(80), fill=AMARILLO, anchor="mm")
    esc_halo(im, ESC + e_ + ".png", 470, y + 130, 200); d = ImageDraw.Draw(im)
    d.text((600, y + 95), riv, font=ajustar(d, riv, 72, 620), fill=BLANCO, anchor="lm")
    d.text((600, y + 180), cat, font=F(46, False), fill=GRIS, anchor="lm")
    d.text((1770, y + 130), res, font=ajustar(d, res, 60, 470), fill=(255, 90, 80), anchor="rm")
    d.text((1770, y + 210), "ELIMINADO", font=F(36), fill=(255, 90, 80), anchor="rm")
im.convert("RGB").save(OUT + "03_negro.png")

# 04 pasa, pero sufriendo
im, d = base("PASA, PERO SUFRIENDO", "Los últimos cruces ante modestos")
jugador(im, REC + "simeone.png", 1540, 940, ROJO); d = ImageDraw.Draw(im)
for k, (an, riv, res) in enumerate((("2022", "Arenteiro", "1-3"), ("2024", "Lugo", "1-3"),
                                     ("2025", "Marbella", "0-1"), ("2025", "Baleares", "2-3"))):
    y = 320 + k * 220
    d.rounded_rectangle([110, y, 1200, y + 190], 28, fill=CARD, outline=VERDE, width=4)
    d.text((240, y + 95), an, font=F(60), fill=AMARILLO, anchor="mm")
    d.text((380, y + 95), riv, font=F(62), fill=BLANCO, anchor="lm")
    d.text((1170, y + 95), res, font=ajustar(d, res, 58, 480), fill=BLANCO, anchor="rm")
im.convert("RGB").save(OUT + "04_sufre.png")

# 05 otra vez Galicia
im, d = base("OTRA VEZ GALICIA", "Donde ya lo pasó mal")
for k, (riv, an, t, col) in enumerate((("Arenteiro", "2022", "Sufrió para pasar", CARD), ("Lugo", "2024", "Le empataron antes del descanso", CARD),
                                       ("Arosa", "2026", "¿Otro susto?", ROJO))):
    y = 330 + k * 280
    d.rounded_rectangle([210, y, 1710, y + 240], 30, fill=col, outline=AMARILLO if col == ROJO else (90, 98, 120), width=5)
    d.text((300, y + 85), riv, font=F(78), fill=BLANCO, anchor="lm")
    d.text((1620, y + 85), an, font=F(70), fill=AMARILLO, anchor="rm")
    d.text((300, y + 175), t, font=F(48, False), fill=BLANCO, anchor="lm")
    if riv == "Arosa": esc_halo(im, AROSA, 1250, y + 120, 200); d = ImageDraw.Draw(im)
im.convert("RGB").save(OUT + "05_galicia.png")

# 06 pregunta
im, d = base("¿Y TÚ QUÉ DICES?", "Arosa - Atlético")
esc(im, ATM, 960, 560, 420); d = ImageDraw.Draw(im)
chip(d, W / 2, 920, "¿Pasa sin sustos o vemos otro Cornellà?", 60, CARD)
chip(d, W / 2, 1110, "Os leo en comentarios", 62, ROJO)
im.convert("RGB").save(OUT + "06_pregunta.png")

# PORTADA vertical
PW, PH = 1080, 1920
p = estadio.fondo(PW, PH, semilla=57, horizonte=0.47).convert("RGBA")
jugador_luz(p, REC + "simeone.png", 540, 1250, 900, (200, 30, 30))
humo_delante(p, 700, 0.6)
g = Image.new("RGBA", (PW, 760), (0, 0, 0, 0))
for i in range(760): ImageDraw.Draw(g).line([(0, i), (PW, i)], fill=(0, 0, 0, int(210 * min(1, i / 300))))
p.alpha_composite(g, (0, 1160)); d = ImageDraw.Draw(p)
chip(d, PW / 2, 160, "COPA DEL REY · ATLETI", 48, ROJO)
borde(d, (PW / 2, 1300), "EL PASADO", F(150), BLANCO, 12)
borde(d, (PW / 2, 1460), "NEGRO", F(190), (255, 70, 60), 13)
borde(d, (PW / 2, 1610), "¿OTRO CORNELLÀ?", F(88), AMARILLO, 10)
t = "Albacete · Cultural · Cornellà… y ahora el Arosa"; w = d.textlength(t, font=F(38))
d.rounded_rectangle([PW / 2 - w / 2 - 30, 1690, PW / 2 + w / 2 + 30, 1760], 22, fill=(0, 0, 0, 215)); d.text((PW / 2, 1725), t, font=F(38), fill=BLANCO, anchor="mm")
logo(p, PW / 2, 1830, 70)
# portada: la sustituye la imagen del usuario
