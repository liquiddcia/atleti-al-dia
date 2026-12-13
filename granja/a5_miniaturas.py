"""AGENTE 5 · MINIATURAS (las haces tú)
Para cada tema nuevo escribe el título del vídeo y 3 prompts de miniatura para ChatGPT (o la IA de
imágenes que uses). Tú generas las imágenes y las dejas en  <datos>/miniaturas/  con el id del vídeo:
    <id>.jpg   (la principal)    <id>_2.jpg   <id>_3.jpg   (opcionales, el agente 7 las prueba en el vídeo ya publicado)
En cuanto hay una miniatura, el vídeo pasa al guionista. Sin miniatura no se gasta nada más en ese tema."""
import os
from typing import List
from pydantic import BaseModel
import comun as c

A = "5·miniaturas"
N = c.CFG["miniaturas"]["opciones"]


class Opcion(BaseModel):
    prompt: str
    texto: str


class Planteo(BaseModel):
    titulo_youtube: str
    opciones: List[Opcion]


def escribir_prompts():
    pendientes = [v for v in c.en_etapa("miniatura") if v.get("opciones")]
    lineas = ["# Miniaturas pendientes\n",
              "Genera cada imagen con el prompt, añade el texto con Canva (2-4 palabras, mayúsculas, borde oscuro) y súbela a la carpeta "
              "`miniaturas/` de la rama `granja-datos` con el nombre indicado.\n"]
    for v in pendientes:
        lineas.append(f"\n## {v['titulo_youtube']}\n`{v['id']}` · tema: {v['tema']}\n")
        for i, o in enumerate(v["opciones"]):
            nombre = f"{v['id']}.jpg" if i == 0 else f"{v['id']}_{i + 1}.jpg"
            lineas.append(f"**Opción {i + 1}** → archivo `{nombre}`" + (" (obligatoria)" if i == 0 else " (opcional)") +
                          f"\n- Texto para poner encima: **{o['texto']}**\n- Prompt:\n\n> {o['prompt']}\n")
    if not pendientes:
        lineas.append("\nNo hay miniaturas pendientes.\n")
    with open(os.path.join(c.DATOS, "prompts_miniaturas.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lineas))
    return pendientes


def ejecutar():
    liberados = []
    for v in c.en_etapa("miniatura"):
        try:
            if not v.get("opciones"):
                pl = c.preguntar_json(f"""Video topic: {v['tema']}
Angle: {v.get('angulo', '')}
Write the YouTube title and {N} thumbnail options for a long-form travel/nature documentary.

TITLE: max 70 characters, curiosity without lying, makes the viewer need to know. No clickbait the video can't deliver.

For each of the {N} thumbnail options give:
  - prompt: a prompt for an AI image generator. Photorealistic, cinematic, vivid saturated colours, strong contrast, 16:9.
    A single clear focal point, with clean empty space on one side where text will be added later. Each option must use a
    DIFFERENT composition (e.g. wide landscape / close detail / dramatic aerial). Include: «no text, no logos, no watermark,
    no recognizable real people, no close-up faces». Describe only what real stock footage of this topic could also show,
    so the thumbnail doesn't promise something the video won't contain.
  - texto: 2 to 4 words in UPPERCASE for the overlay, different per option (a number, a question, a mystery…).""", Planteo, "miniaturas", A)
                c.actualizar(v, nota="título y prompts de miniatura listos", titulo_youtube=pl.titulo_youtube[:100],
                             opciones=[o.model_dump() for o in pl.opciones[:N]])
                c.log(A, f"«{v['titulo_youtube']}» → faltan tus miniaturas ({v['id']}.jpg)")
            if c.miniaturas_de(v) or c.PRUEBA:
                c.actualizar(v, "guion", f"{len(c.miniaturas_de(v))} miniatura(s) recibida(s)" if c.miniaturas_de(v) else "modo prueba: sin miniatura")
                c.log(A, "→ miniatura recibida, pasa al guionista:", v["titulo_youtube"]); liberados.append(v)
        except Exception as e:
            c.log(A, "ERROR", e); c.actualizar(v, "error", f"miniaturas: {e}")
    escribir_prompts()
    return liberados


if __name__ == "__main__":
    ejecutar()
