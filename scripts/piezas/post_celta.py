"""Short post-partido LaLiga J17 (20 dic 2026): Celta 0-2 Atlético. Simeone: «Cero tranquilidad».
Datos: solo los que pasó el usuario (capturas de la crónica, estadísticas y rueda de prensa)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from paneles import F, base, borde, jugador, logo, ATM, ESC, REC, R, W, H, ROJO, AMARILLO, BLANCO, GRIS, VERDE, CARD
from piezas.previa_valencia import escc, chip, sello, recorte

OUT = R + "videos/imagenes/post-celta/"; os.makedirs(OUT, exist_ok=True)
VW, VH = 1080, 1920
CEL = ESC + "celta.png"
SIM = REC + "simeone.png"
ARN = REC + "arnau-negra.png"


def ajusta(d, t, tam, ancho):
    while d.textlength(t, font=F(tam)) > ancho: tam -= 2
    return F(tam)


def marcador(im, cx, cy, txt, alto=220):
    escc(im, CEL, cx - 320, cy, alto, alto * 0.85); escc(im, ATM, cx + 320, cy, alto, alto * 0.85)
    d = ImageDraw.Draw(im); borde(d, (cx, cy), txt, F(170), BLANCO, 12)


def foto(im, ruta, caja, rx=30):
    """Foto recortada a la caja (x0, y0, x1, y1) con esquinas redondeadas y borde."""
    x0, y0, x1, y1 = caja; w, h = x1 - x0, y1 - y0
    f = Image.open(ruta).convert("RGB"); sc = max(w / f.width, h / f.height)
    f = f.resize((round(f.width * sc), round(f.height * sc)), Image.LANCZOS)
    f = f.crop(((f.width - w) // 2, (f.height - h) // 2, (f.width - w) // 2 + w, (f.height - h) // 2 + h)).convert("RGBA")
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], rx, fill=255)
    im.paste(f, (x0, y0), m); ImageDraw.Draw(im).rounded_rectangle([x0, y0, x1, y1], rx, outline=BLANCO, width=6)


def portada():
    im = Image.new("RGB", (VW, VH)); d = ImageDraw.Draw(im)
    for y in range(VH): d.line([(0, y), (VW, y)], fill=(int(30 - 20 * y / VH), int(6 + 4 * y / VH), int(14 + 20 * y / VH)))
    im = im.convert("RGBA")
    g = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([60, 650, 1020, 1700], fill=(220, 30, 40, 150))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(120)))
    s = Image.open(SIM).convert("RGBA"); alto = 1150; s = s.resize((round(s.width * alto / s.height), alto), Image.LANCZOS)
    a = np.asarray(s.getchannel("A"), np.float32); n = 220; a[-n:] *= np.linspace(1, 0, n)[:, None]; s.putalpha(Image.fromarray(a.astype(np.uint8)))
    im.alpha_composite(s, ((VW - s.width) // 2, VH - alto - 120))
    d = ImageDraw.Draw(im)
    borde(d, (VW / 2, 330), "«CERO", F(230), BLANCO, 16)
    borde(d, (VW / 2, 540), "TRANQUILIDAD»", ajusta(d, "TRANQUILIDAD»", 170, 1000), AMARILLO, 14)
    # banda inferior con el resultado
    d.rectangle([0, 1640, VW, VH], fill=(12, 10, 24))
    d.rectangle([0, 1632, VW, 1644], fill=ROJO)
    escc(im, CEL, 200, 1760, 190, 160); escc(im, ATM, 880, 1760, 190, 160); d = ImageDraw.Draw(im)
    d.text((VW / 2, 1740), "0-2", font=F(170), fill=BLANCO, anchor="mm")
    d.text((VW / 2, 1860), "SIMEONE, TRAS GANAR", font=F(44), fill=GRIS, anchor="mm")
    logo(im, 110, 40, 140)
    im.convert("RGB").save(OUT + "00_portada.jpg", quality=94)


def portada_usuario():
    """Portada del usuario + logo del canal arriba a la izquierda."""
    im = Image.open(OUT + "originales/portada_usuario.png").convert("RGB").resize((VW, VH), Image.LANCZOS).convert("RGBA")
    logo(im, 110, 40, 140)
    im.convert("RGB").save(OUT + "00_portada.jpg", quality=94)


def paneles():
    # 01 gancho
    im, d = base("CELTA 0-2 ATLÉTICO", "LaLiga · Jornada 17 · Balaídos")
    jugador(im, SIM, 1450, 900, ROJO); d = ImageDraw.Draw(im)
    borde(d, (600, 500), "«CERO", F(230), BLANCO, 14)
    borde(d, (600, 720), "TRANQUILIDAD»", ajusta(d, "TRANQUILIDAD»", 130, 960), AMARILLO, 12)
    chip(d, 600, 930, "Simeone, después de ganar", 58, ROJO)
    im.convert("RGB").save(OUT + "01_gancho.png")
    # 02 fin de la racha
    im, d = base("FIN DE LA RACHA", "3 partidos de Liga sin ganar")
    for k in range(3):
        cx = 360 + k * 320; y = 560
        d.rounded_rectangle([cx - 130, y - 130, cx + 130, y + 130], 26, fill=(60, 64, 90))
        d.line([(cx - 75, y - 75), (cx + 75, y + 75)], fill=GRIS, width=16); d.line([(cx - 75, y + 75), (cx + 75, y - 75)], fill=GRIS, width=16)
    cx = 1520; d.rounded_rectangle([cx - 200, 560 - 190, cx + 200, 560 + 190], 32, fill=VERDE, outline=BLANCO, width=8)
    d.text((cx, 515), "0-2", font=F(140), fill=BLANCO, anchor="mm"); d.text((cx, 650), "VICTORIA", font=F(50), fill=BLANCO, anchor="mm")
    marcador(im, W / 2, 950, "0-2", 170)
    im.convert("RGB").save(OUT + "02_racha.png")
    # 03 sin Julián, Arnau titular
    im, d = base("SIN JULIÁN", "Lo intentó con infiltraciones toda la semana")
    j = recorte(REC + "julian.png", 760, gris=True); im.alpha_composite(j, (520 - j.width // 2, H - 760))
    a = recorte(ARN, 760); im.alpha_composite(a, (1400 - a.width // 2, H - 760))
    sello(im, 520, 560, "BAJA", 80, -10); sello(im, 1400, 560, "TITULAR", 80, 8)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([1150, 1110, 1650, 1220], 24, fill=CARD); d.text((1400, 1165), "ARNAU ORTIZ", font=F(60), fill=AMARILLO, anchor="mm")
    d.rounded_rectangle([270, 1110, 770, 1220], 24, fill=CARD); d.text((520, 1165), "JULIÁN", font=F(60), fill=GRIS, anchor="mm")
    im.convert("RGB").save(OUT + "03_julian.png")
    # 04 gol de Llorente
    im, d = base("45+' LLORENTE", "Balón suelto en la frontal")
    foto(im, OUT + "originales/celebracion.jpg", (1000, 300, 1820, 1200))
    d = ImageDraw.Draw(im)
    borde(d, (540, 470), "DE VOLEA", F(150), BLANCO, 12)
    borde(d, (540, 640), "DESDE FUERA", F(110), AMARILLO, 10)
    borde(d, (540, 770), "DEL ÁREA", F(110), AMARILLO, 10)
    marcador(im, 540, 1020, "0-1", 150)
    im.convert("RGB").save(OUT + "04_llorente.png")
    # 05 Oblak
    im, d = base("Y APARECE OBLAK", "Con el 0-1 en el marcador")
    jugador(im, REC + "oblak.png", 1420, 1000, ROJO); d = ImageDraw.Draw(im)
    borde(d, (620, 500), "UNA MANO", F(170), BLANCO, 12)
    borde(d, (620, 700), "DE LAS SUYAS", F(130), AMARILLO, 12)
    chip(d, 620, 920, "Salva el empate a falta directa", 54, ROJO)
    im.convert("RGB").save(OUT + "05_oblak.png")
    # 06 Hancko
    im, d = base("84' HANCKO", "Solo en el segundo palo")
    x0, x1, y = 160, 1760, 470
    px = lambda m: x0 + m / 90 * (x1 - x0)
    d.rounded_rectangle([x0, y - 14, x1, y + 14], 14, fill=(60, 66, 100))
    for m in (0, 45, 90): d.text((px(m), y + 75), f"{m}'", font=F(46, False), fill=GRIS, anchor="mm")
    for m, t, col in ((45, "45+'", BLANCO), (84, "84'", AMARILLO)):
        d.ellipse([px(m) - 46, y - 46, px(m) + 46, y + 46], fill=col); d.text((px(m), y - 100), t, font=F(60), fill=col, anchor="mm")
    marcador(im, W / 2, 820, "0-2", 220)
    d = ImageDraw.Draw(im); d.text((W / 2, 1080), "Balón parado y sentencia", font=F(60), fill=AMARILLO, anchor="mm")
    im.convert("RGB").save(OUT + "06_hancko.png")
    # 07 por qué no David y Kang-In
    im, d = base("¿Y DAVID Y KANG-IN?", "Empezaron en el banquillo")
    jugador(im, REC + "jonathan-david.png", 1480, 950, ROJO); d = ImageDraw.Draw(im)
    d.rounded_rectangle([120, 330, 1130, 900], 34, fill=CARD, outline=AMARILLO, width=6)
    d.text((180, 330), "“", font=F(220), fill=ROJO, anchor="lt")
    for k, t in enumerate(("Si jugamos con", "los dos de inicio,", "no teníamos", "delanteros", "como recambio")):
        d.text((625, 470 + k * 90), t, font=F(70), fill=BLANCO if k < 2 else AMARILLO, anchor="mm")
    d.text((625, 1000), "— Simeone", font=F(56, False), fill=GRIS, anchor="mm")
    im.convert("RGB").save(OUT + "07_david.png")
    # 08 elogios
    im, d = base("LOS ELOGIOS DEL CHOLO", "Barrios y Arnau")
    for cx, ruta, nom, q1, q2 in ((520, REC + "barrios.png", "BARRIOS", "«A UN NIVEL", "SUPERIOR»"), (1400, ARN, "ARNAU", "«SIGUE EN", "CRECIMIENTO»")):
        p = recorte(ruta, 560); im.alpha_composite(p, (cx - p.width // 2, 330))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([cx - 380, 860, cx + 380, 1200], 30, fill=CARD, outline=AMARILLO, width=6)
        d.text((cx, 920), nom, font=F(56), fill=GRIS, anchor="mm")
        d.text((cx, 1030), q1, font=ajusta(d, q1, 80, 700), fill=BLANCO, anchor="mm"); d.text((cx, 1130), q2, font=ajusta(d, q2, 80, 700), fill=AMARILLO, anchor="mm")
    im.convert("RGB").save(OUT + "08_elogios.png")
    # 09 terceros en Navidad
    im, d = base("A NAVIDAD, TERCEROS", "LaLiga tras la jornada 17")
    escc(im, ATM, 560, 680, 560, 480); d = ImageDraw.Draw(im)
    borde(d, (1380, 640), "3º", F(420), AMARILLO, 16)
    chip(d, 1380, 990, "Antes del parón", 60, ROJO)
    im.convert("RGB").save(OUT + "09_tercero.png")
    # 10 pregunta
    im, d = base("TU TURNO", "Te leo en comentarios")
    jugador(im, SIM, 1450, 900, ROJO); d = ImageDraw.Draw(im)
    borde(d, (650, 460), "¿TIENE", F(150), BLANCO, 12)
    borde(d, (650, 640), "RAZÓN", F(150), AMARILLO, 12)
    borde(d, (650, 820), "EL CHOLO?", F(150), AMARILLO, 12)
    marcador(im, 650, 1040, "0-2", 140)
    im.convert("RGB").save(OUT + "10_pregunta.png")


if __name__ == "__main__":
    # portada()  # sustituida por la portada del usuario
    portada_usuario()
    paneles()
