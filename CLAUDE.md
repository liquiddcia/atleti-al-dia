# Diario Colchonero — normas del canal (memoria permanente)

Canal de YouTube/TikTok "Diario Colchonero" sobre el Atlético de Madrid. Web: diariocolchonero.com (no "Atlético al Día").

## Imagen
- **Escudos: siempre del mismo tamaño (misma altura).** `esc`, `esc_halo` (scripts/paneles.py) y `_escudo` (scripts/ficha_partido.py) ya los escalan por altura; usar el mismo tamaño para escudos emparejados. Con escudos muy anchos (p. ej. el óvalo del PSV) meter los dos en la MISMA CAJA (mismo alto máximo y mismo ancho máximo) para que se vean iguales; si no, el ancho parece más grande.
- Logo: el oso (`public/imagenes/logo-canal.jpg`, `public/banner.png`). No usar `public/logo.png` (logo antiguo).
- No usar la foto del Cholo de Bolavip que se borró.
- Si el usuario manda su propia portada, sustituye a la generada (comentar la línea que guarda la portada en el script).
- Portadas del Short y del largo, siempre distintas.
- Logo del canal (el oso) en TODAS las portadas: arriba a la izquierda, pequeño (~140 px en 1080x1920, `logo(im, 110, 40, 140)` de scripts/paneles.py) y sin texto, para que no quite fuerza al titular. También en las portadas que mande el usuario.

- Pantalla final del canal (`scripts/cierre.py` → `videos/imagenes/cierre/cierre_vertical.png`: oso, Metropolitano, SUSCRÍBETE): sale ~2,3 s sin voz al final de TODOS los Shorts (scripts/plato/vertical.py), animada: el oso ruge (fotogramas de la animación del usuario en `videos/imagenes/cierre/oso_anim/`), la mano pulsa el botón y suena la campana. Las capas ya dibujadas están en `videos/imagenes/cierre/capas/` (si se cambia el diseño, `python3 scripts/cierre.py` las regenera). `"cierre": "fija"` usa la imagen fija; `"cierre": false` la quita.

## Textos y guion
- Escribir "Oblak" (nunca "Jan Oblak") y "River" (no "River Plate").
- La fuente que cita el usuario es "Fabrizio Fauno" (no Fabrizio Romano).
- No citar periodistas ni medios en los guiones.
- Ficha y datos del post-partido: solo con los datos que pase el usuario.
- Short y largo no dicen lo mismo con las mismas palabras.
- Pronunciación: aplicar siempre `scripts/nombres.py` (Giuliano→Yuliano, etc.); añadir ahí los nombres nuevos.
- El usuario no graba su voz.
- Velocidad de la voz (ene 2027, el usuario: «me duermo escuchándolo»): más rápida. Por defecto `VELOCIDAD = "+18%"`, `HUECO = 0.2` y silencios internos a 0,11 s (punto medio: con 0,25/0,15 «largas», con 0,12/0,07 «muy cortos») en scripts/plato/demo.py, para Shorts y largos. En los largos NO bajar la velocidad para estirar ("-2%" ya no): para llegar a 15 min, más guion (~3.000 palabras).
- Voz: la de siempre, sin "tono" por frase (se probó con tonos y el usuario prefiere la de siempre). La opción "tono" existe en scripts/plato/demo.py solo si la pide.

## Shorts (según los datos de retención del canal, dic 2026)
- Lo que decide las vistas es "Se quedaron viendo" (vistos vs deslizados): >55 % → +1.000 vistas; <45 % → 100-200.
- Duración: 40-55 s (no "lo más largo posible"). Los de 1:10+ retienen mucho peor.
- Segundo 0: frase de choque + titular grande, sin presentación ni contexto.
- Segundos 3-10: el dato o la respuesta clave (ahí es donde más gente se va).
- Temas que funcionan: Barça/Madrid/liderato, polémicas del Cholo, fichajes de nombres conocidos con rival grande, relevo de Oblak. Noticias "tranquilas" → buscarles un ángulo de conflicto.
- Previas: un solo ángulo fuerte, no un repaso de once/bajas/datos.
- Títulos: el gancho delante (nunca empezar por "POST PARTIDO |" o "PREVIA COLCHONERA |").
- Un tema por Short; si hay más, dos Shorts.
- Caso que funcionó (Celta 0-2, dic 2026: 1.244 vistas en 3,5 h, 3,4× lo habitual, 97 % feed de Shorts, 40 % visto): frase polémica de Simeone tras ganar («cero tranquilidad»), portada del usuario con la cara del Cholo grande y una pregunta, título con el resultado delante y luego el gancho («🚨 CELTA 0-2 ATLÉTICO | ¡¡SIMEONE AVISA: «CERO TRANQUILIDAD»!!»), un solo ángulo.
- Fórmula "nombre grande" (un Short de otro canal, "¿Phil Foden al Atlético?", 33K vistas con 500 suscriptores): cuando haya un rumor REAL con una estrella (aunque sea un sondeo), Short de ~50 s:
  - Segundo 0: "¿[ESTRELLA] AL ATLETI?" en titular y la primera frase ("El Atlético quiere fichar a X y esto podría cambiarlo todo"), sin presentación.
  - Luego: por qué encaja (2-3 virtudes), el problema (su club, el precio) y el plan o el dato real.
  - Cierre con una pregunta fácil: "¿Te imaginas a X en el Atleti?".
  - Portada con la cara del jugador muy grande y la pregunta.
  - Solo con datos reales (los que pase el usuario, p. ej. Fabrizio Fauno): nunca inventar fichajes ni inflar rumores.

## Entrega y subida
- Los json de cada vídeo van en su carpeta: `videos/1-noticias-diarias`, `2-rumores-y-fichajes`, `3-previas`, `4-post`, `5-rueda-de-prensa` (también entrevistas y declaraciones). Las imágenes, en `videos/imagenes/<nombre>/`. Los workflows encuentran el json solo con el nombre.
- Entregar siempre los archivos con SendUserFile.
- Con cada vídeo: título, descripción (con serie), etiquetas, comentario fijado y hora de subida; textos de TikTok si se piden.
- NO dar título ni descripción en inglés (el usuario no los quiere; el Short de Celta 0-2, sin inglés, hizo 1.244 vistas en 3,5 h). Solo si los pide.
- Recordar marcar contenido generado con IA en YouTube/TikTok.
- Los mp4 no se suben al repo.
- Nunca publicar en el canal público de Telegram.
- Nada de claves API en el chat: los secretos los crea el usuario en GitHub.
- Si el usuario dice "espera / te paso más fotos", no hacer nada hasta que diga que sigamos.
- Pendiente: subida automática a YouTube (ver PENDIENTES.md); empezar solo cuando el usuario lo pida.
