"""Post-partido PSV 1-1 Atlético (Champions, jornada 6, 9 dic 2026). Portada del Short y paneles.
Datos: solo los que pasó el usuario (capturas de la app y la narración del partido)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from paneles import F, base, borde, jugador, tarjetas, ATM, ESC, REC, R, W, H, ROJO, AMARILLO, BLANCO, GRIS, CARD
import estadio

OUT = R + "videos/imagenes/post-psv/"; os.makedirs(OUT, exist_ok=True)
PSV = ESC + "psv.png"
VW, VH = 1080, 1920

def escudo_caja(im, ruta, cx, cy, alto, ancho):
    """Escudos emparejados en la MISMA CAJA (el del PSV es ovalado)."""
    e = Image.open(ruta).convert("RGBA"); e = e.crop(e.getbbox())
    s = min(alto / e.height, ancho / e.width); e = e.resize((round(e.width * s), round(e.height * s)), Image.LANCZOS)
    im.alpha_composite(e, (int(cx - e.width / 2), int(cy - e.height / 2)))

def guardar(im, n): im.convert("RGB").save(OUT + n + ".png")

def p01_resultado():
    im, d = base("PSV 1-1 ATLÉTICO", "Champions · jornada 6 · Philips Stadion")
    d.rounded_rectangle([130, 300, W - 130, 800], 40, fill=CARD, outline=ROJO, width=6)
    escudo_caja(im, PSV, 430, 550, 300, 340); escudo_caja(im, ATM, W - 430, 550, 300, 340)
    d = ImageDraw.Draw(im)
    d.text((W / 2, 550), "1 - 1", font=F(230), fill=BLANCO, anchor="mm")
    d.text((W / 2, 870), "20' Grimaldo (p.)   ·   85' Pepi", font=F(60), fill=GRIS, anchor="mm")
    t = "A UN PUNTO DE LA ELIMINACIÓN"; f = F(96); tw = d.textlength(t, font=f)
    d.rounded_rectangle([W / 2 - tw / 2 - 50, 960, W / 2 + tw / 2 + 50, 1140], 30, fill=ROJO)
    d.text((W / 2, 1050), t, font=f, fill=BLANCO, anchor="mm")
    guardar(im, "01_resultado")

def p03_baena():
    im, d = base("SE RETIRA BAENA", "Minuto 32 · primera parte")
    jugador(im, REC + "baena.png", 1550, 1050, (203, 53, 36))
    d = ImageDraw.Draw(im)
    tarjetas(d, 110, [("32'", "Molestias en la cara interior del muslo"), ("", "Entra Kang-In Lee en su lugar"),
                      ("", "Fue él quien provocó el penalti del 0-1")], ancho=1150, y0=360, alto=190, paso=240)
    guardar(im, "03_baena")

def p05_stats():
    im, d = base("NO LO MATÓ", "Estadísticas del partido")
    escudo_caja(im, PSV, 1360, 360, 110, 140); escudo_caja(im, ATM, 1700, 360, 110, 140)
    d = ImageDraw.Draw(im)
    filas = [("Tiros", "9", "15"), ("Tiros a puerta", "2", "5"), ("Ocasiones claras", "0", "2"),
             ("Ocasiones claras falladas", "0", "2"), ("Pases clave", "7", "12"), ("Posesión", "54 %", "46 %")]
    for k, (n, a, b) in enumerate(filas):
        y = 450 + k * 132
        d.rounded_rectangle([110, y, W - 110, y + 112], 22, fill=CARD)
        d.text((150, y + 56), n, font=F(58), fill=BLANCO, anchor="lm")
        mejor = k < 5
        d.text((1360, y + 56), a, font=F(70), fill=GRIS, anchor="mm")
        d.text((1700, y + 56), b, font=F(70), fill=AMARILLO if mejor else GRIS, anchor="mm")
    guardar(im, "05_stats")

def p07_diez():
    im, d = base("¡CON DIEZ!", "Minuto 88 · el lío de los cambios")
    tarjetas(d, 110, [("88'", "Doble cambio: Arnau por Koke y Hjulmand por Cardoso"),
                      ("", "Cardoso ya está fuera… y el árbitro manda a Hjulmand a la banda"),
                      ("10", "El Atleti se queda un minuto con uno menos"),
                      ("+3'", "Solo tres minutos de añadido: el Atleti protesta")], ancho=W - 220, y0=330, alto=180, paso=215)
    guardar(im, "07_diez")

def p08_tabla():
    im, d = base("CHAMPIONS: ASÍ QUEDA", "Clasificación tras la jornada 6")
    filas = [("18", "Bayern Múnich", "8"), ("19", "ATLÉTICO DE MADRID", "8"), ("20", "Manchester United", "8"),
             ("21", "Shakhtar Donetsk", "7"), ("22", "LASK Linz", "7"), ("23", "Stuttgart", "7"), ("24", "Viking", "7"),
             ("25", "Napoli", "7")]
    y = 300
    for k, (pos, eq, pt) in enumerate(filas):
        if pos == "25":
            d.line([(110, y + 8), (W - 110, y + 8)], fill=ROJO, width=8)
            tw = d.textlength("ZONA DE ELIMINACIÓN", font=F(38)); d.rounded_rectangle([W / 2 - tw / 2 - 24, y - 14, W / 2 + tw / 2 + 24, y + 30], 12, fill=ROJO)
            d.text((W / 2, y + 8), "ZONA DE ELIMINACIÓN", font=F(38), fill=BLANCO, anchor="mm")
            y += 30
        atl = pos == "19"
        d.rounded_rectangle([110, y, W - 110, y + 92], 20, fill=(203, 53, 36) if atl else CARD)
        d.text((170, y + 46), pos, font=F(54), fill=BLANCO, anchor="mm")
        d.text((250, y + 46), eq, font=F(54 if not atl else 58), fill=BLANCO, anchor="lm")
        d.text((W - 260, y + 46), "6 PJ", font=F(44, False), fill=BLANCO if atl else GRIS, anchor="mm")
        d.text((W - 160, y + 46), pt, font=F(60), fill=AMARILLO if not atl else BLANCO, anchor="mm")
        y += 105
    d.text((W / 2, 1222), "Top 8 (directo a octavos): 11 puntos  ·  9.º a 24.º: playoff", font=F(44, False), fill=GRIS, anchor="mm")
    guardar(im, "08_tabla")

def p09_pregunta():
    im, d = base("¿Y TÚ QUÉ CREES?", "Déjalo en comentarios")
    jugador(im, REC + "simeone.png", 1520, 1000, (203, 53, 36))
    d = ImageDraw.Draw(im)
    for k, (t, c) in enumerate((("¿FALTÓ", BLANCO), ("MATAR EL", BLANCO), ("PARTIDO…", AMARILLO), ("O NOS LO", BLANCO), ("QUITÓ EL", BLANCO), ("ÁRBITRO?", AMARILLO))):
        borde(d, (600, 380 + k * 140), t, F(120), c, 10)
    guardar(im, "09_pregunta")

def portada():
    im = estadio.fondo(VW, VH, semilla=33, horizonte=0.6).convert("RGBA")
    im.alpha_composite(Image.new("RGBA", (VW, VH), (90, 0, 10, 110)))
    yy, xx = np.mgrid[0:VH, 0:VW]; dist = np.sqrt(((xx - VW / 2) / VW) ** 2 + ((yy - VH * 0.45) / VH) ** 2)
    neg = Image.new("RGBA", (VW, VH), (0, 0, 10, 255)); neg.putalpha(Image.fromarray((np.clip(dist * 2.0 - 0.3, 0, 1) * 230).astype(np.uint8))); im.alpha_composite(neg)
    j = Image.open(REC + "grimaldo-recorte.png").convert("RGBA"); j = j.crop(j.getbbox())
    alto = 1200; j = j.resize((round(j.width * alto / j.height), alto), Image.LANCZOS)
    if j.width > 1040: j = j.crop(((j.width - 1040) // 2, 0, (j.width + 1040) // 2, j.height))
    a = np.asarray(j.getchannel("A"), np.float32); n = 320; a[-n:] *= np.linspace(1, 0, n)[:, None]; j.putalpha(Image.fromarray(a.astype(np.uint8)))
    x0, y0 = (VW - j.width) // 2, 330
    ak = Image.new("L", (VW, VH), 0); ak.paste(j.getchannel("A"), (x0, y0))
    for col, bl in (((255, 40, 30), 45), ((255, 255, 255), 14)):
        g = Image.new("RGBA", (VW, VH), col + (0,)); g.putalpha(ak.filter(ImageFilter.GaussianBlur(bl)).point(lambda p: int(p * 0.8))); im.alpha_composite(g)
    im.alpha_composite(j, (x0, y0))
    # marcador arriba: escudos en la misma caja
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([110, 90, VW - 110, 300], 40, fill=(10, 12, 28, 225), outline=BLANCO, width=5)
    escudo_caja(im, PSV, 250, 195, 150, 170); escudo_caja(im, ATM, VW - 250, 195, 150, 170)
    d = ImageDraw.Draw(im); d.text((VW / 2, 195), "1-1", font=F(150), fill=BLANCO, anchor="mm")
    banda = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); ImageDraw.Draw(banda).rectangle([0, 1300, VW, VH], fill=(0, 0, 0, 180))
    im.alpha_composite(banda.filter(ImageFilter.GaussianBlur(40))); d = ImageDraw.Draw(im)
    borde(d, (VW / 2, 1430), "A UN PUNTO", F(132), AMARILLO, 14)
    borde(d, (VW / 2, 1600), "DEL ABISMO", F(138), BLANCO, 15)
    t = "EMPATE EN EL 85' 😳".replace(" 😳", ""); w = d.textlength(t, font=F(60))
    d.rounded_rectangle([VW / 2 - w / 2 - 34, 1720, VW / 2 + w / 2 + 34, 1825], 20, fill=ROJO)
    d.text((VW / 2, 1772), t, font=F(60), fill=BLANCO, anchor="mm")
    im.convert("RGB").save(OUT + "00_portada.jpg", quality=93)

def portada_usuario():
    """Portada del usuario (ChatGPT): solo se ponen los escudos reales en los círculos (PSV local a la izquierda)."""
    im = Image.open(OUT + "originales/portada_usuario.png").convert("RGBA").resize((VW, VH), Image.LANCZOS)
    for ruta, cx in ((PSV, 222), (ATM, 857)):
        g = Image.new("RGBA", (VW, VH), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([cx - 78, 255 - 78, cx + 78, 255 + 78], fill=(255, 255, 255, 70))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(18)))
        escudo_caja(im, ruta, cx, 255, 118, 128)   # misma caja para los dos
    im.convert("RGB").save(OUT + "00_portada.jpg", quality=93)

if __name__ == "__main__":
    # portada()   # la sustituye la portada del usuario
    portada_usuario(); p01_resultado(); p03_baena(); p05_stats(); p07_diez(); p08_tabla(); p09_pregunta()
