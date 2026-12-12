"""Kiko: '¿Adiós a la Liga?' — portada vertical."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from paneles import W, F, borde, logo, esc, ATM, REC, R, ROJO, AMARILLO, BLANCO
import estadio

OUT = R + "videos/imagenes/kiko-liga/"
VW, VH = 1080, 1920

def portada():
    im = estadio.fondo(VW, VH, semilla=11, horizonte=0.62).convert("RGBA")
    # tinte rojo dramático + viñeta
    capa = Image.new("RGBA", (VW, VH), (150, 10, 10, 120)); im.alpha_composite(capa)
    yy, xx = np.mgrid[0:VH, 0:VW]; dist = np.sqrt(((xx - VW / 2) / VW) ** 2 + ((yy - VH * 0.45) / VH) ** 2)
    vig = Image.fromarray((np.clip(dist * 2.2 - 0.35, 0, 1) * 235).astype(np.uint8))
    neg = Image.new("RGBA", (VW, VH), (0, 0, 0, 255)); neg.putalpha(vig); im.alpha_composite(neg)
    # rayos de luz detrás
    rayos = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); dr = ImageDraw.Draw(rayos); cx, cy = VW // 2, 900
    for k in range(18):
        a0 = k * 20 * np.pi / 180
        dr.polygon([(cx, cy), (cx + 2500 * np.cos(a0), cy + 2500 * np.sin(a0)), (cx + 2500 * np.cos(a0 + 0.12), cy + 2500 * np.sin(a0 + 0.12))], fill=(255, 210, 120, 40))
    im.alpha_composite(rayos.filter(ImageFilter.GaussianBlur(6)))

    # Kiko: medio cuerpo, grande
    k = Image.open(REC + "kiko.png").convert("RGBA"); k = k.crop((0, 0, k.width, int(k.height * 0.56)))
    alto = 1180; k = k.resize((round(k.width * alto / k.height), alto), Image.LANCZOS)
    a = np.asarray(k.getchannel("A"), np.float32); n = 260; a[-n:] *= np.linspace(1, 0, n)[:, None]; k.putalpha(Image.fromarray(a.astype(np.uint8)))
    x0, y0 = (VW - k.width) // 2, 560
    # resplandor (sobre un lienzo completo, para que el desenfoque no deje bordes rectos)
    ak = Image.new("L", (VW, VH), 0); ak.paste(k.getchannel("A"), (x0, y0))
    glow = Image.new("RGBA", (VW, VH), (255, 60, 40, 0)); glow.putalpha(ak.filter(ImageFilter.GaussianBlur(35)))
    im.alpha_composite(glow); im.alpha_composite(glow); im.alpha_composite(k, (x0, y0))

    d = ImageDraw.Draw(im)
    # Texto principal arriba
    borde(d, (VW / 2, 215), "¿ADIÓS A", F(150), BLANCO, 14)
    borde(d, (VW / 2, 375), "LA LIGA?", F(190), AMARILLO, 16)
    # Cinta inferior con la frase
    d.polygon([(0, 1530), (VW, 1470), (VW, 1650), (0, 1710)], fill=ROJO)
    borde(d, (VW / 2, 1590), "“ES UN BATACAZO”", F(92), BLANCO, 8)
    # Etiqueta leyenda
    d.rounded_rectangle([VW / 2 - 300, 1735, VW / 2 + 300, 1830], 22, fill=(0, 0, 0))
    d.text((VW / 2, 1783), "KIKO NO SE CALLA", font=F(58), fill=AMARILLO, anchor="mm")
    # Sello -11 pts
    s = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); ds = ImageDraw.Draw(s)
    ds.ellipse([10, 10, 290, 290], fill=(255, 214, 0), outline=(0, 0, 0), width=10)
    ds.text((150, 125), "-11", font=F(110), fill=(0, 0, 0), anchor="mm"); ds.text((150, 215), "PUNTOS", font=F(46), fill=(0, 0, 0), anchor="mm")
    s = s.rotate(14, resample=Image.BICUBIC); im.alpha_composite(s, (VW - 330, 1150))
    ae = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); esc(ae, ATM, 150, 1250, 190)
    h = Image.new("RGBA", (VW, VH), (255, 255, 255, 0)); h.putalpha(ae.getchannel("A").filter(ImageFilter.GaussianBlur(18)).point(lambda p: int(p * 0.7)))
    im.alpha_composite(h); im.alpha_composite(ae)
    im.convert("RGB").save(OUT + "00_portada.jpg", quality=93)

def envolver(d, t, tam, ancho):
    lineas, linea = [], ""
    for p in t.split():
        if d.textlength((linea + " " + p).strip(), font=F(tam)) > ancho: lineas.append(linea); linea = p
        else: linea = (linea + " " + p).strip()
    return lineas + [linea]

def chip(d, cx, y, t, tam, fondo, col=BLANCO):
    w = d.textlength(t, font=F(tam))
    d.rounded_rectangle([cx - w / 2 - 36, y - tam * 0.95, cx + w / 2 + 36, y + tam * 0.95], 24, fill=fondo)
    d.text((cx, y), t, font=F(tam), fill=col, anchor="mm")

def paneles():
    from paneles import base, jugador, ajustar, CARD, GRIS, VERDE, ESC
    # 01 Kiko
    im, d = base("KIKO NO SE CALLA", "Una leyenda rojiblanca, tras el 5-6")
    k = Image.open(REC + "kiko.png").convert("RGBA"); k = k.crop((0, 0, k.width, int(k.height * 0.62))); k.save(OUT + "_kiko_busto.png")
    jugador(im, OUT + "_kiko_busto.png", 1460, 960, ROJO); d = ImageDraw.Draw(im)
    for k_, (n, t) in enumerate((("96", "Campeón del doblete Liga y Copa"), ("5-6", "Habla tras la derrota con el Betis"), ("", "Sin pelos en la lengua"))):
        y = 360 + k_ * 230
        d.rounded_rectangle([110, y, 1130, y + 190], 26, fill=CARD, outline=ROJO, width=4)
        tx = 150
        if n: d.text((tx, y + 95), n, font=F(80), fill=AMARILLO, anchor="lm"); tx += d.textlength(n, font=F(80)) + 34
        d.text((tx, y + 95), t, font=ajustar(d, t, 52, 1100 - tx), fill=BLANCO, anchor="lm")
    im.convert("RGB").save(OUT + "01_kiko.png")
    # 02 la frase
    im, d = base("LO QUE DIJO", "Kiko Narváez")
    jugador(im, OUT + "_kiko_busto.png", 1560, 900, ROJO); d = ImageDraw.Draw(im)
    for k_, (t, col) in enumerate((("«Es un batacazo importante»", AMARILLO), ("«Te desengancha casi definitivamente de la pelea por la Liga»", BLANCO))):
        y = 350 + k_ * 360
        d.rounded_rectangle([110, y, 1230, y + 320], 30, fill=CARD, outline=ROJO, width=6)
        ls = envolver(d, t, 66, 1020)
        for i, l in enumerate(ls):
            d.text((160, y + 160 + (i - (len(ls) - 1) / 2) * 82), l, font=F(66), fill=col, anchor="lm")
    im.convert("RGB").save(OUT + "02_frase.png")
    # 03 distancia
    im, d = base("¿TIENE RAZÓN?", "LaLiga · tras 16 jornadas")
    for k_, (nom, pts, e_, dif) in enumerate((("Barcelona", 45, ESC + "barcelona.png", ""), ("Real Madrid", 37, ESC + "real-madrid.png", ""), ("Atlético", 34, ATM, ""))):
        y = 360 + k_ * 200; atm = e_ == ATM
        d.rounded_rectangle([130, y, 1250, y + 170], 26, fill=ROJO if atm else CARD, outline=AMARILLO if atm else (120, 128, 150), width=5 if atm else 2)
        d.text((210, y + 85), str(k_ + 1), font=F(76), fill=BLANCO if atm else AMARILLO, anchor="mm")
        esc(im, e_, 350, y + 85, 120); d = ImageDraw.Draw(im)
        d.text((450, y + 85), nom, font=F(66), fill=BLANCO, anchor="lm")
        d.text((1180, y + 85), str(pts), font=F(90), fill=BLANCO, anchor="rm")
    d.ellipse([1360, 400, 1800, 840], fill=AMARILLO, outline=(0, 0, 0), width=10)
    d.text((1580, 590), "-11", font=F(170), fill=(0, 0, 0), anchor="mm"); d.text((1580, 730), "DEL LÍDER", font=F(52), fill=(0, 0, 0), anchor="mm")
    chip(d, 1580, 950, "-3 del Madrid", 52, CARD, AMARILLO)
    im.convert("RGB").save(OUT + "03_distancia.png")
    # 04 cómo se perdió
    im, d = base("CÓMO DUELE", "Dos veces por delante… y nada")
    for k_, (mn, res, t, col) in enumerate((("31'", "2-0", "El Atleti manda", VERDE), ("81'", "5-4", "Vuelve a ponerse por delante", VERDE), ("90+9'", "5-6", "Y lo pierde al final", (200, 60, 60)))):
        y = 340 + k_ * 260
        d.rounded_rectangle([110, y, 1810, y + 220], 28, fill=CARD, outline=col, width=6)
        d.text((250, y + 110), mn, font=ajustar(d, mn, 70, 230), fill=AMARILLO, anchor="mm")
        d.text((540, y + 110), res, font=F(110), fill=BLANCO, anchor="mm")
        d.text((730, y + 110), t, font=ajustar(d, t, 58, 1040), fill=BLANCO, anchor="lm")
    im.convert("RGB").save(OUT + "04_como.png")
    # 05 lo que queda
    im, d = base("¿QUEDA LIGA?", "Lo que falta por jugar")
    for k_, (n, t) in enumerate((("22", "jornadas por delante"), ("66", "puntos en juego"), ("11", "puntos con el líder"))):
        x = 110 + k_ * 580
        d.rounded_rectangle([x, 380, x + 540, 900], 34, fill=CARD, outline=ROJO, width=6)
        d.text((x + 270, 560), n, font=F(220), fill=AMARILLO, anchor="mm")
        ls = envolver(d, t, 52, 470)
        for i, l in enumerate(ls): d.text((x + 270, 760 + i * 64), l, font=F(52), fill=BLANCO, anchor="mm")
    chip(d, W / 2, 1080, "Once puntos no son una sentencia… pero casi", 56, ROJO)
    im.convert("RGB").save(OUT + "05_queda.png")
    # 07 las cuentas
    im, d = base("LAS CUENTAS", "Lo que haría falta para pelear la Liga")
    d.rounded_rectangle([110, 340, 1810, 640], 30, fill=CARD, outline=ROJO, width=6)
    d.text((300, 490), "4", font=F(230), fill=AMARILLO, anchor="mm")
    d.text((470, 440), "derrotas del Barça", font=F(70), fill=BLANCO, anchor="lm")
    d.text((470, 545), "…y que el Atleti gane todos esos partidos", font=ajustar(d, "…y que el Atleti gane todos esos partidos", 52, 1300), fill=GRIS, anchor="lm")
    d.rounded_rectangle([110, 700, 1810, 1000], 30, fill=CARD, outline=(20, 140, 70), width=6)
    esc(im, ESC + "betis.png", 300, 850, 200); d = ImageDraw.Draw(im)
    d.text((470, 800), "Ojo por detrás: el Betis", font=F(70), fill=BLANCO, anchor="lm")
    d.text((470, 905), "a 4 puntos y con un partido menos", font=F(60), fill=(110, 220, 140), anchor="lm")
    im.convert("RGB").save(OUT + "07_cuentas.png")
    # 06 pregunta
    im, d = base("¿Y TÚ QUÉ DICES?", "Te leo en comentarios")
    jugador(im, OUT + "_kiko_busto.png", 1500, 880, ROJO); d = ImageDraw.Draw(im)
    chip(d, 640, 520, "¿Tiene razón Kiko?", 76, CARD)
    chip(d, 640, 760, "¿Está la Liga perdida?", 76, ROJO)
    esc(im, ATM, 640, 1030, 220)
    im.convert("RGB").save(OUT + "06_pregunta.png")

if __name__ == "__main__":
    # portada()  # el usuario ha mandado su propia portada (00_portada.jpg)
    paneles()
