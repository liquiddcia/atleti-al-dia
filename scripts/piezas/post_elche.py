"""Post partido Elche 2-3 Atlético (LaLiga, jornada 14)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from paneles import *
import ficha_partido as fp
OUT = R + "videos/imagenes/post-elche/"; os.makedirs(OUT, exist_ok=True)
ELC = ESC + "elche.png"

fp.ficha({"fecha": "28 nov 2026", "jornada": "LaLiga · Jornada 14", "estadio": "Martínez Valero",
  "local": {"nombre": "Elche", "escudo": ELC, "goles": 2, "formacion": "4-3-3",
            "once": [["Dituro"], ["Sangaré", "Redondo", "Chust", "Revivo|Ponce 85'"],
                     ["Villar|Josan 76'", "Morcillo", "Neto|Diangana 62'"],
                     ["Cepeda|Houary 76'", "Fer Niño|Osorio 85'", "Valera"]]},
  "visitante": {"nombre": "Atlético", "escudo": ATM, "goles": 3, "formacion": "4-4-2",
            "once": [["Oblak"], ["Llorente", "Pubill", "Hancko", "Grimaldo"],
                     ["Giuliano|Le Normand 85'", "Barrios|Cardoso 70'", "Hjulmand|Koke 56'", "Baena|J. David 56'"],
                     ["Julián", "Kang-In Lee|Mendoza 70'"]]},
  "stats": {"tiros": [10, 14], "a_puerta": [5, 4], "paradas": [1, 2], "fueras": [0, 3], "posesion": [53, 47],
            "corners": [5, 1], "faltas": [16, 13], "amarillas": [3, 3], "rojas": [0, 0]},
  "goles": [{"min": 5, "equipo": "visitante", "jugador": "Grimaldo (p.)"}, {"min": 7, "equipo": "visitante", "jugador": "Kang-In"},
            {"min": 26, "equipo": "local", "jugador": "Neto"}, {"min": 41, "equipo": "visitante", "jugador": "Julián"},
            {"min": 48, "equipo": "local", "jugador": "Sangaré"}],
  "duracion": 94}, OUT + "01_ficha.png")

# 02 goles
im, d = base("LOS GOLES", "Cinco goles en 48 minutos")
goles = (("5'", ATM, "Grimaldo", "De penalti, tras un pisotón de Redondo"), ("7'", ATM, "Kang-In Lee", "Robo a Redondo y zurdazo"),
         ("26'", ELC, "Neto", "Tras una mala cesión de Pubill"), ("41'", ATM, "Julián", "Asistencia de Baena · zurda cruzada"),
         ("48'", ELC, "Sangaré", "El Elche aprieta en la reanudación"))
for k, (mn, e_, txt, sub) in enumerate(goles):
    y = 300 + k * 185
    atm = e_ == ATM
    d.rounded_rectangle([110, y, 1810, y + 165], 26, fill=CARD, outline=ROJO if atm else (120, 128, 150), width=4 if atm else 2)
    d.text((230, y + 82), mn, font=F(72), fill=AMARILLO, anchor="mm")
    esc(im, e_, 420, y + 82, 115); d = ImageDraw.Draw(im)
    d.text((520, y + 82), txt, font=F(62), fill=BLANCO, anchor="lm")
    d.text((1780, y + 82), sub, font=ajustar(d, sub, 40, 700, False), fill=GRIS, anchor="rm")
im.convert("RGB").save(OUT + "02_goles.png")

# 03 Julián
im, d = base("EL MEJOR: JULIÁN", "Gol y la mejor nota")
jugador(im, REC + "julian.png", 480, 960, ROJO); d = ImageDraw.Draw(im)
tarjetas(d, 900, [("8,4", "nota, la mejor del partido"), ("41'", "el 1-3, con la zurda"), ("2.º", "gol en Liga esta temporada")], ancho=910, y0=340, alto=200, paso=260)
im.convert("RGB").save(OUT + "03_julian.png")

# 04 Pubill
im, d = base("LA NOCHE DE PUBILL", "Error y sanción")
jugador(im, REC + "pubill.png", 1460, 960, ROJO); d = ImageDraw.Draw(im)
tarjetas(d, 110, [("26'", "cesión mala que regala el 1-2"), ("43'", "amarilla por falta a Fer Niño"), ("", "Se pierde el partido contra el Barça")], ancho=1000, y0=340, alto=200, paso=260)
im.convert("RGB").save(OUT + "04_pubill.png")

# 05 sufrimiento
im, d = base("A SUFRIR", "La segunda parte")
for k, (n, t) in enumerate((("64'", "Koke salva bajo palos tras una mala salida de Oblak"), ("69'", "Gol anulado a Jonathan David por fuera de juego"),
                             ("74'", "Mendoza, solo ante Dituro: Valera lo evita"), ("89'", "Sangaré la manda fuera desde dentro del área"))):
    y = 320 + k * 220
    d.rounded_rectangle([110, y, 1810, y + 190], 28, fill=CARD, outline=ROJO, width=4)
    d.text((250, y + 95), n, font=F(80), fill=AMARILLO, anchor="mm")
    d.text((400, y + 95), t, font=ajustar(d, t, 54, 1370), fill=BLANCO, anchor="lm")
im.convert("RGB").save(OUT + "05_sufrir.png")

# 06 lo que viene
im, d = base("AHORA, EL BARÇA", "Miércoles · en el Camp Nou · sin Pubill")
esc(im, ESC + "barcelona.png", 500, 620, 400); esc(im, ATM, 1420, 620, 400); d = ImageDraw.Draw(im)
d.text((960, 620), "VS", font=F(170), fill=BLANCO, anchor="mm")
for k, t in enumerate(("El Atleti viaja a Barcelona", "Pubill, sancionado por acumulación")):
    w = d.textlength(t, font=F(54)); y = 960 + k * 125
    d.rounded_rectangle([960 - w / 2 - 40, y - 52, 960 + w / 2 + 40, y + 52], 24, fill=ROJO if k == 0 else CARD)
    d.text((960, y), t, font=F(54), fill=BLANCO, anchor="mm")
im.convert("RGB").save(OUT + "06_barca.png")

# 07 pregunta
im, d = base("¿Y TÚ QUÉ DICES?", "Victoria con sufrimiento")
esc(im, ELC, 520, 620, 380); esc(im, ATM, 1400, 620, 400); d = ImageDraw.Draw(im)
d.text((960, 620), "2-3", font=F(200), fill=BLANCO, anchor="mm")
t = "¿Victoria de equipo grande o susto?"; w = d.textlength(t, font=F(56))
d.rounded_rectangle([960 - w / 2 - 40, 920, 960 + w / 2 + 40, 1030], 26, fill=CARD); d.text((960, 975), t, font=F(56), fill=BLANCO, anchor="mm")
d.rounded_rectangle([510, 1080, 1410, 1210], 26, fill=ROJO); d.text((960, 1145), "Os leo en comentarios", font=F(62), fill=BLANCO, anchor="mm")
im.convert("RGB").save(OUT + "07_pregunta.png")

# PORTADA
PW, PH = 1080, 1920
p = estadio.fondo(PW, PH, semilla=13, horizonte=0.47).convert("RGBA")
jugador_luz(p, REC + "julian.png", 540, 1250, 860)
humo_delante(p, 700, 0.55)
g = Image.new("RGBA", (PW, 700), (0, 0, 0, 0))
for i in range(700): ImageDraw.Draw(g).line([(0, i), (PW, i)], fill=(0, 0, 0, int(180 * min(1, i / 300))))
p.alpha_composite(g, (0, 1220)); d = ImageDraw.Draw(p)
t = "POST PARTIDO · LALIGA"; an = d.textlength(t, font=F(48))
d.rounded_rectangle([(PW - an) / 2 - 30, 120, (PW + an) / 2 + 30, 200], 18, fill=ROJO); d.text((PW / 2, 160), t, font=F(48), fill=BLANCO, anchor="mm")
esc_halo(p, ELC, 170, 1330, 160); esc_halo(p, ATM, 910, 1330, 170); d = ImageDraw.Draw(p)
borde(d, (PW / 2, 1330), "2-3", F(200), BLANCO, 13)
borde(d, (PW / 2, 1515), "SUFRIR", F(150), AMARILLO, 12)
borde(d, (PW / 2, 1650), "PARA GANAR", F(110), BLANCO, 11)
t = "Julián decide · Pubill, sin Barça"; w = d.textlength(t, font=F(44))
d.rounded_rectangle([PW / 2 - w / 2 - 40, 1725, PW / 2 + w / 2 + 40, 1810], 24, fill=(0, 0, 0, 210)); d.text((PW / 2, 1767), t, font=F(44), fill=BLANCO, anchor="mm")
logo(p, PW / 2, 1835, 66)
p.convert("RGB").save(OUT + "00_portada.jpg", quality=92); p.convert("RGB").save(R + "entregas/miniatura-post-elche.jpg", quality=92)
