# Pendientes

## Subida automática a YouTube

Estado: pendiente (pedido el 5 dic 2026).

Objetivo: que cada vídeo renderizado por el workflow `video-plato.yml` se suba solo al canal de YouTube de Diario Colchonero con título, descripción, etiquetas, miniatura y hora programada.

Pasos:
1. El usuario crea un proyecto en Google Cloud, activa la YouTube Data API v3 y genera credenciales OAuth (le guiamos paso a paso).
2. El usuario guarda el token como secreto en GitHub él mismo (nunca por el chat).
3. Añadir al workflow un paso de subida que lea los metadatos del vídeo (título, descripción, etiquetas, miniatura, fecha de publicación) desde el JSON del vídeo.
4. Probar con un vídeo en privado antes de usarlo en público.

A mano seguirá haciendo falta: marcar el contenido como generado con IA y fijar el comentario (la API no lo permite).

Descartado por ahora:
- TikTok: la API exige una app auditada por TikTok; hasta entonces solo publica en privado.
- Instagram: requiere cuenta profesional, página de Facebook y app de Meta.
