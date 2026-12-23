"""Vídeo largo (horizontal, ~15 min): 15 años de Simeone en el Atlético.
Genera los paneles en videos/imagenes/simeone-15-largo/ y el json videos/1-noticias-diarias/simeone-15-anos-largo.json.
Datos: oficiales del club a 23/12/2026 (825 partidos, 485 V, 172 E, 168 D, 8 títulos), derbis a sept. 2026
(51: 15 V, 17 E, 19 D; 54,9 % de derbis perdidos antes de él, 37,2 % con él), contrato hasta el 30/06/2027,
Atleti 3º con 38 puntos al cerrar 2026. El resto, historia conocida del club."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
from paneles import F, base, borde, jugador, logo, ATM, ESC, REC, R, W, H, ROJO, AMARILLO, BLANCO, GRIS, VERDE, CARD
from piezas.previa_valencia import escc, chip, sello

CARP = "videos/imagenes/simeone-15-largo/"
OUT = R + CARP; os.makedirs(OUT, exist_ok=True)
SIM, LUIS, KOKE, OBLAK, JULIAN = (REC + x + ".png" for x in ("simeone", "luis-aragones", "koke", "oblak", "julian"))


def ajusta(d, t, tam, ancho):
    while d.textlength(t, font=F(tam)) > ancho: tam -= 2
    return F(tam)


def club(im, cx, cy, nombre, alto=300):
    """Escudo si lo tenemos; si no, un disco con el nombre (misma caja para los dos lados)."""
    ruta = {"ATLÉTICO": ATM}.get(nombre) or ESC + nombre.lower().replace(" ", "-").replace("é", "e").replace("á", "a") + ".png"
    if os.path.exists(ruta):
        escc(im, ruta, cx, cy, alto, alto); return
    d = ImageDraw.Draw(im); r = alto // 2
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=CARD, outline=GRIS, width=8)
    d.text((cx, cy), nombre, font=ajusta(d, nombre, 70, alto - 50), fill=BLANCO, anchor="mm")


def txt(clave, titulo, sub, l1, l2=None, nota=None, persona=SIM, col2=AMARILLO, sello_t=None):
    im, d = base(titulo, sub)
    if persona: jugador(im, persona, 1450, 900, ROJO)
    d = ImageDraw.Draw(im); ancho = 1000 if persona else 1700; cx = 620 if persona else W // 2
    y = 500 if l2 else 600
    borde(d, (cx, y), l1, ajusta(d, l1, 200, ancho), BLANCO, 14)
    if l2: borde(d, (cx, 710), l2, ajusta(d, l2, 130, ancho), col2, 12)
    if nota: chip(d, cx, 930, nota, 54, ROJO)
    if sello_t: sello(im, cx, 1120, sello_t, 60, -5)
    im.convert("RGB").save(OUT + clave + ".png")


def partido(clave, titulo, sub, local, visit, marcador, lugar, nota=None, sello_t=None):
    im, d = base(titulo, sub)
    d.rounded_rectangle([110, 300, 1810, 1060], 40, fill=CARD)
    club(im, 450, 600, local); club(im, 1470, 600, visit); d = ImageDraw.Draw(im)
    borde(d, (960, 600), marcador, ajusta(d, marcador, 210, 560), BLANCO, 14)
    d.text((450, 820), local, font=ajusta(d, local, 64, 520), fill=GRIS, anchor="mm")
    d.text((1470, 820), visit, font=ajusta(d, visit, 64, 520), fill=GRIS, anchor="mm")
    d.text((960, 950), lugar, font=ajusta(d, lugar, 70, 1500), fill=AMARILLO, anchor="mm")
    if nota: chip(d, 960, 1150, nota, 54, ROJO)
    if sello_t: sello(im, 960, 380, sello_t, 60, -4)
    im.convert("RGB").save(OUT + clave + ".png")


def lista(clave, titulo, sub, items, grande=None, col=AMARILLO):
    im, d = base(titulo, sub)
    x0 = 720 if grande else 260
    if grande: borde(d, (360, 700), grande, ajusta(d, grande, 520, 600), col, 18)
    n = len(items); paso = min(170, 800 // n)
    for k, it in enumerate(items):
        y = 700 - (n - 1) * paso // 2 + k * paso
        d.rounded_rectangle([x0, y - paso // 2 + 12, 1800, y + paso // 2 - 12], 24, fill=CARD)
        d.text((x0 + 50, y), it, font=ajusta(d, it, 62, 1800 - x0 - 100), fill=BLANCO, anchor="lm")
    im.convert("RGB").save(OUT + clave + ".png")


def numeros(clave):
    im, d = base("15 AÑOS EN NÚMEROS", "Partidos oficiales a 23 de diciembre de 2026")
    d.rounded_rectangle([140, 330, 1780, 640], 34, fill=CARD, outline=AMARILLO, width=6)
    d.text((560, 485), "825", font=F(230), fill=AMARILLO, anchor="mm"); d.text((1250, 485), "PARTIDOS", font=F(130), fill=BLANCO, anchor="mm")
    for k, (v, t, col) in enumerate((("485", "victorias", VERDE), ("172", "empates", GRIS), ("168", "derrotas", ROJO))):
        cx = 400 + k * 560
        d.rounded_rectangle([cx - 250, 720, cx + 250, 1100], 30, fill=CARD, outline=col, width=6)
        d.text((cx, 870), v, font=F(170), fill=BLANCO, anchor="mm"); d.text((cx, 1020), t, font=F(60, False), fill=col if col != GRIS else BLANCO, anchor="mm")
    im.convert("RGB").save(OUT + clave + ".png")


def porcentaje(clave, titulo, sub, valor, texto, col=VERDE):
    im, d = base(titulo, sub)
    cx, cy, r = 620, 700, 330
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(60, 66, 100), width=60)
    d.arc([cx - r, cy - r, cx + r, cy + r], -90, -90 + 360 * valor / 100, fill=col, width=60)
    d.text((cx, cy), texto, font=F(120), fill=BLANCO, anchor="mm")
    jugador(im, SIM, 1450, 900, ROJO)
    im.convert("RGB").save(OUT + clave + ".png")


def derbis(clave):
    im, d = base("LOS DERBIS DEL CHOLO", "51 contra el Real Madrid (hasta septiembre de 2026)")
    club(im, 330, 520, "ATLÉTICO", 300); club(im, 330, 900, "REAL MADRID", 300); d = ImageDraw.Draw(im)
    for k, (v, t, col) in enumerate((("15", "victorias", VERDE), ("17", "empates", GRIS), ("19", "derrotas", ROJO))):
        cx = 800 + k * 380
        d.rounded_rectangle([cx - 170, 400, cx + 170, 760], 30, fill=CARD, outline=col, width=6)
        d.text((cx, 550), v, font=F(170), fill=BLANCO, anchor="mm"); d.text((cx, 700), t, font=F(50, False), fill=BLANCO, anchor="mm")
    d.text((1180, 880), "Derbis perdidos:", font=F(60), fill=GRIS, anchor="mm")
    d.text((1180, 1000), "54,9 %  →  37,2 %", font=F(100), fill=AMARILLO, anchor="mm")
    d.text((1180, 1100), "antes de él  ·  con él", font=F(48, False), fill=BLANCO, anchor="mm")
    im.convert("RGB").save(OUT + clave + ".png")


def balanza(clave):
    im, d = base("¿RENOVAR O CERRAR EL CICLO?", "El gran debate")
    for k, (t, col, its) in enumerate((("A FAVOR", VERDE, ["Experiencia", "Vestuario con él", "Nadie conoce mejor el club"]),
                                       ("EN CONTRA", ROJO, ["15 años desgastan", "Hacen falta ideas nuevas", "Salir por la puerta grande"]))):
        x0 = 120 + k * 880
        d.rounded_rectangle([x0, 320, x0 + 800, 1140], 34, fill=CARD, outline=col, width=8)
        d.text((x0 + 400, 420), t, font=F(100), fill=col, anchor="mm")
        for j, it in enumerate(its):
            d.text((x0 + 400, 620 + j * 170), it, font=ajusta(d, it, 66, 720), fill=BLANCO, anchor="mm")
    im.convert("RGB").save(OUT + clave + ".png")


# ---------------- Guion: (panel, [(hablado, subtítulo), ...]) ----------------
G = [
 ("01_gancho", [
  ("Hoy, veintitrés de diciembre, Diego Pablo Simeone cumple quince años como entrenador del Atlético de Madrid.", "Simeone cumple 15 años en el Atleti"),
  ("Quince años, ochocientos veinticinco partidos, ocho títulos… y un contrato que se termina dentro de seis meses.", "825 partidos · 8 títulos · contrato hasta 2027"),
  ("En este vídeo repasamos toda la era del Cholo: cómo llegó, cada título, las noches que dolieron, los números que lo convierten en leyenda… y la gran pregunta: ¿debe seguir?", "La era del Cholo, de principio a fin")]),
 ("02_capitulo1", [
  ("Empezamos por el principio. Para entender lo que significan estos quince años, hay que volver a diciembre de dos mil once.", "Capítulo 1: el Atleti que encontró")]),
 ("03_albacete", [
  ("Aquel Atleti estaba en mitad de la tabla, lejos de los puestos europeos, y acababa de caer eliminado de la Copa del Rey contra el Albacete, que entonces jugaba en Segunda B.", "Eliminados por el Albacete"),
  ("La grada estaba harta. Los años anteriores habían sido de cambios de entrenador, de proyectos que no terminaban de arrancar y de mucha frustración.", "Una grada harta"),
  ("El club destituyó a Gregorio Manzano y decidió llamar a alguien que conocía muy bien la casa.", "Fuera Manzano")]),
 ("04_jugador", [
  ("Porque el Cholo ya había sido rojiblanco. Como jugador llegó en mil novecientos noventa y cuatro y fue una pieza clave del doblete de mil novecientos noventa y seis, la Liga y la Copa.", "Jugador del doblete del 96"),
  ("Después pasó por el Inter y por la Lazio, fue capitán de Argentina, con más de cien partidos con la selección, y volvió al Atleti como futbolista en dos mil tres.", "Inter, Lazio, Argentina… y vuelta en 2003"),
  ("La afición nunca le olvidó. Era uno de los suyos.", "Uno de los suyos")]),
 ("05_llegada", [
  ("Como entrenador venía de Argentina, donde había sido campeón con Estudiantes y con River, y de una etapa corta en Italia, en el Catania.", "Campeón con Estudiantes y River"),
  ("Y el veintitrés de diciembre de dos mil once se sentó por primera vez en el banquillo del Atlético.", "23-12-2011: llega el Cholo"),
  ("Desde el primer día dejó clara su idea: trabajo, intensidad, compromiso… y una frase que se convirtió en el lema de toda una época: partido a partido.", "«Partido a partido»")]),
 ("06_capitulo2", [
  ("Y lo increíble es lo rápido que cambió todo.", "Capítulo 2: los primeros títulos")]),
 ("07_bucarest", [
  ("Solo cinco meses después de llegar, el Atleti jugó la final de la Europa League en Bucarest, contra el Athletic de Bielsa.", "Final de Bucarest, mayo de 2012"),
  ("Fue un baile. Tres a cero, con dos goles de Falcao y otro de Diego. El primer título del Cholo como entrenador rojiblanco.", "3-0: doblete de Falcao y gol de Diego")]),
 ("07b_costa", [
  ("Y aquel verano el Cholo empezó a construir algo más. Courtois seguía cedido en la portería, Godín se asentaba en el centro de la defensa, y un delantero que casi nadie conocía, Diego Costa, empezaba a asomar.", "Courtois, Godín y Diego Costa"),
  ("Koke, un chico de la cantera, se convertía en el motor del equipo. Muchos de los nombres de la gran época ya estaban ahí.", "Koke, de la cantera al motor")]),
 ("08_monaco", [
  ("En agosto de ese mismo año, la Supercopa de Europa en Mónaco contra el Chelsea, que acababa de ganar la Champions.", "Supercopa de Europa en Mónaco"),
  ("Cuatro a uno, con un hat-trick de Falcao en la primera parte. En ocho meses, Simeone ya había levantado dos títulos europeos.", "4-1 y hat-trick de Falcao")]),
 ("09_maldicion", [
  ("Pero quedaba una herida abierta. El Atleti llevaba catorce años sin ganarle al Real Madrid. Catorce años de derbis perdidos o empatados.", "14 años sin ganar al Madrid")]),
 ("10_copa", [
  ("Hasta el diecisiete de mayo de dos mil trece. Final de la Copa del Rey, en el Bernabéu.", "Final de Copa en el Bernabéu"),
  ("Adelanta Cristiano, empata Diego Costa y en la prórroga, un cabezazo de Miranda le da la Copa al Atleti. Uno a dos.", "Miranda, en la prórroga: 1-2"),
  ("Campeones en casa del eterno rival. Se acababa la maldición, y el Atleti empezaba a creerse capaz de todo.", "Se acaba la maldición")]),
 ("11_capitulo3", [
  ("Y entonces llegó la temporada más increíble de la historia moderna del club. La dos mil trece, dos mil catorce.", "Capítulo 3: la temporada de los sueños")]),
 ("12_plantilla", [
  ("Falcao se había marchado, pero apareció la mejor versión de Diego Costa. Y detrás, un bloque de hierro.", "Diego Costa toma el relevo"),
  ("Courtois en la portería; Juanfran, Miranda, Godín y Filipe atrás; Gabi, Tiago, Koke, Arda Turan… Un equipo que corría, peleaba y no regalaba nada.", "Un bloque de hierro"),
  ("Con un presupuesto muy inferior, aquel Atleti le plantó cara al Barça y al Madrid en la Liga hasta la última jornada.", "Contra Barça y Madrid hasta el final")]),
 ("13_campnou", [
  ("Diecisiete de mayo de dos mil catorce, Camp Nou. El Atleti necesitaba no perder para ser campeón.", "17 de mayo de 2014, Camp Nou"),
  ("Marcó Alexis y el estadio se vino arriba. Pero en la segunda parte, córner, y Godín de cabeza. Uno a uno.", "Godín, de cabeza: 1-1"),
  ("El Atlético de Madrid, campeón de Liga dieciocho años después. En el estadio del Barça. Con el Cholo en el banquillo.", "Campeones de Liga 18 años después")]),
 ("14_camino_lisboa", [
  ("Y esa misma temporada, en la Champions, el equipo fue eliminando rivales: el Milan en octavos, el Barça en cuartos…", "Champions 2014: Milan y Barça fuera"),
  ("Contra el Barça, en la vuelta en el Calderón, bastó un gol de Koke en los primeros minutos para tumbar al equipo de Messi, Neymar e Iniesta.", "Koke tumba al Barça"),
  ("Y en semifinales, el Chelsea de Mourinho en Stamford Bridge: uno a tres, con goles de Adrián, Diego Costa y Arda. El Atleti, en la final.", "1-3 en Stamford Bridge")]),
 ("15_lisboa", [
  ("Veinticuatro de mayo de dos mil catorce, Lisboa. Final de la Champions contra el Real Madrid.", "Final de Lisboa"),
  ("Godín adelantó al Atleti en la primera parte, y el equipo aguantó… hasta el minuto noventa y tres. Córner y cabezazo de Ramos.", "Ramos, en el 93"),
  ("En la prórroga, con las piernas destrozadas, el Madrid acabó ganando uno a cuatro.", "1-4 en la prórroga"),
  ("Fue la noche más dura de la era Simeone. Pero también la prueba de que el Atleti ya competía con los más grandes de Europa.", "La noche más dura")]),
 ("16_supercopa14", [
  ("La revancha llegó solo tres meses después. Supercopa de España contra el Madrid: empate en el Bernabéu y uno a cero en el Calderón, con gol de Mandzukic.", "Supercopa de España 2014: Mandzukic"),
  ("Era el tercer título contra el eterno rival en poco más de un año.", "Otro título ante el Madrid")]),
 ("17_torres", [
  ("En enero de dos mil quince, además, volvió a casa Fernando Torres, el niño, que cerraba así el círculo con el club de su vida.", "Vuelve Fernando Torres")]),
 ("18_capitulo4", [
  ("Pero la Champions seguía ahí, como una cuenta pendiente.", "Capítulo 4: Milán, la segunda espina")]),
 ("19_camino_milan", [
  ("Primero, en octavos, contra el PSV: dos empates a cero y una tanda de penaltis eterna, que terminó ocho a siete. El último lo marcó Juanfran.", "Octavos 2016: el PSV, en los penaltis"),
  ("En la temporada dos mil quince, dos mil dieciséis, el Atleti volvió a hacer un camino brutal. En cuartos eliminó al Barça, con un doblete de Griezmann en el Calderón.", "Cuartos 2016: fuera el Barça"),
  ("Y en semifinales, al Bayern de Guardiola, con aquel golazo de Saúl en la ida. Otra final de Champions.", "Semis 2016: fuera el Bayern")]),
 ("20_milan", [
  ("Veintiocho de mayo de dos mil dieciséis, San Siro. Otra vez el Real Madrid en la final.", "Final de Milán"),
  ("Marcó Ramos, Griezmann falló un penalti y Carrasco empató en la segunda parte. Uno a uno y a los penaltis.", "Carrasco empata: 1-1"),
  ("El lanzamiento de Juanfran dio en el palo, y el Madrid volvió a ganar. Segunda final perdida contra el mismo rival en tres años.", "Penaltis: el palo de Juanfran"),
  ("Esas dos finales son la gran espina de la era Simeone. Lo único que le falta.", "La gran espina")]),
 ("20b_calderon", [
  ("Un año después, en dos mil diecisiete, el Madrid volvió a cruzarse en semifinales. El Atleti perdió tres a cero en el Bernabéu y ganó dos a uno en la vuelta, en la última gran noche europea del Calderón.", "Semifinal 2017: adiós europeo al Calderón"),
  ("Y en mayo de ese año, el último partido oficial en el viejo estadio: tres a uno al Athletic, con dos goles de Fernando Torres. Una despedida a lo grande.", "Último partido en el Calderón")]),
 ("21_capitulo5", [
  ("Después llegó una etapa de cambios.", "Capítulo 5: casa nueva, más títulos")]),
 ("22_metropolitano", [
  ("En dos mil diecisiete, el Atleti se despidió del Calderón y se mudó al Metropolitano. Un estadio nuevo para un club que, con el Cholo, había cambiado de dimensión.", "2017: del Calderón al Metropolitano"),
  ("Ese mismo verano el club tenía una sanción que le impedía inscribir fichajes, y aun así el equipo siguió compitiendo.", "Sanción sin fichajes")]),
 ("23_lyon", [
  ("La temporada dos mil diecisiete, dos mil dieciocho empezó con un golpe: el Atleti quedó tercero en su grupo de Champions, por detrás del Chelsea y la Roma, y cayó a la Europa League.", "De la Champions a la Europa League"),
  ("Y el Cholo convirtió ese palo en una oportunidad. En mayo de dos mil dieciocho, otra final europea. Europa League en Lyon contra el Marsella.", "Final de Lyon, mayo de 2018"),
  ("Tres a cero, con dos goles de Griezmann y otro de Gabi, el capitán. Segunda Europa League para el Cholo.", "3-0: Griezmann y Gabi")]),
 ("24_tallin", [
  ("Ese verano, en Tallin, la Supercopa de Europa. Otra vez el Real Madrid.", "Supercopa de Europa en Tallin"),
  ("Cuatro a dos en la prórroga, con doblete de Diego Costa, que había vuelto al club, y goles de Saúl y Koke. El Atleti, otra vez supercampeón de Europa.", "4-2 en la prórroga")]),
 ("25_juventus", [
  ("No todo fueron alegrías. En la Champions de dos mil diecinueve, el Atleti ganó dos a cero a la Juventus en la ida… y en Turín, un hat-trick de Cristiano lo dejó fuera.", "La remontada de Turín"),
  ("Ese verano se marchó Griezmann al Barça, y llegó João Félix, el fichaje más caro de la historia del club.", "Se va Griezmann, llega João Félix")]),
 ("26_capitulo6", [
  ("Y cuando muchos pensaban que el ciclo estaba agotado, el Cholo volvió a sorprender.", "Capítulo 6: Anfield y la segunda Liga")]),
 ("27_anfield", [
  ("Marzo de dos mil veinte. Octavos de la Champions en Anfield, contra el Liverpool, el vigente campeón de Europa.", "Anfield, marzo de 2020"),
  ("Dos goles de Marcos Llorente en la prórroga y otro de Morata al final. Dos a tres, y el campeón, eliminado.", "Llorente y Morata: 2-3"),
  ("Una de las noches europeas más recordadas de todo el ciclo.", "Una noche histórica"),
  ("Días después, el fútbol se paró por la pandemia. Cuando volvió, en agosto, la Champions se jugó en Lisboa a partido único, y el Leipzig eliminó al Atleti en cuartos.", "Pandemia y caída ante el Leipzig")]),
 ("28_suarez", [
  ("La temporada siguiente llegó Luis Suárez, que salía del Barça, y con sus goles el Atleti volvió a pelear la Liga.", "Llega Luis Suárez"),
  ("El uruguayo marcó veintiún goles en Liga, y junto a Marcos Llorente, que vivió la mejor temporada de su carrera, llevó al equipo a dominar el campeonato durante meses.", "21 goles de Suárez y un Llorente estelar"),
  ("Pero en la segunda vuelta el equipo se encogió, el Madrid y el Barça se acercaron, y todo se decidió en la última jornada.", "Todo, a la última jornada")]),
 ("29_valladolid", [
  ("Última jornada, en Valladolid. El Atleti perdía, pero marcaron Correa y Suárez. Uno a dos.", "Valladolid 1-2: Correa y Suárez"),
  ("El Atlético de Madrid, campeón de Liga. La segunda del Cholo, siete años después de la del Camp Nou.", "Segunda Liga del Cholo")]),
 ("30_capitulo7", [
  ("Desde entonces, la etapa ha sido más irregular.", "Capítulo 7: la etapa reciente")]),
 ("31_reciente", [
  ("En dos mil veintiuno volvió Griezmann. En dos mil veintidós, el Manchester City de Guardiola eliminó al Atleti en cuartos de la Champions.", "2022: fuera ante el City"),
  ("La temporada siguiente fue de las peores de la era: último de grupo en la Champions y fuera de Europa antes de Navidad.", "2022-23: fuera de Europa"),
  ("Pero el equipo se levantó. En dos mil veinticuatro eliminó al Inter en los penaltis en el Metropolitano y llegó a cuartos, donde cayó contra el Borussia Dortmund.", "2024: fuera el Inter, cae ante el Dortmund"),
  ("En noviembre de dos mil veintitrés, el Cholo renovó hasta junio de dos mil veintisiete. Y el club siguió apostando fuerte por él.", "Renovación de 2023: hasta 2027")]),
 ("32_julian", [
  ("En el verano de dos mil veinticuatro llegó Julián Álvarez, uno de los mejores delanteros del mundo, en una de las mayores apuestas de la historia del club.", "2024: llega Julián"),
  ("Con él llegaron también Sorloth, Le Normand y Gallagher. Un mercado enorme para darle al Cholo una plantilla capaz de pelear por todo.", "Sorloth, Le Normand y Gallagher"),
  ("Y en la Champions de dos mil veinticinco, el Madrid volvió a cruzarse: eliminación en los penaltis, con aquel penalti de Julián anulado por el doble toque.", "2025: el doble toque de Julián")]),
 ("33_hoy", [
  ("Hoy, Koke y Oblak siguen siendo los símbolos de un vestuario que ha cambiado casi por completo.", "Koke y Oblak, los símbolos"),
  ("Y el Atleti cierra dos mil veintiséis en la tercera plaza, con treinta y ocho puntos, después de ganar cero a dos en Balaídos.", "Cierra 2026: 3º con 38 puntos")]),
 ("34_capitulo8", [
  ("Vamos ahora con los números. Porque los números de Simeone son de leyenda.", "Capítulo 8: los números")]),
 ("35_numeros", [
  ("Ochocientos veinticinco partidos oficiales dirigiendo al Atlético de Madrid.", "825 partidos oficiales"),
  ("Cuatrocientas ochenta y cinco victorias, ciento setenta y dos empates y ciento sesenta y ocho derrotas.", "485 V · 172 E · 168 D")]),
 ("36_porcentaje", [
  ("Eso es un cincuenta y ocho coma ocho por ciento de victorias. Casi seis de cada diez partidos, ganados, durante quince años.", "58,8 % de victorias")]),
 ("37_titulos", [
  ("Ocho títulos: dos Ligas, una Copa del Rey, dos Europa League, dos Supercopas de Europa y una Supercopa de España.", "8 títulos"),
  ("Y dos finales de Champions, las de Lisboa y Milán.", "+ 2 finales de Champions")]),
 ("37b_longevo", [
  ("Y hay otro dato que lo dice todo: en el fútbol de hoy, donde los entrenadores duran uno o dos años, Simeone lleva quince en el mismo banquillo.", "15 años en el mismo banquillo"),
  ("Es el entrenador con más tiempo en el cargo de las grandes ligas de Europa. Ha visto pasar a decenas de entrenadores en el Madrid y en el Barça mientras él seguía aquí.", "El más longevo de las grandes ligas")]),
 ("38_luis", [
  ("Es el entrenador con más partidos y con más victorias de toda la historia del Atlético. Por delante del mismísimo Luis Aragonés.", "Nº 1 de la historia: supera a Luis"),
  ("Luis fue el sabio de Hortaleza, el entrenador de la Liga del setenta y siete y de la Eurocopa con España. El Cholo es el que convirtió al Atleti en un fijo de la élite europea.", "Luis y el Cholo")]),
 ("39_derbis", [
  ("¿Y los derbis? Hasta septiembre, cincuenta y uno contra el Real Madrid: quince victorias, diecisiete empates y diecinueve derrotas.", "51 derbis: 15 V · 17 E · 19 D"),
  ("Puede parecer poco, pero antes de su llegada el Atleti perdía casi el cincuenta y cinco por ciento de los derbis. Con él, el treinta y siete.", "Derbis perdidos: del 54,9 % al 37,2 %"),
  ("Y el último, en septiembre, fue victoria rojiblanca: dos a uno.", "Último derbi: 2-1")]),
 ("40_capitulo9", [
  ("Pero el legado del Cholo no se mide solo en números.", "Capítulo 9: el legado")]),
 ("41_nombres", [
  ("Se mide en nombres. Falcao, Diego Costa, Godín, Griezmann, Oblak, Koke, Gabi, Juanfran, Filipe, Saúl… Jugadores que con él vivieron su mejor versión.", "Los nombres de una era"),
  ("Oblak, por ejemplo, ganó varios Zamoras detrás de una de las defensas más difíciles de superar de Europa.", "Oblak y sus Zamoras"),
  ("Koke, con el Cholo, se convirtió en el jugador con más partidos de la historia del club. Y Griezmann, en el máximo goleador de la historia rojiblanca.", "Koke y Griezmann, récords del club"),
  ("Dos récords históricos que nacieron, crecieron y se rompieron bajo la misma mano: la del Cholo.", "Récords bajo la mano del Cholo")]),
 ("42_estilo", [
  ("Se mide en una forma de jugar: orden, sacrificio, intensidad, saber sufrir. Durante años, marcarle un gol al Atleti era casi imposible.", "Orden, sacrificio y saber sufrir"),
  ("Y se mide en frases que ya son del club: «partido a partido», o «si se cree y se trabaja, se puede».", "«Si se cree y se trabaja, se puede»"),
  ("Pero sobre todo, en algo que no sale en ninguna estadística: el Atleti dejó de ser un equipo que sufría para convertirse en un equipo que competía siempre.", "De sufrir a competir siempre")]),
 ("43_capitulo10", [
  ("Y ahora, la gran pregunta.", "Capítulo 10: ¿y ahora qué?")]),
 ("44_desgaste", [
  ("Porque quince años también desgastan.", "15 años desgastan"),
  ("Hay aficionados que creen que el mensaje ya no llega como antes, que el equipo ha perdido su identidad y que en las grandes noches de Europa falta un paso más.", "Las críticas"),
  ("Y hay otros que lo tienen clarísimo: sin el Cholo, el Atleti no estaría donde está hoy.", "Los que lo defienden")]),
 ("45_contrato", [
  ("Su contrato termina el treinta de junio de dos mil veintisiete. Y a día de hoy, no hay renovación.", "Contrato hasta el 30-06-2027"),
  ("Mateu Alemany lo resumió así: «Es la pregunta del año; la del año pasado era Julián».", "Alemany: «la pregunta del año»"),
  ("El club dice que se resolverá con naturalidad, cuando las dos partes lo vean claro. Y Simeone, de momento, solo habla del próximo partido.", "Sin prisa por ninguna parte")]),
 ("45b_futuro", [
  ("Además, el Atleti vive un momento de cambios en los despachos, y el proyecto deportivo de los próximos años depende en buena parte de lo que se decida con el entrenador.", "Un proyecto que depende de él"),
  ("Si se queda, el club tendrá que darle una plantilla para volver a ganar títulos. Y si se va, habrá que buscar a alguien capaz de sustituir a una leyenda. Ninguna de las dos cosas es fácil.", "Seguir o buscar relevo: nada fácil")]),
 ("46_balanza", [
  ("A favor de renovar: su experiencia, un vestuario que le sigue y que nadie conoce el club como él.", "A favor"),
  ("En contra: quince años es muchísimo tiempo, quizá el equipo necesita ideas nuevas… y quizá sea el momento de cerrar el ciclo por la puerta grande.", "En contra"),
  ("Quedan seis meses de temporada, y lo que pase en ellos puede decidir el futuro del entrenador más importante de la historia del club.", "Seis meses decisivos")]),
 ("47_pregunta", [
  ("Así que te lo pregunto a ti: después de quince años, ¿renovarías a Simeone o crees que ha llegado el momento de cambiar?", "¿Renovarías al Cholo?"),
  ("Déjamelo en los comentarios, dale a me gusta si te ha gustado el repaso, y suscríbete a Diario Colchonero para no perderte nada del Atleti.", "Te leo en comentarios"),
  ("Gracias, Cholo, por estos quince años. Y gracias a ti por verlo. ¡Aúpa Atleti!", "Gracias, Cholo")]),
]


def capitulo(clave, n, t, sub):
    im, d = base(f"CAPÍTULO {n}", sub)
    pal = t.split(); m = len(pal) // 2 if len(t) > 13 else len(pal)
    l1, l2 = " ".join(pal[:m]), " ".join(pal[m:])
    borde(d, (620, 600), l1, ajusta(d, l1, 160, 1000), BLANCO, 14)
    if l2: borde(d, (620, 790), l2, ajusta(d, l2, 160, 1000), AMARILLO, 14)
    jugador(im, SIM, 1450, 900, ROJO)
    d = ImageDraw.Draw(im); d.text((620, 400), f"{n:02d}", font=F(140), fill=ROJO, anchor="mm")
    im.convert("RGB").save(OUT + clave + ".png")


def paneles():
    txt("01_gancho", "SIMEONE, 15 AÑOS", "23-12-2011 · 23-12-2026", "15 AÑOS", "825 PARTIDOS · 8 TÍTULOS", "Contrato hasta junio de 2027")
    caps = {"02_capitulo1": (1, "EL ATLETI QUE ENCONTRÓ"), "06_capitulo2": (2, "LOS PRIMEROS TÍTULOS"), "11_capitulo3": (3, "LA TEMPORADA DE LOS SUEÑOS"),
            "18_capitulo4": (4, "MILÁN, LA SEGUNDA ESPINA"), "21_capitulo5": (5, "CASA NUEVA, MÁS TÍTULOS"), "26_capitulo6": (6, "ANFIELD Y LA SEGUNDA LIGA"),
            "30_capitulo7": (7, "LA ETAPA RECIENTE"), "34_capitulo8": (8, "LOS NÚMEROS"), "40_capitulo9": (9, "EL LEGADO"), "43_capitulo10": (10, "¿Y AHORA QUÉ?")}
    for k, (n, t) in caps.items(): capitulo(k, n, t, "15 años de Simeone")
    partido("03_albacete", "DICIEMBRE DE 2011", "Copa del Rey", "ALBACETE", "ATLÉTICO", "ELIMINADO", "Contra un Segunda B", "Fuera Manzano")
    txt("04_jugador", "ROJIBLANCO DE ANTES", "Simeone, jugador del Atlético", "1994", "DOBLETE DEL 96", "Liga y Copa · volvió en 2003")
    txt("05_llegada", "EL DÍA QUE LLEGÓ", "Campeón con Estudiantes y River", "23·12·2011", "«PARTIDO A PARTIDO»", "Llega el Cholo")
    partido("07_bucarest", "PRIMER TÍTULO", "Final de la Europa League · mayo de 2012", "ATLÉTICO", "ATHLETIC", "3-0", "BUCAREST", "Falcao (2) y Diego", "CAMPEONES")
    partido("08_monaco", "SUPERCOPA DE EUROPA", "Agosto de 2012", "ATLÉTICO", "CHELSEA", "4-1", "MÓNACO", "Hat-trick de Falcao", "CAMPEONES")
    txt("09_maldicion", "LA MALDICIÓN", "Sin ganar al Real Madrid", "14 AÑOS", "SIN GANAR AL MADRID", None)
    partido("10_copa", "FINAL DE COPA", "17 de mayo de 2013 · prórroga", "REAL MADRID", "ATLÉTICO", "1-2", "SANTIAGO BERNABÉU", "Diego Costa y Miranda", "CAMPEONES")
    lista("12_plantilla", "EL BLOQUE DE 2014", "Una plantilla de hierro", ["Courtois", "Juanfran · Miranda · Godín · Filipe", "Gabi · Tiago · Koke · Arda", "Diego Costa · Villa"])
    partido("13_campnou", "LA LIGA DE 2014", "17 de mayo de 2014 · última jornada", "BARCELONA", "ATLÉTICO", "1-1", "CAMP NOU", "Godín, de cabeza", "CAMPEONES")
    partido("14_camino_lisboa", "CAMINO A LISBOA", "Semifinal de la Champions 2014", "CHELSEA", "ATLÉTICO", "1-3", "STAMFORD BRIDGE", "Adrián, Diego Costa y Arda")
    partido("15_lisboa", "FINAL DE LISBOA", "24 de mayo de 2014 · prórroga", "ATLÉTICO", "REAL MADRID", "1-4", "ESTADIO DA LUZ", "Ramos, en el 93", "FINAL PERDIDA")
    partido("16_supercopa14", "SUPERCOPA DE ESPAÑA", "Agosto de 2014 · vuelta", "ATLÉTICO", "REAL MADRID", "1-0", "VICENTE CALDERÓN", "Gol de Mandzukic", "CAMPEONES")
    txt("17_torres", "VUELVE EL NIÑO", "Enero de 2015", "TORRES", "VUELVE A CASA", None, persona=None)
    partido("19_camino_milan", "CAMINO A MILÁN", "Champions 2016: PSV, Barça y Bayern", "BARCELONA", "BAYERN", "FUERA", "Cuartos y semifinales", "PSV, en los penaltis · Griezmann · Saúl")
    partido("20_milan", "FINAL DE MILÁN", "28 de mayo de 2016 · penaltis 5-3", "REAL MADRID", "ATLÉTICO", "1-1", "SAN SIRO", "El palo de Juanfran", "FINAL PERDIDA")
    txt("22_metropolitano", "CASA NUEVA", "Del Calderón al Metropolitano", "2017", "METROPOLITANO", "Un club de otra dimensión", persona=None)
    partido("23_lyon", "SEGUNDA EUROPA LEAGUE", "Mayo de 2018", "MARSELLA", "ATLÉTICO", "0-3", "LYON", "Griezmann (2) y Gabi", "CAMPEONES")
    partido("24_tallin", "SUPERCOPA DE EUROPA", "Agosto de 2018 · prórroga", "REAL MADRID", "ATLÉTICO", "2-4", "TALLIN", "Diego Costa (2), Saúl y Koke", "CAMPEONES")
    partido("25_juventus", "LA NOCHE DE TURÍN", "Champions 2019 · vuelta de octavos", "JUVENTUS", "ATLÉTICO", "3-0", "TURÍN", "Ida: 2-0 · Eliminados")
    partido("27_anfield", "NOCHE DE ANFIELD", "Marzo de 2020 · prórroga", "LIVERPOOL", "ATLÉTICO", "2-3", "ANFIELD", "Llorente (2) y Morata", "CAMPEÓN FUERA")
    txt("28_suarez", "LLEGA SUÁREZ", "Temporada 2020-21", "SUÁREZ", "GOLES PARA LA LIGA", None, persona=None)
    partido("29_valladolid", "LA LIGA DE 2021", "Última jornada · mayo de 2021", "VALLADOLID", "ATLÉTICO", "1-2", "ZORRILLA", "Correa y Suárez", "CAMPEONES")
    txt("31_reciente", "LA ETAPA RECIENTE", "Noches grandes, sin títulos", "2021-2026", "RENUEVA HASTA 2027", "Firmado en noviembre de 2023", persona=KOKE)
    txt("32_julian", "LA GRAN APUESTA", "Verano de 2024", "JULIÁN", "LLEGA AL ATLETI", "2025: el doble toque", persona=JULIAN)
    txt("33_hoy", "CIERRE DE 2026", "Tras el 0-2 en Balaídos", "3º", "38 PUNTOS", "Koke y Oblak, los símbolos", persona=OBLAK)
    numeros("35_numeros")
    porcentaje("36_porcentaje", "CASI 6 DE CADA 10", "Partidos ganados", 58.8, "58,8 %")
    lista("37_titulos", "8 TÍTULOS", "La vitrina del Cholo", ["2  LIGAS", "1  COPA DEL REY", "2  EUROPA LEAGUE", "2  SUPERCOPAS DE EUROPA", "1  SUPERCOPA DE ESPAÑA"], "8")
    txt("38_luis", "EL MÁS GRANDE", "Más partidos y más victorias del club", "Nº 1", "POR DELANTE DE LUIS", "En la historia del Atlético", persona=LUIS)
    derbis("39_derbis")
    lista("41_nombres", "LOS NOMBRES DE UNA ERA", "Jugadores en su mejor versión", ["Falcao · Diego Costa · Griezmann", "Godín · Juanfran · Filipe", "Gabi · Koke · Saúl", "Oblak: varios Zamoras", "Koke: más partidos de la historia", "Griezmann: máximo goleador"])
    txt("42_estilo", "EL ESTILO", "Una forma de entender el fútbol", "«SI SE CREE", "Y SE TRABAJA, SE PUEDE»", "Orden · sacrificio · saber sufrir")
    txt("44_desgaste", "15 AÑOS DESGASTAN", "Las críticas y los defensores", "¿AGOTADO?", "O IMPRESCINDIBLE", None)
    txt("45_contrato", "EL CONTRATO", "Termina el 30 de junio de 2027", "JUNIO 2027", "«LA PREGUNTA DEL AÑO»", "Mateu Alemany", sello_t="SIN RENOVAR")
    balanza("46_balanza")
    txt("07b_costa", "SE FORMA EL BLOQUE", "Temporada 2012-13", "COURTOIS · GODÍN", "DIEGO COSTA · KOKE", "Los cimientos de una época", persona=KOKE)
    txt("20b_calderon", "ADIÓS AL CALDERÓN", "Mayo de 2017", "3-1", "AL ATHLETIC", "Doblete de Fernando Torres", persona=None)
    txt("37b_longevo", "EL MÁS LONGEVO", "De las grandes ligas de Europa", "15 AÑOS", "EN EL MISMO BANQUILLO", "Desde el 23 de diciembre de 2011")
    txt("45b_futuro", "¿Y EL FUTURO?", "Seguir o buscar relevo", "SI SE QUEDA…", "…O SI SE VA", "Ninguna es fácil")
    txt("47_pregunta", "TU TURNO", "Te leo en comentarios", "¿RENOVARÍAS", "AL CHOLO?", "15 años · 825 partidos · 8 títulos")


def portada_horizontal():
    PW, PH = 1920, 1080
    im = Image.new("RGB", (PW, PH)); d = ImageDraw.Draw(im)
    for x in range(PW): d.line([(x, 0), (x, PH)], fill=(int(40 - 28 * x / PW), int(8 + 4 * x / PW), int(16 + 16 * x / PW)))
    im = im.convert("RGBA")
    g = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([1000, 80, 1900, 1100], fill=(220, 30, 40, 160))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(120)))
    s = Image.open(SIM).convert("RGBA"); alto = 1000; s = s.resize((round(s.width * alto / s.height), alto), Image.LANCZOS)
    im.alpha_composite(s, (1440 - s.width // 2, PH - alto))
    d = ImageDraw.Draw(im)
    borde(d, (520, 330), "15 AÑOS", ajusta(d, "15 AÑOS", 250, 860), BLANCO, 16)
    borde(d, (520, 540), "DEL CHOLO", ajusta(d, "DEL CHOLO", 170, 900), AMARILLO, 14)
    d.rounded_rectangle([110, 680, 930, 800], 26, fill=ROJO)
    d.text((520, 740), "8 TÍTULOS · 825 PARTIDOS", font=ajusta(d, "8 TÍTULOS · 825 PARTIDOS", 64, 760), fill=BLANCO, anchor="mm")
    borde(d, (520, 900), "¿Y AHORA QUÉ?", F(100), BLANCO, 10)
    logo(im, 110, 40, 140)
    im.convert("RGB").save(OUT + "00_portada_horizontal.jpg", quality=94)


def portada_usuario():
    """Miniatura que mandó el usuario (sustituye a la generada) + logo del canal."""
    im = Image.open(OUT + "originales/portada_usuario.png").convert("RGBA").resize((1920, 1080), Image.LANCZOS)
    logo(im, 110, 40, 140)
    im.convert("RGB").save(OUT + "00_portada_horizontal.jpg", quality=94)


def guardar_json():
    frases, pan = [], []
    for clave, fr in G:
        frases += [{"hablado": h, "subtitulo": s} for h, s in fr]
        pan.append({"ruta": CARP + clave + ".png", "completa": True, "frases": len(fr)})
    j = {"titular": ["SIMEONE,", "15 AÑOS"], "frases": frases,
         "imagen": {"tipo": "foto", "grande": True, "ruta": CARP + "01_gancho.png"},
         "suscribete": "medio", "hueco": 0.35, "velocidad": "-2%", "plato": {"paneles": pan},
         "portada_horizontal": CARP + "00_portada_horizontal.jpg"}
    json.dump(j, open(R + "videos/1-noticias-diarias/simeone-15-anos-largo.json", "w"), ensure_ascii=False, indent=2)
    print(len(frases), "frases,", sum(len(f["hablado"].split()) for f in frases), "palabras,", len(pan), "paneles")


if __name__ == "__main__":
    paneles(); guardar_json()
    # portada_horizontal()  # la generada: sustituida por la del usuario
    portada_usuario()
