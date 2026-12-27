# Rehace la descripción de un vídeo ya subido con los créditos nuevos (sin repetir, en una línea o en página propia).
# Uso desde el flujo «YouTube - arreglar descripción». Variables: CANAL (ciencia, ba…), VIDEO (id), FICHA (ruta de la ficha en hechas/).
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hacer_short as h
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

TOKENS = {"ciencia": ("YT_CIENCIA_REFRESH_TOKEN", "Ciencia y Porqués"), "ba": ("YT_BELLEZA_REFRESH_TOKEN", "Belleza Ancestral")}
var, nombre = TOKENS[os.environ["CANAL"]]
ficha = json.load(open(os.environ["FICHA"]))
desc, url = h.descripcion(ficha, ficha["resultado"]["creditos"])
if os.environ["CANAL"] == "ba":  # igual que en la subida: línea del canal de Telegram de Belleza Ancestral
    desc = h.yt_extra.con_telegram_ba(desc)
    if ficha.get("voz_propia"):  # 27/12/2026: línea del libro Historias en los vídeos con la voz de Jose Miguel
        desc = h.yt_extra.con_libro_ba(desc)
print("Descripción nueva:", len(desc), "caracteres. Página de créditos:", url)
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
print("Descripción antigua:", len(sn.get("description", "")), "caracteres. Acaba en:", repr(sn.get("description", "")[-120:]))
nuevo = {k: sn[k] for k in ("title", "categoryId", "tags", "defaultLanguage", "defaultAudioLanguage") if k in sn}
nuevo["description"] = desc
yt.videos().update(part="snippet", body={"id": os.environ["VIDEO"], "snippet": nuevo}).execute()
print("HECHO: descripción actualizada.")
