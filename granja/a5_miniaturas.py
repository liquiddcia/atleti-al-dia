"""AGENTE 5 · MINIATURAS
Hace 10 versiones de miniatura (texto, estilo y color distintos), las ordena por clics esperados
y pone la mejor. Como antes de publicar no existen clics reales, la primera elección la hace Claude
mirándolas; después, el agente 7 va rotando las mejores en el vídeo ya publicado, mide el CTR real
de cada una y deja fija la que más clics saca."""
import os
from typing import List
from pydantic import BaseModel
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import comun as c
from a4_animador import B, ROJO, BLANCO, AMBAR, escudo, fondo_base, ajustar, pegar

A = "5·miniaturas"
TW, TH = 1280, 720
ESTILOS = ["amarillo", "caja_roja", "blanco_flecha", "cifra_gigante", "escudo_pregunta"]
COLORES = [(255, 214, 0), BLANCO, (255, 90, 70), (80, 220, 140), AMBAR]


def base(v, k):
    """Fondo: alterna fotogramas del propio vídeo (desenfocados) y fondos limpios."""
    d = c.carpeta(v); escenas = sorted(f for f in os.listdir(d) if f.startswith("escena"))
    if k % 2 == 0 and escenas:
        im = Image.open(os.path.join(d, escenas[(k // 2) % len(escenas)])).convert("RGB").resize((TW, TH))
        im = ImageEnhance.Brightness(im.filter(ImageFilter.GaussianBlur(6))).enhance(0.55)
    else:
        im = fondo_base(k * 7 + 3).convert("RGB").resize((TW, TH))
    return im.convert("RGBA")


def dibujar(v, k, texto_mini, ruta):
    im = base(v, k); d = ImageDraw.Draw(im, "RGBA"); estilo = ESTILOS[k % len(ESTILOS)]; col = COLORES[k % len(COLORES)]
    # Manda el escudo del Atleti; el del rival (si sale en el guion) acompaña en el estilo de pregunta
    esc = escudo("escudoB")
    rival = escudo(next((e["escudo"] for e in v["guion"]["escenas"] if e["escudo"] not in ("", "escudoA", "escudoB")), ""))
    t = texto_mini.upper()
    if estilo == "caja_roja":
        lineas, f = ajustar(d, t, B, 150, 1100, 2)
        y = TH / 2 - len(lineas) * f.size * 0.6
        for i, l in enumerate(lineas):
            ancho = d.textlength(l, font=f)
            d.rectangle([60, y + i * f.size * 1.15 - 10, 60 + ancho + 50, y + (i + 1) * f.size * 1.15 - 5], fill=ROJO)
            d.text((85, y + i * f.size * 1.15), l, font=f, fill=BLANCO)
        pegar(im, esc, TW - 200, TH - 200, 300)
    elif estilo == "cifra_gigante":
        pegar(im, esc, 250, TH / 2, 360)
        lineas, f = ajustar(d, t, B, 190, 760, 3)
        for i, l in enumerate(lineas):
            d.text((TW - 60, TH / 2 + (i - (len(lineas) - 1) / 2) * f.size * 1.1), l, font=f, fill=col, anchor="rm",
                   stroke_width=10, stroke_fill=(0, 0, 0))
    elif estilo == "escudo_pregunta":
        if rival:
            pegar(im, esc, TW / 2 - 230, 260, 300); pegar(im, rival, TW / 2 + 230, 260, 300)
            d.text((TW / 2, 260), "VS", font=B(90), fill=BLANCO, anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
        else:
            pegar(im, esc, TW / 2, 260, 330)
        d.text((TW - 110, 230), "?", font=B(300), fill=ROJO, anchor="mm", stroke_width=12, stroke_fill=BLANCO)
        lineas, f = ajustar(d, t, B, 130, 1180, 2)
        for i, l in enumerate(lineas):
            d.text((TW / 2, 520 + i * f.size * 1.05), l, font=f, fill=col, anchor="mm", stroke_width=9, stroke_fill=(0, 0, 0))
    else:  # amarillo / blanco_flecha: texto gigante con borde a la izquierda y escudo a la derecha
        lineas, f = ajustar(d, t, B, 175, 820, 3)
        for i, l in enumerate(lineas):
            d.text((60, TH / 2 + (i - (len(lineas) - 1) / 2) * f.size * 1.08), l, font=f, fill=col, anchor="lm",
                   stroke_width=10, stroke_fill=(0, 0, 0))
        pegar(im, esc, TW - 230, TH / 2, 380)
        if estilo == "blanco_flecha":
            d.polygon([(700, 600), (790, 600), (790, 560), (860, 625), (790, 690), (790, 650), (700, 650)], fill=ROJO,
                      outline=BLANCO, width=6)
    d.rectangle([0, 0, TW, 14], fill=ROJO)
    im.convert("RGB").save(ruta, quality=90)


class Puesto(BaseModel):
    version: int
    ctr_estimado: float
    motivo: str


class Ranking(BaseModel):
    orden: List[Puesto]


def ejecutar():
    hechos = []
    n = c.CFG["miniaturas"]["versiones"]
    for v in c.en_etapa("miniaturas"):
        try:
            d = c.carpeta(v); textos = (v["guion"]["textos_miniatura"] + [v["guion"]["titulo_youtube"]] * n)[:n]
            rutas = []
            for k, t in enumerate(textos):
                r = f"{d}/miniatura{k:02d}.jpg"; dibujar(v, k, t, r); rutas.append(r)
            peques = []
            for k, r in enumerate(rutas):  # versión pequeña, como se ve en el móvil
                p = f"{d}/mini_small{k:02d}.jpg"; Image.open(r).resize((480, 270)).save(p, quality=80); peques.append(p)
            rk = c.preguntar_json(f"""Te paso {n} miniaturas candidatas (en orden: versión 0, 1, 2…) para este vídeo de YouTube:
Título: {v['guion']['titulo_youtube']}
Las ves al tamaño del feed del móvil. Ordénalas de más a menos clics esperados (CTR) para la audiencia
de un canal de {c.CFG['nicho']}. Valora: se lee de un vistazo, contraste, curiosidad sin mentir,
que complemente al título en vez de repetirlo. Incluye las {n} versiones.""", Ranking, imagenes=peques, esfuerzo="medium")
            orden = [p.version for p in rk.orden if 0 <= p.version < n]
            orden += [k for k in range(n) if k not in orden]
            c.actualizar(v, "publicar", f"mejor miniatura: v{orden[0]} «{textos[orden[0]]}»",
                         miniaturas=rutas, ranking_miniaturas=orden, textos_miniatura=textos,
                         motivos_miniaturas={p.version: p.motivo for p in rk.orden})
            c.log(A, f"→ {n} miniaturas; elegida v{orden[0]}: {textos[orden[0]]}"); hechos.append(v)
        except Exception as e:
            c.log(A, "ERROR", e); c.actualizar(v, "error", f"miniaturas: {e}")
    return hechos


if __name__ == "__main__":
    ejecutar()
