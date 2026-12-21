# Prueba de solo lectura: lista los últimos Reels de la página de Facebook de Estudio Arte y Bisutería.
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mcp import Composio
c = Composio()
print('Conectado a Composio.')
r = c.ejecutar('FACEBOOK_LIST_PAGE_REELS', {'page_id': '1472755462580748', 'fields': 'id,description,created_time', 'limit': 3},
               cuenta='facebook_task-roamer')
s = json.dumps(r, ensure_ascii=False)
print('Respuesta (inicio):', s[:1500])
