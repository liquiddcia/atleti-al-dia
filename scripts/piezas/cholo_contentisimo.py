"""Short: Simeone «contentísimo» tras el 1-1 en Eindhoven (rueda de prensa, 9 dic 2026). Portada y paneles."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image, ImageDraw
from paneles import F, logo, R, BLANCO

OUT = R + "videos/imagenes/cholo-contentisimo/"; os.makedirs(OUT, exist_ok=True)
VW, VH = 1080, 1920

def portada_usuario():
    """Portada del usuario (ChatGPT) con el logo del canal (el oso) arriba a la izquierda."""
    im = Image.open(OUT + "originales/portada_usuario.png").convert("RGBA").resize((VW, VH), Image.LANCZOS)
    logo(im, 170, 50, 180)
    d = ImageDraw.Draw(im)
    for k, t in enumerate(("DIARIO", "COLCHONERO")):
        d.text((170, 262 + k * 42), t, font=F(36), fill=BLANCO, anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
    im.convert("RGB").save(OUT + "00_portada.jpg", quality=93)

if __name__ == "__main__":
    portada_usuario()
