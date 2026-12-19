"""Jugadas animadas para los paneles del plató (1920x1272): campo dibujado, sin imágenes de la retransmisión.
Uso: python3 scripts/piezas/jugada_animada.py <escena> salida.mp4
Escenas: penalti_gol, linea_yarek, gol_pepi (PSV 1-1 Atlético, Champions, 9 dic 2026)."""
import os, sys, subprocess, math
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from paneles import F, ATM, ESC, ROJO, AMARILLO, BLANCO

W, H, FPS = 1920, 1272, 30
FF = os.environ.get("FF", "ffmpeg")
PX = 34.0                         # píxeles por metro (se ven 50 m de ancho)
X0, X1 = 110, 1810
GL = 330                          # línea de gol (portería arriba)
CX = W // 2
SPOT = GL + round(11 * PX)
MEDIA = round(7.32 * PX / 2)
C_ATM, C_PSV, C_KOVAR, C_OBLAK = (203, 53, 36), (240, 240, 245), (190, 235, 40), (255, 200, 0)
VERDE_GOL = (80, 230, 120)
PSV = ESC + "psv.png"

def suave(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def tramo(t, t0, t1): return suave((t - t0) / (t1 - t0))
def ruta(puntos, t):  # recorrido por varios puntos, t de 0 a 1
    n = len(puntos) - 1; k = min(int(t * n), n - 1); return lerp(puntos[k], puntos[k + 1], t * n - k)

def escudo_caja(im, ruta_e, cx, cy, alto, ancho):
    """Escudos emparejados: misma caja (mismo alto y ancho máximos)."""
    e = Image.open(ruta_e).convert("RGBA"); e = e.crop(e.getbbox())
    s = min(alto / e.height, ancho / e.width); e = e.resize((round(e.width * s), round(e.height * s)), Image.LANCZOS)
    im.alpha_composite(e, (int(cx - e.width / 2), int(cy - e.height / 2)))

def campo():
    im = Image.new("RGBA", (W, H), (12, 16, 32, 255)); d = ImageDraw.Draw(im)
    for k, y in enumerate(range(GL - 110, H, 85)):
        d.rectangle([X0, y, X1, y + 85], fill=(34, 120, 58) if k % 2 else (40, 134, 64))
    L, w = (235, 245, 235), 6
    d.line([(X0, GL), (X1, GL)], fill=L, width=w)
    a = round(40.32 * PX / 2); d.rectangle([CX - a, GL, CX + a, GL + round(16.5 * PX)], outline=L, width=w)
    a = round(18.32 * PX / 2); d.rectangle([CX - a, GL, CX + a, GL + round(5.5 * PX)], outline=L, width=w)
    r = round(9.15 * PX); d.arc([CX - r, SPOT - r, CX + r, SPOT + r], 37, 143, fill=L, width=w)
    d.ellipse([CX - 9, SPOT - 9, CX + 9, SPOT + 9], fill=L)
    red(d, 0)
    v = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(v).rectangle([0, 0, W, H], outline=(0, 0, 0, 190), width=120)
    im.alpha_composite(v.filter(ImageFilter.GaussianBlur(70)))
    return im

def red(d, o):
    L = (235, 245, 235); top = GL - 55 + o
    d.rectangle([CX - MEDIA, top, CX + MEDIA, GL], fill=(215, 222, 228), outline=L, width=7)
    for x in range(CX - MEDIA, CX + MEDIA, 16): d.line([(x, top), (x, GL)], fill=(150, 160, 170), width=2)
    for y in range(int(top), GL, 13): d.line([(CX - MEDIA, y), (CX + MEDIA, y)], fill=(150, 160, 170), width=2)

def ficha(d, p, col, num="", borde=(20, 20, 20)):
    x, y = p; r = 40
    d.ellipse([x - r - 4, y - r + 8, x + r + 4, y + r + 12], fill=(0, 0, 0, 100))
    d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=borde, width=6)
    if num: d.text((x, y + 1), str(num), font=F(38), fill=(20, 20, 20) if sum(col) > 450 else BLANCO, anchor="mm")

def nombre(d, p, t, dx=0, dy=68):
    d.text((p[0] + dx, p[1] + dy), t, font=F(44), fill=BLANCO, anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0))

def balon(d, p):
    x, y = p; d.ellipse([x - 17, y - 17, x + 17, y + 17], fill=BLANCO, outline=(0, 0, 0), width=4)

def estela(d, a, b, t, col, ancho=9):
    n = int(30 * t)
    for k in range(0, n, 2):
        d.line([lerp(a, b, k / 30), lerp(a, b, (k + 1) / 30)], fill=col, width=ancho)

def estela_ruta(d, puntos, t, col):
    n = int(60 * t)
    for k in range(0, n, 2):
        d.line([ruta(puntos, k / 60), ruta(puntos, (k + 1) / 60)], fill=col, width=9)

def alfa(capa, a): capa.putalpha(capa.getchannel("A").point(lambda p: int(p * a))); return capa

def cabecera(im, minuto, texto, t, col=AMARILLO):
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle([40, 24, W - 40, 200], 34, fill=(18, 22, 44, 240), outline=ROJO, width=6)
    d.text((90, 112), minuto, font=F(120), fill=col, anchor="lm")
    tx = 90 + d.textlength(minuto, font=F(120)) + 45; tam = 96
    while d.textlength(texto, font=F(tam)) > W - 470 - tx: tam -= 2
    d.text((tx, 112), texto, font=F(tam), fill=BLANCO, anchor="lm")
    # leyenda de colores
    for k, (e, col_f) in enumerate(((ATM, C_ATM), (PSV, C_PSV))):
        x = W - 360 + k * 170
        d.ellipse([x - 26, 86, x + 26, 138], fill=col_f, outline=(20, 20, 20), width=4)
        escudo_caja(c, e, x + 72, 112, 90, 100)
    im.alpha_composite(alfa(c, suave(t / 0.3)))

def pie(im, texto, t):
    if t <= 0: return
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle([60, 1090, W - 60, 1240], 30, fill=(203, 53, 36, 245))
    tam = 72
    while d.textlength(texto, font=F(tam)) > W - 200: tam -= 2
    d.text((CX, 1165), texto, font=F(tam), fill=BLANCO, anchor="mm")
    im.alpha_composite(alfa(c, suave(t / 0.3)))

def sello(im, texto, t, col, cx=CX, cy=820, tam=190, giro=-7):
    if t <= 0: return
    s = 1.6 - 0.6 * suave(t / 0.25); f = F(tam); tw = int(ImageDraw.Draw(im).textlength(texto, font=f)) + 100
    c = Image.new("RGBA", (tw, tam + 100), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle([0, 0, tw - 1, tam + 99], 30, fill=col + (235,), outline=BLANCO, width=8)
    d.text((tw / 2, (tam + 100) / 2), texto, font=f, fill=(20, 20, 20) if col == AMARILLO else BLANCO, anchor="mm")
    c = c.rotate(giro, expand=True, resample=Image.BICUBIC); c = c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS)
    im.alpha_composite(alfa(c, suave(t / 0.2)), (int(cx - c.width / 2), int(cy - c.height / 2)))

def marcador(im, txt, t, cy=800):
    if t <= 0: return
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle([CX - 480, cy - 130, CX + 480, cy + 130], 36, fill=(18, 22, 44, 245), outline=BLANCO, width=6)
    escudo_caja(c, PSV, CX - 330, cy, 170, 210); escudo_caja(c, ATM, CX + 330, cy, 170, 210)
    d.text((CX, cy), txt, font=F(170), fill=BLANCO, anchor="mm")
    im.alpha_composite(alfa(c, suave(t / 0.3)))

def temblor_red(d, t0, t):
    if t >= t0:
        o = 10 * math.sin((t - t0) * 32) * max(0, 1 - (t - t0) / 0.7); red(d, o)

FONDO = None

# ---------- escenas ----------
def penalti_gol(t):
    """17' Kovar derriba a Baena, el VAR pita penalti. 20' Grimaldo por el centro, Kovar a su derecha: 0-1."""
    im = FONDO.copy(); d = ImageDraw.Draw(im)
    if t < 4.0:
        b0, b1 = (1380, 1180), (1030, 640); k0, k1 = (CX, GL + 40), (1010, 615); df0, df1 = (640, 1150), (820, 900)
        tb, tk, tdf = tramo(t, 0.2, 1.6), tramo(t, 0.8, 1.6), tramo(t, 0.3, 1.6)
        pb, pk, pdf = lerp(b0, b1, tb), lerp(k0, k1, tk), lerp(df0, df1, tdf)
        estela(d, b0, b1, tb, (255, 255, 255, 210)); estela(d, k0, k1, tk, C_KOVAR + (230,))
        choque = t >= 1.6
        if choque:
            pb = (pb[0] + 22, pb[1] - 10); r = 95 + 30 * math.sin(min(1, (t - 1.6) / 0.4) * math.pi)
            d.ellipse([pb[0] - r, pb[1] - r, pb[0] + r, pb[1] + r], outline=AMARILLO, width=10)
        bal = (pb[0] - 30, pb[1] - 50)
        if choque: bal = lerp(bal, (1180, 560), tramo(t, 1.6, 2.2))
        ficha(d, pdf, C_PSV); ficha(d, pk, C_KOVAR, 32); ficha(d, pb, C_ATM, 10, BLANCO); balon(d, bal)
        nombre(d, pb, "BAENA", dx=60); nombre(d, pk, "KOVAR", dx=-170, dy=0)
        cabecera(im, "17'", "PENALTI A BAENA", t)
        sello(im, "¡PENALTI!", t - 1.8, ROJO, cy=850)
        if t > 2.5: sello(im, "VAR ✓", t - 2.5, (30, 34, 58), cx=1560, cy=480, tam=90, giro=0)
        pie(im, "Kovar se lleva a Baena y el VAR pita penalti", t - 2.0)
    else:
        t2 = t - 4.0
        g0, g1 = (880, SPOT + 230), (935, SPOT + 45)
        pg = lerp(g0, g1, tramo(t2, 0.3, 1.1))
        pk = lerp((CX, GL + 18), (CX - 150, GL + 30), tramo(t2, 1.05, 1.45))   # Kovar se tira a su derecha
        dest = (CX, GL - 30)                                                    # por el centro
        pb = (CX, SPOT) if t2 < 1.1 else lerp((CX, SPOT), dest, tramo(t2, 1.1, 1.45))
        if t2 >= 1.1: estela(d, (CX, SPOT), dest, tramo(t2, 1.1, 1.45), (255, 255, 255, 230))
        temblor_red(d, 1.45, t2)
        ficha(d, pk, C_KOVAR, 32); ficha(d, pg, C_ATM, 22, BLANCO); balon(d, pb)
        nombre(d, pg, "GRIMALDO"); nombre(d, pk, "KOVAR", dx=-40, dy=70)
        cabecera(im, "20'", "GOL DE GRIMALDO", t2, col=VERDE_GOL)
        if t2 < 2.4: sello(im, "¡GOOOL!", t2 - 1.5, ROJO, cy=820, tam=210)
        marcador(im, "0 - 1", t2 - 2.4)
        pie(im, "Por el centro, con Kovar tirado a su derecha", t2 - 1.8)
    if 3.75 <= t < 4.25:  # fundido entre las dos jugadas
        a = 1 - abs(t - 4.0) / 0.25
        im = Image.blend(im, Image.new("RGBA", im.size, (0, 0, 0, 255)), a)
    return im

def linea_yarek(t):
    """45+4' Barrios regatea a Kovar y Yarek saca el segundo sobre la línea."""
    im = FONDO.copy(); d = ImageDraw.Draw(im)
    rb = [(1350, 900), (1150, 640), (1080, 520), (1180, 430)]               # Barrios
    tb = tramo(t, 0.2, 1.6); pb = ruta(rb, tb); estela_ruta(d, rb, tb, (255, 255, 255, 210))
    pk = lerp((CX, GL + 40), (1060, 560), tramo(t, 0.5, 1.2))               # Kovar sale y se queda en el suelo
    if t > 1.2: pk = (pk[0] - 30, pk[1] + 10)
    py = lerp((700, 560), (CX + 40, GL + 22), tramo(t, 1.3, 2.1))           # Yarek corre a la línea
    bal = (pb[0] - 32, pb[1] - 44)
    if t >= 1.6:
        tiro = tramo(t, 1.6, 2.1); bal = lerp((1148, 386), (CX + 40, GL + 8), tiro)
        estela(d, (1148, 386), (CX + 40, GL + 8), tiro, (255, 255, 255, 230))
        if t >= 2.1: bal = lerp((CX + 40, GL + 8), (CX + 260, GL + 160), tramo(t, 2.1, 2.5))
    ficha(d, pk, C_KOVAR, 32); ficha(d, py, C_PSV); ficha(d, pb, C_ATM, "", BLANCO); balon(d, bal)
    nombre(d, pb, "BARRIOS", dx=110, dy=40); nombre(d, py, "YAREK", dx=-150, dy=0); nombre(d, pk, "KOVAR", dx=0, dy=70)
    cabecera(im, "45+4'", "¡SALVADO EN LA LÍNEA!", t)
    if t > 2.1:
        r = 90; x, y = CX + 40, GL + 22
        d.ellipse([x - r, y - r, x + r, y + r], outline=AMARILLO, width=10)
    sello(im, "¡NO ENTRA!", t - 2.2, ROJO, cy=840)
    pie(im, "Barrios regatea a Kovar y Yarek lo saca bajo palos", t - 2.0)
    return im

def gol_pepi(t):
    """85' Contra del PSV: centro de Dest, cabezazo de Lammers, paradón de Oblak y Pepi la pica en el rechace."""
    im = FONDO.copy(); d = ImageDraw.Draw(im)
    pdst = lerp((1560, 1150), (1500, 760), tramo(t, 0.1, 1.2))
    pl = lerp((860, 1000), (905, 520), tramo(t, 0.6, 1.9))
    pp = lerp((1240, 1000), (1070, 470), tramo(t, 1.4, 2.6))
    po = (CX, GL + 30)
    if t > 1.85: po = lerp((CX, GL + 30), (CX - 70, GL + 40), tramo(t, 1.85, 2.15))   # paradón
    if t > 2.6: po = lerp(po, (CX + 60, GL + 70), tramo(t, 2.6, 2.95))                # intenta reaccionar
    a1 = lerp((560, 1150), (700, 700), tramo(t, 0.3, 2.0)); a2 = lerp((1380, 1180), (1330, 860), tramo(t, 0.3, 2.0))
    # balón: Dest -> centro -> cabezazo -> rechace -> vaselina
    if t < 1.2: bal = (pdst[0] - 30, pdst[1] - 50)
    elif t < 1.75:
        k = tramo(t, 1.2, 1.75); bal = lerp((1470, 710), (905, 480), k); estela(d, (1470, 710), (905, 480), k, (255, 255, 255, 230))
    elif t < 2.1:
        k = tramo(t, 1.75, 2.1); bal = lerp((905, 480), (CX - 50, GL + 30), k); estela(d, (905, 480), (CX - 50, GL + 30), k, (255, 255, 255, 230))
    elif t < 2.65: bal = lerp((CX - 50, GL + 30), (1050, 440), tramo(t, 2.1, 2.5))
    else:
        k = tramo(t, 2.65, 3.05); bal = lerp((1050, 440), (CX + 40, GL - 32), k); estela(d, (1050, 440), (CX + 40, GL - 32), k, (255, 255, 255, 230))
    temblor_red(d, 3.05, t)
    for p in (a1, a2): ficha(d, p, C_ATM, "", BLANCO)
    ficha(d, po, C_OBLAK, 13); ficha(d, pdst, C_PSV); ficha(d, pl, C_PSV); ficha(d, pp, C_PSV); balon(d, bal)
    nombre(d, pdst, "DEST", dx=0, dy=70); nombre(d, pl, "LAMMERS", dx=-190, dy=0); nombre(d, pp, "PEPI", dx=120, dy=30)
    nombre(d, po, "OBLAK", dx=-150, dy=40)
    cabecera(im, "85'", "EMPATA EL PSV", t, col=BLANCO)
    if t > 2.0 and t < 3.0: sello(im, "¡PARADÓN!", t - 2.05, (30, 34, 58), cx=1560, cy=470, tam=90, giro=0)
    if t < 3.9: sello(im, "GOL DEL PSV", t - 3.1, ROJO, cy=820, tam=170)
    marcador(im, "1 - 1", t - 3.9)
    pie(im, "Dest centra, Lammers remata, Oblak para... y Pepi la pica", t - 3.2)
    return im

ESCENAS = {"penalti_gol": (penalti_gol, 9.0), "linea_yarek": (linea_yarek, 5.0), "gol_pepi": (gol_pepi, 7.5)}

def render(escena, salida):
    global FONDO
    FONDO = campo(); fn, dur = ESCENAS[escena]
    os.makedirs(os.path.dirname(os.path.abspath(salida)), exist_ok=True)
    p = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", salida], stdin=subprocess.PIPE)
    for i in range(int(dur * FPS)): p.stdin.write(fn(i / FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait()

if __name__ == "__main__":
    render(sys.argv[1], sys.argv[2])
