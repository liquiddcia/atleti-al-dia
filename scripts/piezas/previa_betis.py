"""Previa Atlético - Betis (LaLiga, Metropolitano, domingo 6 dic 2026, 21:00)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from paneles import *
OUT = R + "videos/imagenes/previa-betis/"; os.makedirs(OUT, exist_ok=True)
BET = ESC + "betis.png"; VERDEB = (20, 140, 70)

def esc2(im, ruta, cx, cy, alto):
    """Escudo escalado por altura, para que todos midan lo mismo."""
    e = Image.open(ruta).convert("RGBA"); e = e.crop(e.getbbox())
    e = e.resize((round(e.width * alto / e.height), alto), Image.LANCZOS)
    im.alpha_composite(e, (int(cx - e.width / 2), int(cy - e.height / 2)))

def chip(d, cx, y, t, tam, fondo, col=BLANCO):
    w = d.textlength(t, font=F(tam))
    d.rounded_rectangle([cx - w / 2 - 36, y - tam * 0.95, cx + w / 2 + 36, y + tam * 0.95], 24, fill=fondo)
    d.text((cx, y), t, font=F(tam), fill=col, anchor="mm")

def envolver(d, t, tam, ancho):
    lineas, linea = [], ""
    for p in t.split():
        if d.textlength((linea + " " + p).strip(), font=F(tam)) > ancho: lineas.append(linea); linea = p
        else: linea = (linea + " " + p).strip()
    return lineas + [linea]

def cara(im, ruta, cx, base_y, alto, glow):
    j = Image.open(ruta).convert("RGBA"); j = j.resize((round(j.width * alto / j.height), alto), Image.LANCZOS)
    a_ = j.getchannel("A"); j = ImageEnhance.Brightness(ImageEnhance.Contrast(j.convert("RGB")).enhance(1.12)).enhance(1.12).filter(ImageFilter.UnsharpMask(2, 80)).convert("RGBA"); j.putalpha(a_)
    aa = np.asarray(j.getchannel("A"), dtype=np.float32); n = int(alto * 0.2)
    aa[-n:] *= np.linspace(1, 0, n)[:, None]; j.putalpha(Image.fromarray(aa.astype(np.uint8)))
    h = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(h).ellipse([cx - 330, base_y - alto, cx + 330, base_y - alto * 0.1], fill=glow + (120,))
    im.alpha_composite(h.filter(ImageFilter.GaussianBlur(80))); im.alpha_composite(j, (int(cx - j.width / 2), base_y - alto))

# 01 partido
im, d = base("ATLÉTICO - BETIS", "LaLiga · Metropolitano")
esc2(im, ATM, 470, 620, 420); esc2(im, BET, 1450, 620, 420); d = ImageDraw.Draw(im)
d.text((960, 620), "VS", font=F(170), fill=BLANCO, anchor="mm")
chip(d, W / 2, 960, "Domingo 6 · 21:00", 58, ROJO)
chip(d, W / 2, 1100, "3.º contra 4.º", 56, CARD, AMARILLO)
im.convert("RGB").save(OUT + "01_partido.png")

# 02 Simeone responde
im, d = base("SIMEONE RESPONDE", "Rueda de prensa antes del Betis")
cara(im, REC + "simeone.png", 1500, H, 820, ROJO); d = ImageDraw.Draw(im)
for k, t in enumerate(("«Aparecieron estos que estaban escondidos en la arena»",
                       "«Esperando a tener imagen en Instagram, en la radio, en televisión»",
                       "«Hay líneas que no hay que pasar»")):
    y = 330 + k * 280
    d.rounded_rectangle([110, y, 1130, y + 240], 28, fill=CARD, outline=ROJO if k != 2 else AMARILLO, width=5)
    ls = envolver(d, t, 50, 940)
    for i, l in enumerate(ls):
        d.text((150, y + 120 + (i - (len(ls) - 1) / 2) * 64), l, font=F(50), fill=BLANCO, anchor="lm")
im.convert("RGB").save(OUT + "02_simeone.png")

# 03 tabla
im, d = base("ASÍ ESTÁ LA TABLA", "LaLiga · antes de la jornada")
d.text((1460, 320), "PJ", font=F(40), fill=GRIS, anchor="mm"); d.text((1660, 320), "PTS", font=F(40), fill=GRIS, anchor="mm")
for k, (pos, nom, pj, pts, e_) in enumerate((("1", "Barcelona", "15", "42", ESC + "barcelona.png"), ("2", "Real Madrid", "15", "36", ESC + "real-madrid.png"),
                                             ("3", "Atlético", "15", "34", ATM), ("4", "Real Betis", "14", "27", BET))):
    y = 360 + k * 165
    atm = e_ in (ATM, BET)
    d.rounded_rectangle([130, y, 1790, y + 145], 24, fill=CARD, outline=ROJO if e_ == ATM else (VERDEB if e_ == BET else (120, 128, 150)), width=5 if atm else 2)
    d.text((220, y + 72), pos, font=F(70), fill=AMARILLO, anchor="mm")
    esc2(im, e_, 370, y + 72, 100); d = ImageDraw.Draw(im)
    d.text((470, y + 72), nom, font=F(62), fill=BLANCO, anchor="lm")
    d.text((1460, y + 72), pj, font=F(56, False), fill=GRIS, anchor="mm")
    d.text((1660, y + 72), pts, font=F(80), fill=AMARILLO if e_ == ATM else BLANCO, anchor="mm")
chip(d, W / 2, 1100, "El Atleti, a 8 del líder · el Betis, con un partido menos", 46, ROJO)
im.convert("RGB").save(OUT + "03_tabla.png")

# 04 rachas
im, d = base("RACHAS EN JUEGO", "Algo se rompe el domingo")
tarjetas(d, 160, [("2013", "última vez que el Atleti perdió dos de Liga seguidos en casa"),
                  ("0-1", "el Betis ya ganó en el Metropolitano la temporada pasada"),
                  ("1.ª", "vez que ganaría dos visitas seguidas al Atleti en Liga")],
         ancho=1600, y0=330, alto=230, paso=280)
im.convert("RGB").save(OUT + "04_rachas.png")

# 05 cara a cara
im, d = base("LOS ÚLTIMOS DUELOS", "Cara a cara")
for k, (fecha, comp, l, r, a, b) in enumerate((("8/2", "LaLiga", ATM, BET, 0, 1), ("5/2", "Copa", BET, ATM, 0, 5), ("27/10/25", "LaLiga", BET, ATM, 0, 2),
                                                ("18/5/25", "LaLiga", ATM, BET, 4, 1), ("27/10/24", "LaLiga", BET, ATM, 1, 0))):
    y = 300 + k * 185
    gana = (a > b and l == ATM) or (b > a and r == ATM)
    d.rounded_rectangle([200, y, 1720, y + 160], 24, fill=CARD, outline=VERDE if gana else (200, 60, 60), width=5)
    d.text((260, y + 55), fecha, font=F(40), fill=AMARILLO, anchor="lm"); d.text((260, y + 115), comp, font=F(34, False), fill=GRIS, anchor="lm")
    esc2(im, l, 770, y + 80, 105); esc2(im, r, 1350, y + 80, 105); d = ImageDraw.Draw(im)
    d.text((1060, y + 80), f"{a} - {b}", font=F(84), fill=BLANCO, anchor="mm")
im.convert("RGB").save(OUT + "05_cara.png")

# 06 Pellegrini vs Simeone
im, d = base("PELLEGRINI SUFRE AL CHOLO", "17 duelos entre ellos")
cara(im, REC + "simeone.png", 1540, H, 800, ROJO); d = ImageDraw.Draw(im)
for k, (n, t, col) in enumerate((("2", "victorias de Pellegrini", BLANCO), ("4", "empates", BLANCO), ("11", "victorias del Cholo", AMARILLO))):
    y = 340 + k * 250
    d.rounded_rectangle([110, y, 1150, y + 210], 28, fill=CARD, outline=ROJO if k == 2 else (120, 128, 150), width=5 if k == 2 else 2)
    d.text((260, y + 105), n, font=F(120), fill=col, anchor="mm")
    d.text((400, y + 105), t, font=ajustar(d, t, 58, 700), fill=BLANCO, anchor="lm")
im.convert("RGB").save(OUT + "06_pellegrini.png")

# 07 duelo Baena vs Antony
im, d = base("EL DUELO", "Baena vs Antony")
jugador(im, REC + "baena.png", 400, 900, ROJO); d = ImageDraw.Draw(im)
d.rounded_rectangle([800, 330, 1810, 640], 30, fill=CARD, outline=ROJO, width=5)
d.text((850, 400), "BAENA", font=F(64), fill=AMARILLO, anchor="lm")
for i, l in enumerate(envolver(d, "Ha participado en 4 goles (3 goles y 1 asistencia) en sus últimos 5 contra el Betis", 46, 900)):
    d.text((850, 480 + i * 60), l, font=F(46, False), fill=BLANCO, anchor="lm")
d.rounded_rectangle([800, 700, 1810, 1010], 30, fill=CARD, outline=VERDEB, width=5)
esc2(im, BET, 1720, 785, 120); d = ImageDraw.Draw(im)
d.text((850, 770), "ANTONY", font=F(64), fill=(90, 210, 120), anchor="lm")
for i, l in enumerate(envolver(d, "Abrió el marcador en 6 de sus últimos 7 goles", 46, 820)):
    d.text((850, 850 + i * 60), l, font=F(46, False), fill=BLANCO, anchor="lm")
chip(d, 1305, 1130, "Baena, a una amarilla de la sanción", 44, ROJO)
im.convert("RGB").save(OUT + "07_duelo.png")

# 08 / 09 onces
def once(nombre, sub, lineas, archivo, color=ROJO, notas=()):
    im, d = base(nombre, sub)
    d.rounded_rectangle([110, 300, 1810, 1220], 30, fill=(28, 90, 50))
    d.line([(110, 760), (1810, 760)], fill=(90, 160, 110), width=4); d.ellipse([860, 660, 1060, 860], outline=(90, 160, 110), width=4)
    paso = 840 / len(lineas)
    for k, fila_ in enumerate(lineas):
        y = 370 + k * paso
        for i, n in enumerate(fila_):
            x = 110 + 1700 * (i + 1) / (len(fila_) + 1)
            d.ellipse([x - 26, y - 26, x + 26, y + 26], fill=color, outline=BLANCO, width=4)
            d.text((x, y + 66), n, font=F(46), fill=BLANCO, anchor="mm", stroke_width=4, stroke_fill=(0, 0, 0))
    for k, t in enumerate(notas):
        w = d.textlength(t, font=F(40)); d.rounded_rectangle([1790 - w - 50, 320 + k * 80, 1790, 385 + k * 80], 18, fill=(0, 0, 0, 200))
        d.text((1790 - 25, 352 + k * 80), t, font=F(40), fill=AMARILLO, anchor="rm")
    im.convert("RGB").save(OUT + archivo)
once("EL POSIBLE ONCE", "Atlético · 4-5-1", [["Julián"], ["Giuliano", "Barrios", "Koke", "Johnny", "Baena"], ["Grimaldo", "Hancko", "Pubill", "Llorente"], ["Oblak"]], "08_once.png")
once("EL ONCE DEL BETIS", "Probable · 4-2-3-1", [["Cucho"], ["Ez Abde", "Isco", "Antony"], ["Fornals", "Roca"], ["Fran García", "Natan", "Bartra", "Bellerín"], ["Valles"]],
     "09_once_betis.png", VERDEB, ("Lo Celso, baja",))

# 10 bajas y vueltas
im, d = base("BAJAS Y VUELTAS", "Lo que dijo el Cholo")
for k, (t, s, col) in enumerate((("Lookman y Sorloth", "siguen fuera", (200, 60, 60)), ("Cuti Romero", "ya está con el grupo · se decide si es titular", VERDE),
                                  ("Grimaldo", "«Va a volver a jugar»", VERDE))):
    y = 330 + k * 250
    d.rounded_rectangle([110, y, 1810, y + 215], 30, fill=CARD, outline=col, width=6)
    d.text((170, y + 75), t, font=F(70), fill=BLANCO, anchor="lm")
    d.text((170, y + 155), s, font=F(48, False), fill=GRIS, anchor="lm")
chip(d, W / 2, 1150, "«Necesitamos ganar, tener a los mejores en el campo»", 46, ROJO)
im.convert("RGB").save(OUT + "10_bajas.png")

# 11 pronóstico
im, d = base("¿Y TÚ QUÉ DICES?", "Tu pronóstico")
esc2(im, ATM, 500, 600, 380); esc2(im, BET, 1420, 600, 380); d = ImageDraw.Draw(im)
d.text((960, 600), "?-?", font=F(200), fill=BLANCO, anchor="mm")
chip(d, W / 2, 920, "Probabilidad de victoria: Atleti 56% · Betis 22%", 44, CARD)
chip(d, W / 2, 1090, "Os leo en comentarios", 62, ROJO)
im.convert("RGB").save(OUT + "11_pronostico.png")

# PORTADA vertical
PW, PH = 1080, 1920
p = estadio.fondo(PW, PH, semilla=66, horizonte=0.47).convert("RGBA")
jugador_luz(p, REC + "simeone.png", 540, 1260, 920, (230, 40, 30))
humo_delante(p, 760, 0.55)
g = Image.new("RGBA", (PW, 760), (0, 0, 0, 0))
for i in range(760): ImageDraw.Draw(g).line([(0, i), (PW, i)], fill=(0, 0, 0, int(200 * min(1, i / 300))))
p.alpha_composite(g, (0, 1160))
esc_halo(p, ATM, 170, 330, 230); esc_halo(p, BET, 910, 330, 220); d = ImageDraw.Draw(p)
chip(d, PW / 2, 120, "PREVIA · DOMINGO 21:00", 46, ROJO)
borde(d, (PW / 2, 1330), "EL CHOLO", F(160), BLANCO, 13)
borde(d, (PW / 2, 1500), "ESTALLA", F(190), (255, 70, 60), 14)
borde(d, (PW / 2, 1650), "Y AHORA, EL BETIS", F(86), AMARILLO, 10)
logo(p, PW / 2, 1800, 80)
# portada: la sustituye la imagen del usuario
