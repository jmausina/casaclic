# Añade la línea del canal de Telegram a las descripciones de los vídeos YA subidos de Belleza Ancestral.
# 06/12/2026: además añade ?src=youtube al enlace de Hotmart del recetario (yt_extra.con_src_ba).
# Aprobado por Jose Miguel el 05/12/2026. Solo a mano (flujo «YouTube BA - enlace de Telegram»).
# MODO: prueba = solo enseña qué cambiaría · uno = cambia solo el más reciente · todos = cambia todos.
# Cupo: ~1 unidad por lectura y 50 por vídeo cambiado. Nunca pasa de 5.000 caracteres (regla 36).
import os, sys
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
import yt_extra

MODO = os.environ.get("MODO", "prueba")
cr = Credentials(None, refresh_token=os.environ["YT_BELLEZA_REFRESH_TOKEN"], token_uri="https://oauth2.googleapis.com/token",
                 client_id=os.environ["YT_CLIENT_ID"], client_secret=os.environ["YT_CLIENT_SECRET"])
yt = build("youtube", "v3", credentials=cr, cache_discovery=False)
ch = yt.channels().list(part="snippet,contentDetails", mine=True).execute()["items"][0]
if ch["snippet"]["title"] != "Belleza Ancestral":
    sys.exit(f"ERROR: el permiso es de «{ch['snippet']['title']}», no de «Belleza Ancestral». No se toca nada.")
subidas = ch["contentDetails"]["relatedPlaylists"]["uploads"]
ids, tok = [], None
while True:
    r = yt.playlistItems().list(part="contentDetails", playlistId=subidas, maxResults=50, pageToken=tok).execute()
    ids += [i["contentDetails"]["videoId"] for i in r["items"]]
    tok = r.get("nextPageToken")
    if not tok:
        break
print(f"Vídeos en el canal: {len(ids)}")
cambiados = saltados = 0
for k in range(0, len(ids), 50):
    for v in yt.videos().list(part="snippet,status", id=",".join(ids[k:k + 50])).execute()["items"]:
        sn = v["snippet"]
        nueva = yt_extra.con_telegram_ba(sn.get("description", ""))
        if nueva == sn.get("description", ""):
            saltados += 1
            continue
        if len(nueva) > 5000:
            print(f"SALTADO por largo ({len(nueva)} caracteres): {v['id']} {sn['title']}")
            saltados += 1
            continue
        print(f"{'CAMBIARÍA' if MODO == 'prueba' else 'CAMBIO'}: {v['id']} [{v['status']['privacyStatus']}] {sn['title']}")
        if MODO == "prueba":
            print("   " + "\n   ".join(nueva.split("\n")[:4]))
            cambiados += 1
            continue
        body = {"id": v["id"], "snippet": {"title": sn["title"], "description": nueva, "categoryId": sn["categoryId"],
                                           "tags": sn.get("tags", []),
                                           **({"defaultLanguage": sn["defaultLanguage"]} if sn.get("defaultLanguage") else {}),
                                           **({"defaultAudioLanguage": sn["defaultAudioLanguage"]} if sn.get("defaultAudioLanguage") else {})}}
        yt.videos().update(part="snippet", body=body).execute()
        cambiados += 1
        if MODO == "uno":
            break
    if MODO == "uno" and cambiados:
        break
print(f"Resumen: {cambiados} {'para cambiar' if MODO == 'prueba' else 'cambiados'}, {saltados} sin cambios.")
with open(os.environ.get("GITHUB_STEP_SUMMARY", os.devnull), "a") as s:
    s.write(f"Modo {MODO}: {cambiados} vídeos {'para cambiar' if MODO == 'prueba' else 'cambiados'}, {saltados} sin cambios.\n")
