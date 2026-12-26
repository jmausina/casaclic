# Mini-test de 10 preguntas de informática para el canal @InformaticaAuxiliarAGE.
# 26/12/2026, aprobado por Jose Miguel («si es todo correcto publicas el domingo»), tras comprobar el temario en el BOE-A-2026-24839.
# Publica de una vez: 1 mensaje de presentación + 10 tests, cada uno con su mensaje de explicación debajo.
# Solo se publica el 27/12/2026 o después (nunca antes) y solo una vez: guarda lo hecho en minitest_canal_estado.json.
# Si se corta a medias, la siguiente ejecución sigue donde se quedó, sin repetir nada.
import os, sys, json, time, datetime as dt, urllib.request
from zoneinfo import ZoneInfo

CANAL = '@InformaticaAuxiliarAGE'
AQUI = os.path.dirname(os.path.abspath(__file__))
LISTA = os.path.join(AQUI, 'minitest_canal.json'); ESTADO = os.path.join(AQUI, 'minitest_canal_estado.json')
DESDE = dt.date(2026, 12, 27)
INTRO = ("📝 Mini-test de informática · 10 preguntas.\n\n"
         "Si estás pensando en Auxiliar Administrativo del Estado, el plazo de solicitudes termina el 29 de diciembre. "
         "El temario de informática incluye Windows 11, Microsoft 365 (Word, Excel, Access, Outlook, Teams y OneDrive), navegadores y asistentes de inteligencia artificial.\n\n"
         "Prueba tu nivel con estas 10 preguntas. Debajo de cada una tienes la explicación. Gratis.")


def tg(metodo, datos):
    req = urllib.request.Request(f"https://api.telegram.org/bot{os.environ['TELEGRAM_BOT_TOKEN']}/{metodo}",
                                 data=json.dumps(datos).encode(), headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r: return json.loads(r.read())
    except urllib.error.HTTPError as e:
        return json.loads(e.read() or b'{}')


def guardar(estado):
    json.dump(estado, open(ESTADO, 'w'), ensure_ascii=False, indent=1)


def publicar(ensayo=False):
    hoy = dt.datetime.now(ZoneInfo('Europe/Madrid')).date()
    lista = json.load(open(LISTA))
    estado = json.load(open(ESTADO)) if os.path.exists(ESTADO) else {'intro': False, 'hechas': []}
    pendientes = [e for e in lista if e['id'] not in estado['hechas']]
    if ensayo:
        return [f"Ensayo: {len(lista)} preguntas en la lista, {len(pendientes)} sin publicar, intro {'hecha' if estado['intro'] else 'pendiente'}. No se ha enviado nada."]
    if hoy < DESDE:
        return [f"Mini-test: todavía no toca (se publica desde el {DESDE.isoformat()}). No se ha enviado nada."]
    if estado['intro'] and not pendientes:
        return ['Mini-test: ya estaba publicado entero. No se ha enviado nada.']
    out = []
    if not estado['intro']:
        m = tg('sendMessage', {'chat_id': CANAL, 'text': INTRO})
        if not m.get('ok'):
            return [f"FALLO Telegram mini-test: no se publicó la presentación ({m.get('description')})."]
        estado['intro'] = True; guardar(estado); out.append('Presentación publicada.'); time.sleep(3)
    for e in pendientes:
        p = tg('sendPoll', {'chat_id': CANAL, 'question': e['pregunta'], 'options': [{'text': o} for o in e['opciones']],
                            'type': 'quiz', 'correct_option_id': e['correcta'], 'is_anonymous': True,
                            'explanation': e['explicacion'][:200]})
        if not p.get('ok'):
            out.append(f"FALLO Telegram mini-test: se paró en {e['id']} ({p.get('description')}). Quedan sin publicar las siguientes.")
            return out
        estado['hechas'].append(e['id']); guardar(estado)
        time.sleep(2)
        m = tg('sendMessage', {'chat_id': CANAL, 'text': e['mensaje']})
        out.append(f"Publicada {e['id']}" + ('' if m.get('ok') else ' (FALLO en el mensaje de explicación)'))
        time.sleep(3)
    out.append(f"Mini-test completo: {len(estado['hechas'])} de {len(lista)} publicadas.")
    return out


if __name__ == '__main__':
    print('\n'.join(publicar(ensayo=len(sys.argv) > 1 and sys.argv[1] == 'ensayo')))
