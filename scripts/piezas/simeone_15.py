"""Short noticia: 15 años de Simeone en el Atlético (23 dic 2011 - 23 dic 2026).
Datos oficiales del club a 23/12/2026: 825 partidos, 485 victorias, 172 empates, 168 derrotas, 8 títulos.
Contrato hasta junio de 2027, sin renovar."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from paneles import F, base, borde, jugador, logo, ATM, ESC, REC, R, W, H, ROJO, AMARILLO, BLANCO, GRIS, VERDE, CARD
from piezas.previa_valencia import escc, chip, sello, recorte

OUT = R + "videos/imagenes/simeone-15/"; os.makedirs(OUT, exist_ok=True)
VW, VH = 1080, 1920
SIM = REC + "simeone.png"


def ajusta(d, t, tam, ancho):
    while d.textlength(t, font=F(tam)) > ancho: tam -= 2
    return F(tam)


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
    borde(d, (VW / 2, 330), "15 AÑOS", F(230), BLANCO, 16)
    borde(d, (VW / 2, 540), "¿Y AHORA QUÉ?", ajusta(d, "¿Y AHORA QUÉ?", 170, 1000), AMARILLO, 14)
    d.rectangle([0, 1640, VW, VH], fill=(12, 10, 24)); d.rectangle([0, 1632, VW, 1644], fill=ROJO)
    escc(im, ATM, 150, 1765, 190, 160); d = ImageDraw.Draw(im)
    d.text((620, 1730), "CONTRATO HASTA", font=F(64), fill=BLANCO, anchor="mm")
    d.text((620, 1820), "JUNIO DE 2027", font=F(74), fill=AMARILLO, anchor="mm")
    logo(im, 110, 40, 140)
    im.convert("RGB").save(OUT + "00_portada.jpg", quality=94)


def portada_usuario():
    """Portada que mandó el usuario (sustituye a la generada) + logo del canal."""
    im = Image.open(OUT + "originales/portada_usuario.png").convert("RGBA").resize((VW, VH), Image.LANCZOS)
    logo(im, 110, 40, 140)
    im.convert("RGB").save(OUT + "00_portada.jpg", quality=94)


def paneles():
    # 01 gancho
    im, d = base("SIMEONE, 15 AÑOS", "23 de diciembre de 2011 - 23 de diciembre de 2026")
    jugador(im, SIM, 1450, 900, ROJO); d = ImageDraw.Draw(im)
    borde(d, (600, 520), "15 AÑOS", F(230), BLANCO, 14)
    borde(d, (580, 730), "…Y 6 MESES MÁS", ajusta(d, "…Y 6 MESES MÁS", 110, 940), AMARILLO, 12)
    chip(d, 600, 930, "Contrato hasta junio de 2027", 58, ROJO)
    im.convert("RGB").save(OUT + "01_gancho.png")
    # 02 llegada
    im, d = base("EL DÍA QUE LLEGÓ", "El Cholo se sienta en el banquillo rojiblanco")
    escc(im, ATM, 400, 680, 520, 440); d = ImageDraw.Draw(im)
    borde(d, (1240, 560), "23·12·2011", ajusta(d, "23·12·2011", 190, 1120), BLANCO, 14)
    chip(d, 1240, 800, "LLEGA EL CHOLO", 80, ROJO)
    im.convert("RGB").save(OUT + "02_llegada.png")
    # 03 números
    im, d = base("15 AÑOS EN NÚMEROS", "Partidos oficiales")
    d.rounded_rectangle([140, 330, 1780, 640], 34, fill=CARD, outline=AMARILLO, width=6)
    d.text((560, 485), "825", font=F(230), fill=AMARILLO, anchor="mm"); d.text((1250, 485), "PARTIDOS", font=F(130), fill=BLANCO, anchor="mm")
    for k, (v, t, col) in enumerate((("485", "victorias", VERDE), ("172", "empates", GRIS), ("168", "derrotas", ROJO))):
        cx = 400 + k * 560
        d.rounded_rectangle([cx - 250, 720, cx + 250, 1100], 30, fill=CARD, outline=col, width=6)
        d.text((cx, 870), v, font=F(170), fill=BLANCO, anchor="mm"); d.text((cx, 1020), t, font=F(60, False), fill=col if col != GRIS else BLANCO, anchor="mm")
    im.convert("RGB").save(OUT + "03_numeros.png")
    # 04 porcentaje
    im, d = base("CASI 6 DE CADA 10", "Partidos ganados")
    cx, cy, r = 620, 720, 330
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(60, 66, 100), width=60)
    d.arc([cx - r, cy - r, cx + r, cy + r], -90, -90 + 360 * 0.588, fill=VERDE, width=60)
    d.text((cx, cy), "58,8 %", font=F(120), fill=BLANCO, anchor="mm")
    jugador(im, SIM, 1450, 900, ROJO); d = ImageDraw.Draw(im)
    im.convert("RGB").save(OUT + "04_porcentaje.png")
    # 05 títulos
    im, d = base("8 TÍTULOS", "La vitrina del Cholo")
    borde(d, (360, 700), "8", F(560), AMARILLO, 18)
    for k, (n, t) in enumerate((("2", "LIGAS"), ("1", "COPA DEL REY"), ("2", "EUROPA LEAGUE"), ("2", "SUPERCOPAS DE EUROPA"), ("1", "SUPERCOPA DE ESPAÑA"))):
        y = 360 + k * 170
        d.rounded_rectangle([720, y - 70, 1800, y + 70], 24, fill=CARD)
        d.text((790, y), n, font=F(90), fill=AMARILLO, anchor="mm"); d.text((870, y), t, font=ajusta(d, t, 64, 880), fill=BLANCO, anchor="lm")
    im.convert("RGB").save(OUT + "05_titulos.png")
    # 06 récord
    im, d = base("EL MÁS GRANDE DEL CLUB", "En partidos y en victorias")
    jugador(im, SIM, 1450, 900, ROJO); d = ImageDraw.Draw(im)
    borde(d, (620, 480), "Nº 1", F(260), AMARILLO, 16)
    d.text((620, 720), "Más partidos", font=F(90), fill=BLANCO, anchor="mm")
    d.text((620, 840), "Más victorias", font=F(90), fill=BLANCO, anchor="mm")
    chip(d, 620, 1020, "En la historia del Atlético", 56, ROJO)
    im.convert("RGB").save(OUT + "06_record.png")
    # 07 Champions
    im, d = base("LA ESPINA", "Dos finales de Champions, las dos ante el Madrid")
    for k, (anio, sede) in enumerate((("2014", "LISBOA"), ("2016", "MILÁN"))):
        cx = 520 + k * 880
        d.rounded_rectangle([cx - 360, 340, cx + 360, 1120], 34, fill=CARD, outline=ROJO, width=6)
        d.text((cx, 470), anio, font=F(170), fill=BLANCO, anchor="mm"); d.text((cx, 610), sede, font=F(80), fill=GRIS, anchor="mm")
        escc(im, ATM, cx - 150, 830, 220, 190); escc(im, ESC + "real-madrid.png", cx + 150, 830, 220, 190); d = ImageDraw.Draw(im)
        d.text((cx, 1040), "FINAL PERDIDA", font=F(64), fill=ROJO, anchor="mm")
    im.convert("RGB").save(OUT + "07_champions.png")
    # 08 contrato
    im, d = base("Y AHORA, LO DIFÍCIL", "Su contrato termina este verano")
    jugador(im, SIM, 1450, 900, ROJO); d = ImageDraw.Draw(im)
    d.text((600, 420), "CONTRATO HASTA", font=F(90), fill=GRIS, anchor="mm")
    borde(d, (600, 610), "JUNIO 2027", ajusta(d, "JUNIO 2027", 170, 960), BLANCO, 14)
    sello(im, 600, 880, "SIN RENOVAR", 66, -6)
    im.convert("RGB").save(OUT + "08_contrato.png")
    # 09 pregunta
    im, d = base("TU TURNO", "Te leo en comentarios")
    jugador(im, SIM, 1450, 900, ROJO); d = ImageDraw.Draw(im)
    borde(d, (620, 480), "¿RENOVARÍAS", F(130), BLANCO, 12)
    borde(d, (620, 660), "AL CHOLO?", F(170), AMARILLO, 14)
    chip(d, 620, 920, "15 años · 825 partidos · 8 títulos", 52, ROJO)
    im.convert("RGB").save(OUT + "09_pregunta.png")


if __name__ == "__main__":
    # portada()  # la generada: sustituida por la del usuario
    portada_usuario()
    paneles()
