"""Short previa Copa (16 dic 2026): Arosa - Atlético. 4 sin ganar… y el Cholo rota con canteranos."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from paneles import F, base, borde, jugador, logo, ATM, ESC, REC, R, W, H, ROJO, AMARILLO, BLANCO, GRIS, CARD
import estadio
from piezas.previa_valencia import sello, chip, escc, recorte

OUT = R + "videos/imagenes/previa-arosa/"; os.makedirs(OUT, exist_ok=True)
VW, VH = 1080, 1920
ARO = ESC + "arosa-claro.png"  # letras en blanco para fondo oscuro
AZUL = (20, 30, 80)

def portada():
    im = estadio.fondo(VW, VH, semilla=11, horizonte=0.6).convert("RGBA")
    im.alpha_composite(Image.new("RGBA", (VW, VH), (110, 10, 10, 120)))
    yy, xx = np.mgrid[0:VH, 0:VW]; dist = np.sqrt(((xx - VW / 2) / VW) ** 2 + ((yy - VH * 0.45) / VH) ** 2)
    neg = Image.new("RGBA", (VW, VH), (5, 0, 0, 255)); neg.putalpha(Image.fromarray((np.clip(dist * 2.0 - 0.3, 0, 1) * 230).astype(np.uint8))); im.alpha_composite(neg)
    j = recorte(REC + "simeone.png", 1050)
    if j.width > 1000: j = j.crop(((j.width - 1000) // 2, 0, (j.width + 1000) // 2, j.height))
    a = np.asarray(j.getchannel("A"), np.float32); n = 260; a[-n:] *= np.linspace(1, 0, n)[:, None]; j.putalpha(Image.fromarray(a.astype(np.uint8)))
    im.alpha_composite(j, ((VW - j.width) // 2, 330))
    escc(im, ARO, 330, 330, 190, 160); escc(im, ATM, 750, 330, 190, 160)
    d = ImageDraw.Draw(im); borde(d, (540, 330), "VS", F(90), BLANCO, 8)
    banda = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); ImageDraw.Draw(banda).rectangle([0, 1250, VW, VH], fill=(0, 0, 0, 190))
    im.alpha_composite(banda.filter(ImageFilter.GaussianBlur(40))); d = ImageDraw.Draw(im)
    borde(d, (VW / 2, 1390), "4 SIN GANAR…", F(118), BLANCO, 13)
    borde(d, (VW / 2, 1560), "¿Y TIRA DE", F(130), AMARILLO, 13)
    borde(d, (VW / 2, 1710), "LA CANTERA?", F(130), AMARILLO, 13)
    chip(d, VW / 2, 1830, "COPA · HOY 21:00", 48, ROJO)
    logo(im, 110, 40, 140)
    im.convert("RGB").save(OUT + "00_portada.jpg", quality=93)

def portada_usuario():
    """Portada del usuario: escudos reales (el del Arosa estaba inventado) en la misma caja y logo del canal."""
    import cv2
    src = Image.open(OUT + "originales/portada_usuario.png").convert("RGB").resize((VW, VH), Image.LANCZOS)
    a = cv2.cvtColor(np.asarray(src).copy(), cv2.COLOR_RGB2BGR); m = np.zeros((VH, VW), np.uint8)
    cv2.rectangle(m, (395, 55), (622, 330), 255, -1); cv2.rectangle(m, (812, 55), (1045, 330), 255, -1)
    a = cv2.inpaint(a, m, 25, cv2.INPAINT_TELEA)
    bl = cv2.GaussianBlur(a, (0, 0), 18); mm = cv2.GaussianBlur(m, (0, 0), 10)[..., None] / 255.0
    a = (a * (1 - mm) + bl * mm).astype(np.uint8)
    im = Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGB)).convert("RGBA")
    for ruta, cx in ((ARO, 508), (ATM, 928)):  # juega fuera: Arosa primero
        escc(im, ruta, cx, 192, 250, 200)
    logo(im, 110, 40, 140)
    im.convert("RGB").save(OUT + "00_portada.jpg", quality=94)

def tarjeta(d, cx, y, nombre, edad, pos, col=ROJO):
    d.rounded_rectangle([cx - 200, y, cx + 200, y + 560], 30, fill=CARD, outline=col, width=6)
    d.ellipse([cx - 110, y + 50, cx + 110, y + 270], fill=(45, 50, 80), outline=BLANCO, width=5)
    ini = "".join(p[0] for p in nombre.split()[:2])
    d.text((cx, y + 160), ini, font=F(100), fill=BLANCO, anchor="mm")
    nn = nombre.split(); d.text((cx, y + 330), nn[0].upper(), font=F(50), fill=GRIS, anchor="mm")
    tn = 64
    while d.textlength(nn[-1].upper(), font=F(tn)) > 360: tn -= 2
    d.text((cx, y + 390), nn[-1].upper(), font=F(tn), fill=BLANCO, anchor="mm")
    d.text((cx, y + 470), edad, font=F(54), fill=AMARILLO, anchor="mm")
    d.text((cx, y + 525), pos, font=F(36, False), fill=GRIS, anchor="mm")

def paneles():
    # 01 gancho
    im, d = base("4 PARTIDOS SIN GANAR", "2 empates y 2 derrotas en los últimos 4")
    jugador(im, REC + "simeone.png", 1500, 980, ROJO); d = ImageDraw.Draw(im)
    borde(d, (620, 500), "¿Y AHORA", F(150), BLANCO, 12); borde(d, (620, 690), "ROTA?", F(170), AMARILLO, 13)
    chip(d, 620, 960, "Copa del Rey · Hoy 21:00", 56, ROJO)
    im.convert("RGB").save(OUT + "01_gancho.png")
    # 02 rival
    im, d = base("AROSA - ATLÉTICO", "Copa del Rey · Vilagarcía · 21:00")
    escc(im, ARO, 360, 640, 520, 400); d = ImageDraw.Draw(im)
    for k, (t, v, col) in enumerate((("Categoría", "Segunda Federación", BLANCO), ("Puesto", "15º de 18 · descenso", AMARILLO), ("Victorias", "2 en 15 partidos", BLANCO), ("Empates", "8", BLANCO))):
        y = 400 + k * 200
        d.rounded_rectangle([720, y - 80, 1820, y + 80], 26, fill=CARD)
        d.text((770, y), t, font=F(48, False), fill=GRIS, anchor="lm"); d.text((1780, y), v, font=F(64), fill=col, anchor="rm")
    sello(im, 360, 1050, "EN DESCENSO", 60, -8)
    im.convert("RGB").save(OUT + "02_rival.png")
    # 03 cita
    im, d = base("EL CHOLO LO TIENE CLARO", "Rueda de prensa previa")
    jugador(im, REC + "simeone.png", 1530, 980, ROJO); d = ImageDraw.Draw(im)
    L = ["«NO HARÉ NADA", "DIFERENTE A LO", "QUE SUELO HACER»"]; t = 112
    while max(d.textlength(l, font=F(t)) for l in L) > 1000: t -= 4
    for k, l in enumerate(L):
        borde(d, (620, 450 + k * 150), l, F(t), AMARILLO if k == 2 else BLANCO, 10)
    chip(d, 620, 1010, "«Respetar al rival y respetarnos a nosotros»", 42, ROJO)
    im.convert("RGB").save(OUT + "03_cita.png")
    # 04 rotaciones
    im, d = base("LAS ROTACIONES", "Lo que se espera en Vilagarcía")
    d.rounded_rectangle([110, 330, 900, 600], 30, fill=CARD, outline=AMARILLO, width=6)
    d.text((505, 410), "EN LA PORTERÍA", font=F(46, False), fill=GRIS, anchor="mm")
    d.text((505, 510), "MUSSO", font=F(120), fill=AMARILLO, anchor="mm")
    chip(d, 505, 690, "Oblak, convocado", 46, (60, 64, 90))
    for k, n in enumerate(("LE NORMAND", "HJULMAND", "MENDOZA", "ARNAU")):
        y = 830 + k * 105; d.rounded_rectangle([110, y - 45, 900, y + 45], 20, fill=ROJO if k % 2 == 0 else (150, 30, 30))
        d.text((505, y), n, font=F(60), fill=BLANCO, anchor="mm")
    for cx, f in ((1230, "le-normand.png"), (1640, "arnau.png")):
        j = recorte(REC + f, 900)
        if j.width > 460: j = j.crop(((j.width - 460) // 2, 0, (j.width + 460) // 2, j.height))
        im.alpha_composite(j, (cx - j.width // 2, H - j.height))
    im.convert("RGB").save(OUT + "04_rotaciones.png")
    # 05 debutantes
    im, d = base("HASTA 4 POSIBLES DEBUTS", "Canteranos en la convocatoria")
    for k, (n, e, p) in enumerate((("Romeo Hueso", "19 años", "Banda derecha"), ("Jorge Castillo", "20 años", "Centrocampista"),
                                   ("Marc Domenech", "19 años", "Ataque"), ("Salvador Esquivel", "3er portero", "Portero"))):
        tarjeta(d, 270 + k * 460, 380, n, e, p, AMARILLO if k == 2 else ROJO)
    chip(d, 960, 1080, "La Copa, tiempo de oportunidades", 50, ROJO)
    im.convert("RGB").save(OUT + "05_debuts.png")
    # 06 filial
    im, d = base("LOS QUE YA AVISAN", "Del filial al primer equipo")
    for k, (t, v, s) in enumerate((("DOMENECH", "7 GOLES", "en el filial esta temporada"), ("CUBO", "18 AÑOS", "ya marcó en su debut en Mestalla"), ("DOMÍNGUEZ", "SUBCAMPEÓN", "del Mundial Sub-17"))):
        y = 420 + k * 260
        d.rounded_rectangle([110, y - 110, 1810, y + 110], 30, fill=CARD)
        d.text((170, y - 30), t, font=F(80), fill=BLANCO, anchor="lm"); d.text((170, y + 55), s, font=F(44, False), fill=GRIS, anchor="lm")
        d.text((1760, y), v, font=F(96), fill=AMARILLO, anchor="rm")
    im.convert("RGB").save(OUT + "06_filial.png")
    # 07 espina
    im, d = base("LA ESPINA DE LA COPA", "La final perdida en los penaltis")
    jugador(im, REC + "simeone.png", 1530, 980, ROJO); d = ImageDraw.Draw(im)
    L = ["«REVANCHA NO HAY,", "NO SE PUEDE REPETIR", "EL PARTIDO»"]; t = 100
    while max(d.textlength(l, font=F(t)) for l in L) > 1000: t -= 4
    for k, l in enumerate(L):
        borde(d, (620, 470 + k * 150), l, F(t), AMARILLO if k == 2 else BLANCO, 10)
    chip(d, 620, 1010, "«Trataremos de dar lo mejor»", 48, ROJO)
    im.convert("RGB").save(OUT + "07_espina.png")
    # 08 pregunta
    im, d = base("¿Y TÚ QUÉ HARÍAS?", "Te leo en comentarios")
    escc(im, ARO, 480, 500, 280, 250); escc(im, ATM, 1440, 500, 280, 250); d = ImageDraw.Draw(im)
    d.text((960, 500), "VS", font=F(160), fill=BLANCO, anchor="mm")
    borde(d, (960, 860), "¿ROTARÍAS TÚ", F(120), BLANCO, 10)
    borde(d, (960, 1020), "CON EL EQUIPO ASÍ?", F(120), AMARILLO, 10)
    im.convert("RGB").save(OUT + "08_pregunta.png")

if __name__ == "__main__":
    # portada()  # la portada es la del usuario:
    portada_usuario()
    paneles()
