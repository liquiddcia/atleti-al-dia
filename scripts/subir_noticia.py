"""Sube a la web (tabla noticias de Supabase) las noticias escritas a mano en noticias/*.json.

Se publican directamente en la web y NO se envían al canal de Telegram.
Si una noticia ya está subida (misma clave en titulo_original), no se repite.
Necesita SUPABASE_URL y SUPABASE_SERVICE_KEY (secretos de GitHub).
"""
import datetime, glob, json, os, sys, urllib.parse, urllib.request

for s in ("SUPABASE_URL", "SUPABASE_SERVICE_KEY"):
    if not os.environ.get(s):
        sys.exit(f"::error::Falta el secreto {s} en GitHub (Settings → Secrets and variables → Actions)")

URL = os.environ["SUPABASE_URL"].rstrip("/") + "/rest/v1/noticias"
KEY = os.environ["SUPABASE_SERVICE_KEY"]
CAB = {"apikey": KEY, "Authorization": "Bearer " + KEY, "Content-Type": "application/json"}


def pedir(metodo, url, cuerpo=None, extra=None):
    req = urllib.request.Request(url, method=metodo, headers={**CAB, **(extra or {})},
                                 data=json.dumps(cuerpo).encode() if cuerpo is not None else None)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read() or b"null")


fallos = 0
for ruta in sorted(glob.glob("noticias/*.json")):
    n = json.load(open(ruta, encoding="utf-8"))
    clave = n["clave"]
    ya = pedir("GET", URL + "?select=id&titulo_original=eq." + urllib.parse.quote(clave))
    if ya:
        print(f"{ruta}: ya estaba subida (id {ya[0]['id']})")
        continue
    fila = {
        "categoria": n.get("categoria", "liga"),
        "titular": n["titular"],
        "resumen": n["resumen"],
        "cuerpo": n["cuerpo"],
        "fuentes": "Diario Colchonero",
        "enlace_original": "https://diariocolchonero.com",
        "titulo_original": clave,
        "publicado_en": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "oculta": False,
        "borrador": False,
    }
    for c in ("imagen_url", "video_url"):
        if n.get(c):
            fila[c] = n[c]
    try:
        r = pedir("POST", URL, fila, {"Prefer": "return=representation"})
        print(f"{ruta}: subida con id {r[0]['id']}")
    except urllib.error.HTTPError as e:
        print(f"::error::{ruta}: {e.code} {e.read().decode()[:300]}")
        fallos += 1
sys.exit(1 if fallos else 0)
