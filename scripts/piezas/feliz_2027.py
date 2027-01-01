"""Felicitación de Año Nuevo 2027 (horizontal 1920x1080) con el logo del canal y el Metropolitano de fondo."""
import os, sys, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
from paneles import F, borde, R, ROJO, AMARILLO, BLANCO

OUT = R + "videos/imagenes/feliz-2027/"
W, H = 1920, 1080

def fondo():
    f = Image.open(R + "videos/imagenes/cierre/metropolitano.jpg").convert("RGB")
    sc = max(W / f.width, H / f.height); f = f.resize((round(f.width * sc), round(f.height * sc)), Image.LANCZOS)
    f = f.crop(((f.width - W) // 2, (f.height - H) // 2, (f.width - W) // 2 + W, (f.height - H) // 2 + H))
    f = ImageEnhance.Brightness(f.filter(ImageFilter.GaussianBlur(3))).enhance(0.45).convert("RGBA")
    v = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(v)
    for i in range(H):   # degradado rojo abajo
        a = int(170 * max(0, (i - H * 0.45) / (H * 0.55)))
        d.line([(0, i), (W, i)], fill=(150, 10, 25, a))
    f.alpha_composite(v); return f

def fuegos(im):
    random.seed(2027); capa = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    for cx, cy, r, col in ((260, 230, 170, (255, 210, 80)), (1660, 210, 190, (255, 255, 255)), (1500, 470, 110, (230, 40, 50)), (420, 520, 120, (255, 255, 255)), (960, 120, 90, (255, 210, 80))):
        for k in range(44):
            import math
            ang = 2 * math.pi * k / 44; l = r * random.uniform(0.6, 1.0)
            x1, y1 = cx + l * math.cos(ang), cy + l * math.sin(ang)
            d.line([(cx + 0.25 * l * math.cos(ang), cy + 0.25 * l * math.sin(ang)), (x1, y1)], fill=col + (200,), width=4)
            d.ellipse([x1 - 6, y1 - 6, x1 + 6, y1 + 6], fill=col + (255,))
    for _ in range(140):   # destellos
        x, y = random.randint(0, W), random.randint(0, H); s = random.randint(2, 5)
        d.ellipse([x - s, y - s, x + s, y + s], fill=(255, 230, 150, random.randint(120, 255)))
    im.alpha_composite(capa.filter(ImageFilter.GaussianBlur(8))); im.alpha_composite(capa)

def oso(im, cx, cy, lado):
    l = Image.open(R + "public/imagenes/logo-canal.jpg").convert("RGBA").resize((lado, lado), Image.LANCZOS)
    m = Image.new("L", (lado, lado), 0); ImageDraw.Draw(m).ellipse([0, 0, lado - 1, lado - 1], fill=255)
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([cx - lado // 2 - 30, cy - lado // 2 - 30, cx + lado // 2 + 30, cy + lado // 2 + 30], fill=(255, 200, 60, 150))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(30)))
    im.paste(l, (cx - lado // 2, cy - lado // 2), m)
    ImageDraw.Draw(im).ellipse([cx - lado // 2, cy - lado // 2, cx + lado // 2, cy + lado // 2], outline=BLANCO, width=8)

def main():
    im = fondo(); fuegos(im); oso(im, 960, 330, 340); d = ImageDraw.Draw(im)
    borde(d, (960, 590), "¡FELIZ AÑO", F(120), BLANCO, 14)
    borde(d, (960, 780), "2027!", F(230), AMARILLO, 18)
    borde(d, (960, 935), "DIARIO COLCHONERO", F(66), BLANCO, 10)
    d.text((960, 1020), "¡Aúpa Atleti!", font=F(40, False), fill=(255, 230, 230), anchor="mm")
    im.convert("RGB").save(OUT + "feliz_2027_horizontal.jpg", quality=94)

if __name__ == "__main__":
    main()


def con_oso_esmoquin():
    """Versión con el oso de esmoquin que generó el usuario."""
    im = Image.open(OUT + "originales/oso_esmoquin.png").convert("RGBA").resize((W, H), Image.LANCZOS)
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); dg = ImageDraw.Draw(g)
    dg.ellipse([20, 330, 560, 760], fill=(0, 0, 0, 150)); dg.ellipse([1370, 330, 1900, 760], fill=(0, 0, 0, 150))
    dg.rectangle([0, 950, W, H], fill=(150, 10, 25, 210))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(30)))
    d = ImageDraw.Draw(im)
    borde(d, (290, 470), "¡FELIZ", F(130), BLANCO, 14); borde(d, (290, 620), "AÑO", F(130), BLANCO, 14)
    borde(d, (1635, 545), "2027!", F(170), AMARILLO, 16)
    borde(d, (960, 1015), "DIARIO COLCHONERO  ·  ¡AÚPA ATLETI!", F(64), BLANCO, 10)
    im.convert("RGB").save(OUT + "feliz_2027_oso_esmoquin.jpg", quality=94)



from PIL import ImageFont
from paneles import ATM
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
CURSIVA = "/usr/share/fonts/truetype/freefont/FreeSerifBoldItalic.ttf"


def texto_metal(im, xy, t, tam, fuente, arriba, abajo, contorno=(60, 20, 10), ancho_max=None):
    """Texto con degradado vertical (dorado o rojo), contorno y brillo."""
    f = ImageFont.truetype(fuente, tam)
    if ancho_max:
        while ImageDraw.Draw(im).textlength(t, font=f) > ancho_max: tam -= 2; f = ImageFont.truetype(fuente, tam)
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).text(xy, t, font=f, anchor="mm", fill=255)
    bb = m.getbbox(); gr = Image.new("RGBA", im.size, (0, 0, 0, 0)); dg = ImageDraw.Draw(gr)
    for y in range(bb[1], bb[3] + 1):
        k = (y - bb[1]) / max(1, bb[3] - bb[1]); dg.line([(bb[0], y), (bb[2], y)], fill=tuple(int(arriba[c] + (abajo[c] - arriba[c]) * k) for c in range(3)) + (255,))
    brillo = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(brillo).text(xy, t, font=f, anchor="mm", fill=(255, 200, 90, 160), stroke_width=8, stroke_fill=(255, 190, 80, 110))
    im.alpha_composite(brillo.filter(ImageFilter.GaussianBlur(14)))
    ImageDraw.Draw(im).text(xy, t, font=f, anchor="mm", fill=contorno, stroke_width=4, stroke_fill=contorno)
    im.paste(gr, (0, 0), m)


def linea_con_texto(im, cy, t, tam, oro, oro2):
    d = ImageDraw.Draw(im); f = ImageFont.truetype(CURSIVA, tam); w = d.textlength(t, font=f)
    for x0, x1 in ((im.width // 2 - w / 2 - 230, im.width // 2 - w / 2 - 30), (im.width // 2 + w / 2 + 30, im.width // 2 + w / 2 + 230)):
        d.line([(x0, cy + 6), (x1, cy + 6)], fill=oro, width=4)
    texto_metal(im, (im.width // 2, cy), t, tam, CURSIVA, oro2, oro)


def cinta(im, puntos, ancho):
    c = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.line(puntos, fill=(200, 20, 35, 255), width=ancho, joint="curve")
    d.line(puntos, fill=(255, 255, 255, 255), width=ancho // 3, joint="curve")
    for a, b in zip(puntos, puntos[1:]):
        d.line([a, b], fill=(225, 185, 90, 255), width=3)
    sombra = c.filter(ImageFilter.GaussianBlur(6)); im.alpha_composite(sombra); im.alpha_composite(c)


def fuegos_reales(im, lista, semilla=7):
    import math
    rnd = random.Random(semilla); c = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    for cx, cy, r, col in lista:
        blanco = tuple(min(255, v + 90) for v in col)
        for k in range(110):
            ang = rnd.uniform(0, 2 * math.pi); l = r * rnd.uniform(0.45, 1.0); pasos = 26
            for j in range(pasos):
                t = j / (pasos - 1); x = cx + l * t * math.cos(ang); y = cy + l * t * math.sin(ang) + 0.22 * r * t * t
                a = int(255 * t ** 1.6); s2 = 0.6 + 1.8 * t
                d.ellipse([x - s2, y - s2, x + s2, y + s2], fill=(blanco if t > 0.85 else col) + (a,))
            if rnd.random() < 0.5:   # chispas que caen
                x = cx + l * math.cos(ang); y = cy + l * math.sin(ang) + 0.22 * r
                for j in range(6): d.ellipse([x - 1.5, y + j * 9 - 1.5, x + 1.5, y + j * 9 + 1.5], fill=col + (int(200 * (1 - j / 6)),))
        d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(255, 250, 230, 255))
    glow = c.filter(ImageFilter.GaussianBlur(12)); im.alpha_composite(glow); im.alpha_composite(glow); im.alpha_composite(c)
    d = ImageDraw.Draw(im)
    for _ in range(220):   # purpurina
        x, y = rnd.randint(0, im.width), rnd.randint(0, im.height); s2 = rnd.choice((1, 1, 2, 2, 3))
        d.ellipse([x - s2, y - s2, x + s2, y + s2], fill=(255, 225, 150, rnd.randint(120, 255)))


def estilo_estado():
    """Versión 1080x1350 al estilo del estado que mandó el usuario: escudo grande, estadio, fuegos y texto dorado."""
    import math
    W2, H2 = 1080, 1350
    f = Image.open(R + "videos/imagenes/cierre/metropolitano.jpg").convert("RGB")
    sc = max(W2 / f.width, H2 / f.height); f = f.resize((round(f.width * sc), round(f.height * sc)), Image.LANCZOS)
    f = f.crop(((f.width - W2) // 2, 0, (f.width - W2) // 2 + W2, H2))
    im = ImageEnhance.Brightness(f.filter(ImageFilter.GaussianBlur(5))).enhance(0.5).convert("RGBA")
    v = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(v)
    for y in range(H2):
        if y < 380: a = int(210 * (1 - y / 380)); d.line([(0, y), (W2, y)], fill=(10, 14, 40, a))
        if y > 700: a = int(235 * min(1, (y - 700) / 300)); d.line([(0, y), (W2, y)], fill=(95, 10, 22, a))
    im.alpha_composite(v)
    # fuegos artificiales con estela, caída y brillo
    fuegos_reales(im, [(300, 170, 150, (255, 80, 70)), (790, 130, 170, (255, 70, 60)), (560, 70, 110, (255, 205, 110)),
                       (960, 360, 120, (255, 200, 110)), (130, 430, 110, (255, 215, 150)), (900, 640, 90, (255, 90, 80)), (170, 700, 80, (255, 200, 120))])
    # cintas rojiblancas en las esquinas
    cinta(im, [(560, -20), (700, 30), (820, 20), (930, 90), (1000, 200), (1100, 240)], 44)
    cinta(im, [(-20, 60), (60, 20), (160, -20)], 44)
    cinta(im, [(-30, 1080), (40, 1150), (30, 1250), (90, 1370)], 44)
    cinta(im, [(1110, 1050), (1040, 1130), (1060, 1230), (990, 1370)], 44)
    # escudo en relieve con borde dorado (recortado de la referencia del usuario)
    e = Image.open(OUT + "originales/escudo_relieve.png").convert("RGBA")
    e.putalpha(e.split()[3].filter(ImageFilter.MinFilter(7)))
    hh = 560; e = e.resize((round(e.width * hh / e.height), hh), Image.LANCZOS); x0, y0 = 540 - e.width // 2, 410 - hh // 2
    halo = Image.new("RGBA", im.size, (0, 0, 0, 0)); halo.paste((255, 185, 70, 255), (x0, y0), e.split()[3].filter(ImageFilter.MaxFilter(31)))
    im.alpha_composite(halo.filter(ImageFilter.GaussianBlur(34)))
    sombra = Image.new("RGBA", im.size, (0, 0, 0, 0)); sombra.paste((0, 0, 0, 170), (x0 + 10, y0 + 18), e.split()[3])
    im.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(14))); im.alpha_composite(e, (x0, y0))
    # logo del canal (el oso) arriba a la izquierda, en medallón dorado
    lado = 230; l = Image.open(R + "entregas/logo-diario-colchonero-1080.jpg").convert("RGBA").resize((lado, lado), Image.LANCZOS)
    m = Image.new("L", (lado, lado), 0); ImageDraw.Draw(m).ellipse([0, 0, lado - 1, lado - 1], fill=255)
    d = ImageDraw.Draw(im); cx, cy = 150, 150
    d.ellipse([cx - lado // 2 - 16, cy - lado // 2 - 16, cx + lado // 2 + 16, cy + lado // 2 + 16], fill=(185, 140, 60), outline=(250, 215, 130), width=5)
    im.paste(l, (cx - lado // 2, cy - lado // 2), m)
    # textos
    ORO, ORO2 = (200, 145, 55), (255, 228, 150); ROJO1, ROJO2 = (235, 40, 45), (150, 10, 20)
    linea_con_texto(im, 770, "Desde", 80, ORO, ORO2)
    texto_metal(im, (540, 880), "DIARIO", 118, SERIF, ROJO1, ROJO2, (255, 225, 150))
    texto_metal(im, (540, 995), "COLCHONERO", 118, SERIF, ROJO1, ROJO2, (255, 225, 150), ancho_max=960)
    linea_con_texto(im, 1090, "os deseamos", 64, ORO, ORO2)
    texto_metal(im, (540, 1190), "FELIZ AÑO 2027", 100, SERIF, ORO2, ORO, (90, 40, 10), ancho_max=960)
    texto_metal(im, (540, 1280), "¡AÚPA ATLETI!", 52, SERIF, (255, 255, 255), (230, 220, 210), (120, 20, 20))
    im.convert("RGB").save(OUT + "feliz_2027_estado.jpg", quality=94)


if __name__ == "__main__":
    estilo_estado()
