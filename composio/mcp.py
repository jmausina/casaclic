# Cliente mínimo de Composio (MCP) para los robots de GitHub (21/12/2026).
# Usa la llave COMPOSIO_CONSUMER_KEY (secreto de GitHub) contra https://connect.composio.dev/mcp,
# igual que se conecta Claude. Sirve para ejecutar herramientas de Composio sin gastar cupo de Claude.
import os, json, urllib.request

URL = 'https://connect.composio.dev/mcp'


class Composio:
    def __init__(self):
        self.key = os.environ['COMPOSIO_CONSUMER_KEY']; self.sesion = None; self.n = 0
        self._rpc('initialize', {'protocolVersion': '2025-06-18', 'capabilities': {},
                                 'clientInfo': {'name': 'casaclic-robot', 'version': '1.0'}})
        self._rpc('notifications/initialized', None, notificacion=True)

    def _rpc(self, metodo, params, notificacion=False):
        self.n += 1
        cuerpo = {'jsonrpc': '2.0', 'method': metodo}
        if params is not None: cuerpo['params'] = params
        if not notificacion: cuerpo['id'] = self.n
        cab = {'Content-Type': 'application/json', 'Accept': 'application/json, text/event-stream',
               'x-consumer-api-key': self.key}
        if self.sesion: cab['Mcp-Session-Id'] = self.sesion
        req = urllib.request.Request(URL, data=json.dumps(cuerpo).encode(), headers=cab, method='POST')
        with urllib.request.urlopen(req, timeout=300) as r:
            self.sesion = r.headers.get('Mcp-Session-Id') or self.sesion
            txt = r.read().decode('utf-8', 'ignore')
        if notificacion or not txt.strip(): return None
        if txt.lstrip().startswith('{'):
            msg = json.loads(txt)
        else:  # respuesta en formato SSE: líneas «data: {...}»
            datos = [l[5:].strip() for l in txt.splitlines() if l.startswith('data:')]
            msg = [json.loads(d) for d in datos if d][-1]
        if 'error' in msg: raise RuntimeError(f"Composio: {msg['error']}")
        return msg.get('result')

    def herramienta(self, nombre, argumentos):
        r = self._rpc('tools/call', {'name': nombre, 'arguments': argumentos})
        textos = [c.get('text', '') for c in (r or {}).get('content', []) if c.get('type') == 'text']
        txt = '\n'.join(textos)
        try: return json.loads(txt)
        except Exception: return txt

    def ejecutar(self, slug, argumentos, cuenta=None):
        """Ejecuta una herramienta de Composio (p. ej. FACEBOOK_LIST_PAGE_REELS)."""
        t = {'tool_slug': slug, 'arguments': argumentos}
        if cuenta: t['account'] = cuenta
        return self.herramienta('COMPOSIO_MULTI_EXECUTE_TOOL', {'tools': [t], 'sync_response_to_workbench': False,
                                                                 'thought': 'robot de GitHub', 'current_step': 'ROBOT'})
