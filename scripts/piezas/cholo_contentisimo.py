"""Short: Simeone «contentísimo» tras el 1-1 en Eindhoven (rueda de prensa, 9 dic 2026). Portada y paneles."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image, ImageDraw
from paneles import F, base, borde, jugador, tarjetas, logo, REC, R, W, BLANCO, AMARILLO, ROJO, GRIS
import video_noticia as vn

OUT = R + "videos/imagenes/cholo-contentisimo/"; os.makedirs(OUT, exist_ok=True)
VW, VH = 1080, 1920

def portada_usuario():
    """Portada del usuario (ChatGPT) con el logo del canal (el oso) arriba a la izquierda."""
    im = Image.open(OUT + "originales/portada_usuario.png").convert("RGBA").resize((VW, VH), Image.LANCZOS)
    logo(im, 110, 40, 140)   # logo del canal, pequeño y sin texto (norma de portadas)
    im.convert("RGB").save(OUT + "00_portada.jpg", quality=93)

def cita(n, titulo, sub, lineas, amarillas=()):
    """Frase del Cholo en grande, con su foto a la derecha."""
    im, d = base(titulo, sub)
    jugador(im, REC + "simeone.png", 1530, 1000, (203, 53, 36))
    d = ImageDraw.Draw(im)
    tam = 112
    while max(d.textlength(l, font=F(tam)) for l in lineas) > 1000: tam -= 4
    y0 = 300 + (900 - len(lineas) * (tam + 26)) / 2
    for k, l in enumerate(lineas):
        borde(d, (620, y0 + k * (tam + 26) + tam / 2), l, F(tam), AMARILLO if k in amarillas else BLANCO, 10)
    im.convert("RGB").save(OUT + n + ".png")

def paneles():
    cita("01_contentisimo", "SIMEONE, TRAS EL 1-1", "Rueda de prensa en Eindhoven", ["«CONTENTO NO:", "¡ESTOY", "CONTENTÍSIMO!»"], (2,))
    cita("02_camino", "«EL CAMINO ES ESTE»", "Simeone no tiene dudas", ["«NO TENGO", "DUDA DE QUE", "EL CAMINO", "ES ESTE»"], (2, 3))
    im, d = base("SU ANÁLISIS", "Lo que vio el Cholo en Eindhoven")
    jugador(im, REC + "simeone.png", 1530, 1000, (203, 53, 36)); d = ImageDraw.Draw(im)
    tarjetas(d, 110, [("1", "Jugamos hacia delante"), ("2", "El PSV generó pocas ocasiones"), ("3", "Solo faltó contundencia")],
             ancho=1100, y0=380, alto=200, paso=250)
    im.convert("RGB").save(OUT + "03_analisis.png")
    cita("04_defensivo", "«HICIMOS UN GRAN PARTIDO»", "A los que dicen que fue defensivo", ["«TODOS HABRÁN", "DICHO QUE ERA", "DEFENSIVO…»"], (2,))
    im, d = base("SUS ELOGIOS", "Los señalados por Simeone")
    jugador(im, REC + "koke.png", 1660, 1000, (203, 53, 36)); d = ImageDraw.Draw(im)
    tarjetas(d, 110, [("", "Cardoso: «Presionó increíblemente bien»"), ("", "Koke"), ("", "Barrios, en la segunda parte"), ("", "Le Normand")],
             ancho=1150, y0=340, alto=180, paso=215)
    im.convert("RGB").save(OUT + "05_elogios.png")
    cita("06_correr", "MENSAJE AL VESTUARIO", "Simeone, a sus jugadores", ["«EL QUE QUIERA", "JUGAR, A CORRER", "COMO CORRIERON", "HOY»"], (1,))
    cita("07_prensa", "¡A LA PRENSA!", "La frase que más va a dar que hablar", ["«USTEDES SON", "ESPECIALISTAS", "EN OPINAR…»"], (1, 2))
    cita("09_pregunta", "¿Y TÚ QUÉ CREES?", "Déjalo en comentarios", ["¿TIENE RAZÓN", "EL CHOLO", "O VE OTRO", "PARTIDO?"], (1, 3))

if __name__ == "__main__":
    portada_usuario(); paneles()
