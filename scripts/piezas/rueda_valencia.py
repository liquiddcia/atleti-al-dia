"""Short rueda de prensa (12 dic 2026): Simeone confirma que Julián tampoco juega ante el Valencia. Portada y paneles."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from paneles import F, base, borde, jugador, logo, ATM, ESC, REC, R, W, H, ROJO, AMARILLO, BLANCO, GRIS, CARD
import estadio
from piezas.previa_valencia import sello, recorte, chip, escc, VAL

OUT = R + "videos/imagenes/rueda-valencia/"; os.makedirs(OUT, exist_ok=True)
VW, VH = 1080, 1920

def portada():
    im = estadio.fondo(VW, VH, semilla=7, horizonte=0.6).convert("RGBA")
    im.alpha_composite(Image.new("RGBA", (VW, VH), (110, 10, 10, 130)))
    yy, xx = np.mgrid[0:VH, 0:VW]; dist = np.sqrt(((xx - VW / 2) / VW) ** 2 + ((yy - VH * 0.45) / VH) ** 2)
    neg = Image.new("RGBA", (VW, VH), (5, 0, 0, 255)); neg.putalpha(Image.fromarray((np.clip(dist * 2.0 - 0.3, 0, 1) * 230).astype(np.uint8))); im.alpha_composite(neg)
    # los otros tres, pequeños y apagados, arriba
    for k, n in enumerate(("baena", "lookman", "sorloth")):
        j = recorte(REC + n + ".png", 420, gris=True); cx = 200 + k * 340
        if j.width > 330: j = j.crop(((j.width - 330) // 2, 0, (j.width + 330) // 2, j.height))
        im.alpha_composite(j, (int(cx - j.width / 2), 200)); sello(im, cx, 520, "BAJA", 48, -10)
    # Julián, grande
    j = recorte(REC + "julian.png", 1100, gris=True)
    if j.width > 1000: j = j.crop(((j.width - 1000) // 2, 0, (j.width + 1000) // 2, j.height))
    a = np.asarray(j.getchannel("A"), np.float32); n = 300; a[-n:] *= np.linspace(1, 0, n)[:, None]; j.putalpha(Image.fromarray(a.astype(np.uint8)))
    x0, y0 = (VW - j.width) // 2, 560
    ak = Image.new("L", (VW, VH), 0); ak.paste(j.getchannel("A"), (x0, y0))
    g = Image.new("RGBA", (VW, VH), (255, 40, 30, 0)); g.putalpha(ak.filter(ImageFilter.GaussianBlur(30))); im.alpha_composite(g)
    im.alpha_composite(j, (x0, y0)); sello(im, 800, 1150, "BAJA", 100, -14)
    banda = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); ImageDraw.Draw(banda).rectangle([0, 1330, VW, VH], fill=(0, 0, 0, 185))
    im.alpha_composite(banda.filter(ImageFilter.GaussianBlur(40))); d = ImageDraw.Draw(im)
    borde(d, (VW / 2, 1440), "TAMPOCO", F(160), BLANCO, 14)
    borde(d, (VW / 2, 1610), "JULIÁN", F(180), AMARILLO, 15)
    t = "4 ATACANTES FUERA"; w = d.textlength(t, font=F(60))
    d.rounded_rectangle([VW / 2 - w / 2 - 34, 1730, VW / 2 + w / 2 + 34, 1835], 20, fill=ROJO)
    d.text((VW / 2, 1782), t, font=F(60), fill=BLANCO, anchor="mm")
    logo(im, 110, 40, 140)
    im.convert("RGB").save(OUT + "00_portada.jpg", quality=93)

def portada_usuario():
    """Portada del usuario (ChatGPT): sin el círculo, con los 4 atacantes de baja en las camisetas y el logo."""
    import cv2
    from PIL import ImageFont
    src = Image.open(OUT + "originales/portada_usuario.png").convert("RGB").resize((VW, VH), Image.LANCZOS)
    a = np.asarray(src).copy(); m = np.zeros((VH, VW), np.uint8); cv2.circle(m, (962, 129), 118, 255, -1)
    a = cv2.inpaint(cv2.cvtColor(a, cv2.COLOR_RGB2BGR), m, 15, cv2.INPAINT_TELEA)
    im = Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGB)).convert("RGBA")
    fn = R + "assets/fuentes/Anton-Regular.ttf"
    AZUL = (20, 30, 80)
    # (centro x, y del nombre, ancho de la camiseta, nombre, dorsal)
    for cx, y, ancho, nom, num in ((140, 590, 200, "BAENA", "10"), (358, 600, 150, "LOOKMAN", "11"),
                                   (593, 615, 240, "JULIÁN", "19"), (803, 600, 135, "SØRLOTH", "9")):
        capa = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); dc = ImageDraw.Draw(capa)
        tn = 60
        while ImageFont.truetype(fn, tn).getlength(nom) > ancho * 0.82: tn -= 2
        dc.text((cx, y), nom, font=ImageFont.truetype(fn, tn), fill=AZUL, anchor="mm", stroke_width=4, stroke_fill=BLANCO)
        dc.text((cx, y + tn * 0.6 + ancho * 0.36), num, font=ImageFont.truetype(fn, int(ancho * 0.62)), fill=AZUL, anchor="mm", stroke_width=5, stroke_fill=BLANCO)
        im.alpha_composite(capa)
    logo(im, 110, 40, 140)
    im.convert("RGB").save(OUT + "00_portada.jpg", quality=94)

def cita(n, titulo, sub, lineas, amarillas=(), foto="simeone.png", pie=None):
    im, d = base(titulo, sub)
    jugador(im, REC + foto, 1530, 980, ROJO); d = ImageDraw.Draw(im)
    tam = 112
    while max(d.textlength(l, font=F(tam)) for l in lineas) > 1000: tam -= 4
    y0 = 300 + (860 - len(lineas) * (tam + 26)) / 2
    for k, l in enumerate(lineas):
        borde(d, (620, y0 + k * (tam + 26) + tam / 2), l, F(tam), AMARILLO if k in amarillas else BLANCO, 10)
    if pie: chip(d, 620, 1150, pie, 44, ROJO)
    im.convert("RGB").save(OUT + n + ".png")

def paneles():
    # 01 cuatro atacantes fuera
    im, d = base("Y AHORA, TAMPOCO JULIÁN", "Cuatro atacantes fuera ante el Valencia")
    for k, (n, t) in enumerate((("baena", "BAENA"), ("lookman", "LOOKMAN"), ("sorloth", "SØRLOTH"), ("julian", "JULIÁN"))):
        cx = 260 + k * 466; jul = n == "julian"
        j = recorte(REC + n + ".png", 760 if jul else 680, gris=True)
        if j.width > 440: j = j.crop(((j.width - 440) // 2, 0, (j.width + 440) // 2, j.height))
        im.alpha_composite(j, (int(cx - j.width / 2), H - j.height - 70))
        d = ImageDraw.Draw(im); d.rectangle([cx - 215, 1130, cx + 215, 1232], fill=ROJO if jul else (0, 0, 0))
        d.text((cx, 1181), t, font=F(60), fill=BLANCO, anchor="mm")
        sello(im, cx, 960, "BAJA", 58)
    im.convert("RGB").save(OUT + "01_cuatro.png")
    cita("02_julian", "JULIÁN, BAJA", "Lo confirma Simeone", ["«NO NOS VA", "A ACOMPAÑAR»"], (1,), "julian.png", "Golpe ante el Elche · se resintió")
    cita("03_arnau", "LA PISTA DEL CHOLO", "¿Quién juega arriba?", ["«ARNAU PODRÁ", "APROVECHAR LA", "OPORTUNIDAD»"], (2,), "arnau.png", "Domènech, al banquillo")
    cita("04_medios", "EL PLAN", "Tres centrocampistas", ["«CON TRES MEDIOS", "ESTÁS MÁS", "CUBIERTO»"], (2,), "simeone.png", "Pero con menos delanteros")
    cita("05_baena", "SOBRE BAENA", "Simeone, en rueda de prensa", ["«A TODOS LOS", "EQUIPOS LES", "PASA»"], (2,))
    cita("06_animo", "¿PREOCUPADO?", "2 derrotas y 1 empate en los últimos 3", ["«¿TENDRÍA QUE", "ESTAR MAL?", "TENGO SALUD»"], (2,))
    im, d = base("¿Y TÚ QUÉ DICES?", "Hoy, 14:00 · Riyadh Air Metropolitano")
    escc(im, ATM, 480, 500, 280, 250); escc(im, VAL, 1440, 500, 280, 250); d = ImageDraw.Draw(im)
    d.text((960, 500), "VS", font=F(160), fill=BLANCO, anchor="mm")
    borde(d, (960, 860), "¿PUEDE ARNAU", F(120), BLANCO, 10)
    borde(d, (960, 1020), "SER EL HÉROE?", F(120), AMARILLO, 10)
    im.convert("RGB").save(OUT + "07_pregunta.png")

if __name__ == "__main__":
    # portada()  # la portada es la del usuario:
    portada_usuario()
    paneles()
