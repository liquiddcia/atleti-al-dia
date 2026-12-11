# Granja de vídeos para YouTube

Siete agentes que se pasan el trabajo como en una cadena de montaje. Se ejecutan solos con
GitHub Actions (`.github/workflows/granja.yml`).

```
 ┌──────────────┐ 10/10 ┌────────────┐      ┌──────┐      ┌──────────┐      ┌──────────────┐      ┌────────────┐
 │1 Tendencias  │──────▶│2 Guionista │─────▶│3 Voz │─────▶│4 Animador│─────▶│5 Miniaturas  │─────▶│6 Publicador│
 └──────────────┘       └────────────┘      └──────┘      └──────────┘      │  10 versiones│      └─────┬──────┘
                              ▲                                              └──────────────┘            │
                              │ la retención cae en los 3 primeros segundos                              ▼
                              └────────────────────────────────────────────────────────────────── ┌────────────┐
                                                                                                    │7 Retención │
                                                                                                    └────────────┘
```

| Agente | Fichero | Qué hace |
|---|---|---|
| 1 Tendencias | `a1_tendencias.py` | Lee Google News del nicho (últimas 48 h) y los vídeos que despuntan en YouTube (72 h, con su multiplicador sobre la media del canal que los sube). Claude puntúa cada tema de 0 a 10. **Solo pasa lo que saca 10/10** (`tendencias.umbral`). |
| 2 Guionista | `a2_guionista.py` | Investiga el tema con búsqueda web, escribe el guion escena a escena (gancho en los 3 primeros segundos, bucles abiertos, plantilla visual por escena) y aplica las lecciones aprendidas por el agente 7. |
| 3 Voz | `a3_voz.py` | Locución con edge-tts (`es-ES-AlvaroNeural`, los ajustes de las previas), quitando silencios. |
| 4 Animador | `a4_animador.py` | Dibuja cada escena (7 plantillas: portada, cifras, comparativa, lista, cronología, cita, frase) y la anima **sin repetirse**: entrada del contenido, movimiento de cámara y transición distintos en cada escena, sin repetir combinación hasta gastarlas todas. Música que se agacha con la voz y *whoosh* en cada cambio. |
| 5 Miniaturas | `a5_miniaturas.py` | 10 miniaturas con textos, estilos y colores distintos. Claude las ordena por clics esperados y se pone la primera. |
| 6 Publicador | `a6_publicador.py` | Sube el vídeo programado para la siguiente hora pico libre (`publicacion.horas_pico`) y le pone la miniatura. |
| 7 Retención | `a7_retencion.py` | A las 48 h mira la curva de retención. Si a los 3 s queda menos del 70 % (`retencion.minimo_a_los_3s`), Claude diagnostica el arranque, guarda una lección para todos los guiones futuros y **devuelve el tema al guionista** para rehacerlo con otro gancho. Además rota las 3 mejores miniaturas (48 h cada una), mide el CTR real y deja fija la ganadora. |

## Cómo se ejecuta

- **Producir** (08:13 y 16:13, hora de Madrid en invierno): agentes 1 → 6.
- **Revisar** (cada 6 horas): agente 7, y si devuelve algún tema, la cadena 2 → 6.
- A mano, desde *Actions → Granja de vídeos → Run workflow*: `producir`, `revisar` o `tema` (salta el agente 1 y hace el vídeo del tema que escribas).

El estado (cola de vídeos y lecciones) vive en la rama `granja-datos`: `videos.json` y `lecciones.json`.
Cada vídeo, sus 10 miniaturas y los fotogramas quedan 14 días como artefacto de la ejecución.

En local: `pip install -r granja/requirements.txt` y `python granja/granja.py estado | producir | revisar | tema "…"`.

## Puesta en marcha (una vez)

Secretos del repositorio en GitHub (*Settings → Secrets and variables → Actions*):

| Secreto | Para qué | Cómo conseguirlo |
|---|---|---|
| `ANTHROPIC_API_KEY` | Agentes 1, 2, 5 y 7 | console.anthropic.com → API Keys |
| `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN` | Subir, poner miniaturas y leer la retención | `python granja/obtener_token.py` (instrucciones dentro del fichero) |
| `YT_API_KEY` (opcional) | Buscar tendencias en YouTube sin gastar cuota del canal | Google Cloud → Credenciales → Clave de API |

Sin los secretos de YouTube la granja funciona igual hasta el agente 5 y deja el vídeo en los
artefactos para subirlo a mano.

Además: el canal tiene que estar **verificado** en YouTube para poder poner miniaturas
personalizadas, y la cuota gratuita de la API (10 000 unidades/día) da para unos 5 vídeos al día
(cada subida cuesta ~1 600).

## Ajustes (`config.json`)

- `tendencias.umbral`: 10 = solo los 10/10. Con 9 saldrán más vídeos.
- `tendencias.max_videos_por_ejecucion`: tope de vídeos por pasada.
- `publicacion.horas_pico`: cuándo publicar cada día. Ajústalo con YouTube Studio → Estadísticas → Audiencia → «Cuándo están en YouTube tus espectadores» (la API no da ese dato).
- `retencion.minimo_a_los_3s`, `rehacer_video`, `max_reintentos`: el bucle 7 → 2.
- `voz`, `guion.duracion_objetivo_segundos`, `miniaturas.versiones`…
- Música propia: deja mp3 en `assets/musica/` y se usa en lugar de la sintetizada.

## Límites a tener en cuenta

- **«Coge la miniatura que más clics saca»**: antes de publicar no hay clics, así que la primera la elige Claude y después el agente 7 hace el test real por turnos. La prueba A/B nativa de YouTube (*Probar y comparar*) no tiene API.
- **Rehacer un vídeo** con poca retención sale como vídeo nuevo: YouTube no deja cambiar el archivo de uno publicado. Si prefieres que solo aprenda la lección sin repetir el tema, pon `retencion.rehacer_video` a `false`.
- YouTube Analytics da los datos con 1-3 días de retraso, por eso el agente 7 espera 48 h.
- Nada se inventa a propósito (el guionista trabaja con un dossier de búsqueda web y tiene prohibido inventar datos), pero conviene echar un ojo a los primeros vídeos antes de dejarlo en piloto automático: puedes poner `publicacion.privacidad_final` a `"private"` para revisarlos antes de publicarlos.
