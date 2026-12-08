# Diario Colchonero — normas del canal (memoria permanente)

Canal de YouTube/TikTok "Diario Colchonero" sobre el Atlético de Madrid. Web: diariocolchonero.com (no "Atlético al Día").

## Imagen
- **Escudos: siempre del mismo tamaño (misma altura).** `esc`, `esc_halo` (scripts/paneles.py) y `_escudo` (scripts/ficha_partido.py) ya los escalan por altura; usar el mismo tamaño para escudos emparejados. Con escudos muy anchos (p. ej. el óvalo del PSV) meter los dos en la MISMA CAJA (mismo alto máximo y mismo ancho máximo) para que se vean iguales; si no, el ancho parece más grande.
- Logo: el oso (`public/imagenes/logo-canal.jpg`, `public/banner.png`). No usar `public/logo.png` (logo antiguo).
- No usar la foto del Cholo de Bolavip que se borró.
- Si el usuario manda su propia portada, sustituye a la generada (comentar la línea que guarda la portada en el script).
- Portadas del Short y del largo, siempre distintas.

## Textos y guion
- Escribir "Oblak" (nunca "Jan Oblak") y "River" (no "River Plate").
- La fuente que cita el usuario es "Fabrizio Fauno" (no Fabrizio Romano).
- No citar periodistas ni medios en los guiones.
- Ficha y datos del post-partido: solo con los datos que pase el usuario.
- Short y largo no dicen lo mismo con las mismas palabras.
- Pronunciación: aplicar siempre `scripts/nombres.py` (Giuliano→Yuliano, etc.); añadir ahí los nombres nuevos.
- El usuario no graba su voz.

## Entrega y subida
- Entregar siempre los archivos con SendUserFile.
- Con cada vídeo: título, descripción (con serie), etiquetas, comentario fijado y hora de subida; textos de TikTok si se piden.
- Con cada vídeo, también título y descripción en INGLÉS para añadir en YouTube Studio → Idiomas → Añadir idioma → Inglés → Título y descripción (desde el navegador en versión ordenador). El vídeo sigue siendo en español: no subir versiones en inglés al canal ni mezclar idiomas en el título.
- Recordar marcar contenido generado con IA en YouTube/TikTok.
- Los mp4 no se suben al repo.
- Nunca publicar en el canal público de Telegram.
- Nada de claves API en el chat: los secretos los crea el usuario en GitHub.
- Si el usuario dice "espera / te paso más fotos", no hacer nada hasta que diga que sigamos.
- Pendiente: subida automática a YouTube (ver PENDIENTES.md); empezar solo cuando el usuario lo pida.
