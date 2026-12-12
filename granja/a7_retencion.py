"""AGENTE 7 · RETENCIÓN
Revisa los vídeos ya publicados:
  · Si la retención cae en los 3 primeros segundos (por debajo de retencion.minimo_a_los_3s), Claude diagnostica el
    arranque, se guarda la lección para todos los guiones futuros y el tema vuelve al AGENTE 2 con ese diagnóstico para
    rehacerlo con otro gancho (YouTube no deja cambiar el archivo de un vídeo publicado: sale como vídeo nuevo, con tus
    mismas miniaturas).
  · Si dejaste varias miniaturas (<id>.jpg, <id>_2.jpg, <id>_3.jpg), las va rotando en el vídeo publicado, mide el CTR
    real de cada una y deja fija la que más clics saca.
La API de YouTube Analytics da datos por días y con 1-3 días de retraso: por eso los plazos son largos."""
import datetime, os, shutil
from pydantic import BaseModel
import comun as c
import youtube as yt

A = "7·retención"
R = c.CFG["retencion"]
M = c.CFG["miniaturas"]


class Diagnostico(BaseModel):
    diagnostico: str
    leccion: str
    nueva_idea_de_gancho: str


def curva(v):
    inicio = v["publicar_en"][:10]; fin = c.ahora().date().isoformat()
    return yt.informe("audienceWatchRatio,relativeRetentionPerformance", inicio, fin,
                      dimensiones="elapsedVideoTimeRatio", filtros=f"video=={v['youtube_id']}")


def interpolar(puntos, x):
    """Valor de la curva en x (fracción del vídeo), interpolando entre los puntos que da YouTube."""
    if x <= puntos[0][0]:
        return puntos[0][1]
    for (x0, y0), (x1, y1) in zip(puntos, puntos[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / ((x1 - x0) or 1)
    return puntos[-1][1]


def rehacer(v, dg, gancho):
    """Crea el vídeo nuevo para el guionista, reutilizando título y miniaturas."""
    n = c.nuevo_video(v["tema"], angulo=v.get("angulo", ""), puntuacion=v.get("puntuacion"), titulo_youtube=v["titulo_youtube"],
                      opciones=v.get("opciones", []), origen=v["id"], intento=v.get("intento", 0) + 1, gancho_anterior=gancho,
                      feedback_retencion=f"{dg.diagnostico} Idea de gancho: {dg.nueva_idea_de_gancho}")
    for f in c.miniaturas_de(v):
        shutil.copy(f, os.path.join(c.MINIATURAS, os.path.basename(f).replace(v["id"], n["id"], 1)))
    return n


def revisar_retencion(v):
    filas = curva(v)
    if not filas:
        c.log(A, v["youtube_id"], "aún sin datos de retención"); return False
    dur = v.get("duracion") or 1800
    ret = interpolar(sorted((f["elapsedVideoTimeRatio"], f["audienceWatchRatio"]) for f in filas), R["segundos_gancho"] / dur)
    resumen = ", ".join(f"{f['elapsedVideoTimeRatio'] * dur:.0f}s→{f['audienceWatchRatio']:.0%}" for f in filas[:12])
    c.log(A, f"{v['youtube_id']} · a los {R['segundos_gancho']} s sigue el {ret:.0%} (mínimo {R['minimo_a_los_3s']:.0%})")
    datos = dict(retencion_3s=ret, curva_inicio=resumen)
    gancho = v["guion"]["escenas"][0]["locucion"]
    if ret >= R["minimo_a_los_3s"]:
        if ret >= R["minimo_a_los_3s"] + 0.10:
            c.anotar_leccion(f"Hook that WORKED ({ret:.0%} at 3 s): «{gancho}»", v["id"])
        c.actualizar(v, "revisado", f"retención a 3 s: {ret:.0%} ✔", **datos); return True
    dg = c.preguntar_json(f"""This video loses its audience in the first seconds. Diagnose why and what to change.
Title: {v['titulo_youtube']}
Retention at {R['segundos_gancho']} s: {ret:.0%} (target ≥ {R['minimo_a_los_3s']:.0%})
Start of the curve (second → % of viewers still watching): {resumen}
Narration of the first 3 scenes:
{chr(10).join('- ' + e['locucion'] for e in v['guion']['escenas'][:3])}
Visual search terms of the first 3 scenes: {[e['busquedas_visuales'] for e in v['guion']['escenas'][:3]]}
In «leccion» write ONE short, general rule for all future scripts. In «diagnostico» and «nueva_idea_de_gancho», be specific.""",
                         Diagnostico, "retencion", A)
    c.anotar_leccion(dg.leccion, v["id"])
    c.actualizar(v, "revisado", f"retención a 3 s: {ret:.0%} ✘ → {dg.diagnostico[:120]}", diagnostico=dg.model_dump(), **datos)
    if R["rehacer_video"] and v.get("intento", 0) < R["max_reintentos"]:
        rehacer(v, dg, gancho)
        c.log(A, "→ vuelve al guionista con el diagnóstico:", v["tema"])
    return True


# ------------------------------------------------------------------ miniaturas
def ctr_por_dia(v):
    inicio = v["publicar_en"][:10]; fin = c.ahora().date().isoformat(); filtro = f"video=={v['youtube_id']}"
    try:
        filas = yt.informe("videoThumbnailImpressions,videoThumbnailImpressionsClickRate", inicio, fin, "day", filtro)
        return {f["day"]: (f["videoThumbnailImpressions"], f["videoThumbnailImpressionsClickRate"]) for f in filas}, "ctr"
    except Exception as e:  # si la cuenta no expone el CTR por API, se compara por visitas diarias
        c.log(A, "CTR no disponible, se usan visitas:", str(e)[:120])
        filas = yt.informe("views", inicio, fin, "day", filtro)
        return {f["day"]: (f["views"], 1.0) for f in filas}, "visitas"


def rotar_miniaturas(v):
    archivos = c.miniaturas_de(v)
    if len(archivos) < 2 or v.get("miniatura_final") is not None or c.ahora().isoformat() < v["publicar_en"]:
        return
    pruebas = v["pruebas_miniatura"]; candidatas = list(range(len(archivos)))
    ultima = datetime.datetime.fromisoformat(pruebas[-1]["desde"])
    if c.ahora() - ultima < datetime.timedelta(hours=M["horas_por_miniatura"]):
        return
    if len(pruebas) < len(candidatas):  # toca probar la siguiente
        sig = candidatas[len(pruebas)]
        yt.poner_miniatura(v["youtube_id"], c.preparar_miniatura(archivos[sig], f"{c.carpeta(v)}/miniatura_{sig}.jpg"))
        pruebas.append({"version": sig, "desde": c.ahora().isoformat()})
        c.actualizar(v, nota=f"miniatura en prueba: v{sig}", pruebas_miniatura=pruebas, miniatura_activa=sig)
        c.log(A, v["youtube_id"], "prueba la miniatura", sig); return
    datos, criterio = ctr_por_dia(v)
    resultado = {}
    for i, p in enumerate(pruebas):  # solo cuentan los días completos que estuvo puesta
        desde = datetime.datetime.fromisoformat(p["desde"]).date()
        hasta = datetime.datetime.fromisoformat(pruebas[i + 1]["desde"]).date() if i + 1 < len(pruebas) else ultima.date() + datetime.timedelta(days=99)
        dias = [d for d in datos if desde < datetime.date.fromisoformat(d) < hasta]
        if not dias:
            c.log(A, v["youtube_id"], "aún sin datos completos para la miniatura", p["version"]); return
        impr = sum(datos[d][0] for d in dias)
        resultado[p["version"]] = (sum(datos[d][0] * datos[d][1] for d in dias) / impr if impr else 0) if criterio == "ctr" else impr / len(dias)
    ganadora = max(resultado, key=resultado.get)
    yt.poner_miniatura(v["youtube_id"], c.preparar_miniatura(archivos[ganadora], f"{c.carpeta(v)}/miniatura_{ganadora}.jpg"))
    textos = [o["texto"] for o in v.get("opciones", [])]
    nombre = lambda k: f"«{textos[k]}»" if k < len(textos) else f"opción {k + 1}"
    c.anotar_leccion(f"Winning thumbnail by {criterio}: {nombre(ganadora)} over " + ", ".join(nombre(k) for k in resultado if k != ganadora), v["id"])
    c.actualizar(v, nota=f"miniatura ganadora: v{ganadora} ({criterio})", miniatura_final=ganadora, miniatura_activa=ganadora,
                 resultado_miniaturas={str(k): x for k, x in resultado.items()})
    c.log(A, v["youtube_id"], "→ miniatura fija:", ganadora, resultado)


def ejecutar():
    if not yt.configurado():
        c.log(A, "sin credenciales de YouTube: nada que revisar"); return
    for v in c.videos():
        if v["etapa"] not in ("publicado", "revisado") or not v.get("youtube_id"):
            continue
        try:
            if v["etapa"] == "publicado":
                edad = c.ahora() - datetime.datetime.fromisoformat(v["publicar_en"])
                if edad >= datetime.timedelta(hours=R["horas_minimas_para_medir"]):
                    if not revisar_retencion(v) and edad > datetime.timedelta(days=R["dias_maximos_para_medir"]):
                        c.actualizar(v, "revisado", "sin datos de retención tras el plazo")
            rotar_miniaturas(v)
        except Exception as e:
            c.log(A, "ERROR", v["id"], e)


if __name__ == "__main__":
    ejecutar()
