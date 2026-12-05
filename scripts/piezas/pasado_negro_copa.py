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

# 01 sorteo
im, d = base("SORTEO DE COPA", "Dieciseisavos de final")
insignia(d, 520, 600, 210, "ARO", (40, 90, 170))
esc(im, ATM, 1400, 600, 420); d = ImageDraw.Draw(im)
d.text((960, 600), "VS", font=F(150), fill=AMARILLO, anchor="mm")
d.text((520, 880), "Arosa SC", font=F(64), fill=BLANCO, anchor="mm")
d.text((1400, 880), "Atlético", font=F(64), fill=BLANCO, anchor="mm")
chip(d, W / 2, 1080, "A Lomba (Vilagarcía de Arousa) · 15-17 de diciembre", 50, ROJO)
im.convert("RGB").save(OUT + "01_sorteo.png")

# 02 el rival
im, d = base("OJO AL AROSA", "El matagigantes gallego")
tarjetas(d, 160, [("2.ª RFEF", "quinta categoría del fútbol español"), ("5.000", "asientos en el campo de A Lomba"),
                  ("94'", "gol de Lucas Castro para eliminar al Celta")], ancho=1600, y0=340, alto=220, paso=270)
im.convert("RGB").save(OUT + "02_arosa.png")

# 03 el pasado negro
im, d = base("EL PASADO NEGRO", "Eliminado por equipos de categoría inferior")
for k, (an, riv, cat, res) in enumerate((("2011", "Albacete", "Segunda B", "2-1 y 0-1"),
                                         ("2020", "Cultural Leonesa", "Segunda B", "2-1 en la prórroga"),
                                         ("2021", "Cornellà", "Segunda B", "1-0 siendo líder"))):
    y = 320 + k * 300
    d.rounded_rectangle([110, y, 1810, y + 260], 30, fill=CARD, outline=(200, 50, 50), width=6)
    d.text((260, y + 130), an, font=F(84), fill=AMARILLO, anchor="mm")
    d.text((440, y + 95), riv, font=F(76), fill=BLANCO, anchor="lm")
    d.text((440, y + 180), cat, font=F(46, False), fill=GRIS, anchor="lm")
    d.text((1770, y + 130), res, font=ajustar(d, res, 60, 520), fill=(255, 90, 80), anchor="rm")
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
p.convert("RGB").save(OUT + "00_portada.jpg", quality=92); p.convert("RGB").save(R + "entregas/miniatura-pasado-negro-copa.jpg", quality=92)
