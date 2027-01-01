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


if __name__ == "__main__":
    con_oso_esmoquin()
