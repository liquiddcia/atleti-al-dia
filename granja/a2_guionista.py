"""AGENTE 2 · GUIONISTA
Investiga el tema (búsqueda web limitada), planifica los capítulos y escribe la locución capítulo a capítulo,
con unas palabras clave de vídeo de archivo para cada escena. Escribir por capítulos evita que un guion largo
se repita o se desvíe. También recibe los vídeos que devuelve el agente 7 cuando la retención se hunde al
principio: entonces reescribe el arranque con ese aprendizaje."""
from typing import List
from pydantic import BaseModel
import comun as c

A = "2·guionista"
G = c.CFG["guion"]


class Escena(BaseModel):
    locucion: str
    busquedas_visuales: List[str]


class Capitulo(BaseModel):
    escenas: List[Escena]


class CapEsquema(BaseModel):
    titulo: str
    resumen: str


class Esquema(BaseModel):
    descripcion: str
    etiquetas: List[str]
    capitulos: List[CapEsquema]


def investigar(v):
    if not G.get("buscar_en_internet"):
        return "(no research available: stay general and do not invent facts)"
    return c.investigar(f"""Prepare a fact dossier for a {G['duracion_objetivo_minutos']}-minute travel/nature documentary about:
{v['tema']} ({v.get('angulo', '')}). Today is {c.fecha_es(hora=False)}.
Find and verify: geography, history, culture, wildlife, numbers, dates, records, how to get there/when to go, little-known
facts and well-documented curiosities. Separate confirmed facts from legends or disputed claims. Return a list of concrete
facts, each with its source. No filler.""", "guion", A, G["max_busquedas"])


def _lecciones():
    return "\n".join("- " + l["leccion"] for l in c.lecciones()[-15:]) or "(none yet)"


def escribir(v, dossier):
    n_cap = max(2, round(G["duracion_objetivo_minutos"] / G["minutos_por_capitulo"]))
    palabras = G["minutos_por_capitulo"] * G["palabras_por_minuto"]
    vuelta = ""
    if v.get("feedback_retencion"):
        vuelta = f"""
THIS TOPIC COMES BACK FROM THE RETENTION AGENT. The previous version lost viewers in the first seconds. Analysis:
{v['feedback_retencion']}
Previous opening (do NOT repeat it): «{v.get('gancho_anterior', '')}»
"""
    base = f"""You are the scriptwriter of a long-form travel/nature documentary channel. Voice: a calm, curious narrator;
vivid but precise; no hype words; no «welcome back», no channel name, no «in this video».
TOPIC: {v['tema']}   TITLE: {v['titulo_youtube']}   ANGLE: {v.get('angulo', '')}
{vuelta}
VERIFIED FACTS (use ONLY these; where the dossier is silent stay general; never invent names, dates, numbers or quotes):
{dossier}

LESSONS FROM PREVIOUS VIDEOS (apply them):
{_lecciones()}
"""
    es = c.preguntar_json(base + f"""
Plan the documentary: {n_cap} chapters of about {G['minutos_por_capitulo']} minutes each, a clear arc that keeps
curiosity alive (each chapter ends opening a question that the next one answers). Also write the YouTube description
(3-4 sentences + 3 hashtags) and 12 tags.""", Esquema, "guion", A, esfuerzo="medium")
    escenas, previas = [], []
    for k, cap in enumerate(es.capitulos[:n_cap]):
        extra = ""
        if k == 0:
            extra = ("THE FIRST SCENE IS THE HOOK: at most 14 words, starts directly with the most striking fact, number or question "
                     "of the whole video. Nothing before it. The title's promise must be visible within the first 10 seconds.")
        if k == len(es.capitulos[:n_cap]) - 1:
            extra += " This is the final chapter: close the arc and end with one sentence asking viewers to comment and subscribe."
        ch = c.preguntar_json(base + f"""
Outline: {chr(10).join(f'{i + 1}. {x.titulo}: {x.resumen}' for i, x in enumerate(es.capitulos[:n_cap]))}

Write chapter {k + 1} («{cap.titulo}»): about {palabras} words of narration, split into scenes of 35-55 words (15-20 seconds
each). {extra}
Narration is read aloud by a text-to-speech voice: short sentences, numbers written as words when spoken
(«nineteen sixty-nine»), no abbreviations, no emojis, no parentheses, no stage directions.
Do not repeat what earlier chapters already said. Last lines of the previous chapter, to continue from:
{previas[-1] if previas else '(this is the first chapter)'}

For each scene give busquedas_visuales: 2-3 stock-footage search queries in English, 2-4 words each, concrete and filmable,
in priority order. Prefer generic searchable scenery or action («aerial fjord», «narrow cobblestone street», «fishing boat
sunrise», «elephant herd savanna») over a specific named monument or person, which stock libraries rarely have.""",
                            Capitulo, "guion", A, esfuerzo="medium")
        for e in ch.escenas:
            escenas.append({"locucion": " ".join(e.locucion.split()), "busquedas_visuales": e.busquedas_visuales[:3], "capitulo": k})
        previas.append(" ".join(e.locucion for e in ch.escenas[-2:]))
        c.log(A, f"capítulo {k + 1}/{n_cap} «{cap.titulo}» · {sum(len(e.locucion.split()) for e in ch.escenas)} palabras")
    return {"descripcion": es.descripcion, "etiquetas": es.etiquetas, "capitulos": [x.titulo for x in es.capitulos[:n_cap]], "escenas": escenas}


def ejecutar():
    hechos = []
    for v in c.en_etapa("guion"):
        try:
            c.log(A, "investigando:", v["tema"])
            dossier = investigar(v)
            g = escribir(v, dossier)
            palabras = sum(len(e["locucion"].split()) for e in g["escenas"])
            c.actualizar(v, "voz", f"{len(g['escenas'])} escenas, {palabras} palabras (~{palabras / G['palabras_por_minuto']:.0f} min)",
                         guion=g, dossier=dossier[:20000])
            c.log(A, f"→ guion listo: {len(g['escenas'])} escenas · gancho: {g['escenas'][0]['locucion'][:90]}")
            hechos.append(v)
        except Exception as e:
            c.log(A, "ERROR", e); c.actualizar(v, "error", f"guionista: {e}")
    return hechos


if __name__ == "__main__":
    ejecutar()
