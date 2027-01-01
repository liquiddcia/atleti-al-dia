"""Pone una imagen de portada (la miniatura) al principio de un vídeo ya hecho."""
import os, subprocess
import plato_render as pr

def poner(ruta, video, destino, w, h, seg=1.6, fps=30):
    subprocess.run([pr.FFMPEG, "-y", "-loglevel", "error", "-loop", "1", "-framerate", str(fps), "-t", str(seg), "-i", ruta,
                    "-i", video, "-filter_complex",
                    f"[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1,format=yuv420p,"
                    f"zoompan=z='1+0.0008*on':d=1:s={w}x{h}:fps={fps},fade=t=out:st={seg - 0.25}:d=0.25[a];"
                    f"[1:v]setsar=1,format=yuv420p[b];[a][b]concat=n=2:v=1:a=0[v];"
                    f"[1:a]adelay={int(seg * 1000)}|{int(seg * 1000)}[au]",
                    "-map", "[v]", "-map", "[au]", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", destino], check=True)
    os.remove(video)
    print("Portada añadida al principio:", destino)


def cierre(ruta, video, destino, w, h, seg=2.0, fps=30):
    """Pone la pantalla final del canal (scripts/cierre.py) a pantalla completa al final, sin voz.
    `ruta` puede ser la imagen fija (.png/.jpg) o el cierre animado (.mp4)."""
    anim = ruta.lower().endswith(".mp4")
    if anim:
        seg = float(subprocess.run([pr.FFMPEG, "-i", ruta], capture_output=True, text=True).stderr
                    .split("Duration: ")[1].split(",")[0].split(":")[-1]) + 0.0
    entrada = ["-i", ruta] if anim else ["-loop", "1", "-framerate", str(fps), "-t", str(seg), "-i", ruta]
    mov = f"fps={fps}" if anim else f"zoompan=z='1+0.0006*on':d=1:s={w}x{h}:fps={fps}"
    subprocess.run([pr.FFMPEG, "-y", "-loglevel", "error", "-i", video, *entrada,
                    "-f", "lavfi", "-t", str(seg), "-i", "anullsrc=r=44100:cl=stereo", "-filter_complex",
                    f"[0:v]setsar=1,format=yuv420p,fps={fps}[a];"
                    f"[1:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1,format=yuv420p,"
                    f"{mov},fade=t=in:st=0:d=0.2[b];"
                    f"[0:a]aformat=sample_rates=44100:channel_layouts=stereo[aa];"
                    f"[2:a]aformat=sample_rates=44100:channel_layouts=stereo[ba];"
                    f"[a][aa][b][ba]concat=n=2:v=1:a=1[v][au]",
                    "-map", "[v]", "-map", "[au]", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", destino], check=True)
    os.remove(video)
    print("Pantalla final añadida:", destino)
