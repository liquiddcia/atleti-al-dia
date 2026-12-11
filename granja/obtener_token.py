"""Ejecútalo UNA vez en tu ordenador para conseguir el YT_REFRESH_TOKEN del canal.

1. En console.cloud.google.com: crea un proyecto, activa «YouTube Data API v3» y «YouTube Analytics API»,
   configura la pantalla de consentimiento (tipo Externo, añade tu cuenta como usuario de prueba y
   publícala en «En producción» para que el token no caduque a los 7 días) y crea unas credenciales
   OAuth de tipo «Aplicación de escritorio».
2. python granja/obtener_token.py TU_CLIENT_ID TU_CLIENT_SECRET
3. Se abre el navegador: entra con la cuenta de Google que gestiona el canal y acepta.
4. Copia los tres valores que imprime a los secretos del repositorio en GitHub
   (Settings → Secrets and variables → Actions).
"""
import http.server, json, sys, urllib.parse, urllib.request, webbrowser

ALCANCES = "https://www.googleapis.com/auth/youtube https://www.googleapis.com/auth/yt-analytics.readonly"
PUERTO = 8765


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    cid, secreto = sys.argv[1], sys.argv[2]
    redir = f"http://127.0.0.1:{PUERTO}/"
    url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({
        "client_id": cid, "redirect_uri": redir, "response_type": "code", "scope": ALCANCES,
        "access_type": "offline", "prompt": "consent"})
    codigo = {}

    class Manejador(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            codigo["v"] = q.get("code", [None])[0]
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers()
            self.wfile.write("Listo. Ya puedes cerrar esta pestaña.".encode())

        def log_message(self, *a):
            pass

    print("Abriendo el navegador… si no se abre, entra en:\n" + url)
    webbrowser.open(url)
    srv = http.server.HTTPServer(("127.0.0.1", PUERTO), Manejador)
    while not codigo.get("v"):
        srv.handle_request()
    datos = urllib.parse.urlencode({"code": codigo["v"], "client_id": cid, "client_secret": secreto,
                                    "redirect_uri": redir, "grant_type": "authorization_code"}).encode()
    r = json.loads(urllib.request.urlopen("https://oauth2.googleapis.com/token", datos).read())
    if "refresh_token" not in r:
        sys.exit("Google no devolvió refresh_token: " + json.dumps(r))
    print("\nGuarda estos secretos en GitHub:\n")
    print("YT_CLIENT_ID     =", cid)
    print("YT_CLIENT_SECRET =", secreto)
    print("YT_REFRESH_TOKEN =", r["refresh_token"])


if __name__ == "__main__":
    main()
