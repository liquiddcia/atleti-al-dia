"""Short post-partido (13 dic 2026): Atlético 2-2 Valencia. A 13 del Barça. Portada (del usuario) y paneles."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from paneles import F, base, borde, jugador, logo, ATM, REC, R, W, H, ROJO, AMARILLO, BLANCO, GRIS, CARD
from piezas.previa_valencia import sello, recorte, chip, escc, VAL

OUT = R + "videos/imagenes/post-valencia/"; os.makedirs(OUT, exist_ok=True)
VW, VH = 1080, 1920
NARANJA = (240, 140, 30)

def portada_usuario():
    """Portada del usuario: los escudos se rehacen en la misma caja y un poco más abajo para dejar sitio al logo."""
    import cv2
    src = Image.open(OUT + "originales/portada_usuario.png").convert("RGB").resize((VW, VH), Image.LANCZOS)
    a = cv2.cvtColor(np.asarray(src).copy(), cv2.COLOR_RGB2BGR); m = np.zeros((VH, VW), np.uint8)
    cv2.rectangle(m, (40, 60), (300, 365), 255, -1); cv2.rectangle(m, (795, 45), (1060, 365), 255, -1)
    a = cv2.inpaint(a, m, 25, cv2.INPAINT_TELEA)
    bl = cv2.GaussianBlur(a, (0, 0), 18); mm = cv2.GaussianBlur(m, (0, 0), 10)[..., None] / 255.0
    a = (a * (1 - mm) + bl * mm).astype(np.uint8)
    im = Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGB)).convert("RGBA")
    for ruta, cx in ((ATM, 205), (VAL, 875)):
        sombra = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); ds = ImageDraw.Draw(sombra)
        ds.ellipse([cx - 110, 175, cx + 110, 385], fill=(0, 0, 0, 160)); im.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(25)))
        escc(im, ruta, cx, 285, 200, 170)
    logo(im, 110, 40, 140)
    im.convert("RGB").save(OUT + "00_portada.jpg", quality=94)

def gol(n, minuto, titulo, sub, lineas, escudo, foto=None, gris=False, pie=None, amarillas=(1,)):
    im, d = base(titulo, sub)
    if foto:
        j = recorte(REC + foto, 1000, gris)
        if j.width > 760: j = j.crop(((j.width - 760) // 2, 0, (j.width + 760) // 2, j.height))
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([1150, 300, 1850, 1150], fill=(ROJO if escudo == ATM else NARANJA) + (110,))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(90))); im.alpha_composite(j, (1500 - j.width // 2, H - j.height))
    else:
        escc(im, escudo, 1500, 720, 560, 480)
    d = ImageDraw.Draw(im)
    escc(im, escudo, 230, 470, 190, 160)
    borde(d, (560, 470), minuto, F(200), AMARILLO, 12)
    tam = 110
    while max(d.textlength(l, font=F(tam)) for l in lineas) > 960: tam -= 4
    for k, l in enumerate(lineas):
        borde(d, (600, 720 + k * 140), l, F(tam), AMARILLO if k in amarillas else BLANCO, 10)
    if pie: chip(d, 600, 1110, pie, 46, ROJO)
    im.convert("RGB").save(OUT + n + ".png")

def barra(d, y, t, a, b, pa=None):
    d.text((960, y - 62), t, font=F(50), fill=BLANCO, anchor="mm")
    x0, x1 = 300, 1620; tot = (pa if pa is not None else a / (a + b)) if (a + b) else 0.5
    xm = x0 + (x1 - x0) * tot
    d.rounded_rectangle([x0, y - 22, xm - 6, y + 22], 12, fill=ROJO); d.rounded_rectangle([xm + 6, y - 22, x1, y + 22], 12, fill=NARANJA)
    d.text((x0 - 40, y), str(a) + ("%" if pa is not None else ""), font=F(72), fill=BLANCO, anchor="rm")
    d.text((x1 + 40, y), str(b) + ("%" if pa is not None else ""), font=F(72), fill=BLANCO, anchor="lm")

def paneles():
    # 01 marcador
    im, d = base("ATLÉTICO 2-2 VALENCIA", "LaLiga · Jornada 16 · Metropolitano")
    escc(im, ATM, 480, 560, 340, 290); escc(im, VAL, 1440, 560, 340, 290); d = ImageDraw.Draw(im)
    borde(d, (960, 560), "2-2", F(260), BLANCO, 14)
    borde(d, (960, 920), "A 13 DEL BARÇA", F(150), AMARILLO, 12)
    chip(d, 960, 1120, "3 partidos seguidos sin ganar", 52, ROJO)
    im.convert("RGB").save(OUT + "01_marcador.png")
    # 02 pitos
    im, d = base("PITOS EN EL METROPOLITANO", "La afición despide al equipo enfadada")
    jugador(im, REC + "simeone.png", 1500, 980, ROJO); d = ImageDraw.Draw(im)
    borde(d, (620, 520), "3 SIN", F(170), BLANCO, 12); borde(d, (620, 720), "GANAR", F(170), AMARILLO, 12)
    chip(d, 620, 1000, "El problema está en casa", 54, ROJO)
    im.convert("RGB").save(OUT + "02_pitos.png")
    gol("03_autogol", "18'", "1-0 · EN PROPIA PUERTA", "Un balón de Kang-In Lee al área", ["COPETE", "EN PROPIA"], VAL, pie="Suerte para el Atleti")
    gol("04_sadiq", "29'", "1-1 · SADIQ", "Nace de una falta a favor del Atleti", ["LLORENTE Y KOKE", "NO SE ENTIENDEN"], VAL, "koke.png", True, "Sadiq, solo desde su campo")
    gol("05_grimaldo", "34'", "2-1 · GRIMALDO", "De falta directa, con desvío en la barrera", ["GRIMALDO,", "DE FALTA"], ATM, "grimaldo-recorte.png", pie="El mejor del partido: 7,9")
    gol("06_danjuma", "44'", "2-2 · DANJUMA", "Nadie despeja un balón suelto", ["A LA", "ESCUADRA"], VAL, "danjuma.png", pie="3 goles en 2 partidos")
    # 07 estadísticas
    im, d = base("MUCHO BALÓN, POCA PORTERÍA", "Estadísticas del partido")
    escc(im, ATM, 160, 400, 130, 110); escc(im, VAL, 1760, 400, 130, 110); d = ImageDraw.Draw(im)
    barra(d, 520, "Posesión", 63, 37, 0.63); barra(d, 740, "Tiros", 12, 4); barra(d, 960, "Tiros a puerta", 2, 3)
    sello(im, 960, 1180, "SOLO 2 A PUERTA", 56, -4)
    im.convert("RGB").save(OUT + "07_stats.png")
    # 08 roja
    im, d = base("87' · ROJA A HUGO DURO", "Entrada dura sobre Pubill")
    jugador(im, REC + "hugo-duro.png", 1500, 980, NARANJA); d = ImageDraw.Draw(im)
    t = Image.new("RGBA", (300, 420), (0, 0, 0, 0)); ImageDraw.Draw(t).rounded_rectangle([20, 20, 280, 400], 26, fill=(220, 30, 40), outline=BLANCO, width=8)
    t = t.rotate(10, expand=True, resample=Image.BICUBIC); im.alpha_composite(t, (60, 380)); d = ImageDraw.Draw(im)
    borde(d, (760, 560), "CON UNO", F(140), BLANCO, 12); borde(d, (760, 740), "MÁS…", F(140), AMARILLO, 12)
    chip(d, 680, 1080, "…y ni así llegó el tercero", 52, ROJO)
    im.convert("RGB").save(OUT + "08_roja.png")
    # 09 pregunta
    im, d = base("¿Y TÚ QUÉ DICES?", "Te leo en comentarios")
    jugador(im, REC + "simeone.png", 1500, 980, ROJO); d = ImageDraw.Draw(im)
    borde(d, (640, 520), "¿QUÉ TIENE", F(130), BLANCO, 11); borde(d, (640, 690), "QUE CAMBIAR", F(130), BLANCO, 11)
    borde(d, (640, 860), "EL CHOLO?", F(130), AMARILLO, 11)
    im.convert("RGB").save(OUT + "09_pregunta.png")

if __name__ == "__main__":
    portada_usuario()
    paneles()
