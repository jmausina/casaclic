# Sube a YouTube un vídeo ya montado y aprobado por Jose Miguel (vídeo + ficha .json en tartaria/listos/).
# Comprueba antes que el token es del canal correcto y que no se subió ya (campo "subido").
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import yt_extra
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

TOKENS = {'Ciencia y Porqués': 'YT_CIENCIA_REFRESH_TOKEN'}
ruta_ficha = sys.argv[1]
ficha = json.load(open(ruta_ficha))
if ficha.get('subido'):
    print('Ya estaba subido:', ficha['subido']); sys.exit(0)
cr = Credentials(None, refresh_token=os.environ[TOKENS[ficha['canal']]], token_uri='https://oauth2.googleapis.com/token',
                 client_id=os.environ['YT_CLIENT_ID'], client_secret=os.environ['YT_CLIENT_SECRET'])
yt = build('youtube', 'v3', credentials=cr, cache_discovery=False)
nombre = yt.channels().list(part='snippet', mine=True).execute()['items'][0]['snippet']['title']
if nombre.strip().lower() != ficha['canal'].strip().lower():
    raise SystemExit(f"ERROR: el token es de «{nombre}», no de «{ficha['canal']}». No se sube nada.")
if os.environ.get('DRY_RUN') == '1':
    print('PRUEBA OK: token del canal', nombre); sys.exit(0)
_rep = yt_extra.ya_en_canal(yt, ficha['titulo'])  # regla del 11/12/2026: nada repetido
if _rep:
    print('No se sube: ya está en el canal', f'https://youtu.be/{_rep}'); sys.exit(0)
body = {'snippet': {'title': ficha['titulo'][:100], 'description': ficha['descripcion'][:4900], 'tags': ficha.get('tags', [])[:15],
                    'categoryId': ficha.get('categoria', '27'), 'defaultLanguage': 'es', 'defaultAudioLanguage': 'es'},
        'status': {'privacyStatus': ficha.get('privacidad', 'private'), 'selfDeclaredMadeForKids': False, **yt_extra.SINTETICO}}
video = yt_extra.archivo_con_titulo(ficha['video'], ficha['titulo'])
req = yt.videos().insert(part='snippet,status', body=body, media_body=MediaFileUpload(video, mimetype='video/mp4', resumable=True))
resp = None
while resp is None: _, resp = req.next_chunk()
vid = resp['id']
print(f'SUBIDO ({ficha.get("privacidad")}): https://youtube.com/shorts/{vid} ({nombre})')
ficha['subido'] = vid
json.dump(ficha, open(ruta_ficha, 'w'), ensure_ascii=False, indent=1)
if ficha.get('comentario'):
    try:
        yt.commentThreads().insert(part='snippet', body={'snippet': {'videoId': vid, 'topLevelComment': {'snippet': {'textOriginal': ficha['comentario']}}}}).execute()
        print('Comentario publicado (fijarlo a mano en YouTube Studio)')
    except Exception as e:
        print('AVISO: no se pudo poner el comentario:', str(e)[:200])
