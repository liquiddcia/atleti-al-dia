"""AGENTE 2 · GUIONISTA
Investiga el tema (búsqueda web), escribe el guion escena a escena con un gancho para los
3 primeros segundos y lo pasa a la voz. También recibe los vídeos que devuelve el agente 7
cuando la retención se hunde al principio: entonces reescribe el arranque con ese aprendizaje."""
import json, os
from typing import List, Literal
from pydantic import BaseModel
import comun as c

A = "2·guionista"
G = c.CFG["guion"]
ESCUDOS = sorted(os.path.splitext(f)[0] for f in os.listdir(os.path.join(c.REPO, "public", "escudos")) if f.endswith(".png"))


class Cifra(BaseModel):
    valor: str   # "26", "91 %", "2-0"
    texto: str   # "goles en Champions"


class Punto(BaseModel):
    titulo: str
    texto: str
    etiqueta: str  # "BAJA", "DUDA", "1-0"… o "" si no hace falta


class Escena(BaseModel):
    locucion: str
    plantilla: Literal["portada", "cifras", "lista", "cita", "comparativa", "frase", "cronologia"]
    titulo: str
    subtitulo: str
    cifras: List[Cifra]
    puntos: List[Punto]
    frase: str
    autor: str
    escudo: str


class Guion(BaseModel):
    titulo_youtube: str
    descripcion: str
    etiquetas: List[str]
    textos_miniatura: List[str]
    escenas: List[Escena]


def _prompt(v, dossier):
    lecc = "\n".join("- " + l["leccion"] for l in c.lecciones()[-15:]) or "(todavía ninguna)"
    vuelta = ""
    if v.get("feedback_retencion"):
        vuelta = f"""
⚠️ ESTE TEMA VUELVE DEL AGENTE DE RETENCIÓN. La versión anterior perdió a la audiencia en los primeros
segundos. Análisis: {v['feedback_retencion']}
Gancho anterior (NO lo repitas): «{v.get('gancho_anterior', '')}»
Reescribe sobre todo el arranque: la primera frase tiene que atrapar en menos de 3 segundos.
"""
    return f"""Eres el guionista del canal. Escribe el guion de un vídeo de YouTube sobre:
TEMA: {v['tema']}
ÁNGULO: {v.get('angulo', '')}
Fecha de hoy: {c.fecha_es(hora=False)}.
{vuelta}
DATOS VERIFICADOS (usa SOLO estos datos; no inventes nombres, cifras, resultados ni declaraciones):
{dossier}

LECCIONES DE VÍDEOS ANTERIORES (aplícalas):
{lecc}

REGLAS
1. Duración total de la locución: unos {G['duracion_objetivo_segundos']} segundos (≈2,6 palabras por segundo).
   Entre {G['escenas_min']} y {G['escenas_max']} escenas.
2. LA PRIMERA ESCENA ES EL GANCHO: su locución empieza directamente por lo más fuerte (una cifra, una
   pregunta o una afirmación sorprendente) y dura como mucho 6 segundos. Nada de «Hola, bienvenidos»,
   ni el nombre del canal, ni «en el vídeo de hoy». El saludo, si lo hay, va después.
3. Cada 3-4 escenas, un «bucle abierto» que dé motivo para seguir viendo («y lo más llamativo viene al final»).
4. Locución para leer en voz alta: frases cortas, números escritos como se dicen («dos mil dieciséis»,
   «noventa y uno por ciento»), sin abreviaturas, sin emojis, sin paréntesis.
5. Una plantilla visual por escena y NUNCA la misma en dos escenas seguidas. Qué rellenar en cada una:
   - portada: titulo + subtitulo (+ escudo).          - cifras: 2-6 cifras (valor corto + texto).
   - comparativa: exactamente 2 cifras enfrentadas.    - lista: 2-5 puntos (titulo, texto, etiqueta opcional).
   - cronologia: 3-5 puntos ordenados (titulo = fecha). - cita: frase textual corta + autor.
   - frase: una frase-titular grande (máx 9 palabras).
   Los campos que no use la plantilla van vacíos ("" o []). Textos en pantalla MUY cortos: titulo ≤ 32
   caracteres, subtitulo ≤ 70, texto de cifra ≤ 40, valor ≤ 7.
   «escudo»: uno de {ESCUDOS} o "" (escudoB es el del Atlético).
6. La última escena cierra con una pregunta para comentarios y pide suscribirse en una sola frase.
7. titulo_youtube: ≤ 70 caracteres, con curiosidad pero sin mentir. descripcion: 3-4 líneas + 3 hashtags.
   etiquetas: 10-15. textos_miniatura: exactamente {c.CFG['miniaturas']['versiones']} textos distintos de
   2 a 4 palabras en MAYÚSCULAS para probar en miniaturas (distintos enfoques: cifra, pregunta, polémica…)."""


def investigar(v):
    if not G.get("buscar_en_internet"):
        return json.dumps(v.get("fuentes", []), ensure_ascii=False)
    fuentes = "\n".join(f"- {f['titulo']} ({f.get('fecha', '')}) {f.get('url', '')}" for f in v.get("fuentes", []))
    return c.investigar(f"""Prepara un dossier de datos para un vídeo de YouTube sobre: {v['tema']} ({v.get('angulo', '')}).
Hoy es {c.fecha_es(hora=False)}. Titulares de partida:
{fuentes or '(ninguno)'}
Busca y verifica: qué ha pasado exactamente, fechas, nombres, cifras, estadísticas, declaraciones (con
quién las dijo y cuándo), contexto e historial. Distingue lo confirmado de los rumores. Devuelve una lista
de datos concretos, cada uno con su fuente. Nada de relleno.""")


def ejecutar():
    hechos = []
    for v in c.en_etapa("guion"):
        try:
            c.log(A, "investigando:", v["tema"])
            dossier = investigar(v)
            g = c.preguntar_json(_prompt(v, dossier), Guion, esfuerzo="high")
            # Red de seguridad: dos escenas seguidas nunca con la misma plantilla
            for i in range(1, len(g.escenas)):
                if g.escenas[i].plantilla == g.escenas[i - 1].plantilla:
                    g.escenas[i].plantilla = "frase" if g.escenas[i].plantilla != "frase" else "portada"
            palabras = sum(len(e.locucion.split()) for e in g.escenas)
            c.actualizar(v, "voz", f"{len(g.escenas)} escenas, ~{palabras / 2.6:.0f} s",
                         guion=g.model_dump(), dossier=dossier[:20000])
            c.log(A, f"→ guion listo ({len(g.escenas)} escenas) · gancho: {g.escenas[0].locucion[:90]}")
            hechos.append(v)
        except Exception as e:
            c.log(A, "ERROR", e); c.actualizar(v, "error", f"guionista: {e}")
    return hechos


if __name__ == "__main__":
    ejecutar()
