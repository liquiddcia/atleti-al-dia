"""Vídeo largo (horizontal, ~15 min): previa Rayo - Atlético (J18, 2 de enero de 2027, 14:00, Vallecas).
Datos: capturas del usuario (videos/imagenes/previa-rayo/originales/), noticias de Julián y bajas que pasó,
y resultados de diciembre ya contados en el canal. Sin rueda de prensa ni mercado (no estaban)."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image, ImageDraw, ImageFilter
from paneles import F, base, borde, jugador, logo, ATM, ESC, REC, R, W, H, ROJO, AMARILLO, BLANCO, GRIS, VERDE, CARD
from piezas.previa_valencia import escc, chip, sello
import piezas.simeone_15_largo as L

CARP = "videos/imagenes/previa-rayo-largo/"
OUT = R + CARP; os.makedirs(OUT, exist_ok=True)
L.OUT = OUT   # las plantillas del largo de Simeone guardan aquí
RAY = ESC + "rayo-vallecano.png"
SIM, JUL, CUTI, PUB, DAVID, KOKE, OBLAK, GRIMR, GIU, BARR, BAENA, SOR, LOOK, ARNAU = (REC + x + ".png" for x in (
    "simeone", "julian", "cuti", "pubill", "jonathan-david", "koke", "oblak", "grimaldo-recorte", "giuliano", "barrios", "baena", "sorloth", "lookman", "arnau"))
ajusta, txt, partido, lista = L.ajusta, L.txt, L.partido, L.lista


def benat():
    ruta = R + "videos/imagenes/previa-rayo/originales/benat_recorte.jpg"
    if not os.path.exists(ruta):
        Image.open(R + "videos/imagenes/previa-rayo/originales/benat_san_jose.jpg").crop((180, 90, 900, 650)).save(ruta, quality=95)
    return ruta


def foto(im, ruta, caja, rx=30):
    x0, y0, x1, y1 = caja; w, h = x1 - x0, y1 - y0
    f = Image.open(ruta).convert("RGB"); sc = max(w / f.width, h / f.height)
    f = f.resize((round(f.width * sc), round(f.height * sc)), Image.LANCZOS)
    f = f.crop(((f.width - w) // 2, (f.height - h) // 2, (f.width - w) // 2 + w, (f.height - h) // 2 + h)).convert("RGBA")
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], rx, fill=255)
    im.paste(f, (x0, y0), m); ImageDraw.Draw(im).rounded_rectangle([x0, y0, x1, y1], rx, outline=BLANCO, width=6)


def capitulo(clave, n, t):
    im, d = base(f"CAPÍTULO {n}", "Previa Rayo - Atlético")
    pal = t.split(); m = len(pal) // 2 if len(t) > 13 else len(pal)
    l1, l2 = " ".join(pal[:m]), " ".join(pal[m:])
    d.text((560, 400), f"{n:02d}", font=F(140), fill=ROJO, anchor="mm")
    borde(d, (560, 600), l1, ajusta(d, l1, 160, 880), BLANCO, 14)
    if l2: borde(d, (560, 790), l2, ajusta(d, l2, 160, 880), AMARILLO, 14)
    escc(im, RAY, 1330, 680, 330, 300); escc(im, ATM, 1690, 680, 330, 300)
    im.convert("RGB").save(OUT + clave + ".png")


def tabla(clave, filas, titulo, sub, marca):
    im, d = base(titulo, sub)
    n = len(filas); paso = min(200, 820 // n)
    for k, (pos, nom, ruta, pts) in enumerate(filas):
        y = 700 - (n - 1) * paso // 2 + k * paso; col = AMARILLO if nom == marca else BLANCO
        d.rounded_rectangle([200, y - paso // 2 + 14, 1720, y + paso // 2 - 14], 28, fill=CARD, outline=AMARILLO if nom == marca else CARD, width=6)
        d.text((290, y), f"{pos}º", font=F(80), fill=col, anchor="mm")
        if ruta: escc(im, ruta, 440, y, paso - 50, paso - 50); d = ImageDraw.Draw(im)
        d.text((540, y), nom, font=F(70), fill=col, anchor="lm"); d.text((1630, y), f"{pts}", font=F(90), fill=col, anchor="rm")
    im.convert("RGB").save(OUT + clave + ".png")


def forma(clave, titulo, sub, res, crest):
    """Últimos 5 resultados: (local, visitante, marcador, letra)."""
    im, d = base(titulo, sub)
    for k, (a, b, m, r) in enumerate(res):
        y = 360 + k * 170; col = {"V": VERDE, "E": AMARILLO, "D": ROJO}[r]
        d.rounded_rectangle([260, y - 70, 1660, y + 70], 24, fill=CARD)
        d.text((360, y), a, font=ajusta(d, a, 60, 480), fill=BLANCO, anchor="lm")
        d.text((960, y), m, font=F(80), fill=BLANCO, anchor="mm")
        d.text((1180, y), b, font=ajusta(d, b, 60, 380), fill=BLANCO, anchor="lm")
        d.ellipse([1580 - 50, y - 50, 1580 + 50, y + 50], fill=col); d.text((1580, y), r, font=F(60), fill=(20, 20, 30), anchor="mm")
    im.convert("RGB").save(OUT + clave + ".png")


def bajas(clave, titulo, sub, items, nota=None, notacol=VERDE):
    im, d = base(titulo, sub)
    n = len(items); paso = min(180, 820 // n)
    for k, (nom, t, pct, col) in enumerate(items):
        y = 700 - (n - 1) * paso // 2 + k * paso
        d.rounded_rectangle([200, y - paso // 2 + 12, 1720, y + paso // 2 - 12], 24, fill=CARD)
        d.text((260, y), nom, font=ajusta(d, nom, 70, 560), fill=BLANCO, anchor="lm")
        d.text((820, y), t, font=ajusta(d, t, 50, 440), fill=GRIS, anchor="lm")
        if pct is not None:
            d.rounded_rectangle([1300, y - 20, 1520, y + 20], 20, fill=(60, 66, 100))
            if pct: d.rounded_rectangle([1300, y - 20, 1300 + max(40, int(220 * pct / 100)), y + 20], 20, fill=col)
            d.text((1680, y), f"{pct} %", font=F(54), fill=col, anchor="rm")
        else:
            d.text((1660, y), "BAJA", font=F(60), fill=col, anchor="rm")
    if nota: chip(d, 960, 1170, nota, 54, notacol)
    im.convert("RGB").save(OUT + clave + ".png")


def once(clave, titulo, sub, lineas, sis):
    """lineas: de portero a delantero, cada una lista de nombres."""
    im, d = base(titulo, sub)
    d.rounded_rectangle([360, 290, 1560, 1170], 30, fill=(28, 92, 52), outline=BLANCO, width=6)
    d.line([(360, 730), (1560, 730)], fill=(200, 230, 210), width=4); d.ellipse([860, 630, 1060, 830], outline=(200, 230, 210), width=4)
    n = len(lineas)
    for k, fila in enumerate(lineas):
        y = 1100 - k * (760 // (n - 1))
        for j, nom in enumerate(fila):
            x = 360 + (j + 1) * 1200 // (len(fila) + 1)
            d.ellipse([x - 26, y - 70, x + 26, y - 18], fill=ROJO, outline=BLANCO, width=4)
            d.text((x, y + 10), nom, font=ajusta(d, nom, 42, 1100 // max(len(fila), 1) - 20), fill=BLANCO, anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0))
    chip(d, 1700, 330, sis, 50, ROJO)
    im.convert("RGB").save(OUT + clave + ".png")


def duelo(clave, titulo, sub, a, b, nota, pa=None, pb=None):
    im, d = base(titulo, sub)
    if pa: jugador(im, pa, 480, 820, ROJO)
    else: escc(im, RAY, 480, 700, 380, 340)
    if pb: jugador(im, pb, 1440, 820, ROJO)
    d = ImageDraw.Draw(im)
    borde(d, (480, 1120), a, ajusta(d, a, 90, 800), BLANCO, 10); borde(d, (1440, 1120), b, ajusta(d, b, 90, 800), AMARILLO, 10)
    borde(d, (960, 640), "VS", F(170), ROJO, 14)
    chip(d, 960, 380, nota, 54, ROJO)
    im.convert("RGB").save(OUT + clave + ".png")


def atributos(clave):
    im, d = base("CARA A CARA", "Valoración de las plantillas (sobre 100)")
    escc(im, RAY, 560, 400, 170, 160); escc(im, ATM, 1360, 400, 170, 160); d = ImageDraw.Draw(im)
    for k, (t, a, b) in enumerate((("RATING", 85, 91), ("ATAQUE", 72, 77), ("MEDIOCAMPO", 68, 76), ("DEFENSA", 71, 78), ("PORTEROS", 66, 81), ("PLANTILLA", 70, 78))):
        y = 560 + k * 105
        d.text((960, y), t, font=ajusta(d, t, 46, 220), fill=GRIS, anchor="mm")
        d.rounded_rectangle([860 - a * 5, y - 18, 820, y + 18], 14, fill=VERDE); d.text((860 - a * 5 - 20, y), str(a), font=F(50), fill=BLANCO, anchor="rm")
        d.rounded_rectangle([1100, y - 18, 1060 + b * 5, y + 18], 14, fill=(90, 150, 220)); d.text((1060 + b * 5 + 20, y), str(b), font=F(50), fill=BLANCO, anchor="lm")
    im.convert("RGB").save(OUT + clave + ".png")


def cifras(clave, titulo, sub, izq, der, etiqueta, nota=None):
    im, d = base(titulo, sub)
    escc(im, RAY, 480, 470, 300, 280); escc(im, ATM, 1440, 470, 300, 280); d = ImageDraw.Draw(im)
    borde(d, (480, 800), izq, ajusta(d, izq, 170, 780), BLANCO, 14); borde(d, (1440, 800), der, ajusta(d, der, 170, 780), AMARILLO, 14)
    d.text((960, 800), etiqueta, font=ajusta(d, etiqueta, 56, 360), fill=GRIS, anchor="mm")
    if nota: chip(d, 960, 1080, nota, 54, ROJO)
    im.convert("RGB").save(OUT + clave + ".png")


def goleadores(clave):
    im, d = base("LOS GOLEADORES", "Máximos anotadores en LaLiga")
    for c, (crest, filas, col) in enumerate(((RAY, [("Camello", 7), ("De Frutos", 5), ("Álvaro García", 4), ("Pedrosa", 2)], BLANCO),
                                             (ATM, [("Grimaldo", 8), ("Baena", 7), ("J. David", 5), ("Giuliano", 5)], AMARILLO))):
        x0 = 140 + c * 860
        escc(im, crest, x0 + 380, 380, 150, 140); d = ImageDraw.Draw(im)
        for k, (n, g) in enumerate(filas):
            y = 560 + k * 150
            d.rounded_rectangle([x0, y - 60, x0 + 780, y + 60], 22, fill=CARD)
            d.text((x0 + 40, y), n, font=F(62), fill=BLANCO, anchor="lm"); d.text((x0 + 740, y), str(g), font=F(80), fill=col, anchor="rm")
    im.convert("RGB").save(OUT + clave + ".png")


def calendario(clave):
    im, d = base("UN ENERO CARGADO", "Lo que viene")
    for k, (dia, ev, rival, sede) in enumerate((("SÁB 2 · 14:00", "LALIGA · J18", RAY, "VALLECAS"), ("MAR 5 · 21:00", "COPA DEL REY", None, "CERRO DEL ESPINO"))):
        y = 480 + k * 360
        d.rounded_rectangle([160, y - 140, 1760, y + 140], 34, fill=CARD, outline=ROJO if k == 0 else GRIS, width=6)
        d.text((240, y - 50), dia, font=F(70), fill=AMARILLO, anchor="lm"); d.text((240, y + 50), ev, font=F(56), fill=BLANCO, anchor="lm")
        if rival: escc(im, rival, 1150, y, 200, 190)
        else:
            d.ellipse([1050, y - 95, 1250, y + 95], fill=(40, 46, 80), outline=GRIS, width=6); d.text((1150, y), "MAJADAHONDA", font=F(26), fill=BLANCO, anchor="mm")
        d = ImageDraw.Draw(im); d.text((1680, y), sede, font=ajusta(d, sede, 50, 320), fill=GRIS, anchor="rm")
    im.convert("RGB").save(OUT + clave + ".png")


# ---------------- Guion ----------------
G = [
 ("01_gancho", [
  ("La última vez que el Atlético de Madrid fue a Vallecas, perdió tres a cero. Y este sábado vuelve.", "La última vez en Vallecas: 3-0"),
  ("Es el primer partido de dos mil veintisiete, el Atleti está a trece puntos del Barça, y vuelve Julián Álvarez.", "Primer partido de 2027 · vuelve Julián"),
  ("En esta previa te lo cuento todo: cómo llega el Atleti, el rival, las bajas, los onces probables, los duelos clave y mi pronóstico. Vamos allá.", "Previa completa: Rayo - Atlético"),
  ("Son diez capítulos, así que si quieres ir directo a una parte, tienes los capítulos en la descripción.", "10 capítulos")]),
 ("02_ficha", [
  ("Rayo Vallecano contra Atlético de Madrid, jornada dieciocho de LaLiga. Sábado dos de enero, a las dos de la tarde, en el Estadio de Vallecas.", "Sábado 2 de enero · 14:00 · Vallecas"),
  ("Lo podrás ver en DAZN. Y es el partido que abre la jornada y el año en LaLiga.", "Abre la jornada · DAZN"),
  ("El partido llega después del parón de Navidad, con los dos equipos descansados y con ganas de empezar el año con buen pie.", "Tras el parón de Navidad")]),
 ("03_capitulo1", [("Empezamos por la herida.", "Capítulo 1: la herida de Vallecas")]),
 ("04_tres_cero", [
  ("La última visita del Atleti a Vallecas terminó con un tres a cero para el Rayo. Un partido que muchos aficionados rojiblancos todavía no han olvidado.", "Rayo 3-0 Atlético"),
  ("Vallecas es un campo pequeño, con la grada encima del césped, y el Rayo siempre se transforma en casa. Para el Atleti, nunca es un partido fácil.", "Un campo pequeño y una grada encima"),
  ("Aquella tarde el Atleti no encontró la manera de frenar la intensidad del Rayo, y el equipo de Vallecas le pasó por encima.", "El Rayo pasó por encima"),
  ("Por eso este partido tiene algo de revancha. Los jugadores lo saben, y la afición, también.", "Algo de revancha")]),
 ("05_h2h", [
  ("Si miramos los últimos cinco enfrentamientos, el balance está muy igualado: dos victorias del Atleti, dos empates y una victoria del Rayo.", "Últimos 5: 2 V Atleti · 2 E · 1 V Rayo"),
  ("Además del tres a cero en Vallecas, hubo un tres a dos y un tres a cero para el Atleti, y un empate a uno.", "3-2 y 3-0 del Atleti · 1-1"),
  ("Es decir: el Atleti suele ganar a este Rayo, pero cuando pierde, pierde con dolor.", "Cuando pierde, duele"),
  ("Y en los partidos que ganó el Atleti, lo hizo con autoridad: un tres a dos y un tres a cero. Cuando el Atleti impone su ritmo, el Rayo sufre.", "Cuando el Atleti manda, el Rayo sufre")]),
 ("06_capitulo2", [("Segundo capítulo: cómo llega el Atleti.", "Capítulo 2: cómo llega el Atleti")]),
 ("07_tabla", [
  ("El Atleti cierra la primera vuelta tercero, con treinta y ocho puntos en dieciocho partidos.", "3º con 38 puntos"),
  ("El Barça es líder con cincuenta y uno, y el Madrid, segundo, con cuarenta y tres. El Atleti está a trece del primero y a cinco del segundo.", "A 13 del Barça · a 5 del Madrid"),
  ("Por detrás, la ventaja es cómoda: el Betis, cuarto, tiene treinta y uno, aunque con un partido menos.", "Betis 4º, a 7 puntos")]),
 ("08_balance", [
  ("Doce victorias, dos empates y cuatro derrotas. Treinta y nueve goles a favor y veintidós en contra.", "12 V · 2 E · 4 D · 39-22"),
  ("Números de equipo de Champions… pero no de equipo que pelea la Liga, porque el Barça va a un ritmo infernal.", "Números de Champions, no de Liga"),
  ("Para seguir peleando por la segunda plaza, el Atleti no puede permitirse más tropiezos como los de diciembre.", "Sin margen para tropiezos")]),
 ("09_diciembre", [
  ("Y diciembre fue una montaña rusa. Empezó con una victoria sufrida en Elche, dos a tres, con Julián decidiendo.", "Elche 2-3: Julián decide"),
  ("Luego llegó la derrota en el Camp Nou, dos a uno, que dejó la Liga muy lejos.", "Barça 2-1 Atleti"),
  ("Después, la locura del cinco a seis contra el Betis en el Metropolitano: once goles y una derrota que dolió muchísimo.", "Atleti 5-6 Betis"),
  ("Y un empate a dos en casa contra el Valencia, otra vez dejándose puntos en el Metropolitano.", "Atleti 2-2 Valencia")]),
 ("09b_defensa", [
  ("Y aquí está el gran problema del mes: en esos cuatro partidos, el Atleti encajó doce goles. Dos en Elche, dos en el Camp Nou, seis contra el Betis y dos contra el Valencia.", "12 goles encajados en 4 partidos"),
  ("Un equipo de Simeone, famoso por su defensa, recibiendo tres goles por partido. Eso no se veía desde hace mucho tiempo.", "Tres goles por partido"),
  ("En Vigo, al menos, el equipo volvió a dejar la portería a cero, con Oblak salvando el empate con una mano de las suyas. Esa es la línea que tiene que seguir en Vallecas.", "En Vigo, portería a cero")]),
 ("10_cierre_ano", [
  ("Pero el año terminó bien. En la Copa, cero a cinco en Arosa, con cuatro goles de Arnau en veinticuatro minutos.", "Copa: Arosa 0-5 · póker de Arnau"),
  ("Y en Liga, cero a dos en Balaídos contra el Celta, con goles de Llorente y Hancko. Aunque Simeone avisó: «cero tranquilidad».", "Celta 0-2 · «cero tranquilidad»")]),
 ("11_racha", [
  ("Hay un dato que ilusiona: el Atleti lleva catorce partidos seguidos marcando. Su récord en esta estadística es de treinta y dos.", "14 partidos seguidos marcando"),
  ("Con Julián de vuelta, la idea es que esa racha siga creciendo en Vallecas.", "Y vuelve Julián")]),
 ("11b_juego", [
  ("¿Y qué se juega el Atleti el sábado? La Liga está muy lejos, a trece puntos. Pero la segunda plaza, no: el Madrid está a cinco.", "El Madrid, a 5 puntos"),
  ("Y por detrás, el Betis está a siete, con un partido menos. Ganar en Vallecas es seguir mirando hacia arriba y no hacia abajo.", "El Betis, a 7"),
  ("Un tropiezo, en cambio, abriría otra vez el debate sobre el equipo y sobre Simeone, a seis meses de que termine su contrato.", "Un tropiezo reabre el debate")]),
 ("11c_cholo", [
  ("Y el mensaje de Simeone tras Vigo fue claro. Después de ganar, dijo que la victoria no le daba ninguna tranquilidad. Cero.", "Simeone: «cero tranquilidad»"),
  ("También explicó por qué David y Kang-In empezaron en el banquillo: quería tener delanteros de recambio, porque Julián no estaba.", "David y Kang-In, de recambio"),
  ("Y tuvo elogios para dos jugadores: Barrios, al que ve a un nivel superior, y Arnau, que según él sigue en crecimiento.", "Barrios y Arnau, elogiados"),
  ("Arnau, por cierto, fue titular en Vigo y viene de marcar cuatro goles en Copa. Con Julián de vuelta, le tocará pelear por minutos.", "Arnau, a pelear por minutos")]),
 ("12_capitulo3", [("Tercer capítulo: el rival.", "Capítulo 3: el Rayo")]),
 ("13_rayo_tabla", [
  ("El Rayo es undécimo, con veintiún puntos en diecisiete partidos. Está en mitad de la tabla, empatado a puntos con el Espanyol y el Racing.", "Rayo 11º · 21 puntos"),
  ("Seis victorias, tres empates y ocho derrotas. Veintiún goles a favor y treinta y dos en contra.", "6 V · 3 E · 8 D · 21-32"),
  ("Treinta y dos goles encajados en diecisiete partidos: casi dos por partido. Es una de las defensas más castigadas de la categoría.", "Casi 2 goles encajados por partido")]),
 ("14_benat", [
  ("En el banquillo está Beñat San José, que llegó en junio. Su Rayo es un equipo intenso, que presiona y que en casa compite contra cualquiera.", "Beñat San José, desde junio"),
  ("Juega con un cuatro, dos, tres, uno, con dos mediocentros por delante de la defensa y tres jugadores muy rápidos detrás del delantero.", "Sistema: 4-2-3-1"),
  ("En el centro del campo manda el capitán, Óscar Valentín, junto a Unai López. Y por delante, la creatividad de Isi Palazón.", "Valentín, Unai e Isi")]),
 ("15_rayo_forma", [
  ("En sus últimos cinco partidos de Liga, el Rayo ha ganado tres y perdido dos.", "Últimos 5: 3 V · 2 D"),
  ("Ganó al Betis fuera, uno a cero, y al Levante en casa, dos a uno. Pero luego encajó un cero a cinco en casa contra el Athletic.", "0-1 al Betis · 2-1 al Levante · 0-5 del Athletic"),
  ("Perdió dos a cero en Villarreal y cerró el año ganando al Málaga, tres a dos.", "Villarreal 2-0 · Rayo 3-2 Málaga"),
  ("En casa, el Rayo ha sido capaz de lo mejor y de lo peor: ganó al Levante y al Málaga, pero el Athletic le hizo cinco. Es un equipo irregular, y eso el Atleti tiene que aprovecharlo.", "Irregular en casa")]),
 ("16_goleadores", [
  ("Su gran amenaza es Sergio Camello, con siete goles. Detrás, Jorge de Frutos con cinco y Álvaro García con cuatro.", "Camello 7 · De Frutos 5 · Á. García 4"),
  ("Ojo especialmente a Camello, porque es un viejo conocido: se formó en la cantera del Atleti, y siempre tiene un plus de motivación contra su antiguo club.", "Camello, ex canterano rojiblanco")]),
 ("16b_camello", [
  ("Siete goles en Liga, rápido, listo en el área y con muchas ganas de demostrar que el Atleti se equivocó al dejarle ir.", "Ganas de revancha"),
  ("Si el Atleti le deja espacios a la espalda de los centrales, Camello los va a aprovechar.", "Peligro a la espalda")]),
 ("16c_goleadores", [
  ("En el Atleti, ojo al dato: Grimaldo aparece con ocho participaciones de gol, por delante de Baena, con siete, y de Jonathan David y Giuliano, con cinco.", "Atleti: Grimaldo 8 · Baena 7 · David y Giuliano 5")]),
 ("17_rayo_bajas", [
  ("El Rayo también tiene problemas. Lejeune, su central, arrastra una lesión muscular, aunque está cerca de volver.", "Lejeune, casi recuperado"),
  ("Batalla tiene una fractura en la pierna, y Raúl de Tomás y Luiz Felipe, con una lesión de cruzado, están descartados.", "Batalla, RDT y Luiz Felipe, fuera")]),
 ("18_capitulo4", [("Cuarto capítulo: la gran noticia.", "Capítulo 4: vuelve Julián")]),
 ("19_julian", [
  ("Julián Álvarez se perdió los tres últimos partidos del año por un golpe. Desde el lunes ya entrena con el grupo.", "Tres partidos fuera · ya entrena"),
  ("Y todo indica que será titular en Vallecas. Es la referencia ofensiva del equipo, y con él el Atleti es otro.", "Apunta a titular"),
  ("La duda es quién le acompañará arriba: Kang-In Lee, que fue titular en Vigo, o Jonathan David, que suma cinco goles en Liga.", "¿Kang-In o Jonathan David?"),
  ("Julián aporta goles, pero también presión: es el primero en morder la salida del rival. Y contra un Rayo que quiere jugar desde atrás, eso puede ser decisivo.", "Goles y presión"),
  ("Kang-In da más control y último pase; David, más presencia en el área. Simeone elegirá según cómo quiera atacar el partido.", "Kang-In, control · David, área")]),
 ("20_capitulo5", [("Quinto capítulo: la enfermería.", "Capítulo 5: las bajas")]),
 ("21_bajas", [
  ("Hjulmand, con una lesión en el muslo, es baja segura para el sábado.", "Hjulmand: baja segura"),
  ("Sørloth, con una lesión muscular, y Lookman, también lesionado, están en la recta final de su recuperación, pero lo normal es que no lleguen.", "Sørloth y Lookman, en la recta final"),
  ("Y Baena, con una lesión de ingle desde el partido contra el PSV, ya trabaja con balón y a alta intensidad. Está cerca, pero es duda.", "Baena: cerca, pero duda"),
  ("Sin Hjulmand ni Baena, el centro del campo vuelve a depender de Koke, Johnny Cardoso y Barrios, que llevan muchos minutos encima.", "Koke, Johnny y Barrios, con muchos minutos")]),
 ("22_hancko", [
  ("La gran duda atrás es David Hancko. Arrastra molestias desde el partido de Vigo y no se ha entrenado con el grupo.", "Hancko, tocado desde Vigo"),
  ("Si llega, jugará de central izquierdo junto a Cuti Romero. Si no, el elegido sería Marc Pubill.", "Si no llega: Pubill junto a Cuti"),
  ("La buena noticia es Musso, que ya se ha recuperado de su proceso febril.", "Musso, recuperado")]),
 ("23_apercibidos", [
  ("Y ojo a las tarjetas: Johnny Cardoso y Baena están apercibidos. Una amarilla más y se pierden el siguiente partido de Liga.", "Apercibidos: Johnny y Baena"),
  ("Con un enero tan cargado, Simeone tendrá que gestionar muy bien esos minutos.", "Gestión de minutos")]),
 ("24_capitulo6", [("Sexto capítulo: los onces probables.", "Capítulo 6: los onces")]),
 ("25_once_atleti", [
  ("El once probable del Atleti: Oblak en la portería.", "Oblak"),
  ("En defensa, Llorente, Cuti Romero, Hancko o Pubill, y Grimaldo.", "Llorente · Cuti · Hancko/Pubill · Grimaldo"),
  ("En el centro del campo, Giuliano, Johnny Cardoso, Koke y Barrios.", "Giuliano · Johnny · Koke · Barrios"),
  ("Y arriba, Julián Álvarez con Kang-In Lee o Jonathan David.", "Julián + Kang-In o David")]),
 ("26b_plan", [
  ("El plan del Cholo debería ser parecido al de Vigo: un cuatro, cuatro, dos muy junto, con Giuliano y Barrios cerrando por fuera y ayudando a los laterales.", "4-4-2 muy junto"),
  ("La idea es aguantar el empuje inicial del Rayo, robar en el medio y salir rápido, buscando a Julián a la espalda de los centrales.", "Robar y salir rápido"),
  ("Y en las jugadas a balón parado, el Atleti tiene mucho que ganar: Hancko ya marcó en Vigo, solo en el segundo palo.", "El balón parado")]),
 ("26_once_rayo", [
  ("Y el once probable del Rayo, con su último once como referencia: Audero en la portería.", "Audero"),
  ("Ratiu, Mujaid, Pathé Ciss y Adrià Pedrosa en defensa. Unai López y Óscar Valentín, el capitán, en el doble pivote.", "Ratiu · Mujaid · Ciss · Pedrosa · Unai · Valentín"),
  ("Y por delante, De Frutos, Isi Palazón y Álvaro García, por detrás de Camello.", "De Frutos · Isi · Á. García · Camello")]),
 ("27_capitulo7", [("Séptimo capítulo: los duelos que deciden el partido.", "Capítulo 7: los duelos clave")]),
 ("28_duelo1", [
  ("Primer duelo: Camello contra Cuti Romero. El delantero del Rayo es rápido y busca mucho el espacio. Cuti tendrá que estar muy atento a las espaldas.", "Camello vs Cuti Romero"),
  ("Además, Camello conoce bien a este Atleti y no le va a faltar motivación. Es el duelo más personal del partido.", "El duelo más personal")]),
 ("29_duelo2", [
  ("Segundo duelo, por la banda: De Frutos contra Grimaldo. Si el lateral del Atleti sube mucho, el Rayo puede hacer daño a la contra por ahí.", "De Frutos vs Grimaldo"),
  ("Pero Grimaldo es también una de las armas ofensivas del Atleti. Su pie izquierdo puede romper el partido.", "El pie izquierdo de Grimaldo")]),
 ("30_duelo3", [
  ("Tercer duelo: Isi Palazón contra Koke. Isi es el que piensa en el Rayo, y Koke tendrá que cerrarle las líneas de pase.", "Isi Palazón vs Koke"),
  ("Si el Atleti gana la batalla del centro del campo, el Rayo se quedará sin balón y sin ideas. Si la pierde, sufrirá mucho.", "Quien gane el medio, gana el partido")]),
 ("31_duelo4", [
  ("Y el cuarto: Julián contra la defensa del Rayo, que ha encajado treinta y dos goles en diecisiete partidos. Si el Atleti marca pronto, el partido cambia por completo.", "Julián vs una defensa con 32 goles encajados"),
  ("Y ojo, porque el Rayo ya demostró este año que, cuando se le pierde la cara al partido, se puede derrumbar, como en aquel cero a cinco contra el Athletic.", "El 0-5 del Athletic")]),
 ("32_capitulo8", [("Octavo capítulo: las cifras.", "Capítulo 8: cara a cara en números")]),
 ("33_valor", [
  ("La diferencia de plantillas es enorme: la del Rayo vale ciento ochenta y cinco millones y medio. La del Atleti, setecientos treinta y seis.", "185,5 M€ vs 736,8 M€"),
  ("Cuatro veces más. Pero en Vallecas eso nunca ha sido garantía de nada.", "Cuatro veces más"),
  ("El Rayo vive de su intensidad, de su afición y de su campo. Y eso, muchas veces, compensa cualquier diferencia de dinero.", "Intensidad, afición y campo")]),
 ("34_goles", [
  ("En goles, el Atleti marca dos coma once por partido y el Rayo, uno coma dieciocho.", "Goles por partido: 2,11 vs 1,18"),
  ("El Atleti marca casi el doble. Si hace su partido, debería tener más ocasiones. La clave será convertirlas.", "El doble de gol")]),
 ("35_atributos", [
  ("Y en la valoración de las plantillas, el Atleti gana en todo: noventa y uno contra ochenta y cinco de nota general.", "Rating: 91 vs 85"),
  ("Donde más diferencia hay es en la portería: ochenta y uno contra sesenta y seis. Y eso, en un partido igualado, se llama Oblak.", "Porteros: 81 vs 66 · Oblak"),
  ("Pero la plantilla del Rayo puntúa setenta y el Atleti setenta y ocho: la distancia existe, pero no es tan grande como dice el dinero.", "Plantilla: 78 vs 70")]),
 ("36_capitulo9", [("Noveno capítulo: lo que viene después.", "Capítulo 9: el calendario")]),
 ("37_calendario", [
  ("Y es que el partido de Vallecas es solo el principio. El martes cinco, a las nueve de la noche, el Atleti juega la Copa contra el Rayo Majadahonda.", "Martes 5 · 21:00 · Copa"),
  ("Será en el Cerro del Espino, y no en el Metropolitano, como bromeó el club majariego el día de los Inocentes.", "En el Cerro del Espino"),
  ("Con la Liga a trece puntos, la Copa gana mucho peso. Por eso Simeone tendrá que repartir esfuerzos.", "La Copa gana peso"),
  ("Así que no sería raro ver alguna rotación en Copa, pensando en mantener a los titulares frescos para la Liga.", "Rotaciones en Copa"),
  ("Después de eliminar al Arosa en dieciseisavos con aquel cero a cinco, el Majadahonda es el siguiente paso para soñar con la Copa.", "Tras el Arosa, el Majadahonda")]),
 ("38_capitulo10", [("Y décimo capítulo: las claves y mi pronóstico.", "Capítulo 10: claves y pronóstico")]),
 ("39_claves", [
  ("Clave número uno: aguantar los primeros veinte minutos. En Vallecas, el Rayo sale a morder, y la grada empuja muchísimo.", "1. Aguantar el arranque"),
  ("Si el Atleti sobrevive a ese arranque sin encajar, el partido empezará a ponerse de su lado.", "Sobrevivir al arranque"),
  ("Clave número dos: Julián. Si está fino, el Atleti tiene gol en cualquier momento.", "2. Julián"),
  ("Pero viene de tres partidos fuera, así que habrá que ver si aguanta los noventa minutos o si Simeone le dosifica.", "¿Noventa minutos?"),
  ("Clave número tres: no regalar nada atrás, sobre todo si Hancko no llega.", "3. Solidez atrás"),
  ("Después de doce goles encajados en cuatro partidos de diciembre, la defensa tiene que volver a ser la de siempre.", "Volver a ser la defensa de siempre"),
  ("Y clave número cuatro: la cabeza. Después de un diciembre así, el Atleti necesita empezar el año con una victoria.", "4. La cabeza")]),
 ("40_pronostico", [
  ("Mi pronóstico: partido muy duro, con el Rayo apretando al principio, pero con un Atleti que, con Julián, debería ganar. Uno a dos.", "Pronóstico: Rayo 1-2 Atleti"),
  ("Pero cuidado: la última vez que fuimos a Vallecas también éramos favoritos.", "Cuidado: la última vez también éramos favoritos"),
  ("Creo que el Atleti marcará, porque lleva catorce partidos seguidos haciéndolo y el Rayo encaja casi dos por partido. La duda es si sabrá no recibir.", "Marcará… ¿y no recibirá?"),
  ("Si el Rayo marca primero, el partido se le puede hacer muy largo al Atleti. Si marca el Atleti, el Rayo tendrá que abrirse, y ahí Julián y Giuliano pueden hacer mucho daño.", "Quien marque primero…"),
  ("En cualquier caso, es un partido para ganar. Y para empezar dos mil veintisiete demostrando que diciembre fue solo un bache.", "Que diciembre sea un bache")]),
 ("41_pregunta", [
  ("Y ahora te toca a ti: ¿cuál es tu resultado para el Rayo - Atlético? ¿Se venga el Atleti en Vallecas?", "¿Tu resultado?"),
  ("Déjamelo en los comentarios, dale a me gusta si te ha servido la previa y suscríbete a Diario Colchonero para no perderte nada del Atleti.", "Te leo en comentarios"),
  ("Nos vemos en el post partido. ¡Aúpa Atleti!", "¡Aúpa Atleti!"),
  ("Y si quieres el análisis del partido, el sábado por la tarde tendrás el post partido aquí, en el canal.", "El sábado, el post partido")]),
]


def paneles():
    txt("01_gancho", "RAYO - ATLÉTICO", "Jornada 18 · LaLiga", "VALLECAS", "LA ÚLTIMA VEZ: 3-0", "Previa completa", persona=SIM)
    partido("02_ficha", "LA FICHA", "Jornada 18 · LaLiga", "RAYO VALLECANO", "ATLÉTICO", "14:00", "SÁBADO 2 DE ENERO · VALLECAS", "DAZN")
    caps = {"03_capitulo1": "LA HERIDA DE VALLECAS", "06_capitulo2": "CÓMO LLEGA EL ATLETI", "12_capitulo3": "EL RIVAL",
            "18_capitulo4": "VUELVE JULIÁN", "20_capitulo5": "LA ENFERMERÍA", "24_capitulo6": "LOS ONCES PROBABLES",
            "27_capitulo7": "LOS DUELOS CLAVE", "32_capitulo8": "CARA A CARA EN NÚMEROS", "36_capitulo9": "LO QUE VIENE",
            "38_capitulo10": "CLAVES Y PRONÓSTICO"}
    for i, (k, t) in enumerate(caps.items(), 1): capitulo(k, i, t)
    partido("04_tres_cero", "LA ÚLTIMA VEZ EN VALLECAS", "Rayo - Atlético", "RAYO VALLECANO", "ATLÉTICO", "3-0", "ESTADIO DE VALLECAS", "Un campo que nunca es fácil", "DERROTA")
    lista("05_h2h", "LOS ÚLTIMOS 5", "Rayo 1 V · 2 E · 2 V Atleti", ["Rayo 3-0 Atlético", "Atlético 3-2 Rayo", "Atlético 1-1 Rayo", "Atlético 3-0 Rayo", "Balance: 2 V Atleti · 2 E · 1 V Rayo"])
    tabla("07_tabla", [(1, "BARCELONA", ESC + "barcelona.png", 51), (2, "REAL MADRID", ESC + "real-madrid.png", 43), (3, "ATLÉTICO", ATM, 38), (4, "BETIS", ESC + "betis.png", 31)],
          "LA CLASIFICACIÓN", "LaLiga, antes de la jornada 18", "ATLÉTICO")
    lista("08_balance", "EL BALANCE DEL ATLETI", "18 partidos de Liga", ["12 victorias", "2 empates", "4 derrotas", "39 goles a favor · 22 en contra"], "38")
    forma("09_diciembre", "DICIEMBRE, MONTAÑA RUSA", "Los últimos partidos de Liga",
          [("Elche", "Atlético", "2-3", "V"), ("Barcelona", "Atlético", "2-1", "D"), ("Atlético", "Betis", "5-6", "D"), ("Atlético", "Valencia", "2-2", "E"), ("Celta", "Atlético", "0-2", "V")], ATM)
    partido("10_cierre_ano", "CIERRE DE AÑO", "Copa y Liga", "CELTA", "ATLÉTICO", "0-2", "BALAÍDOS", "Y en Copa: Arosa 0-5, póker de Arnau")
    txt("11_racha", "EL DATO", "Partidos seguidos marcando", "14", "PARTIDOS MARCANDO", "Récord: 32", persona=JUL)
    tabla("13_rayo_tabla", [(10, "ESPANYOL", None, 21), (11, "RAYO VALLECANO", RAY, 21), (12, "RACING", None, 21)], "EL RAYO EN LA TABLA", "6 V · 3 E · 8 D · 21-32", "RAYO VALLECANO")
    im, d = base("EL ENTRENADOR", "Rayo Vallecano")
    foto(im, benat(), (110, 300, 860, 1060)); d = ImageDraw.Draw(im)
    d.text((485, 1130), "Beñat San José", font=F(60), fill=BLANCO, anchor="mm")
    borde(d, (1350, 520), "DESDE JUNIO", ajusta(d, "DESDE JUNIO", 130, 900), BLANCO, 12)
    borde(d, (1350, 720), "4-2-3-1", F(150), AMARILLO, 12); chip(d, 1350, 920, "Intensidad y presión", 56, ROJO)
    im.convert("RGB").save(OUT + "14_benat.png")
    forma("15_rayo_forma", "ASÍ LLEGA EL RAYO", "Sus últimos partidos de Liga",
          [("Betis", "Rayo", "0-1", "V"), ("Rayo", "Levante", "2-1", "V"), ("Rayo", "Athletic", "0-5", "D"), ("Villarreal", "Rayo", "2-0", "D"), ("Rayo", "Málaga", "3-2", "V")], RAY)
    goleadores("16_goleadores"); goleadores("16c_goleadores")
    bajas("17_rayo_bajas", "LAS BAJAS DEL RAYO", "Enfermería rival", [("LEJEUNE", "Lesión muscular", 84, VERDE), ("BATALLA", "Fractura en la pierna", 9, ROJO),
          ("RAÚL DE TOMÁS", "Problemas físicos", 0, ROJO), ("LUIZ FELIPE", "Ligamento cruzado", 0, ROJO)], "% = recuperación", GRIS)
    txt("19_julian", "VUELVE JULIÁN", "Tres partidos fuera por un golpe", "VUELVE", "JULIÁN ÁLVAREZ", "¿Con Kang-In o con David?", persona=JUL)
    bajas("21_bajas", "LA ENFERMERÍA DEL ATLETI", "% = recuperación", [("HJULMAND", "Muslo · baja segura", 38, ROJO), ("SØRLOTH", "Lesión muscular", 11, ROJO),
          ("LOOKMAN", "Lesión", None, AMARILLO), ("BAENA", "Ingle", 62, AMARILLO)], "Musso, recuperado", VERDE)
    im, d = base("LA DUDA ATRÁS", "Hancko, tocado desde Vigo · 87 %")
    jugador(im, CUTI, 1250, 860, ROJO); jugador(im, PUB, 1650, 860, ROJO); d = ImageDraw.Draw(im)
    borde(d, (560, 500), "¿HANCKO?", ajusta(d, "¿HANCKO?", 190, 880), BLANCO, 14)
    borde(d, (560, 720), "SI NO LLEGA, PUBILL", ajusta(d, "SI NO LLEGA, PUBILL", 100, 900), AMARILLO, 10)
    chip(d, 560, 920, "Junto a Cuti Romero", 56, ROJO)
    im.convert("RGB").save(OUT + "22_hancko.png")
    txt("23_apercibidos", "OJO A LAS TARJETAS", "A una amarilla de la sanción", "JOHNNY", "Y BAENA", "Apercibidos", persona=None, sello_t="APERCIBIDOS")
    once("25_once_atleti", "ONCE PROBABLE DEL ATLETI", "4-4-2", [["Oblak"], ["Grimaldo", "Hancko/Pubill", "Cuti", "Llorente"],
         ["Barrios", "Koke", "Johnny", "Giuliano"], ["Julián", "Kang-In/David"]], "4-4-2")
    once("26_once_rayo", "ONCE PROBABLE DEL RAYO", "Según su último once", [["Audero"], ["Pedrosa", "Ciss", "Mujaid", "Ratiu"],
         ["Unai López", "Valentín"], ["Á. García", "Isi", "De Frutos"], ["Camello"]], "4-2-3-1")
    duelo("28_duelo1", "DUELO 1", "Velocidad contra contundencia", "CAMELLO", "CUTI ROMERO", "7 goles en Liga", None, CUTI)
    duelo("29_duelo2", "DUELO 2", "La banda izquierda del Atleti", "DE FRUTOS", "GRIMALDO", "5 goles · 8 participaciones", None, GRIMR)
    duelo("30_duelo3", "DUELO 3", "El cerebro contra el capitán", "ISI PALAZÓN", "KOKE", "La batalla del medio", None, KOKE)
    duelo("31_duelo4", "DUELO 4", "El gol contra la defensa", "DEFENSA DEL RAYO", "JULIÁN", "32 goles encajados en 17", None, JUL)
    cifras("33_valor", "VALOR DE LAS PLANTILLAS", "En millones de euros", "185,5", "736,8", "M€", "Cuatro veces más")
    cifras("34_goles", "GOLES POR PARTIDO", "En LaLiga", "1,18", "2,11", "G/P")
    atributos("35_atributos")
    calendario("37_calendario")
    lista("39_claves", "LAS 4 CLAVES", "Para ganar en Vallecas", ["1. Aguantar el arranque", "2. Julián", "3. Solidez atrás", "4. La cabeza"])
    partido("40_pronostico", "MI PRONÓSTICO", "Sábado 2 de enero · 14:00", "RAYO VALLECANO", "ATLÉTICO", "1-2", "VALLECAS", "Partido duro, pero con Julián")
    txt("09b_defensa", "EL PROBLEMA", "Goles encajados en diciembre (Liga)", "12 GOLES", "EN 4 PARTIDOS", "Elche 2 · Barça 2 · Betis 6 · Valencia 2", persona=OBLAK)
    tabla("11b_juego", [(2, "REAL MADRID", ESC + "real-madrid.png", 43), (3, "ATLÉTICO", ATM, 38), (4, "BETIS", ESC + "betis.png", 31)],
          "LO QUE SE JUEGA EL ATLETI", "La segunda plaza y la Champions", "ATLÉTICO")
    txt("16b_camello", "OJO A CAMELLO", "Delantero del Rayo", "CAMELLO", "CANTERANO ROJIBLANCO", "7 goles en Liga", persona=None)
    txt("26b_plan", "EL PLAN DEL CHOLO", "Cómo puede plantear el partido", "4-4-2", "JULIÁN + UNO", "Giuliano y Barrios por fuera", persona=SIM)
    txt("11c_cholo", "LO ÚLTIMO DEL CHOLO", "Tras ganar en Vigo", "«CERO", "TRANQUILIDAD»", "Barrios, «a un nivel superior»", persona=SIM)
    txt("41_pregunta", "TU TURNO", "Te leo en comentarios", "¿TU", "RESULTADO?", "¿Venganza en Vallecas?", persona=SIM)


def portada_usuario():
    """Miniatura que mandó el usuario + escudos (Rayo primero, local) del mismo tamaño + logo."""
    im = Image.open(OUT + "originales/portada_usuario.png").convert("RGBA").resize((1920, 1080), Image.LANCZOS)
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).rounded_rectangle([70, 895, 510, 1065], 40, fill=(0, 0, 0, 150))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(12)))
    escc(im, RAY, 180, 980, 150, 150); escc(im, ATM, 400, 980, 150, 150)
    logo(im, 110, 40, 140)
    im.convert("RGB").save(OUT + "00_portada_horizontal.jpg", quality=94)


def guardar_json():
    frases, pan = [], []
    for clave, fr in G:
        frases += [{"hablado": h, "subtitulo": s} for h, s in fr]
        pan.append({"ruta": CARP + clave + ".png", "completa": True, "frases": len(fr)})
    j = {"titular": ["¿VENGANZA", "EN VALLECAS?"], "frases": frases,
         "imagen": {"tipo": "foto", "grande": True, "ruta": CARP + "01_gancho.png"},
         "suscribete": "medio", "hueco": 0.35, "velocidad": "-2%", "plato": {"paneles": pan},
         "portada_horizontal": CARP + "00_portada_horizontal.jpg"}
    json.dump(j, open(R + "videos/3-previas/previa-rayo-largo.json", "w"), ensure_ascii=False, indent=2)
    print(len(frases), "frases,", sum(len(f["hablado"].split()) for f in frases), "palabras,", len(pan), "paneles")


if __name__ == "__main__":
    portada_usuario(); paneles(); guardar_json()
