# Pone en PRIVADO un vídeo del canal Belleza Ancestral (no lo borra). Aprobado por Jose Miguel el 09/12/2026
# para retirar el Short antiguo de avena y miel que llevaba una foto de chimpancés. Cupo: unas 51 unidades.
import os, sys
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
vid = os.environ["VIDEO_ID"]
cr = Credentials(None, refresh_token=os.environ["YT_BELLEZA_REFRESH_TOKEN"], token_uri="https://oauth2.googleapis.com/token",
                 client_id=os.environ["YT_CLIENT_ID"], client_secret=os.environ["YT_CLIENT_SECRET"])
yt = build("youtube", "v3", credentials=cr, cache_discovery=False)
v = yt.videos().list(part="status,snippet", id=vid).execute()["items"]
if not v: sys.exit(f"No existe el vídeo {vid} en el canal.")
st = v[0]["status"]; st["privacyStatus"] = "private"; st.pop("publishAt", None)
yt.videos().update(part="status", body={"id": vid, "status": st}).execute()
print(f"PRIVADO: {vid} · {v[0]['snippet']['title']}")
