# CasaClic - envío de vídeos a TikTok como BORRADOR (Content Posting API, modo "Upload").
# El vídeo llega a la bandeja de TikTok de casaclic_oficial; Jose Miguel solo pulsa «Publicar».
#
# Secretos de GitHub: TT_CLIENT_KEY y TT_CLIENT_SECRET (app CasaClic, sandbox «Robot CasaClic").
# El permiso de la cuenta (refresh_token) se guarda CIFRADO en tiktok/token.enc con una llave
# derivada de TT_CLIENT_SECRET. Sin ese secreto no se puede leer. Cada uso lo renueva y lo vuelve a guardar.
import os, sys, json, time, base64, hashlib, requests
from cryptography.fernet import Fernet

API = "https://open.tiktokapis.com/v2"
AQUI = os.path.dirname(os.path.abspath(__file__))
# Cuenta de TikTok: vacío o "casaclic" = casaclic_oficial (token.enc); otra, p. ej. "369jma" = token_369jma.enc
CUENTA = (os.environ.get("TT_CUENTA") or "casaclic").strip().lower()
TOKEN_FILE = os.path.join(AQUI, "token.enc" if CUENTA == "casaclic" else f"token_{CUENTA}.enc")
REDIRECT = "https://jmausina.github.io/casaclic/tiktok.html"


def _f():
    k = hashlib.sha256(os.environ["TT_CLIENT_SECRET"].encode()).digest()
    return Fernet(base64.urlsafe_b64encode(k))


def _guardar(datos):
    open(TOKEN_FILE, "wb").write(_f().encrypt(json.dumps(datos).encode()))


def _token(body):
    body.update({"client_key": os.environ["TT_CLIENT_KEY"], "client_secret": os.environ["TT_CLIENT_SECRET"]})
    r = requests.post(f"{API}/oauth/token/", data=body, timeout=30,
                      headers={"Content-Type": "application/x-www-form-urlencoded"})
    d = r.json()
    if "access_token" not in d:
        sys.exit("TikTok rechazó el permiso: " + json.dumps(d)[:400])
    return d


def autorizar(code):
    """Canjea el código de la página tiktok.html y guarda el permiso cifrado."""
    code = code.strip()
    if "?" in code:
        from urllib.parse import urlparse, parse_qs
        q = parse_qs(urlparse(code).query)
        code = (q.get("code") or q.get("robot") or [""])[0]
    d = _token({"code": code, "grant_type": "authorization_code", "redirect_uri": REDIRECT})
    # Seguridad: que no se guarde en este archivo una cuenta que ya es de otro robot.
    import glob
    for otro in glob.glob(os.path.join(AQUI, "token*.enc")):
        if os.path.abspath(otro) == os.path.abspath(TOKEN_FILE):
            continue
        try:
            if json.loads(_f().decrypt(open(otro, "rb").read())).get("open_id") == d.get("open_id"):
                sys.exit(f"Esa cuenta de TikTok ya está guardada en {os.path.basename(otro)}. "
                         "Cierra sesión en TikTok y entra con la cuenta correcta antes de autorizar.")
        except Exception:
            pass
    _guardar({"refresh_token": d["refresh_token"], "open_id": d.get("open_id"), "scope": d.get("scope"),
              "guardado": time.strftime("%Y-%m-%d")})
    return d["access_token"], d.get("scope")


def acceso():
    """Devuelve un access_token nuevo y guarda el refresh_token renovado."""
    if not os.path.exists(TOKEN_FILE):
        sys.exit(f"Falta el permiso de TikTok ({os.path.basename(TOKEN_FILE)}). Hay que lanzar «TikTok - autorizar».")
    viejo = json.loads(_f().decrypt(open(TOKEN_FILE, "rb").read()))
    d = _token({"grant_type": "refresh_token", "refresh_token": viejo["refresh_token"]})
    nuevo = d.get("refresh_token", viejo["refresh_token"])
    if nuevo != viejo["refresh_token"]:  # solo se reescribe si TikTok lo cambia (evita choques entre robots)
        viejo.update({"refresh_token": nuevo, "guardado": time.strftime("%Y-%m-%d")})
        _guardar(viejo)
    return d["access_token"]


def cuenta(at):
    r = requests.get(f"{API}/user/info/?fields=open_id,display_name", headers={"Authorization": "Bearer " + at}, timeout=30)
    return r.json().get("data", {}).get("user", {})


def subir_borrador(path, at=None):
    """Sube el vídeo a la bandeja de TikTok como borrador. Devuelve el publish_id."""
    at = at or acceso()
    print("Cuenta de TikTok:", cuenta(at).get("display_name"))
    try:  # margen de 1,5 s al principio (Jose Miguel, 07/12/2026); si el vídeo ya lo lleva, no se repite
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        import yt_extra
        if yt_extra.con_margen(path, "/tmp/tt_margen.mp4"):
            path = "/tmp/tt_margen.mp4"
    except Exception as e:
        print("AVISO margen:", e)
    n = os.path.getsize(path)
    if n > 64_000_000:
        sys.exit("El vídeo pasa de 64 MB; TikTok pide trocearlo y este robot no lo hace.")
    h = {"Authorization": "Bearer " + at, "Content-Type": "application/json; charset=UTF-8"}
    # Trozos de 8 MiB (TikTok: entre 5 y 64 MiB; el último trozo se queda con el resto;
    # si solo hay 1 trozo, debe ser el vídeo entero).
    chunk = n if n < 2 * 8_388_608 else 8_388_608
    total = max(1, n // chunk)
    r = requests.post(f"{API}/post/publish/inbox/video/init/", headers=h, timeout=30,
                      json={"source_info": {"source": "FILE_UPLOAD", "video_size": n, "chunk_size": chunk, "total_chunk_count": total}}).json()
    if r.get("error", {}).get("code") != "ok":
        sys.exit("TikTok no aceptó el envío: " + json.dumps(r)[:400])
    pid, url = r["data"]["publish_id"], r["data"]["upload_url"]
    datos = open(path, "rb").read()
    for i in range(total):
        ini = i * chunk
        fin = n - 1 if i == total - 1 else ini + chunk - 1
        for intento in range(3):
            up = requests.put(url, data=datos[ini:fin + 1], timeout=300,
                              headers={"Content-Type": "video/mp4", "Content-Range": f"bytes {ini}-{fin}/{n}"})
            if up.status_code in (200, 201, 206):
                break
            print(f"Trozo {i+1}/{total}: TikTok respondió {up.status_code}, reintento", intento + 1)
            time.sleep(5 * (intento + 1))
        else:
            sys.exit(f"Falló la subida a TikTok ({up.status_code}): {up.text[:300]}")
    estado = "?"
    for espera in (5, 10, 15, 20, 30, 30, 30):
        time.sleep(espera)
        s = requests.post(f"{API}/post/publish/status/fetch/", headers=h, json={"publish_id": pid}, timeout=30).json()
        estado = s.get("data", {}).get("status", "?")
        if estado in ("SEND_TO_USER_INBOX", "PUBLISH_COMPLETE"):
            break
        if estado == "FAILED":
            sys.exit("TikTok falló al procesar el vídeo: " + json.dumps(s)[:400])
    print(f"TIKTOK: borrador enviado a la bandeja de {CUENTA} (estado {estado}, id {pid})")
    return pid


if __name__ == "__main__":
    # Uso: python tiktok/tiktok_api.py autorizar <código o dirección completa>
    #      python tiktok/tiktok_api.py subir <video.mp4>
    if sys.argv[1] == "enlace":
        # La clave de cliente es pública (va en el propio enlace de TikTok); el secreto nunca se muestra.
        from urllib.parse import urlencode
        u = "https://www.tiktok.com/v2/auth/authorize/?" + urlencode({"client_key": os.environ["TT_CLIENT_KEY"],
              "scope": "user.info.basic,video.upload", "response_type": "code", "redirect_uri": REDIRECT, "state": "casaclic"})
        print("ENLACE_B64:", base64.b64encode(u.encode()).decode())
    elif sys.argv[1] == "autorizar":
        at, scope = autorizar(sys.argv[2])
        print("Permiso guardado. Ámbitos:", scope, "· Cuenta:", cuenta(at).get("display_name"))
    elif sys.argv[1] == "subir":
        subir_borrador(sys.argv[2])
