"""AGENTE 1 · TENDENCIAS
Decide de qué será el próximo documental. Mira qué vídeos de viajes y naturaleza están despuntando en
YouTube (los que multiplican las visitas medias de su canal), propone temas y puntúa cada uno de 0 a 10.
Solo pasan los que llegan al umbral, y con topes para no gastar de más: máximo de vídeos por semana y
máximo de temas esperando miniatura."""
import datetime
from typing import List
from pydantic import BaseModel
import comun as c
import youtube as yt

A = "1·tendencias"
T = c.CFG["tendencias"]


def videos_youtube():
    """Vídeos recientes del nicho con su multiplicador: visitas / media de visitas por vídeo de su canal."""
    if not yt.puede_buscar():
        c.log(A, "sin credenciales de YouTube: se puntúa solo con el conocimiento de Claude"); return []
    desde = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=T["dias_ventana_youtube"])).strftime("%Y-%m-%dT%H:%M:%SZ")
    ids = []
    for q in T["busquedas_youtube"]:
        try:
            r = yt.get("search", part="id", q=q, type="video", order="viewCount", publishedAfter=desde,
                       relevanceLanguage="en", videoDuration="long", maxResults=12)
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
        out.append({"titulo": v["snippet"]["title"], "canal": v["snippet"]["channelTitle"], "visitas": vistas,
                    "multiplicador": round(vistas / media, 1) if media else None})
    return sorted(out, key=lambda x: -(x["multiplicador"] or 0))


class Tema(BaseModel):
    tema: str
    angulo: str
    puntuacion: int
    por_que: str


class Evaluacion(BaseModel):
    temas: List[Tema]


def ejecutar():
    hechos = c.videos()
    pendientes = [v for v in hechos if v["etapa"] in ("miniatura", "guion", "voz", "animacion")]
    cupo = min(T["max_videos_por_semana"] - len(c.videos_ultima_semana()), T["max_pendientes"] - len(pendientes))
    if cupo <= 0:
        c.log(A, f"sin cupo: {len(c.videos_ultima_semana())} vídeos esta semana, {len(pendientes)} pendientes"); return []
    ys = videos_youtube()
    c.log(A, f"{len(ys)} vídeos de YouTube como señal · cupo de {cupo}")
    lista_yt = "\n".join(f"- {y['titulo']} ({y['canal']}) · {y['visitas']:,} views · x{y['multiplicador']} the channel's average"
                         for y in ys[:25]) or "(no data)"
    hechos_txt = "\n".join("- " + v["tema"] for v in hechos[-60:]) or "(none yet)"
    ev = c.preguntar_json(f"""You are the topic strategist for a long-form travel and nature documentary YouTube channel
(English-speaking audience, mostly US). Today is {c.fecha_es(hora=False)}.

Propose up to {T['max_candidatos']} documentary topics and score each from 0 to 10 on its potential for views.
Be demanding: 10 is for topics with everything in their favour.
  - Curiosity and search demand: would a person click this thumbnail and title? Superlatives, mysteries and
    «hidden / unknown / forbidden / last» angles over the generic.
  - YouTube signal: topics close to videos that multiply (x3, x5, x10…) their channel's average views.
  - FILMABLE WITH GENERIC STOCK FOOTAGE: the video will be narrated over free stock clips (landscapes, cities, animals,
    nature, people walking, drone shots). Penalise topics that need specific footage of named events, real people or brands.
  - Depth: enough to narrate {c.CFG['guion']['duracion_objetivo_minutos']} minutes without padding.
  - Evergreen is a plus, a seasonal hook that is relevant NOW is a plus.
Never repeat the topics already made. Order from highest to lowest score.

Topics already made:
{hechos_txt}

Recent long videos in the niche:
{lista_yt}""", Evaluacion, "tendencias", A)
    for t in ev.temas[:6]:
        c.log(A, f"{t.puntuacion}/10 · {t.tema}")
    elegidos = []
    for t in ev.temas:
        if t.puntuacion >= T["umbral"] and len(elegidos) < cupo:
            elegidos.append(c.nuevo_video(t.tema, etapa="miniatura", angulo=t.angulo, puntuacion=t.puntuacion, por_que=t.por_que))
            c.log(A, "→ tema elegido, espera miniatura:", t.tema)
    if not elegidos:
        c.log(A, f"ningún tema llega a {T['umbral']}/10: hoy no se planifica nada")
    return elegidos


if __name__ == "__main__":
    ejecutar()
