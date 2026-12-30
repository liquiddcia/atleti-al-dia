"""Vídeo largo (horizontal, ~15 min): previa Rayo - Atlético (J18, 2 de enero de 2027, 14:00, Vallecas)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image, ImageDraw, ImageFilter
from paneles import logo, ATM, ESC, R
from piezas.previa_valencia import escc

CARP = "videos/imagenes/previa-rayo-largo/"
OUT = R + CARP; os.makedirs(OUT, exist_ok=True)
RAY = ESC + "rayo-vallecano.png"


def portada_usuario():
    """Miniatura que mandó el usuario + escudos (Rayo primero, local) del mismo tamaño + logo."""
    im = Image.open(OUT + "originales/portada_usuario.png").convert("RGBA").resize((1920, 1080), Image.LANCZOS)
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).rounded_rectangle([70, 895, 510, 1065], 40, fill=(0, 0, 0, 150))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(12)))
    escc(im, RAY, 180, 980, 150, 150); escc(im, ATM, 400, 980, 150, 150)
    d = ImageDraw.Draw(im)
    logo(im, 110, 40, 140)
    im.convert("RGB").save(OUT + "00_portada_horizontal.jpg", quality=94)


if __name__ == "__main__":
    portada_usuario()
