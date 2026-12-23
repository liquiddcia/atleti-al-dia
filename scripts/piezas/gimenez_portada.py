"""Portada del usuario (Giménez): cambia la figura generada por la foto real de Giménez y pone el logo."""
import sys
import cv2, numpy as np
from PIL import Image, ImageFilter
from rembg import remove
sys.path.insert(0, "scripts")
from paneles import logo

D = "videos/imagenes/gimenez-madrid/"
W, H = 1080, 1920
TEXTO_Y = 1085          # desde aquí se respeta la portada original (titular)
ESC, TOP = 1.4, -40     # escala y posición de la foto de Giménez

orig = Image.open(D + "portada_original.png").convert("RGB").resize((W, H), Image.LANCZOS)

# 1) Borrar la figura generada: máscara con rembg + relleno (inpaint)
mask = np.array(remove(orig, only_mask=True))
mask = cv2.dilate((mask > 60).astype(np.uint8) * 255, np.ones((31, 31), np.uint8))
small = cv2.resize(np.array(orig), (W // 3, H // 3))
msmall = cv2.resize(mask, (W // 3, H // 3))
fondo = cv2.inpaint(cv2.cvtColor(small, cv2.COLOR_RGB2BGR), msmall, 15, cv2.INPAINT_TELEA)
fondo = Image.fromarray(cv2.cvtColor(fondo, cv2.COLOR_BGR2RGB)).resize((W, H), Image.LANCZOS)
base = Image.composite(fondo, orig, Image.fromarray(mask).filter(ImageFilter.GaussianBlur(8)))

# 2) Giménez recortado
foto = Image.open(D + "gimenez_foto.png").convert("RGB")
rec = remove(foto)
rec.save(D + "gimenez_recorte.png")
rec = rec.resize((int(rec.width * ESC), int(rec.height * ESC)), Image.LANCZOS)
cx = 730  # centro del cuerpo en la foto original
im = base.convert("RGBA")
im.alpha_composite(rec, (int(540 - cx * ESC), TOP)) if TOP >= 0 else None
if TOP < 0:
    rec = rec.crop((0, -TOP, rec.width, rec.height))
    capa = Image.new("RGBA", (W, H))
    capa.paste(rec, (int(540 - cx * ESC), 0))
    im.alpha_composite(capa)

# 3) Degradado oscuro abajo para fundir la foto y titular original encima
o = np.array(orig).astype(int)
grad = np.zeros((H, W, 4), np.uint8)
for y in range(900, H):
    grad[y, :, :3] = (60, 0, 8)
    grad[y, :, 3] = min(235, int((y - 900) * 235 / 220))
im.alpha_composite(Image.fromarray(grad))
r, g, bb = o[..., 0], o[..., 1], o[..., 2]
amarillo = (r > 200) & (g > 180) & (bb < 120)
blanco = (r > 215) & (g > 215) & (bb > 215)
txt = ((amarillo | blanco).astype(np.uint8) * 255)
txt[:TEXTO_Y - 20] = 0
txt = cv2.dilate(txt, np.ones((13, 13), np.uint8))      # incluye el contorno negro
txt[1600:] = 255                                        # banda roja de la cita, entera
mt = Image.fromarray(txt).filter(ImageFilter.GaussianBlur(2))
im = Image.composite(orig.convert("RGBA"), im, mt)

logo(im, 110, 40, 140)
im.convert("RGB").save(D + "00_portada.jpg", quality=93)
print("ok")
