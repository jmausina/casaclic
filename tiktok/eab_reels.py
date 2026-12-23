# Reels de Estudio Arte y Bisutería en Facebook e Instagram (21/12/2026).
# Hace lo mismo que la tarea nocturna de Claude, aprobada por Jose Miguel el 21/11/2026, pero desde GitHub
# y sin gastar cupo de Claude. Lo llama el vigilante cada día. Devuelve líneas para el resumen.
# Reglas: Facebook, solo la página 1472755462580748 (máx. 2 por día); Instagram @estudioarteybisuteria,
# máx. 2 al día (regla 31); nunca repetir un texto ya publicado; si Instagram da error de cuenta restringida, se para.
import os, sys, json, datetime as dt, urllib.request
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'composio'))
from mcp import Composio

CURSO_FB = '\n\n👉 Aprende a hacerlas paso a paso: https://go.hotmart.com/O101670451Q'
PAGINA = '1472755462580748'; CTA_FB = 'facebook_task-roamer'; CTA_IG = 'estudioarteybisuteria'
BASE = 'https://jmausina.github.io/casaclic/eab/videos/eab_{}.mp4'
MAX_FB, MAX_IG = 2, 2
PRUEBA = os.environ.get('EAB_REELS_PRUEBA') == '1'  # 1 = solo dice qué publicaría, no publica nada


def datos(r):
    """Saca la respuesta de la herramienta de COMPOSIO_MULTI_EXECUTE_TOOL."""
    res = (r or {}).get('data', {}).get('results', [{}])[0].get('response', {}) if isinstance(r, dict) else {}
    if not res.get('successful', False):
        raise RuntimeError(str(res.get('error') or r)[:300])
    return res.get('data', {})


def existe(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, method='HEAD'), timeout=30) as x: return x.status == 200
    except Exception: return False


def limpio(t):
    return ' '.join((t or '').split()).strip().lower()


def publicar():
    out = []
    mad = ZoneInfo('Europe/Madrid'); hoy = dt.datetime.now(mad).date()
    estado = json.load(open('tiktok/eab_estado.json')); guiones = {g['id']: g for g in json.load(open('tiktok/eab_guiones.json'))}
    hechos = estado.get('hechos', {})

    def de_dias(n):  # vídeos de los últimos n días (hoy primero), con su texto y si el vídeo está en la web
        lista = []
        for d in range(n):
            dia = (hoy - dt.timedelta(days=d)).isoformat()
            for turno in ('t', 'm'):
                vid = hechos.get(f'{dia}-{turno}')
                if vid and vid in guiones: lista.append((dia, vid, guiones[vid]['texto']))
        return lista

    recientes = de_dias(2)
    if not any(d == hoy.isoformat() for d, _, _ in recientes):
        out.append('Reels EAB: el robot de vídeos aún no ha hecho los de hoy.')
    c = Composio()

    # Facebook
    try:
        ya = datos(c.ejecutar('FACEBOOK_LIST_PAGE_REELS', {'page_id': PAGINA, 'fields': 'id,description,created_time', 'limit': 25}, CTA_FB))
        publicados = {limpio(x.get('description')) for x in ya.get('data', [])}
        hechos_fb = 0
        for dia, vid, texto in recientes:
            if hechos_fb >= MAX_FB: break
            if limpio(texto) in publicados or limpio(texto + CURSO_FB) in publicados: continue
            url = BASE.format(vid)
            if not existe(url): out.append(f'Facebook: el vídeo {vid} no está en la web; lo salto.'); continue
            if PRUEBA:
                out.append(f'PRUEBA Facebook: publicaría {vid} «{texto[:50]}»'); hechos_fb += 1; continue
            r = datos(c.ejecutar('FACEBOOK_PUBLISH_PAGE_REEL', {'page_id': PAGINA, 'file_url': url, 'description': texto + CURSO_FB,
                                                                 'video_state': 'PUBLISHED'}, CTA_FB))
            rid = str(r.get('video_id') or r.get('id') or '')
            enlace = ''
            if rid:
                try:
                    g = datos(c.ejecutar('FACEBOOK_GET_GRAPH_OBJECT', {'object_id': rid, 'fields': 'published,status,permalink_url'}, CTA_FB))
                    enlace = g.get('permalink_url') or ''
                    if enlace.startswith('/'): enlace = 'https://www.facebook.com' + enlace
                except Exception: pass
            out.append(f'Facebook: publicado «{texto.split("#")[0].strip()}» {enlace}'.strip())
            publicados.add(limpio(texto)); hechos_fb += 1
        if not hechos_fb: out.append('Facebook: nada pendiente.')
    except Exception as e:
        out.append(f'FALLO Facebook: {str(e)[:200]}')

    # Instagram
    try:
        ya = datos(c.ejecutar('INSTAGRAM_GET_IG_USER_MEDIA', {'ig_user_id': 'me', 'fields': 'id,caption,timestamp,permalink', 'limit': 50}, CTA_IG))
        medios = ya.get('data', [])
        publicados = {limpio(m.get('caption')) for m in medios}
        hoy_ig = sum(1 for m in medios if m.get('timestamp') and
                     dt.datetime.fromisoformat(m['timestamp'].replace('+0000', '+00:00')).astimezone(mad).date() == hoy)
        libres = max(0, MAX_IG - hoy_ig); hechos_ig = 0
        cola = [x for x in de_dias(2) + sorted(de_dias(16)[len(de_dias(2)):], key=lambda x: x[0]) if limpio(x[2]) not in publicados]
        vistos = set()
        for dia, vid, texto in cola:
            if hechos_ig >= libres: break
            if vid in vistos: continue
            vistos.add(vid); url = BASE.format(vid)
            if not existe(url): continue
            if PRUEBA:
                out.append(f'PRUEBA Instagram: publicaría {vid} del {dia}'); hechos_ig += 1; continue
            cont = datos(c.ejecutar('INSTAGRAM_POST_IG_USER_MEDIA', {'ig_user_id': 'me', 'video_url': url, 'caption': texto,
                                                                      'media_type': 'REELS', 'share_to_feed': True}, CTA_IG))
            pub = datos(c.ejecutar('INSTAGRAM_POST_IG_USER_MEDIA_PUBLISH', {'ig_user_id': 'me', 'creation_id': str(cont.get('id')),
                                                                             'max_wait_seconds': 180}, CTA_IG))
            mid = str(pub.get('id') or '')
            enlace = ''
            if mid:
                try: enlace = datos(c.ejecutar('INSTAGRAM_GET_IG_MEDIA', {'ig_media_id': mid, 'fields': 'permalink'}, CTA_IG)).get('permalink', '')
                except Exception: pass
            out.append(f'Instagram: publicado «{texto.split("#")[0].strip()}» {enlace}'.strip()); hechos_ig += 1
        pendientes = len({v for _, v, t in cola}) - hechos_ig
        out.append(f'Instagram: hoy {hoy_ig + hechos_ig} de {MAX_IG}; quedan {max(0, pendientes)} en la cola.')
    except Exception as e:
        txt = str(e)
        if 'restrict' in txt.lower() or 'block' in txt.lower():
            out.append('AVISO Instagram: la cuenta parece bloqueada o restringida. No insisto (regla 31).')
        else:
            out.append(f'FALLO Instagram: {txt[:200]}')
    return out


if __name__ == '__main__':
    print('\n'.join(publicar()))
