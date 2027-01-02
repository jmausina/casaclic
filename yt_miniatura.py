# Cambia solo la miniatura (portada) de un vídeo ya subido.
# Uso desde el flujo «YouTube - cambiar miniatura». Variables: CANAL (ciencia o ba), VIDEO (id), IMAGEN (ruta .jpg en el repo).
import os, sys
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

TOKENS = {"ciencia": ("YT_CIENCIA_REFRESH_TOKEN", "Ciencia y Porqués"), "ba": ("YT_BELLEZA_REFRESH_TOKEN", "Belleza Ancestral"),
          "archivo": ("YT_ARCHIVO_REFRESH_TOKEN", "Archivo Desclasificado")}
var, nombre = TOKENS[os.environ["CANAL"]]
img = os.environ["IMAGEN"]
if img.startswith("ficha:"):  # ficha:<ruta json>|pixabay:<id>  → la hace como el robot (foto + franja + texto)
    import requests
    sys.path.insert(0, "ideas"); import hacer_short as hs, json
    ruta, foto = img[6:].split("|")
    ficha = json.load(open(ruta))
    r = requests.get("https://pixabay.com/api/", params={"key": os.environ["PIXABAY_KEY"], "id": foto.split(":")[1]}, timeout=30).json()
    hs.PRIMERA_IMG.append(requests.get(r["hits"][0]["largeImageURL"], timeout=60).content)
    img = hs.miniatura(ficha, ficha["canal"], hs.COLORES[ficha["canal"]], "miniatura.jpg")
    print("Miniatura hecha:", img)
    if os.environ.get("PROBAR") == "1":
        sys.exit(0)
if not os.path.exists(img) or os.path.getsize(img) > 2_000_000:
    sys.exit("ERROR: la imagen no existe o pasa de 2 MB. No se toca nada.")
cr = Credentials(None, refresh_token=os.environ[var], token_uri="https://oauth2.googleapis.com/token",
                 client_id=os.environ["YT_CLIENT_ID"], client_secret=os.environ["YT_CLIENT_SECRET"])
yt = build("youtube", "v3", credentials=cr, cache_discovery=False)
canal = yt.channels().list(part="snippet", mine=True).execute()["items"][0]["snippet"]["title"]
if canal.replace(" ", "") != nombre.replace(" ", ""):
    sys.exit(f"ERROR: el permiso es de «{canal}», no de «{nombre}». No se toca nada.")
it = yt.videos().list(part="snippet", id=os.environ["VIDEO"]).execute().get("items", [])
if not it:
    sys.exit("ERROR: el vídeo no está en el canal.")
print("Vídeo:", it[0]["snippet"]["title"])
r = yt.thumbnails().set(videoId=os.environ["VIDEO"], media_body=MediaFileUpload(img, mimetype="image/jpeg")).execute()
print("HECHO: miniatura cambiada.", r.get("items", [{}])[0].get("maxres", r.get("items", [{}])[0].get("high", {})).get("url", ""))
