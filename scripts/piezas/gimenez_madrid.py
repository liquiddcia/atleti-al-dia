"""Short: Giménez (Depor) «El Real Madrid es el más grande del fútbol mundial». Paneles (la portada sale de gimenez_portada.py)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import ImageDraw
from paneles import F, base, borde, jugador, tarjetas, REC, R, BLANCO, AMARILLO

OUT = R + "videos/imagenes/gimenez-madrid/"; os.makedirs(OUT, exist_ok=True)
FOTO = REC + "gimenez-depor.png"
GLOW = (203, 53, 36)

def con_foto(titulo, sub):
    im, d = base(titulo, sub)
    jugador(im, FOTO, 1580, 900, GLOW)
    return im, ImageDraw.Draw(im)

def cita(n, titulo, sub, lineas, amarillas=()):
    im, d = con_foto(titulo, sub)
    tam = 112
    while max(d.textlength(l, font=F(tam)) for l in lineas) > 1000: tam -= 4
    y0 = 300 + (900 - len(lineas) * (tam + 26)) / 2
    for k, l in enumerate(lineas):
        borde(d, (620, y0 + k * (tam + 26) + tam / 2), l, F(tam), AMARILLO if k in amarillas else BLANCO, 10)
    im.convert("RGB").save(OUT + n + ".png")

def lista(n, titulo, sub, filas):
    im, d = con_foto(titulo, sub)
    tarjetas(d, 110, filas, ancho=1080, y0=400, alto=200, paso=250)
    im.convert("RGB").save(OUT + n + ".png")

if __name__ == "__main__":
    cita("01_grande", "JOSEMA GIMÉNEZ", "13 temporadas en el Atleti", ["«EL REAL MADRID", "ES EL MÁS", "GRANDE DEL", "FÚTBOL MUNDIAL»"], (1, 2))
    lista("02_depor", "AHORA, EN EL DEPOR", "Antes de jugar contra el Madrid", [("13", "Temporadas en el Atleti"), ("20", "De diciembre: Depor - Madrid")])
    cita("03_clase", "«CLASE MUNDIAL»", "Giménez, sobre el Madrid", ["«TIENE", "JUGADORES DE", "CLASE", "MUNDIAL»"], (2, 3))
    cita("04_mejores", "Y FUE MÁS ALLÁ", "«Hay que ser realista»", ["«A NIVEL", "INDIVIDUAL", "SON MEJORES", "QUE NOSOTROS»"], (2, 3))
    lista("05_plan", "SU PLAN", "Para hacer daño al Madrid", [("1", "No desesperarse"), ("2", "Estar ordenados"), ("3", "Defender bien")])
    cita("06_veloces", "«MUY VELOCES»", "Lo que más teme del Madrid", ["«CON ESPACIOS", "SON MUY", "BUENOS»"], (1, 2))
    cita("07_metropolitano", "EN EL METROPOLITANO…", "No va a gustar nada", ["13 AÑOS", "DEFENDIENDO", "LA ROJIBLANCA…"], (0,))
    cita("08_pregunta", "¿Y TÚ QUÉ CREES?", "Déjalo en comentarios", ["¿TE HA DOLIDO", "O ES SOLO", "REALISMO?"], (2,))
