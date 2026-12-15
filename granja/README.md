# Granja de documentales de viajes para YouTube

Siete agentes que se pasan el trabajo como en una cadena de montaje, ejecutados solos con GitHub Actions
(`.github/workflows/granja.yml`). **Las miniaturas las haces tú** en ChatGPT con los prompts que te deja la granja,
y hasta que no hay miniatura no se gasta nada más en ese vídeo.

```
1 Tendencias ─▶ 5 Prompts de miniatura ─▶ (TÚ haces la miniatura) ─▶ 2 Guionista ─▶ 3 Voz ─▶ 4 Montaje ─▶ 6 Publicador ─▶ 7 Retención
   9/10                                                                  ▲                                                   │
                                                                         └──── la retención cae en los 3 primeros segundos ──┘
```

| Agente | Fichero | Modelo | Qué hace |
|---|---|---|---|
| 1 Tendencias | `a1_tendencias.py` | Haiku 5.5 | Mira qué vídeos largos de viajes y naturaleza despuntan en YouTube (los que multiplican las visitas medias de su canal), propone temas y los puntúa de 0 a 10. Pasa solo lo que llega al umbral (9) y respeta los topes semanales. |
| 5 Miniaturas | `a5_miniaturas.py` | Haiku 5.5 | Escribe el título y 3 prompts de miniatura por tema (`prompts_miniaturas.md`). Cuando encuentra tu imagen, libera el tema. |
| 2 Guionista | `a2_guionista.py` | Sonnet 5.5 | Investiga (3 búsquedas web como máximo), planifica capítulos y escribe la locución capítulo a capítulo, con palabras clave de vídeo de archivo por escena y un gancho de menos de 14 palabras al principio. |
| 3 Voz | `a3_voz.py` | – | edge-tts (`en-GB-RyanNeural`), quitando silencios largos. |
| 4 Montaje | `a4_animador.py` | – | Busca en Pexels clips para cada escena, los recorta a 4-8 s en 1080p y los encadena sin repetir ninguno. Música de fondo que se agacha con la voz. |
| 6 Publicador | `a6_publicador.py` | – | Sube el vídeo programado para la próxima hora pico libre y le pone tu miniatura principal. |
| 7 Retención | `a7_retencion.py` | Haiku 5.5 | A las 48 h mira la retención. Si a los 3 s queda menos del 70 %, diagnostica, guarda una lección para todos los guiones y devuelve el tema al guionista. Si dejaste varias miniaturas, las rota y deja la de más CTR. |

## Cómo hacer las miniaturas

1. Abre el último resumen de la ejecución en *Actions* (o `granja/datos/prompts_miniaturas.md`).
2. Para cada vídeo hay 3 prompts. Genera la imagen en ChatGPT, añade el texto con Canva y guárdala con el nombre que se indica:
   `<id>.jpg` (obligatoria), `<id>_2.jpg` y `<id>_3.jpg` (opcionales).
3. Súbelas en GitHub a la rama **`granja-datos`**, carpeta **`miniaturas/`** (*Add file → Upload files*).
4. En la siguiente ejecución, ese vídeo pasa a guion, voz, montaje y subida.

Con una sola miniatura, esa es la que se pone. Con varias, el agente 7 las va rotando (48 h cada una) en el vídeo ya publicado.

## Cómo se ejecuta

- **Producir** (una vez al día): agentes 1 → 5 y, para los temas que ya tienen miniatura, 2 → 3 → 4 → 6.
- **Revisar** (cada 6 horas): agente 7, y si devuelve algún tema, lo produce.
- A mano, en *Actions → Granja de vídeos → Run workflow*: `producir`, `revisar`, `prompts` o `tema` (añade un tema tuyo).

El estado (cola de vídeos, lecciones y gasto) vive en la rama `granja-datos`. En local: `pip install -r granja/requirements.txt`
y `python granja/granja.py estado | producir | revisar | prompts | tema "…"`.

## Puesta en marcha (una vez)

**Crea un canal nuevo de YouTube para los documentales** (no uses el de otro tema) y guarda estos secretos en GitHub
(*Settings → Secrets and variables → Actions*):

| Secreto | Para qué | Cómo conseguirlo |
|---|---|---|
| `ANTHROPIC_API_KEY` | Agentes 1, 2, 5 y 7 | console.anthropic.com → API Keys (puede ser la misma de tu web) |
| `PEXELS_API_KEY` | Vídeo de archivo | pexels.com/api (gratis) |
| `PIXABAY_API_KEY` | Vídeo de archivo, si Pexels no da claves | pixabay.com/api/docs (gratis, al registrarte). Se usa solo si no hay `PEXELS_API_KEY` |
| `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN` | Subir, poner miniaturas y leer la retención | `python granja/obtener_token.py`, entrando con la cuenta del canal nuevo (instrucciones dentro del fichero) |
| `YT_API_KEY` (opcional) | Buscar tendencias sin gastar cuota del canal | Google Cloud → Credenciales → Clave de API |

Además: el canal tiene que estar **verificado** para poner miniaturas personalizadas, y la cuota gratuita de la API de YouTube
(10 000 unidades al día) da para unas 6 subidas diarias.

## Gasto

Cada ejecución termina con una línea `[gasto] esta ejecución ≈ … $ · últimos 30 días ≈ … $`, calculada con los tokens reales
que devuelve Anthropic (la búsqueda web no está incluida). Para no gastar de más:
- `tendencias.max_videos_por_semana` (2) y `tendencias.max_pendientes` (3).
- `guion.duracion_objetivo_minutos` (30): empieza corto; un guion de 60 minutos cuesta el doble.
- `modelos`: Haiku 5.5 en todo y Sonnet 5.5 solo en el guion. Para más calidad, cambia `guion` a `claude-opus-5-5`.
- Pon un límite mensual en console.anthropic.com → *Limits* para que nunca se coma el saldo de tu web.

## Ajustes (`config.json`)

- `publicacion.horas_pico`: cuándo publicar (hora de Nueva York). Son valores de partida: ajústalos con YouTube Studio →
  Estadísticas → Audiencia cuando haya datos.
- `publicacion.privacidad_final`: ponlo a `"private"` para revisar los primeros vídeos antes de que salgan.
- `retencion.minimo_a_los_3s`, `rehacer_video`, `max_reintentos`: el bucle 7 → 2.
- Música propia: deja mp3 en `assets/musica/` y se usa en lugar de la sintetizada.

## Límites a tener en cuenta

- **No he probado Pexels ni edge-tts ni YouTube con datos reales** (desde el entorno de desarrollo no hay acceso). Todo lo demás
  está probado de punta a punta con esos servicios simulados. La primera ejecución real es la prueba de verdad: empieza con
  `privacidad_final` en `"private"`.
- Pexels permite 200 peticiones por hora: un documental de 30 minutos usa unas 100.
- Vídeo de archivo y voz sintética es justo lo que YouTube vigila como contenido masivo. Los guiones propios y los datos verificados
  ayudan, pero no hay garantía de monetización.
- **Rehacer un vídeo** con poca retención sale como vídeo nuevo, con el mismo título y miniaturas: YouTube no deja cambiar el
  archivo de uno publicado. Para que solo aprenda la lección, pon `retencion.rehacer_video` a `false`.
- La API de YouTube Analytics da los datos con 1-3 días de retraso; por eso el agente 7 espera 48 horas.
