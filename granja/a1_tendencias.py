"""AGENTE 1 · TENDENCIAS
Mira qué está pasando en el nicho (Google News + vídeos que despuntan en YouTube), puntúa cada
tema de 0 a 10 y solo los que llegan al umbral (10/10 por defecto) pasan al guionista."""
import datetime, html, re, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from typing import List
from pydantic import BaseModel
import comun as c
import youtube as yt

A = "1·tendencias"
T = c.CFG["tendencias"]


def noticias():
    out = []
    for q in T["busquedas_noticias"]:
        url = "https://news.google.com/rss/search?" + urllib.parse.urlencode({"q": q + " when:2d", "hl": "es", "gl": "ES", "ceid": "ES:es"})
        try:
            raiz = ET.fromstring(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read())
        except Exception as e:
            c.log(A, "RSS falló", q, e); continue
        for it in raiz.iter("item"):
            desc = re.sub("<[^>]+>", " ", html.unescape(it.findtext("description") or ""))
            out.append({"tipo": "noticia", "titulo": it.findtext("title"), "fecha": it.findtext("pubDate"),
                        "resumen": " ".join(desc.split())[:300], "url": it.findtext("link")})
    vistos, unicos = set(), []
    for n in out:
        k = n["titulo"].lower()[:70]
        if k not in vistos:
            vistos.add(k); unicos.append(n)
    return unicos[:80]


def videos_youtube():
    """Vídeos de las últimas 72 h en el nicho, con su multiplicador: visitas / media del canal que lo sube."""
    if not yt.puede_buscar():
        c.log(A, "sin credenciales de YouTube: solo se usan noticias"); return []
    desde = (datetime.datetime.utcnow() - datetime.timedelta(hours=72)).strftime("%Y-%m-%dT%H:%M:%SZ")
    ids = []
    for q in T["busquedas_youtube"]:
        try:
            r = yt.get("search", part="id", q=q, type="video", order="viewCount", publishedAfter=desde,
                       regionCode="ES", relevanceLanguage="es", maxResults=15)
            ids += [i["id"]["videoId"] for i in r.get("items", [])]
        except Exception as e:
            c.log(A, "búsqueda YouTube falló", e)
    if not ids:
        return []
    vids = yt.get("videos", part="snippet,statistics", id=",".join(dict.fromkeys(ids))).get("items", [])
    canales = {ch["id"]: ch for ch in yt.get("channels", part="statistics",
                                             id=",".join({v["snippet"]["channelId"] for v in vids})).get("items", [])}
    out = []
    for v in vids:
        vistas = int(v["statistics"].get("viewCount", 0))
        ch = canales.get(v["snippet"]["channelId"], {}).get("statistics", {})
        media = int(ch.get("viewCount", 0)) / max(int(ch.get("videoCount", 1)), 1)
        out.append({"tipo": "youtube", "titulo": v["snippet"]["title"], "canal": v["snippet"]["channelTitle"],
                    "fecha": v["snippet"]["publishedAt"], "visitas": vistas,
                    "multiplicador": round(vistas / media, 1) if media else None})
    return sorted(out, key=lambda x: -(x["multiplicador"] or 0))


class Tema(BaseModel):
    tema: str
    angulo: str
    puntuacion: int
    por_que: str
    titulares_relacionados: List[str]


class Evaluacion(BaseModel):
    temas: List[Tema]


def ejecutar():
    recientes = [v["tema"] for v in c.videos()
                 if v.get("creado", "") >= (c.ahora() - datetime.timedelta(days=T["dias_sin_repetir_tema"])).isoformat()]
    ns, ys = noticias(), videos_youtube()
    c.log(A, f"{len(ns)} noticias y {len(ys)} vídeos de YouTube")
    if not ns and not ys:
        return []
    lista = "\n".join(f"- [{n['fecha']}] {n['titulo']} · {n['resumen']}" for n in ns)
    lista_yt = "\n".join(f"- {y['titulo']} ({y['canal']}) · {y['visitas']} visitas · x{y['multiplicador']} sobre la media del canal" for y in ys[:25])
    ev = c.preguntar_json(f"""Eres el analista de tendencias del canal. Fecha y hora: {c.fecha_es()}.

Agrupa lo de abajo en temas para un vídeo de YouTube de unos {c.CFG['guion']['duracion_objetivo_segundos'] // 60} minutos y
puntúa cada tema de 0 a 10 según su potencial de visitas HOY. Sé muy exigente: el 10 es solo para temas
con todo a favor, y lo normal es que haya cero o uno.
  - Interés real de la afición ahora mismo (lo repiten muchos medios, es reciente, genera debate).
  - Señal en YouTube: vídeos del tema que multiplican (x3, x5, x10…) la media de su canal.
  - Da para un vídeo con datos y un gancho fuerte en los primeros 3 segundos, no solo para un tuit.
  - Aún no está quemado: no lo hemos hecho ya.
Nunca subas la nota a un tema que no trate claramente del nicho ({c.CFG['nicho']}).
Devuelve como mucho {T['max_candidatos']} temas, de mayor a menor nota. En «titulares_relacionados» copia
literalmente los titulares de la lista que sirven de fuente.

Temas que YA hemos hecho esta semana (no los repitas salvo que haya un giro importante):
{chr(10).join('- ' + r for r in recientes) or '(ninguno)'}

NOTICIAS (últimas 48 h):
{lista or '(ninguna)'}

VÍDEOS QUE DESPUNTAN EN YOUTUBE (últimas 72 h):
{lista_yt or '(sin datos)'}""", Evaluacion)
    for t in ev.temas[:8]:
        c.log(A, f"{t.puntuacion}/10 · {t.tema}")
    elegidos = []
    for t in ev.temas:
        if t.puntuacion >= T["umbral"] and len(elegidos) < T["max_videos_por_ejecucion"]:
            fuentes = [n for n in ns if n["titulo"] in t.titulares_relacionados]
            elegidos.append(c.nuevo_video(t.tema, angulo=t.angulo, puntuacion=t.puntuacion, por_que=t.por_que,
                                          fuentes=fuentes, señal_youtube=ys[:10]))
            c.log(A, "→ pasa al guionista:", t.tema)
    if not elegidos:
        c.log(A, f"ningún tema llega a {T['umbral']}/10: hoy no se produce nada")
    return elegidos


if __name__ == "__main__":
    ejecutar()
