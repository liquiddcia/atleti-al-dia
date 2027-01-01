"""Post partido Barcelona 2-1 Atlético (LaLiga, Camp Nou, 2 dic 2026)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from paneles import *
import ficha_partido as fp
OUT = R + "videos/imagenes/post-barca-camp-nou/"; os.makedirs(OUT, exist_ok=True)
FCB = ESC + "barcelona.png"

fp.ficha({"fecha": "2 dic 2026", "jornada": "LaLiga · Jornada 15", "estadio": "Camp Nou",
  "local": {"nombre": "Barcelona", "escudo": FCB, "goles": 2, "formacion": "4-2-3-1",
            "once": [["Joan García"], ["Koundé|Cancelo 86'", "Cubarsí", "Eric", "Martín"],
                     ["Rodri|Christensen 80'", "Pedri"],
                     ["Yamal|Adeyemi 62'", "Olmo|Gavi 80'", "Gordon|G. Jesus 86'"], ["Raphinha"]]},
  "visitante": {"nombre": "Atlético", "escudo": ATM, "goles": 1, "formacion": "4-4-2",
            "once": [["Oblak"], ["Llorente", "Le Normand", "Hancko", "Grimaldo|D. Martínez 77'"],
                     ["Giuliano", "Barrios|Cardoso 53'", "Koke|Mendoza 73'", "Baena|Arnau 73'"],
                     ["Julián", "Kang-In Lee|J. David 53'"]]},
  "stats": {"tiros": [13, 10], "a_puerta": [7, 5], "paradas": [4, 5], "fueras": [1, 3], "posesion": [57, 43],
            "corners": [5, 7], "faltas": [10, 11], "amarillas": [3, 1], "rojas": [0, 0]},
  "goles": [{"min": 27, "equipo": "local", "jugador": "Raphinha (p.)"}, {"min": 50, "equipo": "local", "jugador": "Yamal"},
            {"min": 88, "equipo": "visitante", "jugador": "J. David"}],
  "duracion": 97}, OUT + "01_ficha.png")

# 02 goles
im, d = base("LOS GOLES", "Dos golpes del Barça y uno tardío")
goles = (("27'", FCB, "Raphinha", "Penalti de Koke sobre Yamal"), ("50'", FCB, "Yamal", "Asistencia de Olmo · al primer toque"),
         ("88'", ATM, "Jonathan David", "Pase de Julián · punterazo a la escuadra"))
for k, (mn, e_, txt, sub) in enumerate(goles):
    y = 330 + k * 250
    atm = e_ == ATM
    d.rounded_rectangle([110, y, 1810, y + 210], 26, fill=CARD, outline=ROJO if atm else (120, 128, 150), width=4 if atm else 2)
    d.text((230, y + 105), mn, font=F(80), fill=AMARILLO, anchor="mm")
    esc(im, e_, 420, y + 105, 140); d = ImageDraw.Draw(im)
    d.text((530, y + 105), txt, font=F(66), fill=BLANCO, anchor="lm")
    d.text((1780, y + 105), sub, font=ajustar(d, sub, 42, 720, False), fill=GRIS, anchor="rm")
im.convert("RGB").save(OUT + "02_goles.png")

# 03 Oblak
im, d = base("OBLAK SOSTUVO AL ATLETI", "El Barça pudo hacer más")
jugador(im, REC + "oblak.png", 1460, 960, ROJO); d = ImageDraw.Draw(im)
tarjetas(d, 110, [("5", "paradas en el partido"), ("63'", "doble parada a Raphinha y Gordon"), ("13", "remates del Barça, 7 a puerta")], ancho=1000, y0=340, alto=200, paso=260)
im.convert("RGB").save(OUT + "03_oblak.png")

# 04 ocasiones
im, d = base("PUDO SER OTRA COSA", "Las ocasiones del Atleti")
for k, (n, t) in enumerate((("43'", "Cabezazo de Le Normand al larguero"), ("65'", "Gol de Jonathan David anulado por fuera de juego"),
                             ("83'", "Arnau Ortiz estrella su disparo en el poste"), ("85'", "Cardoso desde fuera: gran parada de Joan García"))):
    y = 320 + k * 220
    d.rounded_rectangle([110, y, 1810, y + 190], 28, fill=CARD, outline=ROJO, width=4)
    d.text((250, y + 95), n, font=F(80), fill=AMARILLO, anchor="mm")
    d.text((400, y + 95), t, font=ajustar(d, t, 54, 1370), fill=BLANCO, anchor="lm")
im.convert("RGB").save(OUT + "04_ocasiones.png")

# 05 tabla
im, d = base("ASÍ QUEDA LA TABLA", "LaLiga · tras 15 jornadas")
filas = ((1, FCB, "Barcelona", 42, False), (2, ESC + "real-madrid.png", "Real Madrid", 36, False),
         (3, ATM, "Atlético", 34, True), (4, ESC + "betis.png", "Betis", 27, False))
for k, (pos, e_, nom, pts, atm) in enumerate(filas):
    y = 320 + k * 215
    d.rounded_rectangle([210, y, 1710, y + 185], 28, fill=ROJO if atm else CARD, outline=AMARILLO if atm else (90, 98, 120), width=4)
    d.text((320, y + 92), str(pos), font=F(90), fill=BLANCO, anchor="mm")
    esc(im, e_, 490, y + 92, 140); d = ImageDraw.Draw(im)
    d.text((600, y + 92), nom, font=F(72), fill=BLANCO, anchor="lm")
    d.text((1640, y + 92), f"{pts} pts", font=F(80), fill=AMARILLO if not atm else BLANCO, anchor="rm")
im.convert("RGB").save(OUT + "05_tabla.png")

# 06 pregunta
im, d = base("¿Y TÚ QUÉ DICES?", "Derrota en el Camp Nou")
esc(im, FCB, 520, 620, 400); esc(im, ATM, 1400, 620, 400); d = ImageDraw.Draw(im)
d.text((960, 620), "2-1", font=F(200), fill=BLANCO, anchor="mm")
t = "¿Faltó valentía o el Barça fue mejor?"; w = d.textlength(t, font=F(56))
d.rounded_rectangle([960 - w / 2 - 40, 920, 960 + w / 2 + 40, 1030], 26, fill=CARD); d.text((960, 975), t, font=F(56), fill=BLANCO, anchor="mm")
d.rounded_rectangle([510, 1080, 1410, 1210], 26, fill=ROJO); d.text((960, 1145), "Os leo en comentarios", font=F(62), fill=BLANCO, anchor="mm")
im.convert("RGB").save(OUT + "06_pregunta.png")

# PORTADA
PW, PH = 1080, 1920
p = estadio.fondo(PW, PH, semilla=23, horizonte=0.47).convert("RGBA")
jugador_luz(p, REC + "oblak.png", 540, 1250, 860)
humo_delante(p, 700, 0.55)
g = Image.new("RGBA", (PW, 700), (0, 0, 0, 0))
for i in range(700): ImageDraw.Draw(g).line([(0, i), (PW, i)], fill=(0, 0, 0, int(180 * min(1, i / 300))))
p.alpha_composite(g, (0, 1220)); d = ImageDraw.Draw(p)
t = "POST PARTIDO · LALIGA"; an = d.textlength(t, font=F(48))
d.rounded_rectangle([(PW - an) / 2 - 30, 120, (PW + an) / 2 + 30, 200], 18, fill=ROJO); d.text((PW / 2, 160), t, font=F(48), fill=BLANCO, anchor="mm")
esc_halo(p, FCB, 170, 1330, 170); esc_halo(p, ATM, 910, 1330, 170); d = ImageDraw.Draw(p)
borde(d, (PW / 2, 1330), "2-1", F(200), BLANCO, 13)
borde(d, (PW / 2, 1515), "A 8 DEL", F(150), AMARILLO, 12)
borde(d, (PW / 2, 1650), "LÍDER", F(120), BLANCO, 11)
t = "Oblak salva · David llega tarde"; w = d.textlength(t, font=F(44))
d.rounded_rectangle([PW / 2 - w / 2 - 40, 1725, PW / 2 + w / 2 + 40, 1810], 24, fill=(0, 0, 0, 210)); d.text((PW / 2, 1767), t, font=F(44), fill=BLANCO, anchor="mm")
logo(p, PW / 2, 1835, 66)
p.convert("RGB").save(OUT + "00_portada.jpg", quality=92); p.convert("RGB").save(R + "entregas/miniatura-post-barca-camp-nou.jpg", quality=92)
