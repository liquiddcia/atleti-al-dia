"""Short previa LaLiga J17 (20 dic 2026, 16:15): Celta - Atlético. Arnau, 4 goles en Copa… ¿y al banquillo?"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from paneles import F, base, borde, jugador, logo, ATM, ESC, REC, R, W, H, ROJO, AMARILLO, BLANCO, GRIS, VERDE, CARD
from piezas.previa_valencia import escc, chip, sello

OUT = R + "videos/imagenes/previa-celta/"; os.makedirs(OUT, exist_ok=True)
VW, VH = 1080, 1920
CEL = ESC + "celta.png"
ARN = REC + "arnau-negra.png"
CELESTE = (120, 190, 235)


def ajusta(d, t, tam, ancho):
    while d.textlength(t, font=F(tam)) > ancho: tam -= 2
    return F(tam)


def portada_usuario():
    """Portada del usuario + Arnau real abajo + escudos reales (Celta primero: juega en casa) + logo."""
    im = Image.open(OUT + "originales/portada_usuario.png").convert("RGB").resize((VW, VH), Image.LANCZOS).convert("RGBA")
    j = Image.open(ARN).convert("RGBA"); alto = 820; j = j.resize((round(j.width * alto / j.height), alto), Image.LANCZOS)
    a = np.asarray(j.getchannel("A"), np.float32); n = 160; a[-n:] *= np.linspace(1, 0, n)[:, None]; j.putalpha(Image.fromarray(a.astype(np.uint8)))
    h = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); ImageDraw.Draw(h).ellipse([VW / 2 - 420, VH - 800, VW / 2 + 420, VH + 100], fill=(20, 40, 120, 170))
    im.alpha_composite(h.filter(ImageFilter.GaussianBlur(90)))
    im.alpha_composite(j, ((VW - j.width) // 2, VH - alto))
    escc(im, CEL, 150, 1450, 200, 170); escc(im, ATM, 930, 1450, 200, 170)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([VW / 2 - 260, 1820, VW / 2 + 260, 1895], 20, fill=ROJO)
    d.text((VW / 2, 1857), "DOMINGO · 16:15", font=F(50), fill=BLANCO, anchor="mm")
    logo(im, 110, 40, 140)
    im.convert("RGB").save(OUT + "00_portada.jpg", quality=94)


def paneles():
    # 01 gancho
    im, d = base("CELTA - ATLÉTICO", "LaLiga · Domingo 16:15 · Balaídos")
    jugador(im, ARN, 1430, 1030, ROJO); d = ImageDraw.Draw(im)
    borde(d, (620, 470), "4 GOLES…", F(190), BLANCO, 14)
    borde(d, (620, 690), "¿Y AL BANQUILLO?", F(110), AMARILLO, 12)
    chip(d, 620, 900, "Alineaciones probables", 56, ROJO)
    im.convert("RGB").save(OUT + "01_gancho.png")
    # 02 once probable
    im, d = base("EL ONCE PROBABLE", "Sin Arnau en el once")
    lineas = [["KANG-IN", "J. DAVID", "GIULIANO"], ["BARRIOS", "KOKE", "JOHNNY"], ["GRIMALDO", "HANCKO", "CUTI", "LLORENTE"], ["OBLAK"]]
    for k, fila in enumerate(lineas):
        y = 380 + k * 215; paso = 300
        for i, nom in enumerate(fila):
            cx = 680 + (i - (len(fila) - 1) / 2) * paso
            d.rounded_rectangle([cx - 140, y - 75, cx + 140, y + 75], 24, fill=CARD, outline=ROJO if k == 0 else (70, 76, 110), width=5)
            d.text((cx, y), nom, font=ajusta(d, nom, 52, 250), fill=BLANCO, anchor="mm")
    d.rounded_rectangle([1340, 320, 1820, 1060], 30, fill=CARD, outline=AMARILLO, width=6)
    d.text((1580, 400), "BANQUILLO", font=F(58), fill=GRIS, anchor="mm")
    j = Image.open(ARN).convert("RGBA"); j = j.resize((round(j.width * 470 / j.height), 470), Image.LANCZOS)
    im.alpha_composite(j, (1580 - j.width // 2, 460)); d = ImageDraw.Draw(im)
    d.rectangle([1346, 930, 1814, 1054], fill=CARD)
    d.text((1580, 990), "ARNAU", font=F(90), fill=AMARILLO, anchor="mm")
    im.convert("RGB").save(OUT + "02_once.png")
    # 03 clasificación
    im, d = base("LA LIGA APRIETA", "3 partidos de Liga sin ganar")
    filas = (("1", ESC + "barcelona.png", "Barcelona", "48", BLANCO), ("2", ESC + "real-madrid.png", "Real Madrid", "40", BLANCO), ("3", ATM, "Atlético", "35", AMARILLO))
    for k, (pos, esc, nom, pts, col) in enumerate(filas):
        y = 420 + k * 200
        d.rounded_rectangle([200, y - 80, 1250, y + 80], 26, fill=CARD, outline=AMARILLO if k == 2 else CARD, width=5)
        d.text((260, y), pos, font=F(70), fill=GRIS, anchor="lm"); escc(im, esc, 400, y, 120, 120); d = ImageDraw.Draw(im)
        d.text((490, y), nom, font=F(64), fill=col, anchor="lm"); d.text((1200, y), pts, font=F(80), fill=col, anchor="rm")
    for k, (t, c) in enumerate((("A 13", "del Barça"), ("A 5", "del Madrid"))):
        y = 480 + k * 300
        d.text((1580, y), t, font=F(130), fill=ROJO if k == 0 else BLANCO, anchor="mm"); d.text((1580, y + 100), c, font=F(56, False), fill=GRIS, anchor="mm")
    im.convert("RGB").save(OUT + "03_tabla.png")
    # 04 bajas
    im, d = base("BAJAS Y DUDAS", "Parte médico del Atleti")
    for k, (nom, lesion) in enumerate((("BAENA", "Muslo"), ("LOOKMAN", "Rodilla"), ("HJULMAND", "Muslo"))):
        y = 380 + k * 190
        d.rounded_rectangle([140, y - 75, 1000, y + 75], 24, fill=CARD, outline=ROJO, width=5)
        d.text((190, y), nom, font=F(70), fill=BLANCO, anchor="lm"); d.text((960, y), lesion, font=F(52, False), fill=GRIS, anchor="rm")
    d.text((570, 960), "BAJA", font=F(70), fill=ROJO, anchor="mm")
    for k, (nom, lesion) in enumerate((("JULIÁN", "Pie"), ("SORLOTH", "Gemelo"))):
        y = 475 + k * 190
        d.rounded_rectangle([1100, y - 75, 1800, y + 75], 24, fill=CARD, outline=AMARILLO, width=5)
        d.text((1150, y), nom, font=F(70), fill=BLANCO, anchor="lm"); d.text((1760, y), lesion, font=F(52, False), fill=GRIS, anchor="rm")
    d.text((1450, 960), "DUDA", font=F(70), fill=AMARILLO, anchor="mm")
    im.convert("RGB").save(OUT + "04_bajas.png")
    # 05 David vs Arnau
    im, d = base("DOS MANERAS DE MARCAR", "Liga contra Copa")
    jugador(im, REC + "jonathan-david.png", 480, 900, ROJO); jugador(im, ARN, 1440, 900, ROJO); d = ImageDraw.Draw(im)
    for cx, n, t1, t2 in ((480, "5", "GOLES", "en 11 partidos de Liga"), (1440, "4", "GOLES", "en una noche de Copa")):
        d.rounded_rectangle([cx - 330, 920, cx + 330, 1210], 30, fill=CARD, outline=AMARILLO, width=6)
        d.text((cx - 150, 1040), n, font=F(170), fill=AMARILLO, anchor="mm"); d.text((cx + 90, 1010), t1, font=F(64), fill=BLANCO, anchor="mm")
        d.text((cx, 1150), t2, font=F(42, False), fill=GRIS, anchor="mm")
    borde(d, (960, 620), "VS", F(120), BLANCO, 10)
    im.convert("RGB").save(OUT + "05_david.png")
    # 06 Celta
    im, d = base("ENFRENTE, EL CELTA", "16º con 14 puntos")
    escc(im, CEL, 400, 660, 520, 420); d = ImageDraw.Draw(im)
    for k, (t, v, col) in enumerate((("Liga sin ganar", "7 partidos", AMARILLO), ("Victorias", "2 en 16", BLANCO), ("Bajas", "Iago Aspas y Febas", BLANCO), ("Duda", "Borja Iglesias", BLANCO))):
        y = 380 + k * 200
        d.rounded_rectangle([760, y - 80, 1820, y + 80], 26, fill=CARD)
        d.text((810, y), t, font=F(48, False), fill=GRIS, anchor="lm"); d.text((1780, y), v, font=ajusta(d, v, 64, 650), fill=col, anchor="rm")
    im.convert("RGB").save(OUT + "06_celta.png")
    # 07 ojo: mayo
    im, d = base("PERO OJO", "El último precedente")
    escc(im, CEL, 560, 600, 380, 320); escc(im, ATM, 1360, 600, 380, 320); d = ImageDraw.Draw(im)
    borde(d, (560, 880), "GANÓ", F(100), AMARILLO, 10)
    chip(d, 960, 1080, "Mayo: el Celta ganó en el Metropolitano", 60, ROJO)
    im.convert("RGB").save(OUT + "07_mayo.png")
    # 08 pregunta
    im, d = base("TU TURNO", "Te leo en comentarios")
    jugador(im, ARN, 1430, 1030, ROJO); d = ImageDraw.Draw(im)
    borde(d, (620, 450), "¿TIENE QUE", F(130), BLANCO, 12)
    borde(d, (620, 620), "SER TITULAR", F(130), AMARILLO, 12)
    borde(d, (620, 790), "EN VIGO?", F(130), AMARILLO, 12)
    escc(im, CEL, 470, 1030, 170, 150); escc(im, ATM, 770, 1030, 170, 150)
    im.convert("RGB").save(OUT + "08_pregunta.png")


if __name__ == "__main__":
    portada_usuario()
    paneles()
