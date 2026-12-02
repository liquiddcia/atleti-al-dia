"""Paneles extra y portada horizontal del vídeo largo post Barcelona 2-1 Atlético."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from paneles import *
OUT = R + "videos/imagenes/post-barca-camp-nou/"; os.makedirs(OUT, exist_ok=True)
FCB = ESC + "barcelona.png"

# 07 números del partido
im, d = base("EL PARTIDO EN NÚMEROS", "Barcelona · Atlético")
esc(im, FCB, 560, 330, 120); esc(im, ATM, 1360, 330, 120); d = ImageDraw.Draw(im)
filas = (("Goles esperados", "2,2", "0,42"), ("Pases completados", "549", "382"), ("Ataques", "108", "65"),
         ("Grandes ocasiones", "6", "1"), ("Intercepciones", "6", "15"), ("Duelos ganados", "49", "51"))
for k, (n, a, b) in enumerate(filas):
    y = 430 + k * 128
    d.rounded_rectangle([300, y, 1620, y + 108], 22, fill=CARD)
    d.text((560, y + 54), a, font=F(62), fill=BLANCO, anchor="mm")
    d.text((960, y + 54), n, font=F(44, False), fill=GRIS, anchor="mm")
    d.text((1360, y + 54), b, font=F(62), fill=AMARILLO if n in ("Intercepciones", "Duelos ganados") else BLANCO, anchor="mm")
im.convert("RGB").save(OUT + "07_numeros.png")

# 08 notas del Atleti
im, d = base("LAS NOTAS DEL ATLETI", "Los mejores y el peor")
jugador(im, REC + "julian.png", 1500, 900, ROJO); d = ImageDraw.Draw(im)
notas = (("7,4", "Julián Álvarez · asistencia del gol"), ("7,3", "Jonathan David · entró y marcó"),
         ("6,9", "Oblak y Barrios"), ("5,4", "Koke · el penalti y la peor nota"))
for k, (n, t) in enumerate(notas):
    y = 320 + k * 220
    peor = k == 3
    d.rounded_rectangle([110, y, 1180, y + 190], 28, fill=CARD, outline=(200, 60, 60) if peor else VERDE, width=5)
    d.text((250, y + 95), n, font=F(84), fill=(255, 90, 80) if peor else AMARILLO, anchor="mm")
    d.text((390, y + 95), t, font=ajustar(d, t, 48, 760), fill=BLANCO, anchor="lm")
im.convert("RGB").save(OUT + "08_notas.png")

# 09 historia
im, d = base("UN CAMPO MALDITO", "El Camp Nou se le sigue resistiendo")
tarjetas(d, 160, [("2006", "última victoria del Atleti en el Camp Nou en Liga"), ("26/27", "victorias del Barça en sus últimos 27 de Liga en casa"),
                  ("6", "triunfos seguidos del Barça en Liga"), ("1.ª", "vez esta temporada que el Atleti se va perdiendo al descanso")],
         ancho=1600, y0=320, alto=190, paso=225)
im.convert("RGB").save(OUT + "09_historia.png")

# 10 pregunta (largo)
im, d = base("TU OPINIÓN", "Ocho puntos de distancia")
esc(im, ATM, 960, 560, 420); d = ImageDraw.Draw(im)
t = "¿Sigue viva la Liga para el Atleti?"; w = d.textlength(t, font=F(62))
d.rounded_rectangle([960 - w / 2 - 40, 860, 960 + w / 2 + 40, 980], 26, fill=CARD); d.text((960, 920), t, font=F(62), fill=BLANCO, anchor="mm")
d.rounded_rectangle([560, 1040, 1360, 1180], 26, fill=ROJO); d.text((960, 1110), "SÍ o NO en comentarios", font=F(60), fill=BLANCO, anchor="mm")
im.convert("RGB").save(OUT + "10_opinion.png")

# PORTADA HORIZONTAL — Koke y Jonathan David
W2, H2 = 1920, 1080
q = estadio.fondo(W2, H2, semilla=31, horizonte=0.56).convert("RGBA")
jugador_luz(q, REC + "koke.png", 330, 1080, 760, (255, 70, 60))
jugador_luz(q, REC + "jonathan-david.png", 800, 1080, 800, (255, 200, 60))
humo_delante(q, 450, 0.5)
sh = Image.new("RGBA", (W2, H2), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
for i in range(900): ds.line([(1020 + i, 0), (1020 + i, H2)], fill=(0, 0, 0, int(150 * min(1, i / 260))))
q.alpha_composite(sh); d = ImageDraw.Draw(q)
d.rounded_rectangle([1090, 55, 1790, 145], 22, fill=ROJO); d.text((1440, 100), "ANÁLISIS POST PARTIDO", font=F(52), fill=BLANCO, anchor="mm")
borde(d, (1440, 330), "¿SE ACABÓ", F(132), BLANCO, 11)
borde(d, (1440, 500), "LA LIGA?", F(160), AMARILLO, 12)
esc_halo(q, FCB, 1200, 720, 160); esc_halo(q, ATM, 1680, 720, 160); d = ImageDraw.Draw(q)
borde(d, (1440, 720), "2-1", F(140), BLANCO, 10)
d.rounded_rectangle([1080, 880, 1850, 980], 22, fill=(0, 0, 0, 220)); d.text((1465, 930), "Notas, números y el penalti de Koke", font=F(44), fill=BLANCO, anchor="mm")
q.convert("RGB").save(OUT + "00_portada_horizontal.jpg", quality=92); q.convert("RGB").save(R + "entregas/miniatura-post-barca-camp-nou-larga.jpg", quality=92)
