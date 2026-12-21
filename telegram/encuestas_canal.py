# Encuesta diaria del canal de Telegram «Informática para Auxiliar del Estado» (@InformaticaAuxiliarAGE).
# 21/12/2026, aprobado por Jose Miguel («monta el robot y que empiece por la encuesta 11»).
# Publica 1 test al día (la siguiente de telegram/encuestas_canal.json) y debajo el mensaje de explicación,
# como dice el mensaje fijado del canal. Sin gastar cupo de Claude. Lo llama el vigilante cada día.
# Uso aparte: python3 telegram/encuestas_canal.py comprobar  → solo mira si el bot puede publicar.
import os, sys, json, datetime as dt, urllib.request, urllib.parse
from zoneinfo import ZoneInfo

CANAL = '@InformaticaAuxiliarAGE'
AQUI = os.path.dirname(os.path.abspath(__file__))
LISTA = os.path.join(AQUI, 'encuestas_canal.json'); ESTADO = os.path.join(AQUI, 'encuestas_canal_estado.json')


def tg(metodo, datos):
    req = urllib.request.Request(f"https://api.telegram.org/bot{os.environ['TELEGRAM_BOT_TOKEN']}/{metodo}",
                                 data=json.dumps(datos).encode(), headers={'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r: return json.loads(r.read())
    except urllib.error.HTTPError as e:
        return json.loads(e.read() or b'{}')


def comprobar():
    me = tg('getMe', {}); bot = me.get('result', {})
    out = [f"Bot: @{bot.get('username')}" if me.get('ok') else 'FALLO: la llave del bot no funciona.']
    ch = tg('getChat', {'chat_id': CANAL})
    if not ch.get('ok'):
        return out + [f"FALLO Telegram: el bot no ve el canal {CANAL} ({ch.get('description')}). Hay que hacerlo administrador."]
    mi = tg('getChatMember', {'chat_id': ch['result']['id'], 'user_id': bot.get('id')})
    st = mi.get('result') or {}
    if not mi.get('ok'):
        st = {'status': f"desconocido: {mi.get('description')}"}
    puede = st.get('status') == 'creator' or (st.get('status') == 'administrator' and st.get('can_post_messages'))
    out.append(f"Canal {CANAL}: el bot es «{st.get('status')}»" + ('' if puede else ' y NO puede publicar. Hay que darle permiso de publicar.'))
    return out, puede


def publicar():
    r = comprobar()
    if isinstance(r, list): return r
    out, puede = r
    if not puede: return out
    hoy = dt.datetime.now(ZoneInfo('Europe/Madrid')).date().isoformat()
    estado = json.load(open(ESTADO)) if os.path.exists(ESTADO) else {'hechas': {}}
    if hoy in estado['hechas']:
        return [f"Telegram canal: la encuesta de hoy ya estaba ({estado['hechas'][hoy]})."]
    usadas = set(estado['hechas'].values())
    libres = [e for e in json.load(open(LISTA)) if e['id'] not in usadas]
    if not libres:
        return ['AVISO Telegram canal: no quedan encuestas en la lista. Hay que preparar más.']
    e = libres[0]
    p = tg('sendPoll', {'chat_id': CANAL, 'question': e['pregunta'], 'options': [{'text': o} for o in e['opciones']],
                        'type': 'quiz', 'correct_option_id': e['correcta'], 'is_anonymous': True,
                        'explanation': e['explicacion'][:200]})
    if not p.get('ok'):
        return [f"FALLO Telegram canal: no se publicó la encuesta {e['id']} ({p.get('description')})."]
    m = tg('sendMessage', {'chat_id': CANAL, 'text': e['mensaje']})
    estado['hechas'][hoy] = e['id']
    json.dump(estado, open(ESTADO, 'w'), ensure_ascii=False, indent=1)
    enlace = f"https://t.me/{CANAL[1:]}/{p['result']['message_id']}"
    linea = f"Telegram canal: publicada la encuesta «{e['pregunta']}» {enlace}" + ('' if m.get('ok') else ' (FALLO en el mensaje de explicación)')
    quedan = len(libres) - 1
    return [linea] + ([f"AVISO Telegram canal: quedan solo {quedan} encuestas en la lista."] if quedan < 5 else [])


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'comprobar':
        r = comprobar(); print('\n'.join(r if isinstance(r, list) else r[0]))
    else:
        print('\n'.join(publicar()))
