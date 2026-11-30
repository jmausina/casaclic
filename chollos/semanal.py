# Robot del vídeo largo semanal de «Chollos de Belleza» (30/11/2026, aprobado por Jose Miguel).
# Cada domingo: lee las ofertas de los últimos 7 días del Telegram @ChollosBellezaES, elige las 8 de más
# descuento (sin repetir producto), fabrica el vídeo con video_largo.py y lo sube a @ChollosdeBelleza
# con capítulos, enlaces numerados, aviso de afiliado, casilla de voz sintética y miniatura propia.
# Nunca inventa precios: todo sale del canal de Telegram, con la fecha en que se publicó cada oferta.
#
# Variables: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_CHOLLOS_REFRESH_TOKEN, EVENT_NAME, DRY_RUN=1 (no sube)
import json, os, re, sys, time, subprocess, urllib.request
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.dirname(AQUI))
import run_chollos as rc  # reutiliza: limpiar, normaliza, euros, recorta, nombre_corto, token, comprobar_canal

TZ = ZoneInfo('Europe/Madrid')
HIST = os.path.join(AQUI, 'semanal.json')
OUT = os.environ.get('OUT_DIR', '/tmp/chollos_semanal')
MAX_OFERTAS, MIN_OFERTAS = 8, 4
MESES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']
log = rc.log


def pagina(before=None):
    url = f'https://t.me/s/{rc.CANAL_TG}' + (f'?before={before}' if before else f'?v={int(time.time())}')
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 ChollosBot/1.0', 'Cache-Control': 'no-cache'})
    for i in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode('utf-8', 'replace')
        except Exception as e:
            log('Telegram falló, reintento', i + 1, e)
            time.sleep(5)
    raise SystemExit('ERROR: no se pudo leer el canal de Telegram')


def parsear(html_):
    ofs = []
    for tr in re.split(r'(?=<div class="tgme_widget_message_wrap)', html_):
        m = re.search(r'data-post="[^"/]+/(\d+)"', tr)
        mt = re.search(r'<div class="tgme_widget_message_text[^"]*"[^>]*>(.*)', tr, re.S)
        fe = re.search(r'<time datetime="([^"]+)"', tr)
        if not (m and mt and fe):
            continue
        c = mt.group(1)
        nombre = re.search(r'🔥.*?<b>(.*?)</b>', c, re.S)
        pr = re.search(r'💰.*?<b>\s*([\d.,]+\s*€)\s*</b>\s*<s>\s*([\d.,]+\s*€)\s*</s>\s*\(\s*(-?\d+)\s*%\s*\)', c, re.S)
        frase = re.search(r'✨(?:</b></i>)?(.*?)(?:<br|$)', c, re.S)
        enlace = re.search(r'href="(https://(?:www\.)?amazon\.es/(?:[^"\s]*/)?dp/([A-Z0-9]{10})[^"]*)"', c)
        if not (nombre and pr and enlace):
            continue
        precio, antes, pct = pr.group(1).strip(), pr.group(2).strip(), abs(int(pr.group(3)))
        try:
            if not (0 < rc.euros(precio) < rc.euros(antes)) or pct <= 0:
                continue
        except ValueError:
            continue
        cuando = datetime.fromisoformat(fe.group(1)).astimezone(TZ)
        url = enlace.group(1).replace('&amp;', '&')
        if 'tag=' not in url:
            continue  # sin código de afiliado no sirve
        ofs.append({'post': int(m.group(1)), 'asin': enlace.group(2), 'url': url, 'cuando': cuando,
                    'nombre': rc.limpiar(nombre.group(1)).strip(), 'precio': precio, 'antes': antes, 'pct': pct,
                    'frase': rc.limpiar(frase.group(1)).strip() if frase else ''})
    return ofs


def ofertas_semana(ahora):
    desde = ahora - timedelta(days=7)
    todas, before = {}, None
    for _ in range(8):
        h = pagina(before)
        ofs = parsear(h)
        for o in ofs:
            todas[o['post']] = o
        posts = [int(x) for x in re.findall(r'data-post="[^"/]+/(\d+)"', h)]
        fechas = [datetime.fromisoformat(x).astimezone(TZ) for x in re.findall(r'<time datetime="([^"]+)"', h)]
        if not posts or (fechas and min(fechas) < desde):
            break
        before = min(posts)
    sem = [o for o in todas.values() if desde <= o['cuando'] <= ahora]
    log('Ofertas de los últimos 7 días:', len(sem))
    # sin repetir producto: se queda la del mayor descuento (y, si empata, la más reciente)
    mejor = {}
    for o in sem:
        k = o['asin']
        if k not in mejor or (o['pct'], o['post']) > (mejor[k]['pct'], mejor[k]['post']):
            mejor[k] = o
    from video_largo import categoria
    vistos, unicas = set(), []
    for o in sorted(mejor.values(), key=lambda o: (-o['pct'], -o['post'])):
        nn = rc.normaliza(rc.nombre_corto(o['nombre'], 60))
        if nn in vistos:
            continue
        vistos.add(nn)
        o['cat'] = categoria(o['nombre'], o['frase'])
        o['hombre'] = bool(re.search(r'\b(hombre|man|men|homme|caballero)\b', o['nombre'] + ' ' + o['frase'], re.I))
        unicas.append(o)
    # variedad: el canal es de belleza para mujer → máx. 2 por categoría y primero lo que no es de hombre
    elegidas, por_cat = [], {}
    for ronda in (0, 1, 2):
        for o in unicas:
            if len(elegidas) >= MAX_OFERTAS or o in elegidas:
                continue
            if ronda == 0 and (o['hombre'] or por_cat.get(o['cat'], 0) >= 2):
                continue
            if ronda == 1 and por_cat.get(o['cat'], 0) >= 2:
                continue
            elegidas.append(o)
            por_cat[o['cat']] = por_cat.get(o['cat'], 0) + 1
    return sorted(elegidas, key=lambda o: (-o['pct'], -o['post']))


def frase_corta(f, maximo=118):
    f = re.sub(r'\s+', ' ', f).strip()
    if len(f) <= maximo:
        return f
    trozo = f[:maximo]
    for sep in ('. ', ': ', '; ', ', '):  # corta en el último signo de puntuación que quepa
        i = trozo.rfind(sep)
        if i >= 50:
            return trozo[:i].rstrip(' ,;:') + '.'
    return rc.recorta(f, maximo, ()) + '.'


def corto(nombre):
    c = rc.nombre_corto(nombre, 40)
    c = re.sub(r'\s+\d+([.,]\d+)?$', '', c)  # que no acabe en un número suelto («... 200»)
    c = re.sub(r'[\s+&/,;:–-]+$', '', c)
    return c.strip()


def rango_txt(ahora):
    a, b = (ahora - timedelta(days=6)).date(), ahora.date()
    if a.month == b.month:
        return f'{a.day} – {b.day} {MESES[b.month - 1]}'
    return f'{a.day} {MESES[a.month - 1]} – {b.day} {MESES[b.month - 1]}'


def mmss(s):
    s = int(s)
    return f'{s // 60}:{s % 60:02d}'


def main():
    ahora = datetime.now(TZ)
    # la «semana» se nombra por su domingo (el de hoy o el último): así un vídeo lanzado a mano un lunes
    # no impide el del domingo siguiente
    semana = 'domingo-' + (ahora.date() - timedelta(days=(ahora.weekday() + 1) % 7)).isoformat()
    try:
        hist = json.load(open(HIST))
    except Exception:
        hist = {'semanas': []}
    if os.environ.get('EVENT_NAME') == 'schedule' and any(s.get('semana') == semana and s.get('video') for s in hist['semanas']):
        rc.salir_sin_error(f'el vídeo de la semana {semana} ya está subido')

    elegidas = ofertas_semana(ahora)
    if len(elegidas) < MIN_OFERTAS:
        rc.salir_sin_error(f'solo hay {len(elegidas)} ofertas esta semana (mínimo {MIN_OFERTAS})')
    plan = {'rango': rango_txt(ahora), 'ofertas': []}
    for i, o in enumerate(elegidas):
        plan['ofertas'].append({
            'n': i + 1, 'nombre': rc.recorta(o['nombre'], 90, (' (',)), 'corto': corto(o['nombre']),
            'frase': frase_corta(o['frase']), 'precio': o['precio'], 'antes': o['antes'], 'pct': o['pct'],
            'visto': o['cuando'].strftime('%d/%m'), 'cat': o['cat'], 'asin': o['asin'], 'url': o['url']})
    # el vídeo va en cuenta atrás: del nº más alto al nº 1
    plan_video = dict(plan, ofertas=list(reversed(plan['ofertas'])))
    os.makedirs(OUT, exist_ok=True)
    json.dump(plan_video, open(f'{OUT}/plan.json', 'w'), ensure_ascii=False, indent=1)
    log(json.dumps(plan['ofertas'], ensure_ascii=False, indent=1))
    subprocess.run([sys.executable, os.path.join(AQUI, 'video_largo.py'), f'{OUT}/plan.json', OUT], check=True)
    video = f'{OUT}/video.mp4'
    if os.path.getsize(video) < 1_000_000:
        raise SystemExit('ERROR: el vídeo salió vacío')
    caps = json.load(open(f'{OUT}/capitulos.json'))['capitulos']

    n, mx = len(elegidas), max(o['pct'] for o in elegidas)
    titulo = f"Top {n} chollos de belleza en Amazon de la semana (hasta -{mx}%) · {plan['rango']}"
    if len(titulo) > 100:
        titulo = f'Top {n} chollos de belleza en Amazon de la semana (hasta -{mx}%)'
    lineas_cap = '\n'.join(f'{mmss(s)} {t}' for s, t in caps)
    enlaces = '\n'.join(f"{o['n']}. {o['nombre']} → {o['precio']} (antes {o['antes']}, -{o['pct']} %, visto el {o['visto']})\n{o['url']}"
                        for o in plan['ofertas'])
    descripcion = (
        f"Los {n} mejores chollos de belleza que hemos visto esta semana en Amazon ({plan['rango']}), con descuentos de hasta el {mx} %. "
        'Perfumes, cuidado de la piel, maquillaje y cabello, en cuenta atrás hasta el nº 1.\n\n'
        '🔗 ENLACES (mismo número que en el vídeo):\n' + enlaces +
        '\n\n⚠️ Cada precio es el que vimos el día indicado en nuestro Telegram. Los precios de Amazon cambian a menudo: '
        'comprueba el precio final en Amazon antes de comprar.\n\n'
        '⏱️ CAPÍTULOS\n' + lineas_cap +
        '\n\n📲 Chollos de belleza cada día, gratis en Telegram: https://t.me/ChollosBellezaES'
        '\n🔔 Suscríbete: cada domingo, el top de la semana.'
        '\n\nComo Afiliado de Amazon, obtenemos ingresos por las compras adscritas que cumplen los requisitos aplicables.'
        '\n🎙️ Voz generada por ordenador: modelo Piper «es_ES-sharvard-medium» (licencia CC BY 3.0). Música y animaciones originales.'
        '\n\n#chollos #belleza #amazon #ofertas #skincare #maquillaje #perfumes #chollosamazon')
    if len(descripcion) > 4900:
        descripcion = descripcion[:4900]
    tags = ['chollos de belleza', 'chollos amazon', 'ofertas amazon belleza', 'belleza', 'skincare', 'maquillaje',
            'perfumes baratos', 'ofertas de la semana', 'amazon españa', 'chollos']
    log('Título:', titulo)
    log('Descripción:\n' + descripcion)
    if os.environ.get('DRY_RUN') == '1':
        rc.salir_sin_error('DRY_RUN: vídeo fabricado, no se sube')

    tok = rc.token_acceso()
    canal = rc.comprobar_canal(tok)
    vid = subir(tok, video, titulo, descripcion, tags)
    log('SUBIDO: https://youtu.be/' + vid)
    mini = poner_miniatura(tok, vid, f'{OUT}/miniatura.jpg')
    hist['semanas'].append({'semana': semana, 'fecha': ahora.strftime('%Y-%m-%d %H:%M'), 'video': vid, 'canal': canal,
                            'titulo': titulo, 'miniatura': mini,
                            'productos': [{k: o[k] for k in ('n', 'asin', 'nombre', 'precio', 'antes', 'visto')} for o in plan['ofertas']]})
    hist['semanas'] = hist['semanas'][-20:]
    json.dump(hist, open(HIST, 'w'), ensure_ascii=False, indent=1)
    with open(os.environ.get('GITHUB_STEP_SUMMARY', os.devnull), 'a') as s:
        s.write(f'Vídeo semanal subido: https://youtu.be/{vid}\n\n{titulo}\n\nMiniatura: {mini}\n')


def subir(tok, ruta, titulo, descripcion, tags):
    import yt_extra
    meta = {'snippet': {'title': titulo, 'description': descripcion, 'tags': tags, 'categoryId': '26',
                        'defaultLanguage': 'es', 'defaultAudioLanguage': 'es'},
            'status': {'privacyStatus': 'public', 'selfDeclaredMadeForKids': False, 'embeddable': True, **yt_extra.SINTETICO}}
    ruta = yt_extra.archivo_con_titulo(ruta, titulo)
    tam = os.path.getsize(ruta)
    st, hd, raw = rc.http_json(
        'https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status',
        json.dumps(meta).encode(),
        {'Authorization': f'Bearer {tok}', 'Content-Type': 'application/json; charset=UTF-8',
         'X-Upload-Content-Type': 'video/mp4', 'X-Upload-Content-Length': str(tam)}, 'POST')
    loc = {k.lower(): v for k, v in hd.items()}.get('location')
    if st != 200 or not loc:
        raise SystemExit(f'ERROR: YouTube no aceptó la subida ({st}): {raw[:500]!r}')
    with open(ruta, 'rb') as fh:
        datos = fh.read()
    for intento in range(3):
        st, _, raw = rc.http_json(loc, datos, {'Authorization': f'Bearer {tok}', 'Content-Type': 'video/mp4',
                                               'Content-Length': str(tam)}, 'PUT')
        if st in (200, 201):
            return json.loads(raw)['id']
        log('Reintento de envío', intento + 1, st, raw[:200])
        time.sleep(10)
    raise SystemExit(f'ERROR: fallo al enviar el vídeo ({st}): {raw[:500]!r}')


def poner_miniatura(tok, vid, ruta):
    """Sube la miniatura propia. Si el permiso o el canal no lo permiten, solo avisa."""
    try:
        datos = open(ruta, 'rb').read()
        st, _, raw = rc.http_json(f'https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}',
                                  datos, {'Authorization': f'Bearer {tok}', 'Content-Type': 'image/jpeg'}, 'POST')
        log('Miniatura:', st, raw[:200])
        return 'puesta' if st == 200 else f'no puesta ({st})'
    except Exception as e:
        log('AVISO miniatura:', e)
        return 'no puesta (error)'


if __name__ == '__main__':
    main()
