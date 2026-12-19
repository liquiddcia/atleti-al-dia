"""Previa PSV - Atlético (Champions, jornada 6, 9 dic 2026). Portada y paneles."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from paneles import F, borde, esc, ATM, ESC, REC, R, ROJO, AMARILLO, BLANCO
import estadio

OUT = R + "videos/imagenes/previa-psv/"; os.makedirs(OUT, exist_ok=True)
PSV = ESC + "psv.png"
VW, VH = 1080, 1920

def capa_glow(tam, dibujar, blur, color):
    c = Image.new("L", tam, 0); dibujar(ImageDraw.Draw(c))
    g = Image.new("RGBA", tam, color + (0,)); g.putalpha(c.filter(ImageFilter.GaussianBlur(blur))); return g

def portada():
    im = estadio.fondo(VW, VH, semilla=21, horizonte=0.6).convert("RGBA")
    im.alpha_composite(Image.new("RGBA", (VW, VH), (10, 30, 120, 120)))  # noche europea (azul)
    # focos / destellos
    rng = np.random.default_rng(5); fl = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); df = ImageDraw.Draw(fl)
    for _ in range(40):
        x, y, r = rng.integers(0, VW), rng.integers(0, 900), rng.integers(3, 9)
        df.ellipse([x - r, y - r, x + r, y + r], fill=(200, 220, 255, 200))
    im.alpha_composite(fl.filter(ImageFilter.GaussianBlur(3))); im.alpha_composite(fl.filter(ImageFilter.GaussianBlur(14)))
    # viñeta
    yy, xx = np.mgrid[0:VH, 0:VW]; dist = np.sqrt(((xx - VW / 2) / VW) ** 2 + ((yy - VH * 0.45) / VH) ** 2)
    neg = Image.new("RGBA", (VW, VH), (0, 0, 10, 255)); neg.putalpha(Image.fromarray((np.clip(dist * 2.0 - 0.3, 0, 1) * 230).astype(np.uint8))); im.alpha_composite(neg)
    # Julián
    j = Image.open(REC + "julian.png").convert("RGBA"); j = j.crop(j.getbbox())
    alto = 1250; j = j.resize((round(j.width * alto / j.height), alto), Image.LANCZOS)
    if j.width > 1000: j = j.crop(((j.width - 1000) // 2, 0, (j.width + 1000) // 2, j.height))
    a = np.asarray(j.getchannel("A"), np.float32); n = 300; a[-n:] *= np.linspace(1, 0, n)[:, None]; j.putalpha(Image.fromarray(a.astype(np.uint8)))
    x0, y0 = (VW - j.width) // 2, 380
    ak = Image.new("L", (VW, VH), 0); ak.paste(j.getchannel("A"), (x0, y0))
    for col, bl in (((60, 120, 255), 45), ((255, 50, 40), 18)):
        g = Image.new("RGBA", (VW, VH), col + (0,)); g.putalpha(ak.filter(ImageFilter.GaussianBlur(bl))); im.alpha_composite(g)
    im.alpha_composite(j, (x0, y0))
    # escudos arriba, misma altura, y VS
    d = ImageDraw.Draw(im)
    for cx in (210, VW - 210):
        im.alpha_composite(capa_glow((VW, VH), lambda dd, cx=cx: dd.ellipse([cx - 120, 60, cx + 120, 300], fill=255), 40, (255, 255, 255)))
    # misma altura exacta (sin tope de ancho: el escudo del PSV es ovalado)
    for ruta, cx in ((ATM, 210), (PSV, VW - 210)):
        e = Image.open(ruta).convert("RGBA"); e = e.crop(e.getbbox()); e = e.resize((round(e.width * 190 / e.height), 190), Image.LANCZOS)
        im.alpha_composite(e, (int(cx - e.width / 2), 180 - 95))
    d = ImageDraw.Draw(im)
    borde(d, (VW / 2, 180), "VS", F(110), (230, 235, 245), 10)
    # franja oscura para el texto
    banda = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); ImageDraw.Draw(banda).rectangle([0, 1270, VW, VH], fill=(0, 0, 0, 170))
    im.alpha_composite(banda.filter(ImageFilter.GaussianBlur(40))); d = ImageDraw.Draw(im)
    borde(d, (VW / 2, 1400), "OBLIGADOS", F(150), AMARILLO, 14)
    borde(d, (VW / 2, 1570), "A GANAR", F(175), BLANCO, 15)
    w = d.textlength("PSV vs ATLETI · 21:00", font=F(56))
    d.rounded_rectangle([VW / 2 - w / 2 - 34, 1700, VW / 2 + w / 2 + 34, 1800], 20, fill=ROJO)
    d.text((VW / 2, 1750), "PSV vs ATLETI · 21:00", font=F(56), fill=BLANCO, anchor="mm")
    im.convert("RGB").save(OUT + "00_portada.jpg", quality=93)

def portada_usuario():
    """Portada del usuario (IA) con escudos reales (PSV local a la izquierda) y Julián en lugar del jugador inventado."""
    import cv2
    from scipy import ndimage
    O = OUT + "originales/"
    src = Image.open(O + "portada_usuario.png").convert("RGB"); a = np.asarray(src).copy(); H, W = a.shape[:2]
    pm = ndimage.binary_dilation(np.asarray(Image.open(O + "portada_usuario_mascara.png")) > 60, iterations=18); pm[1250:] = False
    cm = np.zeros((H, W), np.uint8)
    cv2.rectangle(cm, (40, 35), (395, 440), 255, -1); cv2.ellipse(cm, (880, 215), (215, 165), 0, 0, 360, 255, -1)
    mask = ((pm | (cm > 0)) * 255).astype(np.uint8)
    inp = cv2.inpaint(cv2.cvtColor(cv2.resize(a, (W // 3, H // 3)), cv2.COLOR_RGB2BGR), cv2.resize(mask, (W // 3, H // 3)), 25, cv2.INPAINT_TELEA)
    inp = cv2.GaussianBlur(cv2.cvtColor(cv2.resize(inp, (W, H), interpolation=cv2.INTER_CUBIC), cv2.COLOR_BGR2RGB), (0, 0), 6)
    mf = cv2.GaussianBlur(mask.astype(np.float32) / 255, (0, 0), 8)[..., None]
    im = Image.fromarray((a * (1 - mf) + inp * mf).astype(np.uint8)).convert("RGBA")
    j = Image.open(REC + "julian.png").convert("RGBA"); j = j.crop(j.getbbox()); j = j.resize((1080, round(j.height * 1080 / j.width)), Image.LANCZOS)
    ak = Image.new("L", (W, H), 0); ak.paste(j.getchannel("A"), (0, 330))
    for col, bl in (((60, 120, 255), 40), ((255, 40, 30), 16)):
        g = Image.new("RGBA", (W, H), col + (0,)); g.putalpha(ak.filter(ImageFilter.GaussianBlur(bl))); im.alpha_composite(g)
    im.alpha_composite(j, (0, 330))
    yy = np.arange(H)[:, None]; al = np.clip((yy - 1450) / 250, 0, 1) * 235
    sh = Image.new("RGBA", (W, H), (60, 0, 10, 0)); sh.putalpha(Image.fromarray(np.repeat(al, W, 1).astype(np.uint8))); im.alpha_composite(sh)
    # escudos: local (PSV) a la izquierda, Atleti a la derecha; misma altura
    for ruta, cx in ((PSV, 225), (ATM, 875)):
        e = Image.open(ruta).convert("RGBA"); e = e.crop(e.getbbox())
        sc = min(270 / e.height, 300 / e.width)  # misma caja: el óvalo del PSV no puede verse más grande
        e = e.resize((round(e.width * sc), round(e.height * sc)), Image.LANCZOS)
        x, y = int(cx - e.width / 2), int(225 - e.height / 2)
        gl = Image.new("L", (W, H), 0); gl.paste(e.getchannel("A"), (x, y))
        g = Image.new("RGBA", (W, H), (255, 255, 255, 0)); g.putalpha(gl.filter(ImageFilter.GaussianBlur(22)).point(lambda p: int(p * 0.85))); im.alpha_composite(g)
        im.alpha_composite(e, (x, y))
    hsv = cv2.cvtColor(np.asarray(src), cv2.COLOR_RGB2HSV)
    band = np.zeros((H, W), bool); band[1240:1780, :] = True
    txt = ndimage.binary_fill_holes(ndimage.binary_closing((hsv[..., 2] < 75) & band, iterations=2)); txt[1775:] = True
    o = src.convert("RGBA"); o.putalpha(Image.fromarray((txt * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))); im.alpha_composite(o)
    # banda de abajo: el nombre del estadio en lugar de "PSV vs ATLETI · 21:00"
    banda = Image.new("RGBA", (W, H), (0, 0, 0, 0)); db = ImageDraw.Draw(banda)
    db.polygon([(100, 1762), (1015, 1745), (995, 1895), (85, 1912)], fill=(200, 20, 25, 255))
    im.alpha_composite(banda.filter(ImageFilter.GaussianBlur(1.5)))
    t = Image.new("RGBA", (W, 200), (0, 0, 0, 0)); dt = ImageDraw.Draw(t)
    dt.text((W / 2, 100), "PHILIPS STADION", font=F(84), fill=BLANCO, anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
    t = t.transform(t.size, Image.AFFINE, (1, 0.22, -22, 0, 1, 0), resample=Image.BICUBIC)  # cursiva
    im.alpha_composite(t, (0, 1728))
    im.convert("RGB").save(OUT + "00_portada.jpg", quality=94)

def paneles():
    from paneles import base, jugador, ajustar, tarjetas, CARD, GRIS, VERDE, W
    PSVC = (215, 220, 235)
    def escc(im, ruta, cx, cy, alto, ancho=None):
        ancho = ancho or alto * 1.1
        e = Image.open(ruta).convert("RGBA"); e = e.crop(e.getbbox()); sc = min(alto / e.height, ancho / e.width)
        e = e.resize((round(e.width * sc), round(e.height * sc)), Image.LANCZOS); im.alpha_composite(e, (int(cx - e.width / 2), int(cy - e.height / 2)))
    def chip(d, cx, y, t, tam, fondo, col=BLANCO):
        w = d.textlength(t, font=F(tam)); d.rounded_rectangle([cx - w / 2 - 36, y - tam * 0.95, cx + w / 2 + 36, y + tam * 0.95], 24, fill=fondo)
        d.text((cx, y), t, font=F(tam), fill=col, anchor="mm")
    def filas(d, items, y0=330, alto=200, paso=235, x=110, ancho=1700, tam=58, tam2=44):
        for k, (t, s_, col) in enumerate(items):
            y = y0 + k * paso
            d.rounded_rectangle([x, y, x + ancho, y + alto], 28, fill=CARD, outline=col, width=6)
            if s_:
                d.text((x + 60, y + alto * 0.36), t, font=ajustar(d, t, tam, ancho - 120), fill=BLANCO, anchor="lm")
                d.text((x + 60, y + alto * 0.74), s_, font=ajustar(d, s_, tam2, ancho - 120, False), fill=GRIS, anchor="lm")
            else:
                d.text((x + 60, y + alto / 2), t, font=ajustar(d, t, tam, ancho - 120), fill=BLANCO, anchor="lm")

    # 01 el partido
    im, d = base("PSV - ATLÉTICO", "Champions League · Jornada 6")
    escc(im, PSV, 480, 560, 300, 330); escc(im, ATM, 1440, 560, 300, 330); d = ImageDraw.Draw(im)
    d.text((960, 560), "VS", font=F(130), fill=BLANCO, anchor="mm")
    chip(d, W / 2, 880, "Miércoles 9 de diciembre · 21:00", 56, ROJO)
    chip(d, W / 2, 1020, "Philips Stadion · Eindhoven", 52, CARD)
    chip(d, W / 2, 1150, "TV: M+ Liga de Campeones 2", 46, CARD, AMARILLO)
    im.convert("RGB").save(OUT + "01_partido.png")

    # 02 la clasificación
    im, d = base("ASÍ ESTÁN", "Champions · fase de liga, tras 5 jornadas")
    for k, (pos, nom, pts, e_, col) in enumerate((("18.º", "Atlético", "7", ATM, ROJO), ("30.º", "PSV", "4", PSV, PSVC))):
        y = 340 + k * 220; atm = e_ == ATM
        d.rounded_rectangle([110, y, 1300, y + 190], 28, fill=ROJO if atm else CARD, outline=AMARILLO if atm else col, width=5)
        d.text((210, y + 95), pos, font=F(70), fill=BLANCO, anchor="mm")
        escc(im, e_, 400, y + 95, 130, 150); d = ImageDraw.Draw(im)
        d.text((510, y + 95), nom, font=F(72), fill=BLANCO, anchor="lm")
        d.text((1240, y + 95), pts + " pts", font=F(72), fill=BLANCO, anchor="rm")
    for k, (t, col) in enumerate((("1.º a 8.º", VERDE), ("9.º a 24.º", (150, 90, 220)), ("25.º a 36.º", (200, 60, 60)))):
        y = 340 + k * 150
        d.rounded_rectangle([1370, y, 1810, y + 125], 22, fill=CARD, outline=col, width=5)
        d.text((1590, y + 42), t, font=F(46), fill=BLANCO, anchor="mm")
        d.text((1590, y + 92), ("octavos", "playoff", "eliminado")[k], font=F(36, False), fill=GRIS, anchor="mm")
    chip(d, W / 2, 1060, "Quedan 3 jornadas: ganar acerca la clasificación", 50, CARD, AMARILLO)
    im.convert("RGB").save(OUT + "02_tabla.png")

    # 03 historial
    im, d = base("NUNCA NOS HA GANADO", "7 duelos: 6 victorias y 1 empate del Atleti")
    for k, (f, loc, res, vis) in enumerate((("dic 2025", "PSV", "2-3", "Atleti"), ("nov 2016", "Atleti", "2-0", "PSV"), ("sep 2016", "PSV", "0-1", "Atleti"),
                                            ("mar 2016", "Atleti", "0-0", "PSV"), ("feb 2016", "PSV", "0-0", "Atleti"))):
        y = 320 + k * 165
        d.rounded_rectangle([210, y, 1710, y + 140], 24, fill=CARD, outline=ROJO if k == 0 else (90, 100, 130), width=5 if k == 0 else 2)
        d.text((290, y + 70), f, font=F(42, False), fill=GRIS, anchor="lm")
        d.text((850, y + 70), loc, font=F(56), fill=BLANCO, anchor="rm")
        d.text((1000, y + 70), res, font=F(66), fill=AMARILLO, anchor="mm")
        d.text((1150, y + 70), vis, font=F(56), fill=BLANCO, anchor="lm")
    im.convert("RGB").save(OUT + "03_historial.png")

    # 04 el PSV
    im, d = base("EL PSV", "Fuerte en casa… en su liga")
    filas(d, ((" 5 victorias seguidas en la liga neerlandesa", "22 goles en esos partidos", VERDE),
              (" 1 victoria en sus últimos 8 de Champions", "y 4 partidos en casa sin ganar en Europa", (200, 60, 60)),
              (" Encaja en casa: 10 partidos seguidos", "en Champions como local", (200, 60, 60)),
              (" Viene de perder 5-1 en el Bernabéu", "", PSVC)), paso=225)
    im.convert("RGB").save(OUT + "04_psv.png")

    # 05 el Atleti
    im, d = base("EL ATLETI", "Llega tocado")
    filas(d, (("Dos derrotas seguidas en Liga", "2-1 en el Camp Nou y 5-6 contra el Betis", (200, 60, 60)),
              ("En Champions ganó 2-0 al Viking", "en la jornada 5", VERDE),
              ("Fuera de casa en Champions, le cuesta", "1 victoria en sus últimos 7 a domicilio", (200, 60, 60)),
              ("Sus últimos 4 partidos de Champions", "terminaron con 2 goles exactos", AMARILLO)), paso=225)
    im.convert("RGB").save(OUT + "05_atleti.png")

    # 06 bajas
    im, d = base("BAJAS", "Y dudas")
    d.text((520, 330), "ATLÉTICO", font=F(56), fill=ROJO, anchor="mm"); d.text((1400, 330), "PSV", font=F(56), fill=PSVC, anchor="mm")
    izq = (("Cuti Romero", "permiso por motivos personales"), ("Sorloth", "lesión muscular"), ("Lookman", "esguince de rodilla"), ("Giuliano", "DUDA · se retiró ante el Betis"))
    der = (("Mijnans", "10 goles y 4 asistencias"), ("Mauro Junior", "lateral izquierdo"), ("Pléa y Nagalo", "también fuera"), ("Ouaissa y Schouten", "DUDA"))
    for col_, items, x in ((ROJO, izq, 110), (PSVC, der, 990)):
        for k, (n, t) in enumerate(items):
            y = 400 + k * 205; duda = "DUDA" in t
            d.rounded_rectangle([x, y, x + 820, y + 180], 24, fill=CARD, outline=AMARILLO if duda else col_, width=5)
            d.text((x + 40, y + 62), n, font=ajustar(d, n, 58, 740), fill=BLANCO, anchor="lm")
            d.text((x + 40, y + 132), t, font=ajustar(d, t, 40, 740, False), fill=AMARILLO if duda else GRIS, anchor="lm")
    im.convert("RGB").save(OUT + "06_bajas.png")

    # 07 / 08 onces
    def once(nombre, sub, lineas, archivo, color=ROJO):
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
        im.convert("RGB").save(OUT + archivo)
    once("EL POSIBLE ONCE", "Atlético · 4-4-2", [["J. David", "Julián"], ["Baena", "Barrios", "Koke", "Giuliano"], ["Grimaldo", "Hancko", "Le Normand", "Llorente"], ["Oblak"]], "07_once.png")
    once("EL ONCE DEL PSV", "Probable · 4-4-2", [["Pepi", "Til"], ["Van Bommel", "Sano", "Wanner", "Perisic"], ["Kostic", "Obispo", "Geertruida", "Dest"], ["Kovar"]], "08_once_psv.png", (200, 30, 40))

    # 09 Julián
    im, d = base("JULIÁN, EL HOMBRE", "Su momento")
    jugador(im, REC + "julian.png", 1500, 920, ROJO); d = ImageDraw.Draw(im)
    tarjetas(d, 110, [("8", "seguidos marcando o asistiendo (club y selección)"), ("5+5", "goles y asistencias en esa racha"), ("85'", "participa en un gol cada 85 min en Champions")],
             ancho=1060, y0=340, alto=200, paso=260)
    im.convert("RGB").save(OUT + "09_julian.png")

    # 10 claves
    im, d = base("CLAVES", "Lo que puede decidir el partido")
    filas(d, (("Ojo a Kostic", "abrió el marcador en 2 de los últimos 4 partidos del PSV", (200, 30, 40)),
              ("El PSV siempre encaja en casa", "10 partidos seguidos en Champions", VERDE),
              ("La defensa, tras los 6 del Betis", "el Atleti necesita volver a ser sólido", AMARILLO)), paso=270, alto=230)
    im.convert("RGB").save(OUT + "10_claves.png")

    # 11 pronóstico
    im, d = base("¿Y TÚ QUÉ DICES?", "Tu pronóstico")
    escc(im, PSV, 500, 600, 330, 380); escc(im, ATM, 1420, 600, 330, 380); d = ImageDraw.Draw(im)
    d.text((960, 600), "?-?", font=F(200), fill=BLANCO, anchor="mm")
    chip(d, W / 2, 920, "Probabilidad de victoria: PSV 30% · Atleti 45%", 46, CARD)
    chip(d, W / 2, 1090, "Os leo en comentarios", 62, ROJO)
    im.convert("RGB").save(OUT + "11_pronostico.png")

if __name__ == "__main__":
    # portada()  # la portada es la del usuario, retocada:
    portada_usuario()
    paneles()
