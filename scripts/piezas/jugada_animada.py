"""Jugadas animadas (campo dibujado, sin imágenes de la retransmisión).
Prueba: penalti a Baena (17') y gol de Grimaldo (20') en el PSV - Atlético.
Uso: python3 scripts/piezas/jugada_animada.py salida/jugada_psv.mp4"""
import os, sys, subprocess, math
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from paneles import F, esc, logo, ATM, ESC, ROJO, AMARILLO, BLANCO, GRIS

W, H, FPS = 1080, 1920, 30
PX = 20.0                       # píxeles por metro (se ven 50 m de ancho)
X0, X1 = 40, 1040               # bandas
GL = 560                        # línea de gol (portería arriba)
MID = GL + round(34 * PX)       # se dibuja hasta 34 m de la portería
CX = W // 2
SPOT = GL + round(11 * PX)
COL_ATM, COL_PSV, COL_POR = (203, 53, 36), (235, 235, 240), (190, 235, 40)

def suave(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def tramo(t, t0, t1): return suave((t - t0) / (t1 - t0))

def campo():
    im = Image.new("RGBA", (W, H), (12, 16, 32, 255)); d = ImageDraw.Draw(im)
    for k, y in enumerate(range(GL - 120, MID, 70)):
        d.rectangle([X0, y, X1, min(MID, y + 70)], fill=(34, 120, 58) if k % 2 else (40, 134, 64))
    L = (235, 245, 235); w = 5
    d.line([(X0, GL), (X1, GL)], fill=L, width=w); d.line([(X0, GL), (X0, MID)], fill=L, width=w); d.line([(X1, GL), (X1, MID)], fill=L, width=w)
    a = round(40.32 * PX / 2); d.rectangle([CX - a, GL, CX + a, GL + round(16.5 * PX)], outline=L, width=w)
    a = round(18.32 * PX / 2); d.rectangle([CX - a, GL, CX + a, GL + round(5.5 * PX)], outline=L, width=w)
    r = round(9.15 * PX); d.arc([CX - r, SPOT - r, CX + r, SPOT + r], 37, 143, fill=L, width=w)
    d.ellipse([CX - 7, SPOT - 7, CX + 7, SPOT + 7], fill=L)
    a = round(7.32 * PX / 2)            # portería con red
    d.rectangle([CX - a, GL - 34, CX + a, GL], fill=(220, 225, 230, 255), outline=L, width=6)
    for x in range(CX - a, CX + a, 12): d.line([(x, GL - 34), (x, GL)], fill=(150, 160, 170), width=1)
    for y in range(GL - 34, GL, 10): d.line([(CX - a, y), (CX + a, y)], fill=(150, 160, 170), width=1)
    # viñeta
    v = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(v).rectangle([0, 0, W, H], outline=(0, 0, 0, 170), width=90)
    im.alpha_composite(v.filter(ImageFilter.GaussianBlur(60)))
    return im

def ficha(d, p, col, num, borde=(20, 20, 20)):
    x, y = p; r = 30
    d.ellipse([x - r - 4, y - r + 6, x + r + 4, y + r + 10], fill=(0, 0, 0, 90))
    d.ellipse([x - r, y - r, x + r, y + r], fill=col, outline=borde, width=4)
    d.text((x, y + 1), str(num), font=F(28), fill=(20, 20, 20) if sum(col) > 500 else BLANCO, anchor="mm")

def nombre(d, p, t):
    d.text((p[0], p[1] + 50), t, font=F(30), fill=BLANCO, anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0))

def balon(d, p):
    x, y = p; d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=BLANCO, outline=(0, 0, 0), width=3)

def estela(d, a, b, t, col):
    n = int(28 * t)
    for k in range(n):
        if k % 2: continue
        p, q = lerp(a, b, k / 28), lerp(a, b, (k + 1) / 28)
        d.line([p, q], fill=col, width=7)

def cabecera(im, d, minuto, texto, t, col=AMARILLO):
    al = int(255 * suave(t / 0.3))
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0)); c = ImageDraw.Draw(capa)
    c.rounded_rectangle([60, 150, 1020, 400], 34, fill=(18, 22, 44, 235), outline=ROJO, width=5)
    c.text((110, 275), minuto, font=F(120), fill=col, anchor="lm")
    tx = 110 + c.textlength(minuto, font=F(120)) + 40
    tam = 74
    while c.textlength(texto, font=F(tam)) > 1000 - tx: tam -= 2
    c.text((tx, 275), texto, font=F(tam), fill=BLANCO, anchor="lm")
    capa.putalpha(capa.getchannel("A").point(lambda p: p * al // 255)); im.alpha_composite(capa)

def pie(im, texto, t):
    if t <= 0: return
    al = int(255 * suave(t / 0.3))
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0)); c = ImageDraw.Draw(capa)
    c.rounded_rectangle([60, 1470, 1020, 1620], 30, fill=(203, 53, 36, 240))
    tam = 56
    while c.textlength(texto, font=F(tam)) > 900: tam -= 2
    c.text((CX, 1545), texto, font=F(tam), fill=BLANCO, anchor="mm")
    capa.putalpha(capa.getchannel("A").point(lambda p: p * al // 255)); im.alpha_composite(capa)

def sello(im, texto, t, col, y=900, tam=150, giro=-8):
    if t <= 0: return
    s = 1.6 - 0.6 * suave(t / 0.25); al = int(255 * suave(t / 0.2))
    f = F(tam); tw = int(ImageDraw.Draw(im).textlength(texto, font=f)) + 80
    capa = Image.new("RGBA", (tw, tam + 80), (0, 0, 0, 0)); c = ImageDraw.Draw(capa)
    c.rounded_rectangle([0, 0, tw - 1, tam + 79], 24, fill=col + (230,), outline=BLANCO, width=6)
    c.text((tw / 2, (tam + 80) / 2), texto, font=f, fill=BLANCO if col != AMARILLO else (20, 20, 20), anchor="mm")
    capa = capa.rotate(giro, expand=True, resample=Image.BICUBIC)
    capa = capa.resize((int(capa.width * s), int(capa.height * s)), Image.LANCZOS)
    capa.putalpha(capa.getchannel("A").point(lambda p: p * al // 255))
    im.alpha_composite(capa, (CX - capa.width // 2, y - capa.height // 2))

def marca(im):
    logo(im, 110, 1700, 90)
    ImageDraw.Draw(im).text((175, 1745), "DIARIO COLCHONERO", font=F(40), fill=BLANCO, anchor="lm")

FONDO = None

def escena_penalti(t):
    """0-5 s: Kovar sale y derriba a Baena. Penalti confirmado por el VAR."""
    im = FONDO.copy(); d = ImageDraw.Draw(im)
    b0, b1 = (860, 1220), (640, 800)          # Baena
    k0, k1 = (CX, GL + 30), (612, 786)         # Kovar
    def0, def1 = (280, 1180), (450, 940)      # defensa PSV que no llega
    tb = tramo(t, 0.5, 2.4); tk = tramo(t, 1.3, 2.4); td = tramo(t, 0.6, 2.4)
    pb, pk, pd = lerp(b0, b1, tb), lerp(k0, k1, tk), lerp(def0, def1, td)
    estela(d, b0, b1, tb, (255, 255, 255, 200)); estela(d, k0, k1, tk, COL_POR + (220,))
    choque = t >= 2.4
    if choque:  # Baena cae
        pb = (pb[0] + 18, pb[1] - 8)
        r = 70 + 30 * math.sin(min(1, (t - 2.4) / 0.4) * math.pi)
        d.ellipse([pb[0] - r, pb[1] - r, pb[0] + r, pb[1] + r], outline=AMARILLO, width=8)
    bal = (pb[0] - 26, pb[1] - 40) if not choque else lerp((pb[0] - 26, pb[1] - 40), (760, 760), tramo(t, 2.4, 3.0))
    ficha(d, pd, COL_PSV, 4); ficha(d, pk, COL_POR, 32); ficha(d, pb, COL_ATM, 10, BLANCO); balon(d, bal)
    nombre(d, pb, "BAENA"); nombre(d, (pk[0] - 95, pk[1] - 50) if choque else (pk[0] + 95, pk[1] - 50), "KOVAR")
    cabecera(im, d, "17'", "PENALTI A BAENA", t)
    sello(im, "¡PENALTI!", t - 2.5, ROJO, y=1290)
    if t > 3.4:
        sello(im, "VAR ✓ CONFIRMADO", t - 3.4, (30, 34, 58), y=1090, tam=64, giro=0)
    pie(im, "Kovar llega tarde y se lleva a Baena", t - 2.6)
    marca(im); return im

def escena_gol(t):
    """0-5 s: Grimaldo engaña a Kovar desde los once metros."""
    im = FONDO.copy(); d = ImageDraw.Draw(im)
    g0, g1 = (460, SPOT + 170), (522, SPOT + 30)
    tg = tramo(t, 0.5, 1.5)
    pg = lerp(g0, g1, tg)
    k0 = (CX, GL + 8); k1 = (CX - 105, GL + 26)
    pk = lerp(k0, k1, tramo(t, 1.45, 1.9))
    destino = (CX + 50, GL - 16)
    pbal = (CX, SPOT) if t < 1.5 else lerp((CX, SPOT), destino, tramo(t, 1.5, 1.85))
    if t >= 1.5: estela(d, (CX, SPOT), destino, tramo(t, 1.5, 1.85), (255, 255, 255, 230))
    if t >= 1.85:  # la red se mueve
        a = round(7.32 * PX / 2); o = 8 * math.sin((t - 1.85) * 30) * max(0, 1 - (t - 1.85) / 0.6)
        d.rectangle([CX - a, GL - 34 + o, CX + a, GL - 30 + o], fill=AMARILLO)
    ficha(d, pk, COL_POR, 32); ficha(d, pg, COL_ATM, 22, BLANCO); balon(d, pbal)
    nombre(d, pg, "GRIMALDO")
    cabecera(im, d, "20'", "GOL DE GRIMALDO", t, col=(80, 230, 120))
    if t < 2.7: sello(im, "¡GOOOL!", t - 1.9, ROJO, y=1100, tam=170)
    if t > 2.7:  # marcador
        al = suave((t - 2.7) / 0.3)
        capa = Image.new("RGBA", (W, H), (0, 0, 0, 0)); c = ImageDraw.Draw(capa)
        c.rounded_rectangle([200, 1010, 880, 1190], 30, fill=(18, 22, 44, 240), outline=BLANCO, width=4)
        esc(capa, ESC + "psv.png", 300, 1100, 120); esc(capa, ATM, 780, 1100, 120)
        c.text((CX, 1100), "0 - 1", font=F(110), fill=BLANCO, anchor="mm")
        capa.putalpha(capa.getchannel("A").point(lambda p: int(p * al))); im.alpha_composite(capa)
    pie(im, "Grimaldo engaña a Kovar y adelanta al Atleti", t - 2.2)
    marca(im); return im

def main(salida):
    global FONDO
    FONDO = campo()
    os.makedirs(os.path.dirname(salida) or ".", exist_ok=True)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", salida],
                         stdin=subprocess.PIPE)
    for esc_fn, dur in ((escena_penalti, 5.0), (escena_gol, 5.0)):
        for i in range(int(dur * FPS)):
            t = i / FPS; fr = esc_fn(t)
            if t > dur - 0.25:  # fundido a negro entre escenas
                fr = Image.blend(fr, Image.new("RGBA", fr.size, (0, 0, 0, 255)), suave((t - (dur - 0.25)) / 0.25))
            p.stdin.write(fr.convert("RGB").tobytes())
    p.stdin.close(); p.wait()

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "salida/jugada_psv.mp4")
