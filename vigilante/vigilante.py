# Vigilante de vídeos (21/12/2026). Hace en GitHub lo que antes hacía Claude cada día, sin gastar cupo de Claude.
# Lo lanza a su hora la tarea programada de Claude (GitHub retrasa sus horarios), y deja un resumen en vigilante/AAAA-MM-DD.txt.
# 1) Fichas pendientes de la fábrica (ideas-short.yml) que ya tocan → las lanza (máx. 2).
# 2) Robot CasaClic (casaclic-youtube.yml, ahora solo borrador a TikTok) → si hoy no ha salido, lo lanza una vez.
# 3) Espera a lo lanzado (máx. 25 min) y apunta enlaces y el texto para TikTok.
# 5) Publica la encuesta diaria del canal de Telegram (telegram/encuestas_canal.py).
# 4) Publica los Reels de Estudio Arte y Bisutería en Facebook e Instagram (tiktok/eab_reels.py).
import os, re, io, json, glob, time, zipfile, datetime as dt, urllib.request
from zoneinfo import ZoneInfo

REPO = os.environ.get('GITHUB_REPOSITORY', 'jmausina/casaclic')
TOKEN = os.environ['GH_TOKEN']
MAD = ZoneInfo('Europe/Madrid')
AHORA = dt.datetime.now(MAD); HOY = AHORA.strftime('%Y-%m-%d')
INICIO_HOY = AHORA.replace(hour=0, minute=0, second=0, microsecond=0).astimezone(dt.timezone.utc)
PAUSADOS = {'belleza ancestral', 'casaclic oficial', 'estudio arte y bisutería', 'estudio arte y bisuteria', 'chollos de belleza'}
lineas = []


def api(ruta, metodo='GET', datos=None, crudo=False):
    req = urllib.request.Request(f'https://api.github.com/repos/{REPO}/{ruta}', method=metodo,
                                 data=json.dumps(datos).encode() if datos is not None else None,
                                 headers={'Authorization': f'Bearer {TOKEN}', 'Accept': 'application/vnd.github+json'})
    with urllib.request.urlopen(req, timeout=60) as r:
        b = r.read()
        return b if crudo else (json.loads(b) if b else {})


def ejecuciones(flujo):
    runs = api(f'actions/workflows/{flujo}/runs?per_page=30')['workflow_runs']
    return [r for r in runs if dt.datetime.fromisoformat(r['created_at'].replace('Z', '+00:00')) >= INICIO_HOY]


def lanzar(flujo, inputs=None):
    antes = {r['id'] for r in ejecuciones(flujo)}
    api(f'actions/workflows/{flujo}/dispatches', 'POST', {'ref': 'main', **({'inputs': inputs} if inputs else {})})
    for _ in range(12):
        time.sleep(10)
        nuevas = [r for r in ejecuciones(flujo) if r['id'] not in antes]
        if nuevas: return nuevas[0]['id']
    return None


def esperar(run_id, minutos=25):
    fin = time.time() + minutos * 60
    while time.time() < fin:
        r = api(f'actions/runs/{run_id}')
        if r['status'] == 'completed': return r['conclusion']
        time.sleep(25)
    return 'sigue en marcha'


def registro_de(run_id):
    try:
        z = zipfile.ZipFile(io.BytesIO(api(f'actions/runs/{run_id}/logs', crudo=True)))
        return '\n'.join(z.read(n).decode('utf-8', 'ignore') for n in z.namelist())
    except Exception:
        return ''


lanzadas = []
# 1) Fábrica de vídeos
en_marcha = [r for r in ejecuciones('ideas-short.yml') if r['status'] in ('queued', 'in_progress')]
tocan = []
for p in sorted(glob.glob('ideas/fichas/pendientes/*.json')):
    f = json.load(open(p))
    if f.get('subir_desde', '') <= HOY and (f.get('canal', '').strip().lower() not in PAUSADOS or (f.get('voz_propia') and f.get('aprobado') is True)):
        tocan.append(os.path.basename(p)[:-5])
if tocan and en_marcha:
    lineas.append(f'Fábrica: ya había una ejecución en marcha; no lanzo nada ({", ".join(tocan)}).')
else:
    for nombre in tocan[:2]:
        rid = lanzar('ideas-short.yml', {'solo': nombre})
        lineas.append(f'Fábrica: lanzada la ficha {nombre}.' if rid else f'Fábrica: NO se pudo lanzar {nombre}.')
        if rid: lanzadas.append(('ideas', rid, nombre)); esperar(rid)  # de una en una (grupo «ideas»)

# 2) Robot CasaClic (solo TikTok)
reg = open('registro.txt').read().splitlines() if os.path.exists('registro.txt') else []
hoy_reg = [l for l in reg if l.startswith(HOY) and re.search(r'SUBIDO|TIKTOK: borrador enviado', l)]
runs_cc = ejecuciones('casaclic-youtube.yml')
if hoy_reg:
    hora = hoy_reg[-1][11:16]
    hechas = [r for r in runs_cc if r['conclusion'] == 'success']
    como = 'salió solo' if any(r['event'] == 'schedule' for r in hechas) or not hechas else 'se lanzó a mano'
    lineas.append(f'Robot CasaClic (solo TikTok): {como} a las {hora}.')
    dias_sin = 0
elif any(r['status'] in ('queued', 'in_progress') for r in runs_cc):
    rid = [r for r in runs_cc if r['status'] in ('queued', 'in_progress')][0]['id']
    lineas.append('Robot CasaClic (solo TikTok): estaba en marcha; lo espero.')
    lanzadas.append(('casaclic', rid, '')); dias_sin = None
else:
    rid = lanzar('casaclic-youtube.yml')
    lineas.append(f'Robot CasaClic (solo TikTok): hoy NO salió solo antes de las {AHORA:%H:%M}; lo he lanzado yo.' if rid
                  else 'Robot CasaClic: NO se pudo lanzar.')
    if rid: lanzadas.append(('casaclic', rid, ''))
    dias_sin = 1

# 3) Resultado de lo lanzado
texto_tt = None
for tipo, rid, nombre in lanzadas:
    con = esperar(rid)
    log = registro_de(rid)
    for m in re.findall(r'SUBIDO \(([^)]*)\): (\S+)', log):
        lineas.append(f'Subido ({m[0]}): {m[1]}')
    t = re.search(r'TEXTO PARA TIKTOK:\s*(.+)', log)
    if t: texto_tt = t.group(1).strip()
    if 'TIKTOK: borrador enviado' in log: lineas.append('TikTok CasaClic: borrador enviado.')
    if con != 'success':
        lineas.append(f'FALLO: {tipo} {nombre} terminó en «{con}» (https://github.com/{REPO}/actions/runs/{rid}).')

# Días seguidos sin salir solo (para el aviso)
previos = sorted(glob.glob('vigilante/2*.txt'))[-2:]
if dias_sin == 1 and len(previos) == 2 and all('NO salió solo' in open(p).read() for p in previos):
    lineas.append('Lleva 3 días sin salir solo. Seguimos con el vigilante como hasta ahora.')
if any('borrador enviado' in l for l in lineas) or hoy_reg:
    lineas.append('TikTok: cambia a la cuenta casaclic_oficial («JoseM») para ver el borrador. Textos: https://jmausina.github.io/casaclic/textos.html')
if texto_tt:
    lineas.append(f'Texto para pegar: {texto_tt}')

# 4) Reels de Estudio Arte y Bisutería en Facebook e Instagram (antes, tarea nocturna de Claude)
try:
    import sys as _s; _s.path.insert(0, 'tiktok'); _s.path.insert(0, 'telegram'); import eab_reels
    lineas += eab_reels.publicar()
except Exception as e:
    lineas.append(f'FALLO Reels EAB: {str(e)[:200]}')

# 5) Encuesta diaria del canal de Telegram @InformaticaAuxiliarAGE (telegram/encuestas_canal.py)
try:
    import encuestas_canal
    lineas += encuestas_canal.publicar()
except Exception as e:
    lineas.append(f'FALLO Telegram canal: {str(e)[:200]}')

hubo_algo = bool(lanzadas) or any(x in l for l in lineas for x in ('FALLO', 'NO se pudo', 'publicado', 'AVISO'))
resumen = f'{AHORA:%d/%m/%Y %H:%M} · Vigilante\n' + '\n'.join(lineas) + f"\nACCION: {'si' if hubo_algo else 'no'}\n"
os.makedirs('vigilante', exist_ok=True)
open(f'vigilante/{HOY}.txt', 'w').write(resumen)
print(resumen)
