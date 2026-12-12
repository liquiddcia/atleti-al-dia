"""Orquestador de la granja de documentales de viajes.

  python granja/granja.py producir   -> agente 1 (elige tema) → 5 (título y prompts de miniatura; espera las tuyas)
                                        → 2 guion → 3 voz → 4 montaje → 6 subida, solo para los temas que ya tienen miniatura
  python granja/granja.py revisar    -> agente 7 (retención y rotación de miniaturas) y, si devuelve algún tema, lo produce
  python granja/granja.py tema "…"   -> añade un tema tuyo (salta el agente 1); esperará tu miniatura como cualquier otro
  python granja/granja.py prompts    -> imprime los prompts de miniatura pendientes
  python granja/granja.py estado     -> resumen de la cola y del gasto
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comun as c
import a1_tendencias, a2_guionista, a3_voz, a4_animador, a5_miniaturas, a6_publicador, a7_retencion

# Qué fichero necesita cada etapa para continuar. La carpeta de trabajo no se conserva entre ejecuciones:
# si falta, el vídeo vuelve a la voz (el guion sí está guardado en videos.json, y no se vuelve a gastar en Claude).
NECESITA = {"animacion": "voz00.wav", "publicar": "video.mp4"}


def recuperar_atascados():
    for v in c.videos():
        f = NECESITA.get(v["etapa"])
        if f and not os.path.isfile(os.path.join(c.TRABAJO, v["id"], f)):
            c.actualizar(v, "voz", "se rehace desde la voz (faltan ficheros de una ejecución anterior)")


def cadena():
    recuperar_atascados()
    a5_miniaturas.ejecutar()      # libera los temas que ya tienen miniatura
    a2_guionista.ejecutar(); a3_voz.ejecutar(); a4_animador.ejecutar(); a6_publicador.ejecutar()


def prompts():
    a5_miniaturas.escribir_prompts()
    print(open(os.path.join(c.DATOS, "prompts_miniaturas.md"), encoding="utf-8").read())


def estado():
    for v in c.videos()[-30:]:
        extra = f" · https://youtu.be/{v['youtube_id']}" if v.get("youtube_id") else ""
        print(f"{v['id']}  {v['etapa']:<20} {(v.get('titulo_youtube') or v['tema'])[:70]}{extra}")
    print("\nLecciones aprendidas:")
    for l in c.lecciones()[-10:]:
        print(" -", l["leccion"])
    c.resumen_gasto()


if __name__ == "__main__":
    orden = sys.argv[1] if len(sys.argv) > 1 else "producir"
    if orden == "producir":
        a1_tendencias.ejecutar(); cadena()
    elif orden == "revisar":
        a7_retencion.ejecutar(); cadena()
    elif orden == "tema":
        c.nuevo_video(" ".join(sys.argv[2:]), etapa="miniatura", angulo="", puntuacion=None); cadena()
    elif orden == "prompts":
        prompts()
    elif orden == "estado":
        estado()
    else:
        sys.exit(__doc__)
    if orden in ("producir", "revisar", "tema"):
        c.resumen_gasto()
