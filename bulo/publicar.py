# Robot «Bulo a bulo»: publica en Ciencia y Porqués el Short que toca hoy (lunes, miércoles y viernes).
# Busca en bulo/cola/*.json una ficha con "fecha" = hoy (hora de Madrid), "aprobado": true y "subido": null.
# Lo sube programado para las 18:00 de Madrid (si ya pasó esa hora, lo publica al momento).
# Regla 18: si la ficha ya tiene "subido", no hace nada. Regla 16: espera a que YouTube lo procese.
import glob, json, os, sys, time, datetime
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import yt_extra
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

MAD = ZoneInfo('Europe/Madrid')
ahora = datetime.datetime.now(MAD)
hoy = os.environ.get('FECHA') or ahora.date().isoformat()
fichas = []
for p in sorted(glob.glob('bulo/cola/*.json')):
    f = json.load(open(p, encoding='utf-8'))
    if f.get('fecha') == hoy: fichas.append((p, f))
if not fichas:
    print('Hoy', hoy, 'no toca ningún Short.'); sys.exit(0)
p, f = fichas[0]
if f.get('subido'):
    print('Ya subido hoy:', f['subido']); sys.exit(0)
if not f.get('aprobado'):
    print('AVISO: el Short de hoy no está aprobado por Jose Miguel. No se sube.'); sys.exit(1)

cr = Credentials(None, refresh_token=os.environ['YT_CIENCIA_REFRESH_TOKEN'], token_uri='https://oauth2.googleapis.com/token',
                 client_id=os.environ['YT_CLIENT_ID'], client_secret=os.environ['YT_CLIENT_SECRET'])
yt = build('youtube', 'v3', credentials=cr, cache_discovery=False)
nombre = yt.channels().list(part='snippet', mine=True).execute()['items'][0]['snippet']['title']
if nombre.strip().lower() != 'ciencia y porqués':
    raise SystemExit(f'ERROR: el token es de «{nombre}». No se sube nada.')
_rep = yt_extra.ya_en_canal(yt, f['titulo'])  # regla del 11/12/2026: nada repetido
if _rep:
    print('No se sube: ya está en el canal', f'https://youtu.be/{_rep}'); sys.exit(0)
if os.environ.get('DRY_RUN') == '1':
    print('PRUEBA OK:', hoy, f['titulo'], '· canal', nombre); sys.exit(0)

hora = datetime.datetime.fromisoformat(hoy + 'T18:00:00').replace(tzinfo=MAD)
status = {'selfDeclaredMadeForKids': False, **yt_extra.SINTETICO}
if ahora < hora - datetime.timedelta(minutes=15):
    status.update(privacyStatus='private', publishAt=hora.astimezone(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'))
else:
    status.update(privacyStatus='public')
body = {'snippet': {'title': f['titulo'][:100], 'description': f['descripcion'][:4900], 'tags': f.get('tags', [])[:15],
                    'categoryId': '27', 'defaultLanguage': 'es', 'defaultAudioLanguage': 'es'}, 'status': status}
video = yt_extra.archivo_con_titulo(f['video'], f['titulo'])
req = yt.videos().insert(part='snippet,status', body=body, media_body=MediaFileUpload(video, mimetype='video/mp4', resumable=True))
resp = None
while resp is None: _, resp = req.next_chunk()
vid = resp['id']
f['subido'] = vid
json.dump(f, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f"SUBIDO: https://youtube.com/shorts/{vid} · {status.get('publishAt', 'público ya')}")
for _ in range(20):
    time.sleep(30)
    it = yt.videos().list(part='status', id=vid).execute()['items'][0]['status']
    if it.get('uploadStatus') == 'processed':
        print('PROCESADO ✅', it.get('privacyStatus'), it.get('publishAt', '')); break
else:
    print('AVISO: YouTube aún no lo ha procesado; revisar a mano.')
