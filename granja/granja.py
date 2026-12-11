"""Orquestador de la granja de vídeos.

  python granja/granja.py producir   -> agentes 1→2→3→4→5→6 (busca tema, y si da 10/10 lo produce y lo programa)
  python granja/granja.py revisar    -> agente 7 (retención de los publicados y rotación de miniaturas);
                                        si devuelve algún tema al guionista, lo produce en la misma ejecución
  python granja/granja.py tema "…"   -> se salta el agente 1 y produce ese tema directamente
  python granja/granja.py estado     -> resumen de la cola
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comun as c
import a1_tendencias, a2_guionista, a3_voz, a4_animador, a5_miniaturas, a6_publicador, a7_retencion

# Qué fichero necesita cada etapa para continuar. La carpeta de trabajo no se conserva entre
# ejecuciones: si falta, el vídeo vuelve a la voz (el guion sí está guardado en videos.json).
NECESITA = {"animacion": "voz00.wav", "miniaturas": "video.mp4", "publicar": "miniatura00.jpg"}


def recuperar_atascados():
    for v in c.videos():
        f = NECESITA.get(v["etapa"])
        if f and not os.path.isfile(os.path.join(c.TRABAJO, v["id"], f)):
            c.actualizar(v, "voz", "se rehace desde la voz (faltan ficheros de una ejecución anterior)")


def cadena(desde_guion=True):
    recuperar_atascados()
    if desde_guion:
        a2_guionista.ejecutar()
    a3_voz.ejecutar(); a4_animador.ejecutar(); a5_miniaturas.ejecutar(); a6_publicador.ejecutar()


def estado():
    for v in c.videos()[-30:]:
        extra = f" · https://youtu.be/{v['youtube_id']}" if v.get("youtube_id") else ""
        print(f"{v['id']}  {v['etapa']:<20} {v['tema'][:70]}{extra}")
    print("\nLecciones aprendidas:")
    for l in c.lecciones()[-10:]:
        print(" -", l["leccion"])


if __name__ == "__main__":
    orden = sys.argv[1] if len(sys.argv) > 1 else "producir"
    if orden == "producir":
        a1_tendencias.ejecutar(); cadena()
    elif orden == "revisar":
        a7_retencion.ejecutar(); cadena()
    elif orden == "tema":
        c.nuevo_video(" ".join(sys.argv[2:]), angulo="", puntuacion=None, fuentes=[]); cadena()
    elif orden == "estado":
        estado()
    else:
        sys.exit(__doc__)
