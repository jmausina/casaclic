# CasaClic · «Recetas del mundo» (pedido por Jose Miguel el 08/12/2026)
# - Cada SEMANA cambia el reparto (actores de Pexels de una misma sesión de rodaje): repartos.json
# - Cada DÍA una receta distinta de un país: recetas.json
# - Las imágenes del plato salen de Pixabay (clave en el secreto PIXABAY_KEY)
# Mismo formato y colores que antes (vertical 720x1280, rótulos verde y coral, cierre verde).
import os, json, subprocess, datetime as dt, hashlib, requests
from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
if not os.path.exists(FB):
    import glob
    FB = (glob.glob("/usr/share/fonts/**/DejaVuSans-Bold.ttf", recursive=True) or [FB])[0]
UA = {"User-Agent": "Mozilla/5.0"}
VERDE = (15, 107, 92, 230); CORAL = (255, 122, 89, 235)
LUNES_0 = dt.date(2026, 12, 7)        # semana 0 = reparto 0
DIA_0 = dt.date(2026, 12, 9)          # receta 0
MALAS = {"ai generated", "ai", "cartoon", "3d", "animation", "anime", "illustration", "render", "generative", "ai created"}

def datos():
    rec = json.load(open(os.path.join(AQUI, "recetas.json"), encoding="utf-8"))
    rep = json.load(open(os.path.join(AQUI, "repartos.json"), encoding="utf-8"))
    return rec, rep

def fecha_de_dia(dia):
    return dt.date(2026, 10, 31) + dt.timedelta(days=dia - 9)

# Región de cada receta (pedido de Jose Miguel el 30/12/2026): el reparto sale de la región de la receta.
# "sin_caras" = no hay un reparto fiable: solo platos, manos y cocina (sin caras). Las regiones son una guía aproximada.
REGION = {}
for _p in ("Etiopía", "Senegal", "Nigeria"): REGION[_p] = "africa"
for _p in ("China", "Corea", "Japón"): REGION[_p] = "asia_oriental"
for _p in ("Argentina", "Brasil", "Chile", "Colombia", "México", "Perú"): REGION[_p] = "latam"
for _p in ("Alemania", "Austria", "Escocia", "España", "Francia", "Grecia", "Hungría", "Irlanda", "Italia",
           "Polonia", "Portugal", "Suecia", "Suiza", "Ucrania", "Islandia", "Finlandia", "Noruega", "Dinamarca",
           "Letonia", "Rusia"): REGION[_p] = "europa"
# Todo lo demás (India, Oriente Medio, norte de África, sudeste asiático, Turquía...) = "sin_caras"
GENTE_SIN_CARAS = ["cooking hands kitchen", "kneading dough hands", "chopping vegetables kitchen", "stirring pot kitchen",
                   "salad preparing hands", "cooking pot stove", "home cooking pan", "serving food plate"]
PERSONAS = {"woman", "man", "girl", "boy", "family", "people", "person", "child", "children", "kid", "kids", "couple",
            "chef", "grandmother", "mother", "father", "baby", "senior", "portrait", "smiling", "happy", "face", "female", "male"}

def region_de(pais): return REGION.get(pais, "sin_caras")

def elegir(dia):
    rec, rep = datos(); f = fecha_de_dia(dia)
    r = rec[(f - DIA_0).days % len(rec)]
    semana = (f - LUNES_0).days // 7
    c = rep[semana % len(rep)]
    return f, r, c, (f - DIA_0).days % len(rec) + 1

def meta(dia):
    f, r, c, n = elegir(dia)
    t = f"{r['plato']} ({r['pais']}) 🌍 Receta fácil y casera"
    pasos = "\n".join(f"{k+1}. {' '.join(p)}" for k, p in enumerate(r["pasos"]))
    # 28/12/2026 (sugerencia de Jose Miguel): palabras clave al principio de la descripción.
    d = (f"{r['plato']}: receta fácil y casera de {r['pais']}, paso a paso y con ingredientes sencillos. "
         f"Comida sana casera para hacer en casa.\n\n"
         f"Hoy viajamos a {r['pais']} con una receta casera: {r['plato']}.\n\n"
         f"🛒 Ingredientes: {', '.join(r['ingredientes'])}.\n\n👩‍🍳 Paso a paso:\n{pasos}\n\n"
         "🎁 Recetario de 120 recetas + menú organizado de 21 días: https://hotm.io/n7G5jK\n👉 En los Shorts el enlace no se puede pulsar: lo tienes en el perfil del canal, debajo del nombre.\n\n"
         "🏠 CasaClic: recetas caseras de todo el mundo.\n🔔 Suscríbete: cada día un país nuevo.\n\n"
         "Vídeos de stock: Pexels y Pixabay. Música original de CasaClic.\n\n"
         "#Shorts #recetasdelmundo #recetasfaciles #comidasana #cocinacasera")
    return {"yt_title": t + " #Shorts", "yt_description": d}

def _caja(d, lineas, y0, tam):
    for j, t in enumerate(lineas):
        s = tam
        while True:
            f = ImageFont.truetype(FB, s); w = d.textlength(t, font=f)
            if w <= 640 or s <= 34: break
            s -= 2
        d.rounded_rectangle([(720 - w) / 2 - 22, y0 - 8, (720 + w) / 2 + 22, y0 + s + 14], radius=18, fill=VERDE if j == 0 else CORAL)
        d.text(((720 - w) / 2, y0), t, font=f, fill=(255, 255, 255)); y0 += s + 34

def ov(lineas, path, cta=False):
    im = Image.new("RGBA", (720, 1280), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if cta:
        d.rectangle([0, 0, 720, 1280], fill=(15, 107, 92, 215)); f = ImageFont.truetype(FB, 64); y = 400
        for t, c in [("CasaClic", (255, 255, 255)), ("recetas del mundo", (255, 180, 158)), ("", None), ("Recetario en la", (255, 255, 255)), ("descripción", (255, 255, 255))]:
            if t: w = d.textlength(t, font=f); d.text(((720 - w) / 2, y), t, font=f, fill=c)
            y += 80
        fs = ImageFont.truetype(FB, 34); t = "Mañana, otro país"; w = d.textlength(t, font=fs); d.text(((720 - w) / 2, y + 40), t, font=fs, fill=(255, 255, 255))
    else:
        _caja(d, lineas, 1280 - 120 - 92 * len(lineas) - 140, 56)
        d.text((40, 70), "CasaClic", font=ImageFont.truetype(FB, 30), fill=(255, 255, 255))
    im.save(path)

def _bajar(url, dest):
    import time
    for k in range(4):
        r = requests.get(url, headers=UA, timeout=90)
        if r.status_code == 429: time.sleep(8 * (k + 1)); continue
        r.raise_for_status(); open(dest, "wb").write(r.content); return
    r.raise_for_status()

def _montar(src, lineas, out, tmp, cta=False, ini=1, foto=False):
    o = f"{tmp}/ov.png"; ov(lineas, o, cta)
    if foto:
        vf = ("scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
              "zoompan=z='min(zoom+0.0010,1.15)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=150:s=720x1280:fps=30")
        entrada = ["-loop", "1", "-t", "5", "-i", src]
    else:
        vf = "scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,fps=30"
        entrada = ["-ss", str(ini), "-t", "5", "-i", src]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *entrada, "-i", o, "-t", "5", "-filter_complex",
                    f"[0:v]{vf}[b];[b][1:v]overlay=0:0,format=yuv420p", "-an", "-c:v", "libx264", "-preset", "ultrafast",
                    "-threads", "1", "-crf", "24", out], check=True)

# 28/12/2026 (Jose Miguel: «sin repetir ninguna imagen, es prioritario»): cada foto o vídeo se usa UNA sola vez.
# Registro: usados.json (ids de Pixabay y de Pexels). Solo se apunta cuando el vídeo es de verdad (CC_MODO != prueba).
USADOS = os.path.join(AQUI, "usados.json")
GENTE_Q = ["cooking kitchen family", "cooking hands kitchen", "home cooking pan", "chopping vegetables kitchen",
           "family dinner table", "cooking pot stove", "kneading dough hands", "serving food plate", "kitchen cooking woman",
           "kitchen cooking man", "grandmother cooking", "cooking together kitchen", "stirring pot kitchen", "salad preparing hands"]

def _usados():
    try: return json.load(open(USADOS, encoding="utf-8"))
    except Exception: return {"pixabay": [], "pexels": []}

def _px(tipo, q, key, filtrar=True, pagina=1):
    url = "https://pixabay.com/api/videos/" if tipo == "vid" else "https://pixabay.com/api/"
    p = {"key": key, "q": q, "per_page": 50, "safesearch": "true", "page": pagina}
    if filtrar: p["category"] = "food"
    if tipo == "img": p.update(image_type="photo")
    r = requests.get(url, params=p, timeout=30)
    if r.status_code != 200: print("Pixabay", r.status_code); return []
    pal = [w for w in q.lower().split() if len(w) > 2 and w not in ("food", "fresh", "healthy", "sauce")] or q.lower().split()
    out = []
    for h in r.json().get("hits", []):
        tags = h["tags"].lower(); ts = {t.strip() for t in tags.split(",")}
        if ts & MALAS or (filtrar and not any(w in tags for w in pal)): continue
        if tipo == "vid":
            if h.get("duration", 0) < 6: continue
            out.append(("vid", (h["videos"].get("medium") or h["videos"]["small"])["url"], str(h["id"]), ts))
        else:
            out.append(("img", h["largeImageURL"], str(h["id"]), ts))
    return out

def _sin_usar(lista, ya, semilla):
    c = [x for x in lista if x[2] not in ya]
    if not c: return []
    k = int(hashlib.md5(semilla.encode()).hexdigest(), 16) % len(c)
    return c[k:] + c[:k]

def plato_media(r, semilla, ya, n=4):
    # Fotos y vídeos del plato, nunca usados antes.
    key = os.environ.get("PIXABAY_KEY")
    if not key: return []
    res, extra = [], []
    for q in (r["q"], r["q2"]):
        for tipo in ("img", "vid"):
            c = _sin_usar(_px(tipo, q, key), ya | {x[2] for x in res + extra}, semilla + q + tipo)
            if c: res.append(c[0]); extra += c[1:3]
    for x in extra:
        if len(res) >= n: break
        if x[2] not in {y[2] for y in res}: res.append(x)
    return res[:n]

def gente_media(semilla, ya, n, region="sin_caras"):
    # Tomas de cocina con gente: solo clips de Pexels del reparto de la REGION de la receta (sin repetir ninguno).
    # Si la región es "sin_caras" o se acaban los clips, vídeos de Pixabay de platos y manos, sin etiquetas de personas.
    rec, rep = datos(); out = []
    for reg in ([region, "manos"] if region != "sin_caras" else ["manos"]):
        for c in rep:
            if c.get("region") != reg: continue
            for v in c["clips"]:
                if len(out) >= n: return out
                if str(v[0]) not in ya: out.append(("pe", v, str(v[0])))
    key = os.environ.get("PIXABAY_KEY")
    k0 = int(hashlib.md5(semilla.encode()).hexdigest(), 16) % len(GENTE_SIN_CARAS)
    for j in range(len(GENTE_SIN_CARAS)):
        if len(out) >= n: break
        q = GENTE_SIN_CARAS[(k0 + j) % len(GENTE_SIN_CARAS)]
        lista = [x for x in _px("vid", q, key, filtrar=False) if not (x[3] & PERSONAS)]
        for x in _sin_usar(lista, ya | {y[2] for y in out}, semilla + q)[:3]:
            if len(out) < n: out.append(x)
    return out

def make(dia, tmp="/tmp/ytm"):
    os.makedirs(tmp, exist_ok=True)
    f, r, c, n = elegir(dia)
    print(f"Receta del mundo n.º {n}: {r['plato']} ({r['pais']})")
    reg = _usados(); ya = set(reg["pixabay"]) | set(reg["pexels"])
    plato = plato_media(r, str(f), ya)
    print("Región del reparto:", region_de(r["pais"]))
    gente = gente_media(str(f), ya | {x[2] for x in plato}, 12, region_de(r["pais"]))   # 5 para escenas + CTA + recambios
    ing = r["ingredientes"]
    textos = [["Hoy viajamos a", r["pais"]], [r["plato"]], ["Ingredientes", ing[0], ing[1]], ["Ingredientes", *ing[2:4]],
              ["Paso 1", *r["pasos"][0]], ["Paso 2", *r["pasos"][1]], ["Paso 3", *r["pasos"][2]], ["Paso 4", *r["pasos"][3]]]
    fuentes = []
    for i in range(8):
        if i % 2 == 1 and plato: fuentes.append(plato.pop(0))
        elif gente: fuentes.append(gente.pop(0))
    usados_hoy, files = [], []
    def url_de(x): return x[1] if x[0] in ("vid", "img") else f"https://videos.pexels.com/video-files/{x[1][0]}/{x[1][0]}-{x[1][1]}.mp4"
    for i, x in enumerate(fuentes):
        out = f"{tmp}/c{i}.mp4"
        for intento in [x] + gente[:]:  # si falla, otra toma sin usar
            src = f"{tmp}/s{i}" + (".jpg" if intento[0] == "img" else ".mp4")
            try:
                _bajar(url_de(intento), src); _montar(src, textos[i], out, tmp, foto=(intento[0] == "img"))
                files.append(out); usados_hoy.append(intento); os.remove(src)
                if intento is not x: gente.remove(intento)
                break
            except Exception as e:
                print("clip fallo", intento[0], intento[2], e)
                if intento is not x and intento in gente: gente.remove(intento)
    if not gente: raise RuntimeError("No quedan tomas sin usar para el cierre")
    cta = gente.pop(0); src = f"{tmp}/cta" + (".jpg" if cta[0] == "img" else ".mp4"); out = f"{tmp}/c9.mp4"
    _bajar(url_de(cta), src); _montar(src, [], out, tmp, cta=True, foto=(cta[0] == "img")); files.append(out); usados_hoy.append(cta)
    ids = [x[2] for x in usados_hoy]
    if len(ids) != len(set(ids)): raise RuntimeError("Hay una toma repetida en el vídeo")
    print("Tomas usadas (todas nuevas):", ", ".join(f"{x[0]}:{x[2]}" for x in usados_hoy))
    if os.environ.get("CC_MODO", "") != "prueba":
        for x in usados_hoy: reg["pexels" if x[0] == "pe" else "pixabay"].append(x[2])
        json.dump(reg, open(USADOS, "w", encoding="utf-8"), indent=0)
    return files
