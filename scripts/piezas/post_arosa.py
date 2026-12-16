"""Short post-partido Copa (16 dic 2026): Arosa 0-5 Atlético. Póker de Arnau Ortiz."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from paneles import F, borde, logo, ATM, ESC, R, ROJO, AMARILLO, BLANCO
from piezas.previa_valencia import escc

OUT = R + "videos/imagenes/post-arosa/"; os.makedirs(OUT, exist_ok=True)
VW, VH = 1080, 1920
ARO = ESC + "arosa-claro.png"  # letras en blanco para fondo oscuro


CORTE_ = 726

def portada_usuario():
    """Titular de la portada del usuario + foto real de Arnau + resultado con escudos reales + logo."""
    src = Image.open(OUT + "originales/portada_usuario.png").convert("RGB").resize((VW, VH), Image.LANCZOS)
    import cv2
    a0 = np.asarray(src).copy(); m0 = np.zeros(a0.shape[:2], np.uint8)
    caja = a0[660:CORTE_, 420:620].astype(int)  # pelo de la imagen de IA que asoma sobre la franja roja
    m0[660:CORTE_, 420:620] = (~((caja[..., 0] > 150) & (caja[..., 1] < 90))).astype(np.uint8) * 255
    m0[:690] = 0; m0 = cv2.dilate(m0, np.ones((5, 5), np.uint8))
    src = Image.fromarray(cv2.inpaint(a0, m0, 9, cv2.INPAINT_TELEA))
    BAJA = 150                      # bajamos el titular para dejar sitio al logo (el «4» estaba en la esquina)
    CORTE = CORTE_                     # fin de la franja roja «ARNAU ORTIZ»
    im = Image.new("RGBA", (VW, VH), (8, 8, 12, 255))
    # foto real de Arnau (abajo), entra con degradado
    foto = Image.open(OUT + "originales/arnau_real.jpg").convert("RGB")
    y0 = BAJA + CORTE - 120; alto = VH - y0; sc = alto / foto.height; ancho = VW / sc
    cx = 565; x1 = max(0, min(foto.width - ancho, cx - ancho / 2))
    f = foto.crop((int(x1), 0, int(x1 + ancho), foto.height)).resize((VW, alto), Image.LANCZOS).convert("RGBA")
    a = np.full((alto, VW), 255, np.float32); n = 140; a[:n] *= np.linspace(0, 1, n)[:, None]
    f.putalpha(Image.fromarray(a.astype(np.uint8)))
    osc = np.zeros((alto, VW), np.float32); n2 = 380; osc[:n2] = np.linspace(235, 0, n2)[:, None]  # la niebla de arriba, a oscuro
    capa = Image.new("RGBA", (VW, alto), (8, 8, 12, 0)); capa.putalpha(Image.fromarray(osc.astype(np.uint8))); f.alpha_composite(capa)
    f.putalpha(Image.fromarray(a.astype(np.uint8)))
    im.alpha_composite(f, (0, y0))
    # vuelve a poner la franja roja encima del degradado
    tit = src.crop((0, 0, VW, CORTE)).convert("RGBA")
    m = np.zeros((CORTE, VW), np.float32); m[:] = 255; m[CORTE - 30:] = np.linspace(255, 0, 30)[:, None]; m[:70] = np.linspace(0, 255, 70)[:, None]
    tit.putalpha(Image.fromarray(m.astype(np.uint8))); im.alpha_composite(tit, (0, BAJA))
    # banda inferior: [AROSA] 0-5 [ATLÉTICO] · COPA DEL REY
    banda = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); ImageDraw.Draw(banda).rectangle([0, 1650, VW, VH], fill=(0, 0, 0, 200))
    im.alpha_composite(banda.filter(ImageFilter.GaussianBlur(35)))
    yb = 1765
    escc(im, ARO, 200, yb, 150, 130); escc(im, ATM, 500, yb, 150, 130)  # juega fuera: Arosa primero
    d = ImageDraw.Draw(im)
    borde(d, (350, yb), "0-5", F(110), AMARILLO, 10)
    d.rounded_rectangle([600, yb - 52, 1010, yb + 52], 20, fill=ROJO)
    d.text((805, yb), "COPA DEL REY", font=F(54), fill=BLANCO, anchor="mm")
    logo(im, 110, 40, 140)
    im.convert("RGB").save(OUT + "00_portada.jpg", quality=94)


if __name__ == "__main__":
    portada_usuario()
