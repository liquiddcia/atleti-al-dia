"""Acceso a YouTube (Data API v3 y Analytics API v2) con un refresh token OAuth.

Variables de entorno (secretos de GitHub):
  YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN   -> subir, cambiar miniaturas, leer retención
  YT_API_KEY (opcional)                              -> buscar tendencias sin gastar cuota del canal
Para conseguir el refresh token, ejecuta en tu ordenador: python granja/obtener_token.py
"""
import json, os, time, urllib.request, urllib.parse, urllib.error

_token = {"valor": None, "caduca": 0}


def configurado():
    return all(os.environ.get(k) for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"))


def _token_acceso():
    if _token["valor"] and time.time() < _token["caduca"] - 60:
        return _token["valor"]
    datos = urllib.parse.urlencode({
        "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
    r = json.loads(urllib.request.urlopen("https://oauth2.googleapis.com/token", datos, timeout=30).read())
    _token.update(valor=r["access_token"], caduca=time.time() + r.get("expires_in", 3600))
    return _token["valor"]


def _peticion(metodo, url, cuerpo=None, cabeceras=None, auth=True, crudo=False):
    cab = dict(cabeceras or {})
    if auth:
        cab["Authorization"] = "Bearer " + _token_acceso()
    if isinstance(cuerpo, (dict, list)):
        cuerpo = json.dumps(cuerpo).encode(); cab.setdefault("Content-Type", "application/json")
    req = urllib.request.Request(url, data=cuerpo, headers=cab, method=metodo)
    try:
        resp = urllib.request.urlopen(req, timeout=600)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"YouTube {metodo} {url.split('?')[0]} -> {e.code}: {e.read().decode(errors='ignore')[:800]}")
    if crudo:
        return resp
    texto = resp.read()
    return json.loads(texto) if texto else {}


API = "https://www.googleapis.com/youtube/v3/"


def get(recurso, **params):
    # Con clave de API se usa para todo lo público; si no hay, se tira del OAuth del canal.
    clave = os.environ.get("YT_API_KEY")
    if clave:
        params["key"] = clave
        return _peticion("GET", API + recurso + "?" + urllib.parse.urlencode(params), auth=False)
    return _peticion("GET", API + recurso + "?" + urllib.parse.urlencode(params))


def puede_buscar():
    return configurado() or bool(os.environ.get("YT_API_KEY"))


def subir_video(ruta, titulo, descripcion, etiquetas, categoria, publicar_en=None, privacidad="public"):
    """Subida reanudable. Con publicar_en (ISO 8601) queda privado y YouTube lo publica a esa hora."""
    estado = {"privacyStatus": "private" if publicar_en else privacidad, "selfDeclaredMadeForKids": False}
    if publicar_en:
        estado["publishAt"] = publicar_en
    meta = {"snippet": {"title": titulo[:100], "description": descripcion[:4900], "tags": etiquetas[:30],
                        "categoryId": categoria, "defaultLanguage": "es", "defaultAudioLanguage": "es"},
            "status": estado}
    tam = os.path.getsize(ruta)
    resp = _peticion("POST", "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
                     meta, {"X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(tam)}, crudo=True)
    destino = resp.headers["Location"]
    with open(ruta, "rb") as f:  # se envía en streaming: un vídeo largo pesa varios GB
        r = _peticion("PUT", destino, f, {"Content-Type": "video/mp4", "Content-Length": str(tam)})
    return r["id"]


def poner_miniatura(video_id, ruta_jpg):
    with open(ruta_jpg, "rb") as f:
        _peticion("POST", f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={video_id}",
                  f.read(), {"Content-Type": "image/jpeg"})


def informe(metricas, inicio, fin, dimensiones=None, filtros=None):
    p = {"ids": "channel==MINE", "metrics": metricas, "startDate": inicio, "endDate": fin}
    if dimensiones:
        p["dimensions"] = dimensiones
    if filtros:
        p["filters"] = filtros
    r = _peticion("GET", "https://youtubeanalytics.googleapis.com/v2/reports?" + urllib.parse.urlencode(p))
    cols = [c["name"] for c in r.get("columnHeaders", [])]
    return [dict(zip(cols, fila)) for fila in r.get("rows", []) or []]
