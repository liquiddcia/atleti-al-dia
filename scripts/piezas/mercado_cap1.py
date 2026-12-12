"""Mercado de invierno · Capítulo 1: los 4 agujeros del Atleti. Portada (del usuario) y paneles."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
from PIL import Image
from paneles import logo, R

OUT = R + "videos/imagenes/mercado-cap1/"; os.makedirs(OUT, exist_ok=True)
VW, VH = 1080, 1920

def portada_usuario():
    """Portada del usuario (ChatGPT) con el logo del canal en el hueco de la esquina."""
    import cv2
    src = Image.open(OUT + "originales/portada_usuario.png").convert("RGB").resize((VW, VH), Image.LANCZOS)
    a = np.asarray(src).copy(); mask = np.zeros((VH, VW), np.uint8); mask[14:142, 16:148] = 255
    a = cv2.inpaint(cv2.cvtColor(a, cv2.COLOR_RGB2BGR), mask, 9, cv2.INPAINT_TELEA)
    im = Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGB)).convert("RGBA")
    logo(im, 110, 40, 140)
    im.convert("RGB").save(OUT + "00_portada.jpg", quality=94)

if __name__ == "__main__":
    portada_usuario()
