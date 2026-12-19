"""Short Mercado de invierno · Capítulo 2 (15 dic 2026): ¿Lisandro Martínez al Atleti? Portada (del usuario) y paneles."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from paneles import F, base, borde, logo, ATM, ESC, REC, R, W, H, ROJO, AMARILLO, BLANCO, GRIS, CARD
from piezas.previa_valencia import sello, chip, escc

OUT = R + "videos/imagenes/lisandro/"; os.makedirs(OUT, exist_ok=True)
VW, VH = 1080, 1920
MUN, CHE, LIV, BAR = ESC + "manchester-united.png", ESC + "chelsea.png", ESC + "liverpool.png", ESC + "barcelona.png"
AZUL_CHE = (30, 70, 160)

def portada_usuario():
    im = Image.open(OUT + "originales/portada_usuario.png").convert("RGB").resize((VW, VH), Image.LANCZOS).convert("RGBA")
    logo(im, 110, 40, 140)
    im.convert("RGB").save(OUT + "00_portada.jpg", quality=94)

def lis(im, cx, alto=1000, glow=ROJO, gris=False):
    j = Image.open(REC + "lisandro.png").convert("RGBA"); j = j.resize((round(j.width * alto / j.height), alto), Image.LANCZOS)
    if j.width > 820: j = j.crop(((j.width - 820) // 2, 0, (j.width + 820) // 2, j.height))
    a = np.asarray(j.getchannel("A"), np.float32); n = 160; a[-n:] *= np.linspace(1, 0, n)[:, None]; j.putalpha(Image.fromarray(a.astype(np.uint8)))
    if gris:
        from PIL import ImageEnhance
        al = j.getchannel("A"); j = ImageEnhance.Color(j.convert("RGB")).enhance(0.2).convert("RGBA"); j.putalpha(al)
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([cx - 380, H - alto, cx + 380, H - 80], fill=glow + (120,))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(90))); im.alpha_composite(j, (cx - j.width // 2, H - j.height))

def textos(d, lineas, x=620, y0=520, amarillas=(1,), tam=130, paso=None):
    while max(d.textlength(l, font=F(tam)) for l in lineas) > 1020: tam -= 4
    paso = paso or tam + 40
    for k, l in enumerate(lineas): borde(d, (x, y0 + k * paso), l, F(tam), AMARILLO if k in amarillas else BLANCO, 11)

def campo():
    im, d = base("¿POR QUÉ ENCAJA?", "Central… y también lateral izquierdo")
    # medio campo de césped, portería abajo (dibujo propio)
    x0, y0, x1, y1 = 120, 300, 1000, 1230
    for k in range(8):
        d.rectangle([x0, y0 + k * (y1 - y0) / 8, x1, y0 + (k + 1) * (y1 - y0) / 8], fill=(34, 122, 58) if k % 2 else (28, 110, 52))
    L = (235, 245, 235); mx = (x0 + x1) / 2
    d.rectangle([x0, y0, x1, y1], outline=L, width=6)
    d.arc([mx - 130, y0 - 130, mx + 130, y0 + 130], 0, 180, fill=L, width=5)
    d.rectangle([mx - 300, y1 - 230, mx + 300, y1], outline=L, width=5); d.rectangle([mx - 130, y1 - 85, mx + 130, y1], outline=L, width=5)
    d.arc([mx - 110, y1 - 320, mx + 110, y1 - 140], 180, 360, fill=L, width=5)
    def pos(cx, cy, r, t, tam):
        s = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(s).ellipse([cx - r - 10, cy - r + 14, cx + r + 10, cy + r + 34], fill=(0, 0, 0, 120))
        im.alpha_composite(s.filter(ImageFilter.GaussianBlur(14))); dd = ImageDraw.Draw(im)
        dd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=BLANCO, outline=ROJO, width=8)
        dd.text((cx, cy), t, font=F(tam), fill=(20, 30, 80), anchor="mm")
    pos(mx, y1 - 250, 105, "CEN", 70)
    pos(x0 + 150, y1 - 400, 70, "LI", 52)
    d = ImageDraw.Draw(im)
    for k, (t, n, col) in enumerate((("Central", "8", BLANCO), ("Lateral izquierdo", "2", AMARILLO))):
        y = 470 + k * 230
        d.rounded_rectangle([1090, y - 85, 1820, y + 85], 26, fill=CARD)
        d.text((1130, y), t, font=F(54), fill=col, anchor="lm")
        d.text((1780, y), n, font=F(96), fill=col, anchor="rm")
    d.text((1455, 340), "Partidos en la Premier", font=F(44, False), fill=GRIS, anchor="mm")
    chip(d, 1455, 990, "40 partidos con Argentina", 52, ROJO)
    chip(d, 1455, 1150, "El puesto que pide Simeone", 52, (20, 30, 80), AMARILLO)
    im.convert("RGB").save(OUT + "03_campo.png")

def barra(d, y, t, v, tot, txt):
    d.text((300, y - 70), t, font=F(56), fill=BLANCO, anchor="lm")
    d.rounded_rectangle([300, y - 26, 1120, y + 26], 14, fill=(60, 64, 90))
    d.rounded_rectangle([300, y - 26, 300 + 820 * v / tot, y + 26], 14, fill=ROJO)
    d.text((1170, y), txt, font=F(80), fill=AMARILLO, anchor="lm")

def paneles():
    # 01 gancho
    im, d = base("¿LISANDRO AL ATLETI?", "Mercado de invierno · Capítulo 2")
    lis(im, 1460); d = ImageDraw.Draw(im)
    chip(d, 560, 430, "Campeón del mundo", 56, ROJO)
    textos(d, ["QUIERE VENIR…", "Y EL CHELSEA", "SE METE"], 560, 640, (1, 2), 120)
    im.convert("RGB").save(OUT + "01_gancho.png")
    # 02 libre
    im, d = base("NO RENUEVA CON EL UNITED", "Queda libre en el verano de 2027")
    escc(im, MUN, 480, 640, 420, 360); d = ImageDraw.Draw(im)
    sello(im, 480, 900, "NO RENUEVA", 64, -10)
    borde(d, (1340, 520), "LIBRE EN", F(130), BLANCO, 11); borde(d, (1340, 690), "2027", F(170), AMARILLO, 13)
    chip(d, 1340, 940, "Gratis: 0 € de traspaso", 60, ROJO)
    im.convert("RGB").save(OUT + "02_libre.png")
    campo()
    # 04 ya lo intentó
    im, d = base("YA LO INTENTÓ", "El verano pasado")
    lis(im, 1460); d = ImageDraw.Draw(im)
    textos(d, ["FORZÓ SU SALIDA", "PARA VENIR", "AL ATLETI"], 600, 450, (2,), 120)
    escc(im, ATM, 330, 1050, 200, 170); sello(im, 720, 1050, "EL CLUB LO FRENÓ", 56, -6)
    im.convert("RGB").save(OUT + "04_intento.png")
    # 05 Chelsea
    im, d = base("EL PROBLEMA: EL CHELSEA", "Su entorno lo ha ofrecido en Londres")
    escc(im, ATM, 480, 580, 340, 290); escc(im, CHE, 1440, 580, 340, 290); d = ImageDraw.Draw(im)
    borde(d, (960, 580), "VS", F(170), BLANCO, 12)
    borde(d, (960, 920), "PODRÍA PAGAR YA", F(120), AMARILLO, 11)
    chip(d, 960, 1110, "Para adelantar su salida del United", 52, ROJO)
    im.convert("RGB").save(OUT + "05_chelsea.png")
    # 06 rivales
    im, d = base("MÁS PRETENDIENTES", "También suenan Liverpool y Barça")
    for k, (e, t) in enumerate(((ATM, "ATLETI"), (CHE, "CHELSEA"), (LIV, "LIVERPOOL"), (BAR, "BARÇA"))):
        cx = 300 + k * 440
        escc(im, e, cx, 620, 300, 250); d = ImageDraw.Draw(im)
        d.rounded_rectangle([cx - 190, 860, cx + 190, 960], 22, fill=ROJO if k == 0 else CARD)
        d.text((cx, 910), t, font=F(56), fill=BLANCO, anchor="mm")
    chip(d, 960, 1120, "Cuatro grandes detrás de un central gratis", 52, (20, 30, 80), AMARILLO)
    im.convert("RGB").save(OUT + "06_rivales.png")
    # 07 minutos
    im, d = base("POCO SITIO EN EL UNITED", "Premier League 26/27")
    escc(im, MUN, 1640, 760, 340, 290); d = ImageDraw.Draw(im)
    barra(d, 470, "Partidos jugados", 11, 15, "11 de 15")
    barra(d, 730, "Minutos jugados", 59, 100, "59 %")
    barra(d, 990, "Titular", 67, 100, "67 %")
    chip(d, 960, 1180, "0 goles y 0 asistencias", 50, ROJO)
    im.convert("RGB").save(OUT + "07_minutos.png")
    # 08 pregunta
    im, d = base("¿Y TÚ QUÉ DICES?", "Te leo en comentarios")
    lis(im, 1460); d = ImageDraw.Draw(im)
    textos(d, ["¿TE IMAGINAS", "A LISANDRO", "EN EL ATLETI?"], 600, 520, (1,), 125)
    im.convert("RGB").save(OUT + "08_pregunta.png")

if __name__ == "__main__":
    portada_usuario()
    paneles()
