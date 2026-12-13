"""AGENTE 6 · PUBLICADOR
Sube el vídeo a YouTube programado para la próxima hora de más audiencia (config.json → publicacion.horas_pico,
en la zona horaria del canal) sin pisar otro vídeo ya programado, y le pone tu miniatura principal."""
import datetime, os
import comun as c
import youtube as yt

A = "6·publicador"
P = c.CFG["publicacion"]
DIAS = ["lunes", "martes", "miercoles", "jueves", "viernes", "sabado", "domingo"]


def proximo_hueco():
    ocupados = {v.get("publicar_en") for v in c.videos() if v.get("publicar_en")}
    minimo = c.ahora() + datetime.timedelta(minutes=P["margen_minutos"])
    for dias in range(15):
        dia = (minimo + datetime.timedelta(days=dias)).date()
        for hora in sorted(P["horas_pico"].get(DIAS[dia.weekday()], [])):
            hh, mm = map(int, hora.split(":"))
            cuando = datetime.datetime(dia.year, dia.month, dia.day, hh, mm, tzinfo=c.TZ)
            if cuando >= minimo and cuando.isoformat() not in ocupados:
                return cuando
    return minimo


def ejecutar():
    hechos = []
    for v in c.en_etapa("publicar"):
        if c.PRUEBA:
            c.actualizar(v, "prueba_lista", "vídeo de prueba hecho, no se sube a YouTube")
            c.log(A, f"MODO PRUEBA: no se sube. Vídeo en {v['video']}"); continue
        if not yt.configurado():
            c.log(A, "faltan YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN: el vídeo queda hecho pero sin subir")
            c.actualizar(v, "listo_sin_publicar", "sin credenciales de YouTube"); continue
        try:
            g = v["guion"]; cuando = proximo_hueco()
            vid = yt.subir_video(v["video"], v["titulo_youtube"], g["descripcion"], g["etiquetas"], P["categoria_youtube"],
                                 publicar_en=cuando.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z"),
                                 privacidad=P["privacidad_final"])
            try:
                yt.poner_miniatura(vid, c.preparar_miniatura(c.miniaturas_de(v)[0], f"{c.carpeta(v)}/miniatura_0.jpg"))
            except Exception as e:  # el canal necesita estar verificado para miniaturas personalizadas
                c.log(A, "no se pudo poner la miniatura:", e)
            c.actualizar(v, "publicado", f"programado {c.fecha_es(cuando)}", youtube_id=vid, publicar_en=cuando.isoformat(),
                         miniatura_activa=0, pruebas_miniatura=[{"version": 0, "desde": cuando.isoformat()}])
            c.log(A, f"→ https://youtu.be/{vid} sale el {c.fecha_es(cuando)}"); hechos.append(v)
        except Exception as e:
            c.log(A, "ERROR", e); c.actualizar(v, "error", f"publicador: {e}")
    return hechos


if __name__ == "__main__":
    ejecutar()
