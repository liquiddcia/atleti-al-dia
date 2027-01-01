"""Short previa Rayo - Atlético (J18, sábado 2 de enero de 2027, 14:00, Vallecas).
Solo con los datos que pasó el usuario (capturas en videos/imagenes/previa-rayo/originales/)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from paneles import F, base, borde, jugador, logo, ATM, ESC, REC, R, W, H, ROJO, AMARILLO, BLANCO, GRIS, VERDE, CARD
from piezas.previa_valencia import escc, chip, sello

CARP = "videos/imagenes/previa-rayo/"
OUT = R + CARP; os.makedirs(OUT, exist_ok=True)
VW, VH = 1080, 1920
RAY = ESC + "rayo-vallecano.png"
JUL, CUTI, PUB, DAVID, SIM = (REC + x + ".png" for x in ("julian", "cuti", "pubill", "jonathan-david", "simeone"))


def ajusta(d, t, tam, ancho):
    while d.textlength(t, font=F(tam)) > ancho: tam -= 2
    return F(tam)


def benat():
    """Foto de Beñat San José sin el texto de bienvenida (solo la parte de arriba)."""
    ruta = OUT + "originales/benat_recorte.jpg"
    if not os.path.exists(ruta):
        Image.open(OUT + "originales/benat_san_jose.jpg").crop((180, 90, 900, 650)).save(ruta, quality=95)
    return ruta


def foto(im, ruta, caja, rx=30):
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
    g = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([40, 700, 1040, 1750], fill=(220, 30, 40, 150))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(120)))
    s = Image.open(JUL).convert("RGBA"); alto = 1150; s = s.resize((round(s.width * alto / s.height), alto), Image.LANCZOS)
    a = np.asarray(s.getchannel("A"), np.float32); n = 220; a[-n:] *= np.linspace(1, 0, n)[:, None]; s.putalpha(Image.fromarray(a.astype(np.uint8)))
    im.alpha_composite(s, ((VW - s.width) // 2, VH - alto - 150))
    d = ImageDraw.Draw(im)
    borde(d, (VW / 2, 300), "¿VENGANZA", ajusta(d, "¿VENGANZA", 190, 1000), BLANCO, 16)
    borde(d, (VW / 2, 500), "EN VALLECAS?", ajusta(d, "EN VALLECAS?", 170, 1000), AMARILLO, 14)
    d.rectangle([0, 1640, VW, VH], fill=(12, 10, 24)); d.rectangle([0, 1632, VW, 1644], fill=ROJO)
    escc(im, RAY, 130, 1780, 180, 160); escc(im, ATM, 950, 1780, 180, 160); d = ImageDraw.Draw(im)
    d.text((540, 1735), "LA ÚLTIMA VEZ", font=F(60), fill=BLANCO, anchor="mm")
    d.text((540, 1830), "RAYO 3-0", font=F(90), fill=AMARILLO, anchor="mm")
    logo(im, 110, 40, 140)
    im.convert("RGB").save(OUT + "00_portada.jpg", quality=94)


def portada_usuario():
    """Portada que mandó el usuario (sustituye a la generada) + escudos del mismo tamaño + logo."""
    im = Image.open(OUT + "originales/portada_usuario.png").convert("RGBA").resize((VW, VH), Image.LANCZOS)
    for x, ruta in ((115, ATM), (965, RAY)):
        g = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([x - 110, 1400, x + 110, 1620], fill=(0, 0, 0, 170))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(25)))
        escc(im, ruta, x, 1510, 170, 160)
    logo(im, 110, 40, 140)
    im.convert("RGB").save(OUT + "00_portada.jpg", quality=94)


def txt(clave, titulo, sub, l1, l2=None, nota=None, persona=JUL, col2=AMARILLO, sello_t=None):
    im, d = base(titulo, sub)
    if persona: jugador(im, persona, 1450, 900, ROJO)
    d = ImageDraw.Draw(im); ancho = 1000 if persona else 1700; cx = 620 if persona else W // 2
    y = 500 if l2 else 600
    borde(d, (cx, y), l1, ajusta(d, l1, 200, ancho), BLANCO, 14)
    if l2: borde(d, (cx, 710), l2, ajusta(d, l2, 130, ancho), col2, 12)
    if nota: chip(d, cx, 930, nota, 54, ROJO)
    if sello_t: sello(im, cx, 1120, sello_t, 60, -5)
    im.convert("RGB").save(OUT + clave + ".png")


def paneles():
    # 01 gancho: la última vez en Vallecas
    im, d = base("LA ÚLTIMA VEZ EN VALLECAS", "Rayo - Atlético")
    d.rounded_rectangle([110, 300, 1810, 1060], 40, fill=CARD)
    escc(im, RAY, 450, 620, 330, 330); escc(im, ATM, 1470, 620, 330, 330); d = ImageDraw.Draw(im)
    borde(d, (960, 620), "3-0", F(260), BLANCO, 16)
    d.text((960, 930), "ESTADIO DE VALLECAS", font=F(70), fill=AMARILLO, anchor="mm")
    sello(im, 960, 370, "DERROTA", 60, -4)
    chip(d, 960, 1150, "Y el sábado, vuelta a Vallecas", 54, ROJO)
    im.convert("RGB").save(OUT + "01_gancho.png")
    # 02 Julián
    txt("02_julian", "VUELVE JULIÁN", "Tres partidos fuera por un golpe", "VUELVE", "JULIÁN ÁLVAREZ", "Apunta a titular en Vallecas")
    # 03 tabla
    im, d = base("ASÍ EMPIEZA 2027", "Clasificación de LaLiga")
    for k, (pos, nom, ruta, pts, col) in enumerate(((1, "BARCELONA", ESC + "barcelona.png", 51, GRIS), (2, "REAL MADRID", ESC + "real-madrid.png", 43, GRIS),
                                                  (3, "ATLÉTICO", ATM, 38, AMARILLO))):
        y = 430 + k * 230
        d.rounded_rectangle([200, y - 95, 1720, y + 95], 30, fill=CARD, outline=col if k == 2 else CARD, width=6)
        d.text((290, y), f"{pos}º", font=F(90), fill=col, anchor="mm")
        escc(im, ruta, 450, y, 150, 150); d = ImageDraw.Draw(im)
        d.text((560, y), nom, font=F(80), fill=BLANCO, anchor="lm"); d.text((1620, y), f"{pts}", font=F(110), fill=col, anchor="rm")
    chip(d, 960, 1150, "A 13 del Barça · a 5 del Madrid", 60, ROJO)
    im.convert("RGB").save(OUT + "03_tabla.png")
    # 04 el Rayo
    im, d = base("EL RIVAL", "Rayo Vallecano")
    foto(im, benat(), (110, 300, 860, 1060))
    d = ImageDraw.Draw(im); d.text((485, 1130), "Beñat San José", font=F(60), fill=BLANCO, anchor="mm")
    escc(im, RAY, 1350, 430, 220, 200); d = ImageDraw.Draw(im)
    borde(d, (1350, 680), "11º · 21 PTS", ajusta(d, "11º · 21 PTS", 130, 900), BLANCO, 12)
    d.text((1350, 860), "Máximo goleador:", font=F(60), fill=GRIS, anchor="mm")
    borde(d, (1350, 970), "CAMELLO · 7", F(100), AMARILLO, 10)
    im.convert("RGB").save(OUT + "04_rayo.png")
    # 05 Hancko
    im, d = base("LA DUDA ATRÁS", "Hancko, tocado desde Vigo")
    jugador(im, CUTI, 1250, 860, ROJO); jugador(im, PUB, 1650, 860, ROJO); d = ImageDraw.Draw(im)
    borde(d, (560, 500), "¿HANCKO?", ajusta(d, "¿HANCKO?", 190, 880), BLANCO, 14)
    borde(d, (560, 720), "SI NO LLEGA, PUBILL", ajusta(d, "SI NO LLEGA, PUBILL", 100, 900), AMARILLO, 10)
    chip(d, 560, 920, "Junto a Cuti Romero", 56, ROJO)
    im.convert("RGB").save(OUT + "05_hancko.png")
    # 06 compañero de Julián
    txt("06_pareja", "¿QUIÉN ACOMPAÑA A JULIÁN?", "La otra duda del Cholo", "¿KANG-IN", "O JONATHAN DAVID?", "Uno de los dos, con Julián", persona=DAVID)
    # 07 bajas
    im, d = base("LA ENFERMERÍA", "Bajas del Atlético")
    for k, (n, t, col) in enumerate((("HJULMAND", "Baja segura", ROJO), ("SØRLOTH", "Recta final", AMARILLO),
                                     ("LOOKMAN", "Recta final", AMARILLO), ("BAENA", "Recta final", AMARILLO))):
        y = 400 + k * 190
        d.rounded_rectangle([260, y - 75, 1660, y + 75], 26, fill=CARD)
        d.text((330, y), n, font=F(80), fill=BLANCO, anchor="lm"); d.text((1600, y), t, font=F(60), fill=col, anchor="rm")
    chip(d, 960, 1170, "Musso, ya recuperado", 54, VERDE)
    im.convert("RGB").save(OUT + "07_bajas.png")
    # 08 racha
    txt("08_racha", "EL DATO", "Partidos seguidos marcando", "14", "PARTIDOS MARCANDO", "El Atleti no deja de marcar", persona=None)
    # 09 pregunta
    im, d = base("TU TURNO", "Sábado 2 de enero · 14:00 · Vallecas")
    borde(d, (960, 420), "¿VENGANZA EN VALLECAS?", ajusta(d, "¿VENGANZA EN VALLECAS?", 130, 1700), BLANCO, 12)
    escc(im, RAY, 640, 800, 380, 340); escc(im, ATM, 1280, 800, 380, 340); d = ImageDraw.Draw(im)
    d.text((960, 800), "VS", font=F(110), fill=AMARILLO, anchor="mm")
    chip(d, 960, 1120, "Te leo en comentarios", 56, ROJO)
    im.convert("RGB").save(OUT + "09_pregunta.png")


if __name__ == "__main__":
    # portada()  # la generada: sustituida por la del usuario
    portada_usuario()
    paneles()
