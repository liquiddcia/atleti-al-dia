"""Previa Atlético - Valencia (Liga, jornada 16, dom 13 dic 2026, 14:00). Ángulo: sin Baena, su hombre gol. Portada y paneles."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from paneles import F, base, borde, jugador, ajustar, tarjetas, logo, ATM, ESC, REC, R, W, ROJO, AMARILLO, BLANCO, GRIS, VERDE, CARD
import estadio

OUT = R + "videos/imagenes/previa-valencia/"; os.makedirs(OUT, exist_ok=True)
VAL = ESC + "valencia.png"
NARANJA = (240, 140, 30)
VW, VH = 1080, 1920

def escc(im, ruta, cx, cy, alto, ancho=None):
    """Escudo dentro de una caja (mismo alto y ancho máximos para los dos)."""
    ancho = ancho or alto
    e = Image.open(ruta).convert("RGBA"); e = e.crop(e.getbbox()); sc = min(alto / e.height, ancho / e.width)
    e = e.resize((round(e.width * sc), round(e.height * sc)), Image.LANCZOS); im.alpha_composite(e, (int(cx - e.width / 2), int(cy - e.height / 2)))

def chip(d, cx, y, t, tam, fondo, col=BLANCO):
    w = d.textlength(t, font=F(tam)); d.rounded_rectangle([cx - w / 2 - 36, y - tam * 0.95, cx + w / 2 + 36, y + tam * 0.95], 24, fill=fondo)
    d.text((cx, y), t, font=F(tam), fill=col, anchor="mm")

def sello(im, cx, cy, t="BAJA", tam=70, ang=-12):
    s = Image.new("RGBA", (600, 250), (0, 0, 0, 0)); ds = ImageDraw.Draw(s)
    w = ds.textlength(t, font=F(tam)); ds.rounded_rectangle([300 - w / 2 - 30, 125 - tam * 0.8, 300 + w / 2 + 30, 125 + tam * 0.8], 18, fill=ROJO, outline=BLANCO, width=6)
    ds.text((300, 125), t, font=F(tam), fill=BLANCO, anchor="mm")
    s = s.rotate(ang, expand=True, resample=Image.BICUBIC); im.alpha_composite(s, (int(cx - s.width / 2), int(cy - s.height / 2)))

def recorte(ruta, alto, gris=False):
    j = Image.open(ruta).convert("RGBA"); j = j.crop(j.getbbox()); j = j.resize((round(j.width * alto / j.height), alto), Image.LANCZOS)
    if gris:
        a = j.getchannel("A"); j = ImageEnhance.Color(j.convert("RGB")).enhance(0.25).convert("RGBA"); j.putalpha(a)
    return j

def portada():
    im = estadio.fondo(VW, VH, semilla=13, horizonte=0.6).convert("RGBA")
    im.alpha_composite(Image.new("RGBA", (VW, VH), (120, 10, 10, 120)))
    yy, xx = np.mgrid[0:VH, 0:VW]; dist = np.sqrt(((xx - VW / 2) / VW) ** 2 + ((yy - VH * 0.45) / VH) ** 2)
    neg = Image.new("RGBA", (VW, VH), (5, 0, 0, 255)); neg.putalpha(Image.fromarray((np.clip(dist * 2.0 - 0.3, 0, 1) * 230).astype(np.uint8))); im.alpha_composite(neg)
    # Baena, apagado (baja)
    j = recorte(REC + "baena.png", 1300, gris=True)
    if j.width > 1080: j = j.crop(((j.width - 1080) // 2, 0, (j.width + 1080) // 2, j.height))
    a = np.asarray(j.getchannel("A"), np.float32); n = 320; a[-n:] *= np.linspace(1, 0, n)[:, None]; j.putalpha(Image.fromarray(a.astype(np.uint8)))
    x0, y0 = (VW - j.width) // 2, 360
    ak = Image.new("L", (VW, VH), 0); ak.paste(j.getchannel("A"), (x0, y0))
    g = Image.new("RGBA", (VW, VH), (255, 40, 30, 0)); g.putalpha(ak.filter(ImageFilter.GaussianBlur(30))); im.alpha_composite(g)
    im.alpha_composite(j, (x0, y0))
    sello(im, 790, 1060, "BAJA", 110, -14)
    # escudos (misma caja) y VS
    for ruta, cx in ((ATM, 370), (VAL, 830)):
        escc(im, ruta, cx, 250, 170, 150)
    d = ImageDraw.Draw(im); borde(d, (600, 250), "VS", F(80), BLANCO, 8)
    banda = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); ImageDraw.Draw(banda).rectangle([0, 1280, VW, VH], fill=(0, 0, 0, 175))
    im.alpha_composite(banda.filter(ImageFilter.GaussianBlur(40))); d = ImageDraw.Draw(im)
    borde(d, (VW / 2, 1400), "SIN SU", F(150), AMARILLO, 14)
    borde(d, (VW / 2, 1575), "HOMBRE GOL", F(128), BLANCO, 13)
    t = "ATLETI - VALENCIA · 14:00"; w = d.textlength(t, font=F(56))
    d.rounded_rectangle([VW / 2 - w / 2 - 34, 1700, VW / 2 + w / 2 + 34, 1800], 20, fill=ROJO)
    d.text((VW / 2, 1750), t, font=F(56), fill=BLANCO, anchor="mm")
    logo(im, 110, 40, 140)
    im.convert("RGB").save(OUT + "00_portada.jpg", quality=93)

def filas(d, items, y0=330, alto=190, paso=225, x=110, ancho=1700, tam=58, tam2=42):
    for k, (t, s_, col) in enumerate(items):
        y = y0 + k * paso
        d.rounded_rectangle([x, y, x + ancho, y + alto], 28, fill=CARD, outline=col, width=6)
        if s_:
            d.text((x + 60, y + alto * 0.36), t, font=ajustar(d, t, tam, ancho - 120), fill=BLANCO, anchor="lm")
            d.text((x + 60, y + alto * 0.74), s_, font=ajustar(d, s_, tam2, ancho - 120, False), fill=GRIS, anchor="lm")
        else:
            d.text((x + 60, y + alto / 2), t, font=ajustar(d, t, tam, ancho - 120), fill=BLANCO, anchor="lm")

def paneles():
    # 01 Baena, baja
    im, d = base("SIN SU HOMBRE GOL", "Atlético - Valencia · domingo 14:00")
    jugador(im, REC + "baena.png", 1500, 940, ROJO); sello(im, 1500, 930, "BAJA", 90)
    d = ImageDraw.Draw(im)
    tarjetas(d, 110, [("7", "goles en Liga"), ("4", "asistencias"), ("16/16", "partidos jugados")], ancho=1040, y0=330, alto=180, paso=215)
    chip(d, 630, 1080, "Lesión muscular en el muslo izquierdo", 44, ROJO)
    im.convert("RGB").save(OUT + "01_baena.png")

    # 02 ¿hasta 2027?
    im, d = base("¿HASTA 2027?", "Pendiente de evolución · trabajo en el gimnasio")
    filas(d, (("Atlético - Valencia", "Liga · domingo 13", ROJO), ("Arosa - Atlético", "Copa del Rey · dieciseisavos", ROJO), ("Celta", "Liga", ROJO)), y0=360, paso=250, alto=210)
    for k in range(3): sello(im, 1600, 360 + k * 250 + 105, "BAJA", 54, -8)
    im.convert("RGB").save(OUT + "02_hasta_2027.png")

    # 03 tres atacantes fuera
    im, d = base("TRES ATACANTES FUERA", "No jugarán mañana")
    for k, (ruta, n) in enumerate(((REC + "baena.png", "BAENA"), (REC + "lookman.png", "LOOKMAN"), (REC + "sorloth.png", "SØRLOTH"))):
        cx = 380 + k * 580
        j = recorte(ruta, 760, gris=True)
        if j.width > 560: j = j.crop(((j.width - 560) // 2, 0, (j.width + 560) // 2, j.height))
        im.alpha_composite(j, (int(cx - j.width / 2), 1272 - 760 - 70))
        d = ImageDraw.Draw(im); d.rectangle([cx - 270, 1130, cx + 270, 1232], fill=(0, 0, 0))
        d.text((cx, 1181), n, font=F(66), fill=BLANCO, anchor="mm")
        sello(im, cx, 960, "BAJA", 64)
    im.convert("RGB").save(OUT + "03_bajas.png")

    # 04 el Valencia, en racha
    im, d = base("EL VALENCIA, EN RACHA", "El rival llega lanzado")
    escc(im, VAL, 480, 720, 560, 460); d = ImageDraw.Draw(im)
    borde(d, (1300, 560), "4 DE 5", F(210), NARANJA, 12)
    d.text((1300, 740), "victorias en sus últimos", font=F(60, False), fill=BLANCO, anchor="mm")
    d.text((1300, 820), "5 partidos", font=F(60, False), fill=BLANCO, anchor="mm")
    chip(d, 1300, 1000, "4 victorias y 1 empate en los últimos 6", 44, CARD, AMARILLO)
    im.convert("RGB").save(OUT + "04_valencia.png")

    # 05 historial
    im, d = base("LA HISTORIA ES ROJIBLANCA", "5 victorias seguidas · 12 goles a favor, 1 en contra")
    for k, (f, loc, res, vis) in enumerate((("may 2026", "Valencia", "0-2", "Atleti"), ("dic 2025", "Atleti", "2-1", "Valencia"), ("feb 2025", "Valencia", "0-3", "Atleti"),
                                            ("sep 2024", "Atleti", "3-0", "Valencia"), ("ene 2024", "Atleti", "2-0", "Valencia"))):
        y = 320 + k * 165
        d.rounded_rectangle([210, y, 1710, y + 140], 24, fill=CARD, outline=ROJO, width=3)
        d.text((290, y + 70), f, font=F(42, False), fill=GRIS, anchor="lm")
        d.text((850, y + 70), loc, font=F(56), fill=BLANCO, anchor="rm")
        d.text((1000, y + 70), res, font=F(66), fill=AMARILLO, anchor="mm")
        d.text((1150, y + 70), vis, font=F(56), fill=BLANCO, anchor="lm")
    im.convert("RGB").save(OUT + "05_historial.png")

    # 06 el duelo en la banda
    im, d = base("EL DUELO", "En la banda derecha del Atleti")
    jugador(im, REC + "giuliano.png", 520, 900, ROJO)
    jugador(im, REC + "danjuma.png", 1400, 900, NARANJA)
    escc(im, VAL, 1700, 420, 150, 130); d = ImageDraw.Draw(im)
    borde(d, (960, 620), "VS", F(150), BLANCO, 10)
    for cx, n in ((520, "GIULIANO"), (1400, "DANJUMA")):
        d.rectangle([cx - 300, 1130, cx + 300, 1232], fill=(0, 0, 0)); d.text((cx, 1181), n, font=F(66), fill=BLANCO, anchor="mm")
    chip(d, 1400, 1060, "El más en forma del Valencia", 42, CARD, NARANJA)
    im.convert("RGB").save(OUT + "06_duelo.png")

    # 07 la tabla
    im, d = base("ASÍ ESTÁN", "LaLiga · antes de la jornada 16")
    for k, (pos, nom, pts, j_, e_, atm) in enumerate((("3.º", "Atlético", "34", "16", ATM, True), ("15.º", "Valencia", "16", "15", VAL, False))):
        y = 380 + k * 260
        d.rounded_rectangle([210, y, 1710, y + 220], 30, fill=ROJO if atm else CARD, outline=AMARILLO if atm else NARANJA, width=5)
        d.text((330, y + 110), pos, font=F(80), fill=BLANCO, anchor="mm")
        escc(im, e_, 540, y + 110, 160, 150); d = ImageDraw.Draw(im)
        d.text((660, y + 110), nom, font=F(80), fill=BLANCO, anchor="lm")
        d.text((1640, y + 85), pts + " pts", font=F(80), fill=BLANCO, anchor="rm")
        d.text((1640, y + 165), j_ + " partidos", font=F(38, False), fill=GRIS, anchor="rm")
    chip(d, W / 2, 1050, "Domingo 14:00 · Riyadh Air Metropolitano", 50, CARD, AMARILLO)
    im.convert("RGB").save(OUT + "07_tabla.png")

    # 08 pregunta
    im, d = base("¿Y TÚ QUÉ DICES?", "Déjalo en comentarios")
    escc(im, ATM, 480, 520, 300, 260); escc(im, VAL, 1440, 520, 300, 260); d = ImageDraw.Draw(im)
    d.text((960, 520), "?-?", font=F(200), fill=BLANCO, anchor="mm")
    borde(d, (960, 880), "¿QUIÉN MARCA", F(110), BLANCO, 10)
    borde(d, (960, 1030), "LOS GOLES DE BAENA?", F(110), AMARILLO, 10)
    im.convert("RGB").save(OUT + "08_pregunta.png")



def portada_usuario():
    """Portada del usuario (ChatGPT): escudos en los círculos, logo en la esquina y banda solo con «ATLETI - VALENCIA» centrado."""
    import cv2
    from PIL import ImageFont
    src = Image.open(OUT + "originales/portada_usuario.png").convert("RGB").resize((VW, VH), Image.LANCZOS)
    a = np.asarray(src).copy()
    hsv = cv2.cvtColor(a, cv2.COLOR_RGB2HSV)
    mask = np.zeros((VH, VW), np.uint8)
    # texto viejo de la banda roja (blanco y su contorno negro)
    zona = np.zeros((VH, VW), bool); zona[1708:1862, 60:1040] = True
    txt = ((hsv[..., 1] < 90) | (hsv[..., 2] < 90)) & zona
    mask[txt] = 255; mask = cv2.dilate(mask, np.ones((9, 9), np.uint8))
    mask[14:142, 16:148] = 255  # el cuadrado negro de la esquina
    a = cv2.inpaint(cv2.cvtColor(a, cv2.COLOR_RGB2BGR), mask, 9, cv2.INPAINT_TELEA)
    im = Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGB)).convert("RGBA")
    # escudos dentro de los círculos (misma caja)
    for ruta, cx in ((ATM, 398), (VAL, 682)):
        escc(im, ruta, cx, 128, 150, 135)
    # texto nuevo centrado, en cursiva como el original
    f = ImageFont.truetype(R + "assets/fuentes/Anton-Regular.ttf", 132)
    t = "ATLETI - VALENCIA"
    capa = Image.new("RGBA", (VW, 260), (0, 0, 0, 0)); dc = ImageDraw.Draw(capa)
    dc.text((VW / 2, 130), t, font=f, fill=BLANCO, anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
    capa = capa.transform(capa.size, Image.AFFINE, (1, 0.2, -26, 0, 1, 0), resample=Image.BICUBIC)
    im.alpha_composite(capa, (0, 1785 - 130))
    logo(im, 110, 40, 140)
    im.convert("RGB").save(OUT + "00_portada.jpg", quality=94)

if __name__ == "__main__":
    # portada()  # la portada es la del usuario, retocada:
    portada_usuario()
    paneles()
