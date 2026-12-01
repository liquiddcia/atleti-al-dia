"""Previa Barcelona - Atlético en el Camp Nou (miércoles 2 de diciembre)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from paneles import *
OUT = R + "videos/imagenes/previa-barca-camp-nou/"; os.makedirs(OUT, exist_ok=True)
FCB = ESC + "barcelona.png"; AZUL = (40, 70, 170)

def cara(im, ruta, cx, base_y, alto, glow):
    j = Image.open(ruta).convert("RGBA"); j = j.resize((round(j.width * alto / j.height), alto), Image.LANCZOS)
    a_ = j.getchannel("A"); j = ImageEnhance.Brightness(ImageEnhance.Contrast(j.convert("RGB")).enhance(1.12)).enhance(1.12).filter(ImageFilter.UnsharpMask(2, 80)).convert("RGBA"); j.putalpha(a_)
    aa = np.asarray(j.getchannel("A"), dtype=np.float32); n = int(alto * 0.2)
    aa[-n:] *= np.linspace(1, 0, n)[:, None]; j.putalpha(Image.fromarray(aa.astype(np.uint8)))
    h = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(h).ellipse([cx - 330, base_y - alto, cx + 330, base_y - alto * 0.1], fill=glow + (120,))
    im.alpha_composite(h.filter(ImageFilter.GaussianBlur(80))); im.alpha_composite(j, (int(cx - j.width / 2), base_y - alto))

# 01 partido
im, d = base("BARÇA - ATLÉTICO", "LaLiga · Spotify Camp Nou")
esc(im, FCB, 480, 640, 420); esc(im, ATM, 1440, 640, 440); d = ImageDraw.Draw(im)
d.text((960, 640), "VS", font=F(170), fill=BLANCO, anchor="mm")
for k, t in enumerate(("Miércoles 2 · 21:30", "Árbitro: Munuera Montero")):
    w = d.textlength(t, font=F(56)); y = 960 + k * 120
    d.rounded_rectangle([960 - w / 2 - 40, y - 50, 960 + w / 2 + 40, y + 50], 24, fill=ROJO if k == 0 else CARD)
    d.text((960, y), t, font=F(56), fill=BLANCO, anchor="mm")
im.convert("RGB").save(OUT + "01_partido.png")

# 02 tabla
im, d = base("DUELO EN LA CUMBRE", "LaLiga · tras 14 jornadas")
d.text((1640, 320), "PTS", font=F(44), fill=GRIS, anchor="mm")
for k, (pos, nom, pts, e_) in enumerate((("1", "Barcelona", "39", FCB), ("2", "Atlético", "34", ATM), ("3", "Real Madrid", "33", ESC + "real-madrid.png"), ("4", "Real Betis", "27", ESC + "betis.png"))):
    y = 360 + k * 165
    d.rounded_rectangle([130, y, 1790, y + 145], 24, fill=CARD, outline=ROJO if e_ == ATM else (120, 128, 150), width=5 if e_ == ATM else 2)
    d.text((220, y + 72), pos, font=F(70), fill=AMARILLO, anchor="mm")
    esc(im, e_, 370, y + 72, 105); d = ImageDraw.Draw(im)
    d.text((470, y + 72), nom, font=F(62), fill=BLANCO, anchor="lm")
    d.text((1640, y + 72), pts, font=F(80), fill=AMARILLO if e_ == ATM else BLANCO, anchor="mm")
t = "A 5 del líder: perder es casi despedirse de la Liga"; w = d.textlength(t, font=F(50))
d.rounded_rectangle([960 - w / 2 - 40, 1050, 960 + w / 2 + 40, 1160], 26, fill=ROJO); d.text((960, 1105), t, font=F(50), fill=BLANCO, anchor="mm")
im.convert("RGB").save(OUT + "02_tabla.png")

# 03 forma
im, d = base("ASÍ LLEGAN", "Últimos cinco partidos")
def fila(y, e_, nombre, res, extra):
    esc(im, e_, 220, y + 90, 140); dd = ImageDraw.Draw(im)
    dd.text((330, y + 40), nombre, font=F(60), fill=BLANCO, anchor="lm")
    dd.text((330, y + 130), extra, font=F(42, False), fill=GRIS, anchor="lm")
    for i, (r, c) in enumerate(res):
        x = 980 + i * 168; col = VERDE if c == "V" else ((230, 160, 30) if c == "E" else ROJO)
        dd.rounded_rectangle([x, y + 20, x + 150, y + 160], 22, fill=col)
        dd.text((x + 75, y + 90), r, font=F(50), fill=BLANCO, anchor="mm")
fila(340, FCB, "Barcelona", [("1-5", "V"), ("1-4", "V"), ("3-2", "V"), ("1-2", "V"), ("3-0", "V")], "5 de 5 · 3,4 goles por partido")
fila(640, ATM, "Atlético", [("0-2", "D"), ("1-2", "D"), ("0-3", "V"), ("2-0", "V"), ("2-3", "V")], "3 de 5 · 1,8 goles por partido")
d = ImageDraw.Draw(im)
d.text((960, 1010), "El más reciente, a la derecha", font=F(38, False), fill=GRIS, anchor="mm")
im.convert("RGB").save(OUT + "03_forma.png")

# 04 Flick vs Simeone
im, d = base("FLICK VS SIMEONE", "El 12.º duelo en menos de dos años")
cara(im, REC + "flick.png", 330, 1110, 740, AZUL); cara(im, REC + "simeone.png", 1600, 1110, 660, ROJO); d = ImageDraw.Draw(im)
for k, (n, t, col) in enumerate((("7", "victorias del Barça", BLANCO), ("1", "empate", BLANCO), ("3", "victorias del Atleti", AMARILLO))):
    y = 330 + k * 230
    d.rounded_rectangle([680, y, 1200, y + 200], 26, fill=CARD, outline=ROJO if k == 2 else (120, 128, 150), width=4)
    d.text((765, y + 100), n, font=F(110), fill=col, anchor="mm")
    d.text((840, y + 100), t, font=ajustar(d, t, 48, 340), fill=BLANCO, anchor="lm")
d.text((330, 1180), "FLICK", font=F(60), fill=BLANCO, anchor="mm"); d.text((1600, 1180), "SIMEONE", font=F(60), fill=BLANCO, anchor="mm")
t = "Pero el Atleti le eliminó en Champions y en Copa"; w = d.textlength(t, font=F(44))
d.rounded_rectangle([960 - w / 2 - 30, 1020, 960 + w / 2 + 30, 1100], 22, fill=ROJO); d.text((960, 1060), t, font=F(44), fill=BLANCO, anchor="mm")
im.convert("RGB").save(OUT + "04_flick_simeone.png")

# 05 cara a cara
im, d = base("LOS ÚLTIMOS DUELOS", "Cara a cara")
for k, (fecha, comp, l, r, a, b) in enumerate((("8/11", "LaLiga", ATM, FCB, 1, 2), ("14/4", "Champions", ATM, FCB, 1, 2), ("8/4", "Champions", FCB, ATM, 0, 2), ("4/4", "LaLiga", ATM, FCB, 1, 2), ("3/3", "Copa", FCB, ATM, 3, 0))):
    y = 300 + k * 185
    gana = (a > b and l == ATM) or (b > a and r == ATM)
    d.rounded_rectangle([200, y, 1720, y + 160], 24, fill=CARD, outline=VERDE if gana else (120, 128, 150), width=5 if gana else 2)
    d.text((260, y + 55), fecha, font=F(40), fill=AMARILLO, anchor="lm"); d.text((260, y + 115), comp, font=F(34, False), fill=GRIS, anchor="lm")
    esc(im, l, 780, y + 80, 110); esc(im, r, 1340, y + 80, 110); d = ImageDraw.Draw(im)
    d.text((1060, y + 80), f"{a} - {b}", font=F(84), fill=BLANCO, anchor="mm")
im.convert("RGB").save(OUT + "05_cara.png")

# 06 duelo
im, d = base("EL DUELO", "Raphinha vs Julián · LaLiga")
jugador(im, REC + "raphinha.png", 340, 860, AZUL); jugador(im, REC + "julian.png", 1590, 860, ROJO); d = ImageDraw.Draw(im)
for k, (a, t, b) in enumerate((("18", "Goles", "2"), ("3", "Asistencias", "4"), ("13", "Partidos", "10"))):
    y = 400 + k * 230
    d.rounded_rectangle([680, y, 1240, y + 190], 26, fill=CARD, outline=ROJO, width=4)
    d.text((770, y + 95), a, font=F(90), fill=AMARILLO if int(a) > int(b) else BLANCO, anchor="mm")
    d.text((1150, y + 95), b, font=F(90), fill=AMARILLO if int(b) > int(a) else BLANCO, anchor="mm")
    d.text((960, y + 95), t, font=F(40, False), fill=GRIS, anchor="mm")
im.convert("RGB").save(OUT + "06_duelo.png")

# 07 / 08 onces
def once(nombre, sub, lineas, archivo, dudas=()):
    im, d = base(nombre, sub)
    d.rounded_rectangle([110, 300, 1810, 1220], 30, fill=(28, 90, 50))
    d.line([(110, 760), (1810, 760)], fill=(90, 160, 110), width=4); d.ellipse([860, 660, 1060, 860], outline=(90, 160, 110), width=4)
    paso = 840 / len(lineas)
    for k, fila_ in enumerate(lineas):
        y = 370 + k * paso
        for i, n in enumerate(fila_):
            x = 110 + 1700 * (i + 1) / (len(fila_) + 1)
            d.ellipse([x - 26, y - 26, x + 26, y + 26], fill=ROJO, outline=BLANCO, width=4)
            d.text((x, y + 66), n, font=F(48), fill=BLANCO, anchor="mm", stroke_width=4, stroke_fill=(0, 0, 0))
    for k, t in enumerate(dudas):
        w = d.textlength(t, font=F(40)); d.rounded_rectangle([1790 - w - 50, 320 + k * 80, 1790, 385 + k * 80], 18, fill=(0, 0, 0, 200))
        d.text((1790 - 25, 352 + k * 80), t, font=F(40), fill=AMARILLO, anchor="rm")
    im.convert("RGB").save(OUT + archivo)
once("EL POSIBLE ONCE", "Atlético · 4-2-3-1", [["Julián"], ["Baena", "Kang-In Lee", "Giuliano"], ["Hjulmand", "Johnny"], ["Grimaldo", "Hancko", "Le Normand", "Llorente"], ["Oblak"]], "07_once.png", ("Pubill, sancionado",))
once("EL ONCE DEL BARÇA", "Probable · 4-3-3", [["Gordon", "Raphinha", "Yamal"], ["Pedri", "Olmo", "Rodri"], ["Cancelo", "Cubarsí", "Martín", "Eric"], ["García"]], "08_once_barca.png")

# 09 Simeone dice
im, d = base("HABLA SIMEONE", "Rueda de prensa")
cara(im, REC + "simeone.png", 1500, H, 800, ROJO); d = ImageDraw.Draw(im)
for k, t in enumerate(("«Ante ellos el 1-0 no te alcanza»", "«Pero también han recibido muchos goles de local»", "Julián: «Está suelto, está con alegría»")):
    y = 340 + k * 270
    d.rounded_rectangle([110, y, 1130, y + 230], 28, fill=CARD, outline=ROJO, width=4)
    lineas, linea = [], ""
    for p in t.split():
        if d.textlength((linea + " " + p).strip(), font=F(50)) > 940: lineas.append(linea); linea = p
        else: linea = (linea + " " + p).strip()
    lineas.append(linea)
    for i, l in enumerate(lineas):
        d.text((150, y + 115 + (i - (len(lineas) - 1) / 2) * 64), l, font=F(50), fill=BLANCO, anchor="lm")
im.convert("RGB").save(OUT + "09_simeone.png")

# 10 árbitro
im, d = base("EL ÁRBITRO: MUNUERA", "José Luis Munuera Montero")
for k, (n, t) in enumerate((("3", "tarjetas por partido"), ("5", "penaltis en 7 partidos"), ("14", "victorias del Atleti en 25"), ("21", "victorias del Barça en 31"))):
    x = 130 + (k % 2) * 850; y = 340 + (k // 2) * 300
    d.rounded_rectangle([x, y, x + 810, y + 260], 30, fill=CARD, outline=ROJO, width=4)
    d.text((x + 150, y + 130), n, font=F(120), fill=AMARILLO, anchor="mm")
    d.text((x + 290, y + 130), t, font=ajustar(d, t, 50, 490), fill=BLANCO, anchor="lm")
t = "Con él, al Atleti le han pitado 4 penaltis en contra"; w = d.textlength(t, font=F(48))
d.rounded_rectangle([960 - w / 2 - 40, 1000, 960 + w / 2 + 40, 1110], 26, fill=ROJO); d.text((960, 1055), t, font=F(48), fill=BLANCO, anchor="mm")
im.convert("RGB").save(OUT + "10_arbitro.png")

# 11 pregunta
im, d = base("¿Y TÚ QUÉ DICES?", "Tu pronóstico")
esc(im, FCB, 520, 640, 380); esc(im, ATM, 1400, 640, 400); d = ImageDraw.Draw(im)
d.text((960, 640), "?-?", font=F(200), fill=BLANCO, anchor="mm")
d.rounded_rectangle([510, 1000, 1410, 1130], 26, fill=ROJO); d.text((960, 1065), "Os leo en comentarios", font=F(62), fill=BLANCO, anchor="mm")
im.convert("RGB").save(OUT + "11_pronostico.png")

# PORTADAS
def portada_v():
    PW, PH = 1080, 1920
    p = estadio.fondo(PW, PH, semilla=21, horizonte=0.47).convert("RGBA")
    yy, xx = np.mgrid[0:PH, 0:PW]; lado = (xx - PW / 2) - (yy - PH / 2) * 0.18
    for col, m in ((AZUL, lado < 0), ((210, 25, 30), lado >= 0)):
        a = np.where(m, 0.45 - 0.2 * yy / PH, 0)
        capa = Image.new("RGBA", (PW, PH), col + (0,)); capa.putalpha(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(30))); p.alpha_composite(capa)
    jugador_luz(p, REC + "flick.png", 290, 1260, 640, (90, 120, 255))
    jugador_luz(p, REC + "simeone.png", 790, 1260, 700)
    humo_delante(p, 800, 0.5)
    g = Image.new("RGBA", (PW, 760), (0, 0, 0, 0))
    for i in range(760): ImageDraw.Draw(g).line([(0, i), (PW, i)], fill=(0, 0, 0, int(190 * min(1, i / 320))))
    p.alpha_composite(g, (0, 1160))
    esc_halo(p, FCB, 210, 330, 260); esc_halo(p, ATM, 870, 330, 270); d = ImageDraw.Draw(p)
    borde(d, (PW / 2, 330), "VS", F(160), BLANCO, 14)
    t = "PREVIA · MIÉRCOLES 21:30"; an = d.textlength(t, font=F(44))
    d.rounded_rectangle([(PW - an) / 2 - 30, 70, (PW + an) / 2 + 30, 145], 18, fill=(0, 0, 0, 200)); d.text((PW / 2, 108), t, font=F(44), fill=BLANCO, anchor="mm")
    def gordo(xy, txt, tam):
        f = F(tam)
        d.text(xy, txt, font=f, fill=(0, 0, 0), anchor="mm", stroke_width=26, stroke_fill=(0, 0, 0))
        d.text(xy, txt, font=f, fill=BLANCO, anchor="mm", stroke_width=15, stroke_fill=BLANCO)
        d.text(xy, txt, font=f, fill=(225, 20, 25), anchor="mm")
    tam = 150
    while d.textlength("EN EL CAMP NOU", font=F(tam)) > PW - 120: tam -= 4
    gordo((PW / 2, 1380), "TODO O NADA", min(150, int(tam * 1.2)))
    gordo((PW / 2, 1560), "EN EL CAMP NOU", tam)
    t = "A 5 DEL LÍDER · FLICK VS SIMEONE"; w = d.textlength(t, font=F(46))
    d.rounded_rectangle([PW / 2 - w / 2 - 35, 1690, PW / 2 + w / 2 + 35, 1785], 26, fill=AMARILLO, outline=(0, 0, 0), width=5)
    d.text((PW / 2, 1737), t, font=F(46), fill=(0, 0, 0), anchor="mm")
    logo(p, PW / 2, 1815, 80)
    p.convert("RGB").save(OUT + "00_portada.jpg", quality=93); p.convert("RGB").save(R + "entregas/miniatura-previa-barca-camp-nou.jpg", quality=93)
def portada_h():
    W2, H2 = 1920, 1080
    q = estadio.fondo(W2, H2, semilla=21, horizonte=0.56).convert("RGBA")
    jugador_luz(q, REC + "flick.png", 300, 1080, 720, (90, 120, 255))
    jugador_luz(q, REC + "simeone.png", 790, 1080, 780)
    humo_delante(q, 450, 0.5)
    sh = Image.new("RGBA", (W2, H2), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    for i in range(900): ds.line([(1020 + i, 0), (1020 + i, H2)], fill=(0, 0, 0, int(140 * min(1, i / 260))))
    q.alpha_composite(sh); d = ImageDraw.Draw(q)
    d.rounded_rectangle([1090, 60, 1790, 150], 22, fill=ROJO); d.text((1440, 105), "PREVIA · LALIGA", font=F(56), fill=BLANCO, anchor="mm")
    esc_halo(q, FCB, 1240, 310, 200); esc_halo(q, ATM, 1640, 310, 200); d = ImageDraw.Draw(q)
    borde(d, (1440, 310), "VS", F(90), BLANCO, 7)
    borde(d, (1440, 560), "TODO O NADA", F(120), BLANCO)
    borde(d, (1440, 720), "EN EL CAMP NOU", F(100), AMARILLO)
    d.rounded_rectangle([1050, 880, 1830, 980], 22, fill=(0, 0, 0, 220)); d.text((1440, 930), "Once, datos, Flick vs Simeone y árbitro", font=F(42), fill=BLANCO, anchor="mm")
    q.convert("RGB").save(OUT + "00_portada_horizontal.jpg", quality=92); q.convert("RGB").save(R + "entregas/miniatura-previa-barca-camp-nou-larga.jpg", quality=92)
portada_v(); portada_h()
