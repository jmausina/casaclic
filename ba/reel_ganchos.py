# Belleza Ancestral · reels de Instagram con prueba de ganchos (aprobado por Jose Miguel el 09/12/2026)
# Uso: python3 ba/reel_ganchos.py ba/reels/<ficha>.json [A|B|C|D|todos]
# Hace un vídeo vertical por gancho: la misma receta, solo cambia la primera frase.
# Voz de mujer (sharvard, hablante 1) a 165 palabras por minuto, como decidió Jose Miguel el 07/12/2026.
import os, sys, json, wave, importlib.util
AQUI = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("hs", os.path.join(AQUI, "..", "ideas", "hacer_short.py"))
hs = importlib.util.module_from_spec(spec); spec.loader.exec_module(hs)
VOZ = "https://huggingface.co/rhasspy/piper-voices/resolve/main/es/es_ES/sharvard/medium/es_ES-sharvard-medium.onnx"

def preparar_voz():
    os.makedirs(hs.TMP, exist_ok=True); m = os.path.join(hs.TMP, "sharvard.onnx")
    if not os.path.exists(m):
        open(m, "wb").write(hs.get(VOZ)); open(m + ".json", "wb").write(hs.get(VOZ + ".json"))
    from piper import PiperVoice
    return PiperVoice.load(m)

def hablar(voz, texto, ruta):
    from piper.config import SynthesisConfig
    with wave.open(ruta, "wb") as wf:
        voz.synthesize_wav(texto, wf, syn_config=SynthesisConfig(length_scale=211 / 165, speaker_id=1))
    with wave.open(ruta) as wf:
        return wf.getnframes() / wf.getframerate()

def buscar_pixabay(consultas, usadas):
    """Fotos de Pixabay (clave PIXABAY_KEY): todas las palabras de la búsqueda tienen que salir en sus etiquetas (regla 33).
    Si no hay clave o no encuentra nada, usa Wikimedia como antes."""
    import requests, time
    key = os.environ.get("PIXABAY_KEY")
    if key:
        for q in ([consultas] if isinstance(consultas, str) else consultas):
            r = requests.get("https://pixabay.com/api/", params={"key": key, "q": q, "image_type": "photo", "safesearch": "true",
                                                              "per_page": 30, "orientation": "vertical"}, timeout=30)
            if r.status_code != 200: continue
            pal = [w for w in q.lower().split() if len(w) >= 3]
            for h in r.json().get("hits", []):
                tags = h["tags"].lower()
                if str(h["id"]) in usadas or not all(w in tags for w in pal): continue
                if any(x in tags for x in ("ai generated", "illustration", "3d", "cartoon", "naked", "nude", "sexy", "bikini", "lingerie", "erotic", "topless", "body")): continue
                for k in range(3):
                    b = requests.get(h["largeImageURL"], headers={"User-Agent": "Mozilla/5.0"}, timeout=60)
                    if b.status_code == 429: time.sleep(6 * (k + 1)); continue
                    if b.ok:
                        usadas.add(str(h["id"])); hs.log("Imagen Pixabay:", q, "→", h["id"])
                        return b.content, f"Pixabay {h['id']} — {h['user']} (Licencia de Pixabay)"
                    break
    # Sin Wikimedia: el 09/12 trajo un chimpancé y un desnudo para «lavar la cara». Si no hay foto, se repite la anterior.
    hs.log("Sin imagen:", consultas); return None, None

hs.buscar_imagen_wiki = hs.buscar_imagen
# Desde el 14/12/2026 se usa la búsqueda de hacer_short.py: admite "pixabay:NUMERO" (foto fijada tras verla, regla 38)
# y la lista completa de etiquetas bloqueadas. Nunca Wikimedia (regla 37).
hs.preparar_voz, hs.hablar, hs.buscar_imagen = preparar_voz, hablar, hs.buscar_pixabay

def hacer(ficha, clave):
    g = next(x for x in ficha["ganchos"] if x["clave"] == clave)
    f = dict(ficha, id=f"{ficha['id']}-{clave}", escenas=[dict(rotulo=g["rotulo"], texto=g["texto"], imagen=g["imagen"])] + ficha["escenas"])
    hs.PRIMERA_IMG.clear()
    ruta, total, cred = hs.fabricar(f)
    print(f"GANCHO {clave}: {ruta} · {total:.1f} s")
    return ruta, total, cred

if __name__ == "__main__":
    ficha = json.load(open(sys.argv[1])); cual = sys.argv[2] if len(sys.argv) > 2 else "todos"
    for g in ficha["ganchos"]:
        if cual in ("todos", g["clave"]): hacer(ficha, g["clave"])
