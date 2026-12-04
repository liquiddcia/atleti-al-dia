"""Noticia: enfado en el club por las palabras de Simeone tras perder en el Camp Nou."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from paneles import *
OUT = R + "videos/imagenes/enfado-simeone/"

def chip(d, cx, y, t, tam, fondo, col=BLANCO):
    w = d.textlength(t, font=F(tam))
    d.rounded_rectangle([cx - w / 2 - 36, y - tam * 0.95, cx + w / 2 + 36, y + tam * 0.95], 24, fill=fondo)
    d.text((cx, y), t, font=F(tam), fill=col, anchor="mm")

# 01 rueda de prensa
im, d = base("MALESTAR EN EL ATLETI", "Por las palabras del Cholo tras el Camp Nou")
foto = Image.open(OUT + "rueda.jpg").convert("RGB")
fw = 1380; fh = round(foto.height * fw / foto.width)
foto = foto.resize((fw, fh), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 80, 2))
x0, y0 = (W - fw) // 2, 275
d.rounded_rectangle([x0 - 8, y0 - 8, x0 + fw + 8, y0 + fh + 8], 20, fill=ROJO)
im.paste(foto, (x0, y0)); d = ImageDraw.Draw(im)
chip(d, W / 2, 1180, "«No estamos tan cerca como se pensaba»", 52, (0, 0, 0))
im.convert("RGB").save(OUT + "01_rueda.png")

# 02 la respuesta del club
im, d = base("LO QUE PIENSA EL CLUB", "Una falta de respeto al club, la plantilla y la afición")
for k, n in enumerate(("Cuti Romero", "Grimaldo", "Kang-In Lee", "Jonathan David", "Hjulmand")):
    cx = 330 + (k % 3) * 630 if k < 3 else 645 + (k - 3) * 630
    y = 330 if k < 3 else 560
    d.rounded_rectangle([cx - 280, y, cx + 280, y + 170], 26, fill=CARD, outline=ROJO, width=4)
    d.text((cx, y + 85), n, font=F(56), fill=BLANCO, anchor="mm")
chip(d, W / 2, 880, "Fichajes de primer nivel para competir con Madrid y Barça", 48, ROJO)
chip(d, W / 2, 1060, "La temporada pasada, el Atleti eliminó al Barça en Copa y Champions", 42, CARD, AMARILLO)
im.convert("RGB").save(OUT + "02_club.png")

# 03 la explicación del Cholo
im, d = base("LA EXPLICACIÓN DEL CHOLO", "Un mensaje realista, según Simeone")
jugador(im, REC + "simeone.png", 1480, 960, ROJO); d = ImageDraw.Draw(im)
tarjetas(d, 110, [("86", "puntos de proyección del equipo"), ("Sí", "se les puede ganar en eliminatorias"), ("Liga", "la distancia engaña hasta el final")],
         ancho=1020, y0=340, alto=200, paso=260)
im.convert("RGB").save(OUT + "03_cholo.png")

# 04 Kiko
im, d = base("«FUERA DE LUGAR»", "Kiko Narváez no comparte el mensaje")
for k, t in enumerate(("El equipo compitió bien en el Camp Nou", "Ya ha demostrado que puede eliminar a cualquiera",
                       "Con estos fichajes, está más cerca que otros años", "El mensaje no ayuda al vestuario")):
    y = 320 + k * 220
    d.rounded_rectangle([110, y, 1810, y + 190], 28, fill=CARD, outline=ROJO, width=4)
    d.text((960, y + 95), t, font=ajustar(d, t, 60, 1600), fill=BLANCO, anchor="mm")
im.convert("RGB").save(OUT + "04_kiko.png")

# 05 pregunta
im, d = base("¿Y TÚ QUÉ DICES?", "Simeone contra el club")
esc(im, ATM, 960, 560, 420); d = ImageDraw.Draw(im)
chip(d, W / 2, 920, "¿Tiene razón el Cholo o se equivocó?", 62, CARD)
chip(d, W / 2, 1110, "Os leo en comentarios", 62, ROJO)
im.convert("RGB").save(OUT + "05_pregunta.png")

# PORTADA vertical
PW, PH = 1080, 1920
p = estadio.fondo(PW, PH, semilla=41, horizonte=0.47).convert("RGBA")
jugador_luz(p, REC + "simeone.png", 540, 1250, 900)
humo_delante(p, 700, 0.55)
g = Image.new("RGBA", (PW, 700), (0, 0, 0, 0))
for i in range(700): ImageDraw.Draw(g).line([(0, i), (PW, i)], fill=(0, 0, 0, int(190 * min(1, i / 300))))
p.alpha_composite(g, (0, 1220)); d = ImageDraw.Draw(p)
chip(d, PW / 2, 160, "ÚLTIMA HORA · ATLETI", 48, ROJO)
borde(d, (PW / 2, 1340), "ENFADO", F(190), BLANCO, 13)
borde(d, (PW / 2, 1520), "CON EL CHOLO", F(118), AMARILLO, 12)
t = "Sus palabras molestan al club"; w = d.textlength(t, font=F(46))
d.rounded_rectangle([PW / 2 - w / 2 - 36, 1640, PW / 2 + w / 2 + 36, 1720], 22, fill=(0, 0, 0, 215)); d.text((PW / 2, 1680), t, font=F(46), fill=BLANCO, anchor="mm")
logo(p, PW / 2, 1780, 80)
# portada: la sustituye la imagen del usuario

# 045 ultimátum (añadido): título o despido
im, d = base("TÍTULO O DESPIDO", "El futuro del Cholo, en el aire")
jugador(im, REC + "simeone.png", 1480, 960, ROJO); d = ImageDraw.Draw(im)
d.rounded_rectangle([110, 380, 1180, 640], 30, fill=ROJO)
d.text((645, 470), "Si no gana un título", font=F(76), fill=BLANCO, anchor="mm")
d.text((645, 565), "esta temporada…", font=F(62, False), fill=BLANCO, anchor="mm")
d.rounded_rectangle([110, 700, 1180, 900], 30, fill=CARD, outline=AMARILLO, width=6)
d.text((645, 800), "SERÁ DESPEDIDO", font=F(96), fill=AMARILLO, anchor="mm")
d.text((645, 1010), "Según Fabrizio Romano", font=F(48, False), fill=GRIS, anchor="mm")
im.convert("RGB").save(OUT + "045_ultimatum.png")
