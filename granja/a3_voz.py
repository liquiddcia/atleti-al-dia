"""AGENTE 3 · VOZ
Pone la locución de cada escena con edge-tts (los mismos ajustes que los vídeos de previa) y
deja un .wav limpio por escena, con su duración, para el animador."""
import asyncio, os
import comun as c

A = "3·voz"
V = c.CFG["voz"]
FAKE = os.environ.get("GRANJA_FAKE_VOZ") == "1"   # pruebas sin red: un tono con la duración aproximada


def locutar(texto, mp3):
    texto = " ".join(texto.split())
    if FAKE:  # sin red
        c.run([c.ffmpeg(), "-y", "-f", "lavfi", "-i", f"sine=f=220:r=24000:d={max(len(texto) / 15, 1):.2f}", mp3]); return
    import edge_tts
    for intento in range(3):
        try:
            asyncio.run(edge_tts.Communicate(texto, V["voz"], rate=V["velocidad"], pitch=V["tono"]).save(mp3)); return
        except Exception as e:
            c.log(A, "reintento edge-tts", e)
    raise RuntimeError("edge-tts no responde")


def ejecutar():
    hechos = []
    for v in c.en_etapa("voz"):
        try:
            d = c.carpeta(v); duraciones = []
            for i, esc in enumerate(v["guion"]["escenas"]):
                mp3, wav = f"{d}/voz{i:02d}.mp3", f"{d}/voz{i:02d}.wav"
                locutar(esc["locucion"], mp3)
                # Quita silencios largos, da cuerpo a la voz y deja 0,12 s de aire al final.
                # En la primera escena no se deja nada de silencio al principio: el gancho entra ya.
                c.run([c.ffmpeg(), "-y", "-i", mp3, "-af",
                       "aresample=44100,silenceremove=start_periods=1:start_threshold=-45dB:stop_periods=-1:stop_duration=0.18:"
                       "stop_threshold=-45dB:stop_silence=0.15,bass=g=3:f=120,acompressor=threshold=0.1:ratio=2.5:attack=20:release=250,"
                       "apad=pad_dur=0.25", wav])
                duraciones.append(round(c.duracion(wav), 2))
            c.actualizar(v, "animacion", f"locución de {sum(duraciones):.0f} s", duraciones=duraciones)
            c.log(A, f"→ {len(duraciones)} cortes de voz, {sum(duraciones):.0f} s")
            hechos.append(v)
        except Exception as e:
            c.log(A, "ERROR", e); c.actualizar(v, "error", f"voz: {e}")
    return hechos


if __name__ == "__main__":
    ejecutar()
