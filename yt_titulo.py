# Cambia solo el título de un vídeo ya subido (la descripción, etiquetas y categoría se quedan igual).
# Uso desde el flujo «YouTube - cambiar título». Variables: CANAL (ciencia o ba), VIDEO (id), TITULO.
import os, sys
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

TOKENS = {"ciencia": ("YT_CIENCIA_REFRESH_TOKEN", "Ciencia y Porqués"), "ba": ("YT_BELLEZA_REFRESH_TOKEN", "Belleza Ancestral")}
var, nombre = TOKENS[os.environ["CANAL"]]
titulo = os.environ["TITULO"].strip()
if not titulo or len(titulo) > 100:
    sys.exit(f"ERROR: el título tiene {len(titulo)} caracteres (YouTube admite 1 a 100). No se toca nada.")
cr = Credentials(None, refresh_token=os.environ[var], token_uri="https://oauth2.googleapis.com/token",
                 client_id=os.environ["YT_CLIENT_ID"], client_secret=os.environ["YT_CLIENT_SECRET"])
yt = build("youtube", "v3", credentials=cr, cache_discovery=False)
canal = yt.channels().list(part="snippet", mine=True).execute()["items"][0]["snippet"]["title"]
if canal != nombre:
    sys.exit(f"ERROR: el permiso es de «{canal}», no de «{nombre}». No se toca nada.")
it = yt.videos().list(part="snippet", id=os.environ["VIDEO"]).execute().get("items", [])
if not it:
    sys.exit("ERROR: el vídeo no está en el canal.")
sn = it[0]["snippet"]
print("Título antiguo:", sn["title"])
if sn["title"] == titulo:
    print("Ya tenía ese título. No se toca nada."); sys.exit(0)
nuevo = {k: sn[k] for k in ("description", "categoryId", "tags", "defaultLanguage", "defaultAudioLanguage") if k in sn}
nuevo["title"] = titulo
yt.videos().update(part="snippet", body={"id": os.environ["VIDEO"], "snippet": nuevo}).execute()
import time
for i in range(6):  # YouTube tarda unos segundos en mostrar el cambio (31/12/2026: falsa alarma sin esta espera)
    time.sleep(15)
    comp = yt.videos().list(part="snippet", id=os.environ["VIDEO"]).execute()["items"][0]["snippet"]
    if comp["title"] == titulo: break
print("Título en YouTube ahora:", comp["title"])
print("Descripción conservada:", comp.get("description", "") == sn.get("description", ""))
if comp["title"] != titulo:
    sys.exit("ERROR: YouTube no muestra el título nuevo.")
print("HECHO: título actualizado.")
