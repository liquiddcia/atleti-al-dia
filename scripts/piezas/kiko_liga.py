"""Kiko: '¿Adiós a la Liga?' — portada vertical."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from paneles import F, borde, logo, esc, ATM, REC, R, ROJO, AMARILLO, BLANCO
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

if __name__ == "__main__":
    portada()
