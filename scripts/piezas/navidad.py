"""Felicitación de Navidad 1920x1080: imagen del usuario (oso con gorro de Papá Noel) + texto a la izquierda."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from paneles import logo, R

D = R + "videos/imagenes/navidad/"
W, H = 1920, 1080
INTER = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
INTER_I = "/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf"
SCRIPT = R + "scripts/fuentes/Lobster-Regular.ttf"
ORO = (255, 214, 90); RJ = (215, 20, 35)

def texto_sombra(im, xy, t, f, col, borde=0, sombra=(0, 0, 0), brillo=None):
    if brillo:   # halo de color detrás
        g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).text(xy, t, font=f, fill=brillo + (255,), anchor="mm", stroke_width=borde + 10, stroke_fill=brillo + (255,))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(28)))
    s = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(s).text((xy[0] + 6, xy[1] + 9), t, font=f, fill=sombra + (200,), anchor="mm", stroke_width=borde, stroke_fill=sombra + (200,))
    im.alpha_composite(s.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(im).text(xy, t, font=f, fill=col, anchor="mm", stroke_width=borde, stroke_fill=(120, 0, 10) if borde else None)

def ajusta(t, ruta, tam, ancho):
    while ImageFont.truetype(ruta, tam).getlength(t) > ancho: tam -= 2
    return ImageFont.truetype(ruta, tam)

def felicitacion():
    im = Image.open(D + "originales/oso_navidad.png").convert("RGB").resize((W, H), Image.LANCZOS).convert("RGBA")
    # oscurecer el lado izquierdo para que se lea el texto
    x = np.linspace(0, 1, W)[None, :]; a = np.clip((0.62 - x) / 0.62, 0, 1) ** 1.3 * 170
    sombra = Image.new("RGBA", (W, H), (5, 5, 25, 255)); sombra.putalpha(Image.fromarray(np.repeat(a, H, 0).astype(np.uint8))); im.alpha_composite(sombra)
    CX = 500
    texto_sombra(im, (CX, 370), "CORAZÓN ROJIBLANCO", ajusta("CORAZÓN ROJIBLANCO", INTER, 84, 820), (255, 255, 255), 0)
    d = ImageDraw.Draw(im); d.rectangle([CX - 300, 425, CX + 300, 433], fill=RJ); d.rectangle([CX - 300, 433, CX + 300, 441], fill=(255, 255, 255))
    texto_sombra(im, (CX, 500), "os desea...", ImageFont.truetype(INTER_I, 60), ORO, 0)
    texto_sombra(im, (CX, 680), "Feliz Navidad", ajusta("Feliz Navidad", SCRIPT, 230, 860), (255, 255, 255), 6, brillo=(230, 30, 40))
    texto_sombra(im, (CX, 860), "❤️🤍  GRACIAS POR ESTAR AQUÍ CADA DÍA  🤍❤️".replace("❤️🤍  ", "").replace("  🤍❤️", ""), ImageFont.truetype(INTER, 40), (255, 255, 255), 0)
    logo(im, 100, 36, 110)
    im.convert("RGB").save(D + "felicitacion_navidad.jpg", quality=95)

if __name__ == "__main__":
    felicitacion()
