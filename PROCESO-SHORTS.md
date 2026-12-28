# Proceso de Shorts: rumores del Atleti, enero 2027

Documento de traspaso. Si lo lees en una sesión nueva, esto es todo el contexto.

## Objetivo
Un Short vertical (1080x1920, 25-40 s) por jugador sobre rumores de fichajes y salidas del Atlético para el mercado de invierno, del 12 dic 2026 al 10 ene 2027. Canal: Diario Colchonero.

## Archivos
- `calendario-shorts-enero-2027.md`: fechas, jugador de cada día, gancho, estructura y guiones de ejemplo.
- `portadas-shorts-enero-2027.md`: prompt de portada (9:16) y título en pantalla de cada vídeo.
- `.github/workflows/video-short-puestos.yml`: capítulo 1 (puestos que necesita el Atleti). Es la plantilla para los demás.

## Formato del workflow (igual que las previas)
- `workflow_dispatch`, ubuntu, Python: Pillow para las imágenes, edge-tts (voz `es-ES-AlvaroNeural`, rate +16 %, pitch -6Hz) y ffmpeg de imageio-ffmpeg.
- Un script crea las imágenes (`short.py`) y otro monta el vídeo (`montar.py`): lista `SEG` de (imagen, locución), zoom alterno, pausas recortadas.
- Escudos desde `public/escudos/`; si falta, respaldo dibujado.
- Resultado: artifact con el `.mp4` y las imágenes. Un workflow por capítulo.

## Reglas de contenido
- Todo es **rumor de prensa**: "según...", "suena", "se estudia". Nunca "ficha" ni "oficial".
- Etiqueta **RUMOR** visible en cada vídeo.
- Los jugadores marcados con ⚠️ en el calendario vienen de una sola fuente: verificar antes de publicar.
- Sin rostros generados de jugadores reales; fotos solo propias o con licencia.
- Cada vídeo cierra con una pregunta para comentarios y el teaser del siguiente.

## Estado
- Hecho (publicados o con vídeo): cap. 1 puestos, Lisandro, Zubimendi (cap. 3), Cardona (cap. 4) y Germán Valera (cap. 5, workflow `video-short-valera.yml`).
- Calendario actualizado el 22 dic: siguiente Caito (cap. 6, 23 dic), luego Dodô (Fiorentina, cap. 7, 24 dic), Sørloth, Lookman, Vargas, Ortiz, Ortiz, tablero final (30 dic), sin subida el 31 y el 1, y mercado el 2 ene (Hall y Morante pasan a reserva; antes: Hall (solo si sigue vivo), Sørloth, Lookman, Morante, Vargas, Ortiz, tablero final (30 dic), reserva (31 dic) y apertura del mercado (1-2 ene, por confirmar).
- "Gustavo Varela (Monza)" era un error: se sustituyó por Germán Valera (Elche).
- Regla: los días con contenido de partido no sale capítulo.
- Valera: no se cita el "principio de acuerdo" (solo lo daba una radio sin confirmar); se cuenta como "suena con fuerza".
- Caito (cap. 6) publicado el 23 dic. Dodô (cap. 7) montado el 24 dic. Siguiente: Sørloth (cap. 8). Antes necesitaba foto con fondo liso, capturas de Transfermarkt, escudo y frase de opinión.
- Limitación: la sesión en la nube no llega al servicio de voz; el vídeo se genera en GitHub Actions. El workflow debe estar en `main` para poder lanzarlo.

## Material que hace falta por vídeo
Portada 9:16 en `videos/imagenes/`, 1-2 fotos del jugador (con licencia), escudo PNG del club en `public/escudos/`, captura del titular (opcional), música en `assets/musica/` (opcional).

## Cómo pedir un capítulo
"Lee PROCESO-SHORTS.md y haz el capítulo N siguiendo el de `video-short-puestos.yml`."
