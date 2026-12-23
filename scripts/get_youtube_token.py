# scripts/get_youtube_token.py
"""Ekbar nijer computer-e chaliye YouTube refresh token banao.

Usage:
  python scripts/get_youtube_token.py
  (YT_CLIENT_ID / YT_CLIENT_SECRET env-e thakle segulo nibe, na hole jiggesh korbe)

Browser khulbe, nijer YouTube channel-er Google account diye login + Allow
koro. Refresh token terminal-e dekhabe — seta sudhu GitHub Secret-e bosao,
karo sathe / chat-e share koro na.

Google Cloud-e OAuth client type hote hobe "Desktop app".
Scope: youtube.upload + youtube.force-ssl (thumbnail set-er jonno force-ssl
lagbei; purono upload-only token diye thumbnail 403 ashe).
"""
import getpass
import http.server
import json
import os
import sys
import threading
import urllib.parse
import urllib.request
import webbrowser

# upload = video upload; force-ssl = thumbnails.set shoho baki write kaj.
# Sudhu youtube.upload scope thakle thumbnail set 403 dey, tai dutai lagbe.
SCOPE = ("https://www.googleapis.com/auth/youtube.upload "
         "https://www.googleapis.com/auth/youtube.force-ssl")
REDIRECT = "http://localhost:8765/"


def main():
    client_id = os.environ.get("YT_CLIENT_ID", "").strip() or input(
        "YT_CLIENT_ID paste koro: ").strip()
    client_secret = os.environ.get("YT_CLIENT_SECRET", "").strip() or getpass.getpass(
        "YT_CLIENT_SECRET paste koro (dekhabe na): ").strip()
    if not client_id or not client_secret:
        sys.exit("❌ Client ID/secret khali.")

    auth_url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({
        "client_id": client_id,
        "redirect_uri": REDIRECT,
        "response_type": "code",
        "scope": SCOPE,
        "access_type": "offline",
        "prompt": "consent",
    })

    result = {}

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            result["code"] = (qs.get("code") or [None])[0]
            result["error"] = (qs.get("error") or [None])[0]
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write("<h2>Hoye geche! Ei tab bondho kore terminal-e firo.</h2>".encode())

        def log_message(self, *args):
            pass

    server = http.server.HTTPServer(("localhost", 8765), Handler)
    threading.Thread(target=server.handle_request, daemon=True).start()
    print("Browser khulchi... na khulle ei link-ta nije kholo:\n" + auth_url)
    webbrowser.open(auth_url)
    for _ in range(300):
        if "code" in result or "error" in result:
            break
        threading.Event().wait(1)
    server.server_close()
    if result.get("error") or not result.get("code"):
        sys.exit(f"❌ Login complete hoyni: {result.get('error') or 'timeout'}")

    data = urllib.parse.urlencode({
        "code": result["code"],
        "client_id": client_id,
        "client_secret": client_secret,
        "redirect_uri": REDIRECT,
        "grant_type": "authorization_code",
    }).encode()
    try:
        with urllib.request.urlopen(
                "https://oauth2.googleapis.com/token", data=data, timeout=60) as resp:
            payload = json.loads(resp.read())
    except Exception as exc:  # noqa: BLE001 - secret na dekhiye simple error
        sys.exit(f"❌ Token exchange fail: {exc.__class__.__name__}. "
                 "Client type 'Desktop app' kina check koro.")
    refresh = payload.get("refresh_token")
    if not refresh:
        sys.exit("❌ Refresh token aseni. Abar chalao (prompt=consent ache, "
                 "tai notun token ashar kotha).")
    print("\n✅ YT_REFRESH_TOKEN (sudhu GitHub Secret-e bosao, share koro na):\n")
    print(refresh)


if __name__ == "__main__":
    main()
