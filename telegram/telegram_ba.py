# Telegram «Belleza Ancestral.» (@BellezaAncestralES): 1 receta al día desde GitHub (0 cupo de Claude).
# Aprobado por Jose Miguel el 05/12/2026 (tarea diaria) y pasado a GitHub el 09/12/2026 para ahorrar cupo.
# Reglas: máximo 1 publicación al día; solo el texto de las fichas aprobadas de YouTube; nada inventado.
# MODO=prueba solo enseña el texto que publicaría.
import os, re, json, glob, datetime as dt, urllib.request, urllib.parse
from zoneinfo import ZoneInfo

CHAT = "-1005785117853"
CANAL = "https://t.me/s/BellezaAncestralES"
MODO = os.environ.get("MODO", "normal")
MAD = ZoneInfo("Europe/Madrid")
hoy = dt.datetime.now(MAD).date()

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")

def resumen(txt):
    with open(os.environ.get("GITHUB_STEP_SUMMARY", os.devnull), "a") as s: s.write(txt + "\n")
    print(txt)

html = get(f"{CANAL}?v={int(dt.datetime.now().timestamp())}")
fechas = [dt.datetime.fromisoformat(d).astimezone(MAD).date() for d in re.findall(r'datetime="([^"]+)"', html)]
ya = set(re.findall(r"youtube\.com/shorts/([A-Za-z0-9_-]{6,})", html))
subs = re.search(r'([\d\s.,]+)\s*(?:subscribers|suscriptores)', html)
if hoy in fechas and MODO != "prueba":
    resumen(f"{hoy}: ya hay publicación hoy en el canal. No se publica nada."); raise SystemExit(0)

import html as _h
texto_canal = _h.unescape(re.sub(r"<[^>]+>", " ", html))
def _base(t): return re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", t)).strip().lower()[:40]
canal_base = _base(texto_canal) and re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", texto_canal)).lower()
fichas, temas = [], set()
for f in sorted(glob.glob("ideas/fichas/hechas/*_ba-*.json")):
    if "largo" in f or "prueba" in f or re.search(r"-v\d+\.json$", f): continue
    d = json.load(open(f)); vid = (d.get("resultado") or {}).get("video_id")
    tit = re.sub(r"\s*#\w+", "", d.get("titulo", "")).strip()
    if vid and vid not in ya and (not tit or _base(tit) not in canal_base): fichas.append((f, d, vid))  # el título también cuenta (vídeos rehechos)
if not fichas:
    resumen("Telegram Belleza Ancestral: no quedan recetas nuevas en las fichas. No se publica nada."); raise SystemExit(0)

f, d, vid = fichas[0]
titulo = re.sub(r"\s*#\w+", "", d["titulo"]).strip()
pasos = "\n".join("• " + e["texto"] for e in d.get("escenas", []))
texto = (f"{titulo}\n\n{pasos}\n\n🎥 Míralo en vídeo: https://youtube.com/shorts/{vid}\n\n"
         "🎁 3 recetas gratis del recetario: https://jmausina.github.io/casaclic/regalo/muestra.pdf\n"
         "📖 Todas las recetas, ordenadas y listas para imprimir: https://jmausina.github.io/casaclic/regalo/")
if len(texto) > 4000: texto = texto[:3990] + "…"
if MODO == "prueba":
    if os.environ.get("TELEGRAM_BOT_TOKEN"):
        me = json.loads(urllib.request.urlopen(f"https://api.telegram.org/bot{os.environ['TELEGRAM_BOT_TOKEN']}/getMe", timeout=30).read())
        resumen(f"Llave de Telegram: {'OK, bot @' + me['result']['username'] if me.get('ok') else 'NO FUNCIONA'}")
    resumen(f"PRUEBA ({f}). Quedan {len(fichas)} recetas nuevas. Texto:\n\n{texto}"); raise SystemExit(0)

tok = os.environ["TELEGRAM_BOT_TOKEN"]
datos = urllib.parse.urlencode({"chat_id": CHAT, "text": texto}).encode()
r = json.loads(urllib.request.urlopen(f"https://api.telegram.org/bot{tok}/sendMessage", data=datos, timeout=30).read())
if not r.get("ok"): raise SystemExit(f"ERROR Telegram: {r}")
resumen(f"{hoy}: publicada «{titulo}» (mensaje {r['result']['message_id']}). Quedan {len(fichas) - 1} recetas nuevas."
        + (f" Suscriptores: {subs.group(1).strip()}." if subs else ""))
