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
ya = set(re.findall(r"(?:youtube\.com/shorts/|youtu\.be/|watch\?v=)([A-Za-z0-9_-]{11})", html))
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
PIE = ("🎁 3 recetas gratis del recetario: https://jmausina.github.io/casaclic/regalo/muestra.pdf\n"
       "📖 Las 40 recetas del libro, de 8 culturas: https://jmausina.github.io/casaclic/regalo/?src=telegram")
if fichas:
    f, d, vid = fichas[0]
    titulo = re.sub(r"\s*#\w+", "", d["titulo"]).strip()
    pasos = "\n".join("• " + e["texto"] for e in d.get("escenas", []))
    texto = f"{titulo}\n\n{pasos}\n\n🎥 Míralo en vídeo: https://youtube.com/shorts/{vid}\n\n" + PIE
else:
    # 28/12/2026 (aprobado por Jose Miguel): sin fichas nuevas, se rota un vídeo del canal (RSS público, 0 cupo).
    # Solo se usa el texto de la descripción del propio vídeo: nada inventado.
    import xml.etree.ElementTree as ET
    ns = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015", "m": "http://search.yahoo.com/mrss/"}
    rss = ET.fromstring(get("https://www.youtube.com/feeds/videos.xml?channel_id=UCtFRA8gei8_n6GS8FxpEavw"))
    cand = []
    for e in rss.findall("a:entry", ns):
        v = e.find("yt:videoId", ns).text; tit = e.find("a:title", ns).text or ""
        desc = (e.find("m:group/m:description", ns).text or "")
        parr = [x.strip() for x in desc.split("\n\n") if x.strip()]
        idea = next((x for x in parr if "http" not in x and not x.startswith(tit[:30]) and len(x) > 60 and not x.lower().startswith("fuentes")), "")
        aviso = next((x for x in parr if "http" not in x and x != idea and re.search(r"prueba|alergi|médico|farmac", x, re.I)), "")
        if idea: cand.append((v, re.sub(r"\s*#\w+", "", tit).strip(), idea, aviso))
    if not cand:
        resumen("Telegram Belleza Ancestral: no hay fichas nuevas ni vídeos con descripción en el canal. No se publica nada."); raise SystemExit(0)
    def ultima(c):  # posición de la última vez que salió en el canal, por enlace o por título (-1 = nunca)
        m = [x.start() for x in re.finditer(re.escape(c[0]), html)]
        m += [x.start() / max(len(canal_base), 1) * len(html) for x in re.finditer(re.escape(_base(c[1])), canal_base)]
        return max(m) if m else -1
    f = "rss"; vid, titulo, idea, aviso = min(cand, key=lambda c: (ultima(c) >= 0, ultima(c)))
    if len(idea) > 1200: idea = idea[:1200].rsplit(" ", 1)[0] + "…"
    texto = f"{titulo}\n\n{idea}\n\n" + (f"{aviso}\n\n" if aviso else "") + f"🎥 Míralo en vídeo: https://youtu.be/{vid}\n\n" + PIE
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
resumen(f"{hoy}: publicada «{titulo}» (mensaje {r['result']['message_id']}). Quedan {max(len(fichas) - 1, 0)} recetas nuevas en fichas."
        + (f" Suscriptores: {subs.group(1).strip()}." if subs else ""))
