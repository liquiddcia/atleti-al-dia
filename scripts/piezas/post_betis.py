"""Post partido Atlético 5-6 Betis (LaLiga, Metropolitano, 6 dic 2026). Paneles del Short y del largo."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from paneles import *
import ficha_partido as fp
OUT = R + "videos/imagenes/post-betis/"; os.makedirs(OUT, exist_ok=True)
BET = ESC + "betis.png"; VERDEB = (20, 140, 70); ROJOC = (255, 90, 80)

def chip(d, cx, y, t, tam, fondo, col=BLANCO):
    w = d.textlength(t, font=F(tam))
    d.rounded_rectangle([cx - w / 2 - 36, y - tam * 0.95, cx + w / 2 + 36, y + tam * 0.95], 24, fill=fondo)
    d.text((cx, y), t, font=F(tam), fill=col, anchor="mm")

def envolver(d, t, tam, ancho, negrita=True):
    lineas, linea = [], ""
    for p in t.split():
        if d.textlength((linea + " " + p).strip(), font=F(tam, negrita)) > ancho: lineas.append(linea); linea = p
        else: linea = (linea + " " + p).strip()
    return lineas + [linea]

def citas(d, x, ancho, citas_, y0=330, alto=240, paso=280, tam=48):
    for k, t in enumerate(citas_):
        y = y0 + k * paso
        d.rounded_rectangle([x, y, x + ancho, y + alto], 28, fill=CARD, outline=ROJO, width=5)
        ls = envolver(d, t, tam, ancho - 80)
        for i, l in enumerate(ls):
            d.text((x + 40, y + alto / 2 + (i - (len(ls) - 1) / 2) * (tam + 14)), l, font=F(tam), fill=BLANCO, anchor="lm")

# 01 ficha
fp.ficha({"fecha": "6 dic 2026", "jornada": "LaLiga · Jornada 15", "estadio": "Metropolitano",
  "local": {"nombre": "Atlético", "escudo": ATM, "goles": 5, "formacion": "4-4-2",
            "once": [["Oblak"], ["Llorente", "Pubill", "Hancko", "D. Martínez|Grimaldo 73'"],
                     ["Giuliano|Arnau 87'", "Barrios|Koke 56'", "Johnny|Mendoza 56'", "Baena"],
                     ["Kang-In Lee|Julián 56'", "J. David"]]},
  "visitante": {"nombre": "Betis", "escudo": BET, "goles": 6, "formacion": "4-2-3-1",
            "once": [["Valles"], ["Bellerín|Á. Ortiz 77'", "Bartra", "Natan", "Fran García"],
                     ["Deossa", "Roca"], ["Fornals|Antony 70'", "Isco|Ceballos 58'", "Abde"], ["Cucho|Parrott 70'"]]},
  "stats": {"tiros": [15, 13], "a_puerta": [7, 9], "paradas": [3, 2], "fueras": [5, 3], "posesion": [61, 39],
            "corners": [8, 3], "faltas": [12, 6], "amarillas": [0, 2], "rojas": [0, 0]},
  "goles": [{"min": 6, "equipo": "local", "jugador": "Pubill"}, {"min": 31, "equipo": "local", "jugador": "Giuliano"},
            {"min": 39, "equipo": "visitante", "jugador": "Isco"}, {"min": 46, "equipo": "visitante", "jugador": "Abde"},
            {"min": 51, "equipo": "visitante", "jugador": "Cucho"}, {"min": 55, "equipo": "visitante", "jugador": "Deossa"},
            {"min": 64, "equipo": "local", "jugador": "Baena"}, {"min": 67, "equipo": "local", "jugador": "J. David"},
            {"min": 81, "equipo": "local", "jugador": "Grimaldo (p.)"}, {"min": 86, "equipo": "visitante", "jugador": "Parrott"},
            {"min": 99, "equipo": "visitante", "jugador": "Abde"}],
  "duracion": 99}, OUT + "01_ficha.png")

# 02 los once goles
im, d = base("11 GOLES", "Uno detrás de otro")
goles = (("6'", "Pubill", "1-0", ATM), ("31'", "Giuliano", "2-0", ATM), ("39'", "Isco", "2-1", BET), ("46'", "Abde", "2-2", BET),
         ("51'", "Cucho", "2-3", BET), ("55'", "Deossa", "2-4", BET), ("64'", "Baena", "3-4", ATM), ("67'", "J. David", "4-4", ATM),
         ("81'", "Grimaldo (p.)", "5-4", ATM), ("86'", "Parrott", "5-5", BET), ("90+9'", "Abde", "5-6", BET))
for k, (mn, n, res, e_) in enumerate(goles):
    col, fila = (0, k) if k < 6 else (1, k - 6)
    x = 110 + col * 870; y = 300 + fila * 150
    atm = e_ == ATM
    d.rounded_rectangle([x, y, x + 830, y + 130], 22, fill=CARD, outline=ROJO if atm else VERDEB, width=4)
    d.text((x + 90, y + 65), mn, font=ajustar(d, mn, 46, 150), fill=AMARILLO, anchor="mm")
    esc(im, e_, x + 225, y + 65, 90); d = ImageDraw.Draw(im)
    d.text((x + 300, y + 65), n, font=ajustar(d, n, 50, 330), fill=BLANCO, anchor="lm")
    d.text((x + 800, y + 65), res, font=F(58), fill=BLANCO if atm else (110, 220, 140), anchor="rm")
im.convert("RGB").save(OUT + "02_goles.png")

# 03 montaña rusa
im, d = base("UNA MONTAÑA RUSA", "Dos remontadas en una noche")
for k, (mn, res, t, col) in enumerate((("31'", "2-0", "El Atleti manda", VERDE), ("55'", "2-4", "El Betis le da la vuelta en 16 minutos", (200, 60, 60)),
                                       ("81'", "5-4", "El Atleti remonta… y ya lo tiene", VERDE), ("90+9'", "5-6", "Abde lo rompe todo", (200, 60, 60)))):
    y = 310 + k * 225
    d.rounded_rectangle([110, y, 1810, y + 195], 28, fill=CARD, outline=col, width=6)
    d.text((240, y + 97), mn, font=ajustar(d, mn, 64, 210), fill=AMARILLO, anchor="mm")
    d.text((520, y + 97), res, font=F(100), fill=BLANCO, anchor="mm")
    d.text((700, y + 97), t, font=ajustar(d, t, 52, 1060), fill=BLANCO, anchor="lm")
im.convert("RGB").save(OUT + "03_montana.png")

# 04 Grimaldo
im, d = base("EL PENALTI DE GRIMALDO", "Lo paró Valles… y se repitió")
jugador(im, REC + "grimaldo.png", 1480, 900, ROJO); d = ImageDraw.Draw(im)
tarjetas(d, 110, [("81'", "Bartra derriba a Jonathan David"), ("1.º", "Valles le para el penalti"), ("2.º", "se repite por invasión y marca: 5-4")],
         ancho=1060, y0=340, alto=200, paso=260)
im.convert("RGB").save(OUT + "04_grimaldo.png")

# 05 Abde
im, d = base("ABDE, EL VERDUGO", "Doblete y gol en el minuto 99")
jugador(im, REC + "abde.png", 1480, 920, VERDEB); d = ImageDraw.Draw(im)
tarjetas(d, 110, [("46'", "marca a los 17 segundos de la segunda parte"), ("99'", "la contra que nace de un córner del Atleti"),
                  ("MVP", "elegido jugador del partido")], ancho=1060, y0=340, alto=200, paso=260)
im.convert("RGB").save(OUT + "05_abde.png")

# 06 tabla
im, d = base("ASÍ QUEDA LA TABLA", "LaLiga · tras la jornada 15")
d.text((1460, 320), "PJ", font=F(40), fill=GRIS, anchor="mm"); d.text((1660, 320), "PTS", font=F(40), fill=GRIS, anchor="mm")
for k, (pos, nom, pj, pts, e_) in enumerate((("1", "Barcelona", "16", "45", ESC + "barcelona.png"), ("2", "Real Madrid", "16", "37", ESC + "real-madrid.png"),
                                             ("3", "Atlético", "16", "34", ATM), ("4", "Real Betis", "15", "30", BET))):
    y = 360 + k * 165
    d.rounded_rectangle([130, y, 1790, y + 145], 24, fill=ROJO if e_ == ATM else CARD, outline=AMARILLO if e_ == ATM else (VERDEB if e_ == BET else (120, 128, 150)), width=5 if e_ in (ATM, BET) else 2)
    d.text((220, y + 72), pos, font=F(70), fill=BLANCO if e_ == ATM else AMARILLO, anchor="mm")
    esc(im, e_, 370, y + 72, 105); d = ImageDraw.Draw(im)
    d.text((470, y + 72), nom, font=F(62), fill=BLANCO, anchor="lm")
    d.text((1460, y + 72), pj, font=F(56, False), fill=BLANCO if e_ == ATM else GRIS, anchor="mm")
    d.text((1660, y + 72), pts, font=F(80), fill=BLANCO if e_ == ATM else (AMARILLO if e_ == BET else BLANCO), anchor="mm")
chip(d, W / 2, 1100, "A 11 del líder · el Betis, a 4 y con un partido menos", 46, CARD, AMARILLO)
im.convert("RGB").save(OUT + "06_tabla.png")

# 07 Koke
im, d = base("HABLA KOKE", "Tras el partido")
jugador(im, REC + "koke.png", 1500, 920, ROJO); d = ImageDraw.Draw(im)
citas(d, 110, 1060, ("«Lo teníamos dos veces ganado y no puede ser lo que nos ha pasado»",
                     "«Nuestra identidad siempre ha sido la fuerza defensiva»",
                     "«No puede pasar otra vez que nos den la vuelta y en casa»"), tam=46)
im.convert("RGB").save(OUT + "07_koke.png")

# 08 pregunta (Short)
im, d = base("¿Y TÚ QUÉ DICES?", "5-6 en el Metropolitano")
esc(im, ATM, 500, 600, 380); esc(im, BET, 1420, 600, 380); d = ImageDraw.Draw(im)
d.text((960, 600), "5-6", font=F(200), fill=BLANCO, anchor="mm")
chip(d, W / 2, 920, "¿Culpa de la defensa o de los cambios?", 58, CARD)
chip(d, W / 2, 1100, "Os leo en comentarios", 62, ROJO)
im.convert("RGB").save(OUT + "08_pregunta.png")

# ---- Paneles extra del largo ----
# 09 números
im, d = base("EL PARTIDO EN NÚMEROS", "Atlético · Betis")
esc(im, ATM, 560, 320, 110); esc(im, BET, 1360, 320, 110); d = ImageDraw.Draw(im)
filas = (("Posesión", "61%", "39%"), ("Remates", "15", "13"), ("A puerta", "7", "9"), ("Grandes ocasiones", "5", "5"),
         ("Toques en el área rival", "28", "14"), ("Intercepciones", "12", "23"))
for k, (n, a, b) in enumerate(filas):
    y = 420 + k * 128
    d.rounded_rectangle([300, y, 1620, y + 108], 22, fill=CARD)
    d.text((560, y + 54), a, font=F(62), fill=BLANCO, anchor="mm")
    d.text((960, y + 54), n, font=ajustar(d, n, 44, 520, False), fill=GRIS, anchor="mm")
    d.text((1360, y + 54), b, font=F(62), fill=AMARILLO if n in ("A puerta", "Intercepciones") else BLANCO, anchor="mm")
im.convert("RGB").save(OUT + "09_numeros.png")

# 10 el triple cambio
im, d = base("EL TRIPLE CAMBIO", "Simeone mueve el banquillo en el 56'")
jugador(im, REC + "julian.png", 1500, 900, ROJO); d = ImageDraw.Draw(im)
tarjetas(d, 110, [("56'", "entran Koke, Julián y Mendoza"), ("64'", "Baena recorta: 3-4"), ("67'", "Julián asiste y Jonathan David empata: 4-4")],
         ancho=1060, y0=340, alto=200, paso=260)
im.convert("RGB").save(OUT + "10_cambios.png")

# 11 noche negra
im, d = base("NOCHE NEGRA", "Lo que deja el 5-6")
tarjetas(d, 160, [("1.ª", "vez que el Betis gana dos visitas seguidas al Atleti en Liga"),
                  ("2", "derrotas seguidas en Liga: Barça y Betis"), ("6", "goles encajados en casa por el equipo del Cholo")],
         ancho=1600, y0=330, alto=230, paso=280)
im.convert("RGB").save(OUT + "11_negra.png")

# 12 Abde habla
im, d = base("HABLA ABDE", "El héroe del Betis")
jugador(im, REC + "abde.png", 1500, 920, VERDEB); d = ImageDraw.Draw(im)
citas(d, 110, 1060, ("«Ganar aquí es muy difícil y metiendo seis goles, imagínate»",
                     "«No podía más, pero tenía que dar esa carrera»",
                     "«Nos acercamos al Atlético. El Betis es una locura»"), tam=46)
im.convert("RGB").save(OUT + "12_abde_habla.png")

# 13 opinión (largo)
im, d = base("TU OPINIÓN", "Tras el 5-6")
esc(im, ATM, 960, 560, 420); d = ImageDraw.Draw(im)
chip(d, W / 2, 900, "¿Se ha perdido la identidad del Cholo?", 60, CARD)
chip(d, W / 2, 1090, "SÍ o NO en comentarios", 60, ROJO)
im.convert("RGB").save(OUT + "13_opinion.png")
