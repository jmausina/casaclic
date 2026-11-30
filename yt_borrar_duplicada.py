# Borra la lista «Recetas sanas y caseras (duplicada)» de CasaClic SOLO si todo cuadra
# (aprobado por Jose Miguel el 26/11/2026). BORRAR=0 solo comprueba.
import os, sys
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
cr = Credentials(None, refresh_token=os.environ["YT_REFRESH_TOKEN"], token_uri="https://oauth2.googleapis.com/token",
                 client_id=os.environ["YT_CLIENT_ID"], client_secret=os.environ["YT_CLIENT_SECRET"])
yt = build("youtube", "v3", credentials=cr, cache_discovery=False)
ch = yt.channels().list(part="snippet,contentDetails", mine=True).execute()["items"][0]
if ch["snippet"]["title"] != "CasaClic Oficial":
    sys.exit("ERROR: canal equivocado: " + ch["snippet"]["title"])
def items(pid):
    out, pt = set(), None
    while True:
        r = yt.playlistItems().list(part="contentDetails", playlistId=pid, maxResults=50, pageToken=pt).execute()
        out |= {i["contentDetails"]["videoId"] for i in r["items"]}; pt = r.get("nextPageToken")
        if not pt: return out
listas = yt.playlists().list(part="snippet,status", mine=True, maxResults=50).execute()["items"]
buena = [p for p in listas if p["snippet"]["title"].strip() == "Recetas sanas y caseras"]
dup = [p for p in listas if p["snippet"]["title"].strip() == "Recetas sanas y caseras (duplicada)"]
print("Listas buenas:", len(buena), "· duplicadas:", len(dup))
if len(buena) != 1 or len(dup) != 1:
    sys.exit("NO CUADRA: debe haber una buena y una duplicada. No se borra nada.")
en_buena, en_dup = items(buena[0]["id"]), items(dup[0]["id"])
subidas = items(ch["contentDetails"]["relatedPlaylists"]["uploads"])
publicos = set()
ids = sorted(subidas)
for k in range(0, len(ids), 50):
    for v in yt.videos().list(part="status", id=",".join(ids[k:k+50])).execute()["items"]:
        if v["status"]["privacyStatus"] == "public": publicos.add(v["id"])
faltan_publicos = publicos - en_buena
faltan_de_dup = en_dup - en_buena
print(f"Públicos: {len(publicos)} · en la buena: {len(en_buena)} · en la duplicada: {len(en_dup)}")
print("Públicos que faltan en la buena:", sorted(faltan_publicos) or "ninguno")
print("De la duplicada que faltan en la buena:", sorted(faltan_de_dup) or "ninguno")
if dup[0]["status"]["privacyStatus"] != "private":
    sys.exit("NO CUADRA: la duplicada no es privada. No se borra.")
if faltan_publicos or faltan_de_dup:
    sys.exit("NO CUADRA: faltan vídeos en la buena. No se borra nada.")
if os.environ.get("BORRAR") == "1":
    yt.playlists().delete(id=dup[0]["id"]).execute()
    print("BORRADA la lista duplicada", dup[0]["id"])
else:
    print("Todo cuadra. (Modo comprobar: no se borra.)")
