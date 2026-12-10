# Cambia el estado de un vídeo del canal Belleza Ancestral (no borra nada). Creado el 09/12/2026.
# ACCION: privado (por defecto) = ponerlo en privado; estado = solo mirar; publico = publicarlo
# (solo para vídeos ya aprobados que debían salir y se quedaron en privado). Cupo: unas 51 unidades.
import os, sys, json
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
vid = os.environ["VIDEO_ID"]; accion = os.environ.get("ACCION") or "privado"
cr = Credentials(None, refresh_token=os.environ["YT_BELLEZA_REFRESH_TOKEN"], token_uri="https://oauth2.googleapis.com/token",
                 client_id=os.environ["YT_CLIENT_ID"], client_secret=os.environ["YT_CLIENT_SECRET"])
yt = build("youtube", "v3", credentials=cr, cache_discovery=False)
v = yt.videos().list(part="status,snippet,processingDetails", id=vid).execute()["items"]
if not v: sys.exit(f"No existe el vídeo {vid} en el canal.")
st = v[0]["status"]
print("ESTADO:", json.dumps(st, ensure_ascii=False), "| PROCESO:", json.dumps(v[0].get("processingDetails", {}), ensure_ascii=False))
if accion == "estado":
    sys.exit(0)
if accion == "publico":
    if st.get("uploadStatus") != "processed":
        sys.exit("No se publica: YouTube aún no ha terminado de procesarlo (uploadStatus = %s)." % st.get("uploadStatus"))
    st["privacyStatus"] = "public"; st.pop("publishAt", None)
else:
    st["privacyStatus"] = "private"; st.pop("publishAt", None)
r = yt.videos().update(part="status", body={"id": vid, "status": st}).execute()
print(f"{accion.upper()}: {vid} · {v[0]['snippet']['title']} → {r['status']['privacyStatus']}")
