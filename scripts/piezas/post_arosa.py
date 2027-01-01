"""Short post-partido Copa (16 dic 2026): Arosa 0-5 Atlético. Póker de Arnau Ortiz."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from paneles import F, base, borde, jugador, logo, ATM, ESC, REC, R, W, H, ROJO, AMARILLO, BLANCO, GRIS, VERDE, CARD
from piezas.previa_valencia import escc, chip, sello, recorte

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


ARN = REC + "arnau-negra.png"  # recorte de la foto real del partido
GOLES = ((56, "Regate al portero", "Kang-In"), (60, "El doblete", "Jonathan David"),
         (74, "Zurdazo a la escuadra", "Mendoza"), (80, "Palo corto", "Johnny"))


def ajusta(d, t, tam, ancho):
    while d.textlength(t, font=F(tam)) > ancho: tam -= 2
    return F(tam)


def marcador(im, cx, cy, txt, alto=240):
    escc(im, ARO, cx - 330, cy, alto, alto * 0.85); escc(im, ATM, cx + 330, cy, alto, alto * 0.85)
    d = ImageDraw.Draw(im); borde(d, (cx, cy), txt, F(170), BLANCO, 12)


def linea(n, titulo, sub, grande, pie):
    """Línea de tiempo de la segunda parte con los goles de Arnau (n = cuántos se han marcado ya)."""
    im, d = base(titulo, sub)
    x0, x1, y = 160, 1760, 760
    px = lambda m: x0 + (m - 45) / 45 * (x1 - x0)
    d.rounded_rectangle([x0, y - 14, x1, y + 14], 14, fill=(60, 66, 100))
    for m in (45, 90):
        d.text((px(m), y + 75), f"{m}'", font=F(46, False), fill=GRIS, anchor="mm")
    if n == 4:  # llave de los 24 minutos
        a, b = px(56), px(80); d.line([(a, y - 120), (b, y - 120)], fill=AMARILLO, width=8)
        d.line([(a, y - 120), (a, y - 95)], fill=AMARILLO, width=8); d.line([(b, y - 120), (b, y - 95)], fill=AMARILLO, width=8)
        chip(d, (a + b) / 2, y - 175, "24 MINUTOS", 50, ROJO)
    for k, (m, txt, _) in enumerate(GOLES):
        on = k < n; col = AMARILLO if k == n - 1 else (BLANCO if on else (70, 76, 110))
        d.ellipse([px(m) - 46, y - 46, px(m) + 46, y + 46], fill=col if on else CARD, outline=col, width=8)
        d.text((px(m), y), str(k + 1) if on else "", font=F(54), fill=(10, 10, 20), anchor="mm")
        if on: d.text((px(m) + (-18 if k == 0 else 18 if k == 1 else 0), y + 100), f"{m}'", font=F(56), fill=col, anchor="mm")
    borde(d, (W / 2, 400), grande, ajusta(d, grande, 150, 1700), BLANCO, 12)
    d.text((W / 2, 1060), pie, font=ajusta(d, pie, 64, 1700), fill=AMARILLO, anchor="mm")
    return im


def paneles():
    # 01 gancho
    im, d = base("AROSA 0-5 ATLÉTICO", "Copa del Rey · Dieciseisavos")
    jugador(im, ARN, 1430, 1030, ROJO); d = ImageDraw.Draw(im)
    borde(d, (620, 520), "4 GOLES", F(230), BLANCO, 14)
    borde(d, (620, 730), "EN 24 MINUTOS", F(120), AMARILLO, 12)
    chip(d, 620, 930, "56' · 60' · 74' · 80'", 62, ROJO)
    im.convert("RGB").save(OUT + "01_gancho.png")
    # 02 primeros goles
    im, d = base("SU ESTRENO GOLEADOR", "Con el primer equipo del Atlético")
    jugador(im, REC + "arnau.png", 1450, 1000, ROJO); d = ImageDraw.Draw(im)
    for k, (t, val, col) in enumerate((("ANTES DE HOY", "0", GRIS), ("EN UNA NOCHE", "4", AMARILLO))):
        y = 480 + k * 330
        d.rounded_rectangle([150, y - 130, 1000, y + 130], 30, fill=CARD, outline=col, width=6)
        d.text((210, y), t, font=F(64), fill=BLANCO, anchor="lm"); d.text((940, y), val, font=F(190), fill=col, anchor="rm")
    d.text((575, 1150), "Goles con el primer equipo", font=F(50, False), fill=GRIS, anchor="mm")
    im.convert("RGB").save(OUT + "02_estreno.png")
    # 03 descanso
    im, d = base("DESCANSO: 0-1", "El Atleti, con el freno de mano echado")
    jugador(im, REC + "cuti.png", 1530, 960, ROJO); d = ImageDraw.Draw(im)
    marcador(im, 620, 560, "0-1"); d = ImageDraw.Draw(im)
    chip(d, 620, 860, "11' Cuti Romero, de cabeza", 58, ROJO)
    d.text((620, 990), "Córner de Kang-In", font=F(56, False), fill=GRIS, anchor="mm")
    im.convert("RGB").save(OUT + "03_descanso.png")
    # 04-06 línea de tiempo
    linea(1, "SEGUNDA PARTE", "Aparece Arnau", "56' · 0-2", "Regate al portero y a puerta vacía").convert("RGB").save(OUT + "04_gol56.png")
    linea(3, "SEGUNDA PARTE", "Doblete y triplete", "60' · 0-3   74' · 0-4", "El tercero, un zurdazo a la escuadra").convert("RGB").save(OUT + "05_triplete.png")
    linea(4, "SEGUNDA PARTE", "El póker", "80' · 0-5", "Casi calcado, por el palo corto").convert("RGB").save(OUT + "06_poker.png")
    # 07 asistentes
    im, d = base("4 GOLES, 4 ASISTENTES", "Cada gol de Arnau, de un compañero distinto")
    for k, (m, _, quien) in enumerate(GOLES):
        cx = 300 + k * 440; y = 460
        d.rounded_rectangle([cx - 200, y - 120, cx + 200, y + 520], 30, fill=CARD, outline=AMARILLO if k == 3 else ROJO, width=6)
        d.text((cx, y), f"{m}'", font=F(110), fill=AMARILLO, anchor="mm")
        d.text((cx, y + 150), f"GOL {k + 1}", font=F(48, False), fill=GRIS, anchor="mm")
        d.line([(cx - 120, y + 220), (cx + 120, y + 220)], fill=(70, 76, 110), width=4)
        for j, parte in enumerate(quien.upper().split()):
            d.text((cx, y + 300 + j * 80), parte, font=ajusta(d, parte, 68, 360), fill=BLANCO, anchor="mm")
    im.convert("RGB").save(OUT + "07_asistentes.png")
    # 08 nota y filial
    im, d = base("NOTA: 9,7", "Y el curso pasado, en el filial…")
    d.ellipse([170, 360, 730, 920], fill=CARD, outline=AMARILLO, width=14)
    d.text((450, 620), "9,7", font=F(200), fill=AMARILLO, anchor="mm"); d.text((450, 790), "de 10", font=F(56, False), fill=GRIS, anchor="mm")
    for k, (val, t) in enumerate((("23", "goles"), ("6", "asistencias"), ("38", "partidos"))):
        y = 420 + k * 230
        d.rounded_rectangle([900, y - 95, 1760, y + 95], 26, fill=CARD)
        d.text((960, y), val, font=F(130), fill=BLANCO, anchor="lm"); d.text((1700, y), t, font=F(72, False), fill=GRIS, anchor="rm")
    d.text((1330, 1120), "Temporada pasada en el filial", font=F(50, False), fill=GRIS, anchor="mm")
    im.convert("RGB").save(OUT + "08_nota.png")
    # 09 Hjulmand
    im, d = base("LA MALA NOTICIA", "Problema muscular en el muslo")
    borde(d, (W / 2, 520), "HJULMAND", F(220), BLANCO, 14)
    borde(d, (W / 2, 760), "SE RETIRA LESIONADO", F(110), AMARILLO, 12)
    chip(d, W / 2, 960, "53' Entra Koke", 62, ROJO)
    sello(im, 1600, 330, "LESIÓN", 70, -10)
    im.convert("RGB").save(OUT + "09_hjulmand.png")
    # 10 fin de la racha
    im, d = base("FIN DE LA RACHA", "Venía de 4 partidos sin ganar")
    for k in range(4):
        cx = 330 + k * 300; y = 560
        d.rounded_rectangle([cx - 120, y - 120, cx + 120, y + 120], 26, fill=(60, 64, 90))
        d.line([(cx - 70, y - 70), (cx + 70, y + 70)], fill=GRIS, width=16); d.line([(cx - 70, y + 70), (cx + 70, y - 70)], fill=GRIS, width=16)
    cx = 1600; d.rounded_rectangle([cx - 170, 560 - 170, cx + 170, 560 + 170], 32, fill=VERDE, outline=BLANCO, width=8)
    d.text((cx, 520), "0-5", font=F(120), fill=BLANCO, anchor="mm"); d.text((cx, 640), "VICTORIA", font=F(46), fill=BLANCO, anchor="mm")
    borde(d, (W / 2, 900), "¡A OCTAVOS!", F(150), AMARILLO, 12)
    im.convert("RGB").save(OUT + "10_racha.png")
    # 11 pregunta
    im, d = base("TU TURNO", "Te leo en comentarios")
    jugador(im, ARN, 1430, 1030, ROJO); d = ImageDraw.Draw(im)
    borde(d, (620, 450), "¿MÁS MINUTOS", F(130), BLANCO, 12)
    borde(d, (620, 620), "PARA ARNAU", F(130), AMARILLO, 12)
    borde(d, (620, 790), "EN LIGA?", F(130), AMARILLO, 12)
    marcador(im, 620, 1030, "0-5", 150)
    im.convert("RGB").save(OUT + "11_pregunta.png")


if __name__ == "__main__":
    # portada_usuario()  # ya generada con la portada del usuario
    paneles()
