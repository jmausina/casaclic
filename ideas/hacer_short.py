# Fábrica de Shorts a partir de una «ficha» de idea (la escribe Claude con los resultados del buscador).
# Monta un vídeo vertical 720x1280: voz Piper, fotos libres de Wikimedia Commons (con créditos),
# rótulos y subtítulos, y música propia sin derechos. Lo sube a YouTube en PRIVADO: Jose Miguel decide si se publica.
#
# Uso: python3 ideas/hacer_short.py ideas/fichas/pendientes/xxx.json
# Tokens (secretos de GitHub) según el canal de la ficha. Si falta el token, fabrica el vídeo y no lo sube.
# DRY_RUN=1 → no sube nada.
import json, os, sys, re, math, random, struct, wave, shutil, subprocess, time, urllib.request, urllib.parse
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import yt_extra

W, H = 720, 1280
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
TOKENS = {'CasaClic Oficial': 'YT_REFRESH_TOKEN', 'Chollos de Belleza': 'YT_CHOLLOS_REFRESH_TOKEN',
          'Belleza Ancestral': 'YT_BELLEZA_REFRESH_TOKEN',
          'Ciencia y Porqués': 'YT_CIENCIA_REFRESH_TOKEN',
          'Archivo Desclasificado': 'YT_ARCHIVO_REFRESH_TOKEN'}
# 20/12/2026 (orden de Jose Miguel): canales de YouTube en PAUSA. Sus fichas no se fabrican ni se suben.
PAUSADOS = {'belleza ancestral', 'casaclic oficial', 'estudio arte y bisutería', 'estudio arte y bisuteria', 'chollos de belleza'}
COLORES = {'CasaClic Oficial': ((15, 107, 92), (255, 122, 89)), 'Chollos de Belleza': ((122, 31, 61), (255, 243, 176)),
           'Belleza Ancestral': ((92, 58, 33), (232, 196, 120)),
           'Ciencia y Porqués': ((20, 52, 94), (255, 214, 102)),
           'Archivo Desclasificado': ((18, 20, 28), (226, 184, 92))}
VOZ_URL = 'https://huggingface.co/rhasspy/piper-voices/resolve/main/es/es_ES/davefx/medium/es_ES-davefx-medium.onnx'
UA = {'User-Agent': 'IdeasShortsBot/1.0 (https://github.com/jmausina/casaclic; contacto por GitHub)'}
TMP = os.environ.get('OUT_DIR', '/tmp/ideas_short')
PAGINA_CREDITOS = 'https://jmausina.github.io/casaclic/creditos/'
CONTROL = dict(caras=[], elegidas={})  # 21/12/2026: datos para los controles automáticos antes de subir


def hay_cara(img_bytes):
    """Detector de caras gratuito (OpenCV + modelo YuNet). True si ve una cara clara (regla 37).
    Probado el 21/12/2026: 0 falsos avisos en 281 fotos buenas; ve las caras claras, pero no las muy pequeñas
    ni las de espaldas, así que la revisión de las hojas de fotos sigue haciendo falta."""
    try:
        import cv2, numpy as np
        im = cv2.imdecode(np.frombuffer(img_bytes, np.uint8), cv2.IMREAD_COLOR)
        if im is None: return False
        h, w = im.shape[:2]; k = min(1.0, 1280 / max(w, h))
        if k < 1: im = cv2.resize(im, (int(w * k), int(h * k))); h, w = im.shape[:2]
        det = cv2.FaceDetectorYN.create(os.environ.get('YUNET', '/tmp/yunet.onnx'), '', (w, h), 0.6, 0.3, 5000)
        _, caras = det.detect(im)
        return caras is not None and any(c[2] >= w * 0.02 for c in caras)
    except Exception as e:
        log('AVISO detector de caras:', repr(e)[:120]); CONTROL['detector_roto'] = True; return False


def log(*a):
    print(*a, flush=True)


def get(url, binario=True, intentos=4):
    for i in range(intentos):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                d = r.read(); return d if binario else d.decode()
        except Exception as e:
            log('reintento', i + 1, url[:90], e); time.sleep(4 * (i + 1))
    raise RuntimeError('no se pudo descargar ' + url)


# ---------- Voz ----------
def preparar_voz():
    os.makedirs(TMP, exist_ok=True)
    m = os.path.join(TMP, 'voz.onnx')
    if not os.path.exists(m):
        open(m, 'wb').write(get(VOZ_URL)); open(m + '.json', 'wb').write(get(VOZ_URL + '.json'))
    from piper import PiperVoice
    return PiperVoice.load(m)


def hablar(voz, texto, ruta):
    with wave.open(ruta, 'wb') as wf:
        if hasattr(voz, 'synthesize_wav'):
            try:  # 165 palabras por minuto (Jose Miguel, 07/12/2026); davefx va a ≈189 a velocidad normal
                from piper.config import SynthesisConfig
                voz.synthesize_wav(texto, wf, syn_config=SynthesisConfig(length_scale=1.15))
            except (ImportError, TypeError):
                voz.synthesize_wav(texto, wf)
        else:
            voz.synthesize(texto, wf)
    with wave.open(ruta) as wf:
        return wf.getnframes() / wf.getframerate()


# ---------- Imágenes libres (Wikimedia Commons) ----------
VACIAS = {'with', 'from', 'para', 'como', 'the', 'and', 'photo', 'image', 'del', 'los', 'las'}
# Palabras que delatan fotos de museo, mapas o lugares que no pegan con una receta (salvo que se pidan).
EXCLUIR = ['museum', 'museo', 'musée', 'ancient', 'antique', 'artifact', 'artefact', 'excavat', 'archaeolog', 'relief', 'statue',
           'sarcophag', 'cycladic', 'bronze age', 'map', 'diagram', 'logo', 'factory', 'warehouse', 'market', 'store', 'shop',
           'protest', 'politic', 'stamp', 'coin', 'painting', 'manuscript', 'inscription', 'tomb', 'grave', 'cemetery']
# Documentales (Ciencia y Porqués): ahí los museos, mapas, monedas o manuscritos sí pueden ser justo lo que se cuenta.
EXCLUIR_DOC = ['logo', 'stamp', 'protest', 'politic', 'banner', 'icon', 'flag of', 'coat of arms']
DOC = {'activo': False}  # se enciende con "estilo": "documental" en la ficha


PIXA_MALAS = ("ai generated", "illustration", "3d", "cartoon", "naked", "nude", "sexy", "bikini", "lingerie", "erotic", "topless",
              "body", "monkey", "chimpanzee", "ape", "primate", "coca", "cola", "beer", "alcohol", "cigarette", "weapon", "gun",
              "cemetery", "grave", "child", "children", "kid", "baby", "school")
PIXA = {'orient': 'vertical'}  # en los vídeos largos se cambia a 'horizontal'


def buscar_pixabay(consultas, usadas):
    """Fotos de Pixabay (secreto PIXABAY_KEY). Todas las palabras de la búsqueda tienen que estar en las etiquetas
    (regla 33) y se descartan etiquetas inadecuadas (regla 37, 09/12/2026)."""
    import requests
    key = os.environ.get('PIXABAY_KEY')
    if not key:
        return None, None
    for q in ([consultas] if isinstance(consultas, str) else consultas):
        if q.startswith('File:'):
            continue
        if q.startswith('pixabay:'):  # foto concreta elegida a mano con la hoja de contactos (herramientas/pixabay_candidatos.py)
            r = requests.get('https://pixabay.com/api/', params={'key': key, 'id': q.split(':', 1)[1]}, timeout=30)
            hs = r.json().get('hits', []) if r.status_code == 200 else []
            for h in hs:
                for k in range(3):
                    b = requests.get(h['largeImageURL'], headers={'User-Agent': 'Mozilla/5.0'}, timeout=60)
                    if b.status_code == 429:
                        time.sleep(6 * (k + 1)); continue
                    if b.ok:
                        usadas.add('pixabay:' + str(h['id'])); log('Imagen Pixabay elegida:', h['id'])
                        return b.content, f"Pixabay {h['id']} — {h['user']} (Licencia de Pixabay)"
                    break
            log('No se pudo bajar la foto elegida:', q); continue
        try:
            r = requests.get('https://pixabay.com/api/', params={'key': key, 'q': q, 'image_type': 'photo', 'safesearch': 'true',
                                                              'per_page': 40, 'orientation': PIXA['orient']}, timeout=30)
        except Exception:
            continue
        if r.status_code != 200:
            continue
        pal = [w for w in re.findall(r'[a-záéíóúñ]+', q.lower()) if len(w) >= 3 and w not in VACIAS]
        for h in r.json().get('hits', []):
            tags = h['tags'].lower()
            pals = set(re.findall(r'[a-z0-9]+', tags))  # palabras enteras: «ape» no debe tumbar «grape» ni «landscape»
            if 'pixabay:' + str(h['id']) in usadas or not all(w in tags for w in pal) or \
                    any((x in tags) if ' ' in x else (x in pals) for x in PIXA_MALAS):
                continue
            for k in range(3):
                b = requests.get(h['largeImageURL'], headers={'User-Agent': 'Mozilla/5.0'}, timeout=60)
                if b.status_code == 429:
                    time.sleep(6 * (k + 1)); continue
                if b.ok:
                    usadas.add('pixabay:' + str(h['id'])); log('Imagen Pixabay:', q, '→', h['id'])
                    return b.content, f"Pixabay {h['id']} — {h['user']} (Licencia de Pixabay)"
                break
        log('Sin foto en Pixabay para:', q)
    return None, None


def buscar_imagen(consultas, usadas):
    """Shorts y vídeos de recetas: SOLO Pixabay (regla 37: en Wikimedia salieron un chimpancé y un desnudo).
    Documentales (Ciencia y Porqués): Wikimedia, como antes."""
    if DOC['activo'] and not DOC.get('mixto'):
        return buscar_imagen_wiki(consultas, usadas)
    # 23/12/2026: "fotos": "mixto" (Belleza Ancestral documental): File: = Wikimedia revisada; lo demás, Pixabay.
    # «File:...» = foto concreta de Wikimedia ya revisada a mano (objetos de museo, lugares). No es una búsqueda.
    for q in ([consultas] if isinstance(consultas, str) else consultas):
        if q.startswith('pixabay:') and q in usadas and DOC['activo']:
            log('Foto ya usada, se salta:', q); continue
        if q.startswith('wiki:'):  # 26/12/2026: búsqueda en Wikimedia (documentos oficiales, aviones, barcos); se fija tras verla
            img, cred = buscar_imagen_wiki([q[5:]], usadas)
        else:
            img, cred = (buscar_imagen_wiki([q], usadas) if q.startswith('File:') else buscar_pixabay([q], usadas))
        if img:
            return img, cred
    return None, None


def buscar_imagen_wiki(consultas, usadas):
    """Busca en Wikimedia Commons. Solo acepta fotos cuyo título contenga las palabras clave (evita fotos sin relación).
    `consultas` puede ser un texto o una lista de alternativas (en inglés suele haber más fotos)."""
    for q in ([consultas] if isinstance(consultas, str) else consultas):
        if q.startswith('File:'):  # foto concreta elegida a mano en la revisión
            if DOC['activo'] and q.replace('_', ' ') in usadas:  # 23/12/2026: en documentales ninguna foto se repite (regla 47)
                log('Foto ya usada, se salta:', q[:60]); continue
            p = dict(action='query', format='json', titles=q, prop='imageinfo', iiprop='url|extmetadata|size|mime', iiurlwidth=1280)
            d = json.loads(get('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(p), False)); time.sleep(1.5)
            for pg in d.get('query', {}).get('pages', {}).values():
                ii = (pg.get('imageinfo') or [{}])[0]
                if ii.get('thumburl'):
                    em = ii.get('extmetadata', {}); lic = em.get('LicenseShortName', {}).get('value', '')
                    autor = re.sub(r'<[^>]+>', '', em.get('Artist', {}).get('value', 'Desconocido')).strip()[:60]
                    log('Imagen:', q[:60], '→', pg['title'])
                    usadas.add(pg['title'].replace('_', ' '))
                    return get(ii['thumburl']), f"{pg['title'].replace('File:', '')} — {autor} ({lic})"
            log('Sin imagen clara para:', q[:60]); continue
        claves = [w for w in re.findall(r'[a-záéíóúñ]+', q.lower()) if len(w) >= 3 and w not in VACIAS]
        necesita = len(claves)  # todas las palabras clave tienen que salir en el título de la foto
        p = dict(action='query', format='json', generator='search', gsrsearch='filetype:bitmap ' + q, gsrnamespace=6, gsrlimit=30,
                 prop='imageinfo', iiprop='url|extmetadata|size|mime', iiurlwidth=1280)
        d = json.loads(get('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(p), False))
        time.sleep(1.5)  # evita el error 429 de Wikimedia
        candidatas = []
        for pg in d.get('query', {}).get('pages', {}).values():
            ii = (pg.get('imageinfo') or [{}])[0]
            if ii.get('mime') not in ('image/jpeg', 'image/png') or ii.get('width', 0) < 700 or pg['title'] in usadas:
                continue
            em = ii.get('extmetadata', {})
            lic = em.get('LicenseShortName', {}).get('value', '')
            if not lic or 'fair use' in lic.lower():
                continue
            t = pg['title'].lower().replace('_', ' ')
            if any(x in t and x not in q.lower() for x in (EXCLUIR_DOC if DOC['activo'] else EXCLUIR)):
                continue
            puntos = sum(c in t for c in claves)
            if puntos >= necesita:
                # En los documentales se prefieren fotos apaisadas y grandes (llenan la pantalla 16:9).
                apaisada = 0 if (ii.get('width', 0) >= ii.get('height', 1) * 1.2 and ii.get('width', 0) >= 1000) else 1
                candidatas.append((-puntos, apaisada if DOC['activo'] else 0, pg.get('index', 99), pg, ii, em, lic))
        if candidatas:
            _, _, _, pg, ii, em, lic = sorted(candidatas, key=lambda x: (x[0], x[1], x[2]))[0]
            autor = re.sub(r'<[^>]+>', '', em.get('Artist', {}).get('value', 'Desconocido')).strip()[:60]
            usadas.add(pg['title'])
            log('Imagen:', q, '→', pg['title'])
            return get(ii['thumburl']), f"{pg['title'].replace('File:', '')} — {autor} ({lic})"
        log('Sin imagen clara para:', q)
    return None, None


# ---------- Dibujo ----------
def fuente(s):
    return ImageFont.truetype(FB, s)


def partir(d, texto, F, maxw):
    pal, lin, cur = texto.split(), [], ''
    for w in pal:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=F) <= maxw: cur = t
        else: lin.append(cur); cur = w
    lin.append(cur); return lin


def fotograma(img_bytes, rotulo, subtitulo, canal, ruta, color):
    """Vertical (Short, 720x1280) u horizontal (vídeo largo, 1280x720) según W y H."""
    vertical = H > W
    caja_y, caja_h = (250, 760) if vertical else (0, H)
    maxw = W - 80
    base = Image.new('RGB', (W, H), color[0])
    if img_bytes:
        from io import BytesIO
        im = Image.open(BytesIO(img_bytes)).convert('RGB')
        fondo = im.copy(); r = max(W / fondo.width, H / fondo.height)
        fondo = fondo.resize((int(fondo.width * r) + 1, int(fondo.height * r) + 1)).filter(ImageFilter.GaussianBlur(25))
        base.paste(fondo, ((W - fondo.width) // 2, (H - fondo.height) // 2))
        r = min(W / im.width, caja_h / im.height); im = im.resize((int(im.width * r), int(im.height * r)))
        base.paste(im, ((W - im.width) // 2, caja_y + (caja_h - im.height) // 2))
    d = ImageDraw.Draw(base, 'RGBA')
    d.text((30, 30 if not vertical else 40), canal, font=fuente(28), fill='white', stroke_width=2, stroke_fill=(0, 0, 0))
    if rotulo:
        F = fuente(52 if vertical else 40); y = 120 if vertical else 80
        for l in partir(d, rotulo.upper(), F, maxw)[:2]:
            w = d.textlength(l, font=F); d.rounded_rectangle([(W - w) / 2 - 20, y - 6, (W + w) / 2 + 20, y + F.size + 12], 16, fill=color[0] + (235,))
            d.text(((W - w) / 2, y), l, font=F, fill='white'); y += F.size + 24
    if subtitulo:
        F = fuente(38 if vertical else 34); lineas = partir(d, subtitulo, F, maxw)[:4 if vertical else 3]
        y = (1050 - 24 * (len(lineas) - 1)) if vertical else (H - 40 - (F.size + 14) * len(lineas))
        for l in lineas:
            w = d.textlength(l, font=F); d.rounded_rectangle([(W - w) / 2 - 14, y - 4, (W + w) / 2 + 14, y + F.size + 10], 10, fill=(0, 0, 0, 170))
            d.text(((W - w) / 2, y), l, font=F, fill=color[1]); y += F.size + 16
    base.save(ruta)


def fondo_doc(img_bytes, ruta, color):
    """Documental: la foto llena toda la pantalla (recorte centrado), al doble de tamaño para que el movimiento sea suave."""
    from io import BytesIO
    W2, H2 = W * 2, H * 2
    if img_bytes:
        im = Image.open(BytesIO(img_bytes)).convert('RGB')
        r = max(W2 / im.width, H2 / im.height); im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
        x, y = (im.width - W2) // 2, (im.height - H2) // 2; im = im.crop((x, y, x + W2, y + H2))
    else:
        im = Image.new('RGB', (W2, H2), color[0])
    im.save(ruta)


def capa_doc(rotulo, subtitulo, canal, ruta, color):
    """Documental: textos en una capa transparente que no se mueve con la foto. Subtítulo pequeño abajo y rótulo de capítulo."""
    capa = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(capa, 'RGBA')
    d.text((24, 18), canal, font=fuente(22), fill=(255, 255, 255, 200), stroke_width=2, stroke_fill=(0, 0, 0, 160))
    if rotulo:
        F = fuente(34); y = 470
        for l in partir(d, rotulo.upper(), F, W - 160)[:2]:
            w = d.textlength(l, font=F)
            d.rectangle([40, y - 8, 40 + w + 36, y + F.size + 12], fill=color[0] + (230,))
            d.rectangle([40, y - 8, 48, y + F.size + 12], fill=color[1] + (255,))
            d.text((66, y), l, font=F, fill='white'); y += F.size + 22
    if subtitulo:
        F = fuente(28); lineas = partir(d, subtitulo, F, W - 160)[:3]
        y = H - 28 - (F.size + 12) * len(lineas)
        for l in lineas:
            w = d.textlength(l, font=F); d.rounded_rectangle([(W - w) / 2 - 12, y - 4, (W + w) / 2 + 12, y + F.size + 8], 8, fill=(0, 0, 0, 150))
            d.text(((W - w) / 2, y), l, font=F, fill=(255, 255, 255)); y += F.size + 12
    capa.save(ruta)


MOVIMIENTOS = [  # (zoom, x, y) para zoompan; "P" = avance suavizado del plano de 0 a 1 (arranca y frena despacio)
    ("1+0.25*P", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),          # acercar
    ("1.25-0.25*P", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),       # alejar
    ("1.20", "(iw-iw/zoom)*P", "ih/2-(ih/zoom/2)"),                # deslizar a la derecha
    ("1.20", "(iw-iw/zoom)*(1-P)", "ih/2-(ih/zoom/2)"),            # deslizar a la izquierda
    ("1.20", "iw/2-(iw/zoom/2)", "(ih-ih/zoom)*(1-P)"),            # subir
]


def plano_doc(i, fondo, capa, wav, dur, mp4, previo):
    """Un plano de documental: foto con movimiento suave, textos fijos encima y fundido con el plano anterior."""
    fr = max(2, int(dur * 30)); z, x, y = MOVIMIENTOS[i % len(MOVIMIENTOS)]
    t = f"(on/{fr})"; P = f"({t}*{t}*(3-2*{t}))"  # suavizado: más lento al empezar y al acabar
    mov = f"zoompan=z='{z.replace('P', P)}':x='{x.replace('P', P)}':y='{y.replace('P', P)}':d={fr}:s={W}x{H}:fps=30"
    ent = ['-loop', '1', '-i', fondo, '-loop', '1', '-i', capa, '-i', wav]
    fil = f"[0:v]{mov},setsar=1[m];[1:v]format=rgba[c];[m][c]overlay=0:0:shortest=1,format=yuv420p,trim=duration={dur:.2f},setpts=PTS-STARTPTS[v0]"
    if previo:
        ent += ['-loop', '1', '-t', '0.5', '-i', previo]
        fil += f";[3:v]scale={W}:{H},setsar=1,fps=30,format=yuv420p,trim=duration=0.5,setpts=PTS-STARTPTS[p];[p][v0]xfade=transition=fade:duration=0.5:offset=0[v]"
    else:
        fil += ";[v0]fade=t=in:st=0:d=0.6[v]"
    fil += f";[2:a]apad=pad_dur=0.35,aresample=44100[a]"
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *ent, '-filter_complex', fil, '-map', '[v]', '-map', '[a]', '-t', f'{dur:.2f}',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '24', '-r', '30', '-c:a', 'aac', '-b:a', '128k', '-ac', '1', mp4], check=True)
    ult = mp4[:-4] + '_ult.png'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-sseof', '-0.1', '-i', mp4, '-frames:v', '1', '-update', '1', ult], check=True)
    return ult


def hoja_fotos(fotos, ruta_base):
    """Hoja de revisión: todas las fotos del vídeo numeradas (60 por página), para revisarlas antes de subir."""
    from io import BytesIO
    tw, th, cols, filas = 320, 180, 8, 6
    por = cols * filas; rutas = []
    for pag in range(0, len(fotos), por):
        hoja = Image.new('RGB', (tw * cols, (th + 34) * filas), (30, 30, 30)); d = ImageDraw.Draw(hoja)
        for k, (n, img, q) in enumerate(fotos[pag:pag + por]):
            cx, cy = (k % cols) * tw, (k // cols) * (th + 34)
            if img:
                im = Image.open(BytesIO(img)).convert('RGB'); im.thumbnail((tw - 6, th - 6)); hoja.paste(im, (cx + 3, cy + 3))
            d.text((cx + 6, cy + th - 2), f'{n}: {q}'[:38], font=fuente(16), fill=(255, 230, 120))
        r = f'{ruta_base}_fotos_{pag // por + 1}.jpg'; hoja.save(r, quality=80); rutas.append(r)
    return rutas


# ---------- Música propia (sintetizada, sin derechos) ----------
def musica(ruta, secs, sr=44100, semilla=3, la=432):
    import numpy as np
    n = int(secs * sr); buf = np.zeros(n + sr * 4)
    import datetime as _dt; beat = 60 / [88, 92, 96, 100, 104][(semilla + _dt.date.today().toordinal()) % 5]   # ritmo que cambia un poco cada día
    prog = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
    hz = lambda m: la * 2 ** ((m - 69) / 12)
    def add(t0, dur, fr, amp, dec):
        t = np.arange(int(dur * sr)) / sr; s0 = int(t0 * sr)
        buf[s0:s0 + len(t)] += amp * np.exp(-t * dec) * np.minimum(1, t * 150) * np.sin(2 * np.pi * fr * t)
    t, bar = 0.0, (semilla % 4)
    while t < secs:
        ch = prog[bar % 4]
        add(t, beat * 4, hz(ch[0] - 24), 0.25, 1.0)
        for k in range(8): add(t + k * beat / 2, beat, hz(ch[k % 3] + 12), 0.06, 5)
        t += beat * 4; bar += 1
    buf = buf[:n]; buf /= max(1e-6, np.abs(buf).max())
    i = np.arange(n); env = np.minimum(1, np.minimum(i / (0.5 * sr), (n - i) / (2 * sr)))
    with wave.open(ruta, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((buf * env * 0.6 * 32767).astype('<i2').tobytes())


def musica_misterio(ruta, secs, sr=22050, semilla=7, la=432):
    """26/12/2026: música de misterio e intriga (sintetizada, sin derechos): re menor lento, colchón oscuro,
    nota grave de fondo, campanitas sueltas con eco, latido suave y viento. Para "musica": "misterio"."""
    import numpy as np
    rng = np.random.default_rng(semilla); n = int(secs * sr); buf = np.zeros(n + sr * 12, dtype=np.float32)
    hz = lambda m: la * 2 ** ((m - 69) / 12); beat = 60 / 56; compas = beat * 4; seg = compas * 2
    acordes = [[50, 53, 57], [46, 50, 53], [43, 46, 50], [45, 49, 52], [50, 53, 57], [51, 55, 58], [43, 46, 50], [45, 48, 52]]
    def pon(t0, x):
        i0 = int(t0 * sr); j = min(len(buf), i0 + len(x)); buf[i0:j] += x[:j - i0]
    t, k = 0.0, 0
    while t < secs:  # colchón: cada acorde dura 2 compases, con entrada y salida suaves que se solapan
        dur = seg + 3; tt = np.arange(int(dur * sr), dtype=np.float32) / sr
        env = np.minimum(1, tt / 2.5) * np.minimum(1, (dur - tt) / 3).clip(0)
        x = np.zeros_like(tt)
        for m in acordes[k % len(acordes)]:
            for d in (-0.12, 0, 0.12):
                f = hz(m + d) * (1 + 0.002 * np.sin(2 * np.pi * 0.2 * tt))
                x += np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(4 * np.pi * f * tt)
        pon(t, 0.05 * env * x)
        # latido grave al principio de cada compás
        for b in (0, compas):
            tk = np.arange(int(0.6 * sr), dtype=np.float32) / sr
            pon(t + b, 0.35 * np.minimum(1, tk * 150) * np.exp(-tk * 9) * np.sin(2 * np.pi * (45 + 30 * np.exp(-tk * 20)) * tk))
        t += seg; k += 1
    tt = np.arange(n, dtype=np.float32) / sr  # nota grave continua (re) con un temblor lento
    buf[:n] += 0.12 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.07 * tt)) * np.sin(2 * np.pi * hz(38) * tt)
    escala = [62, 63, 65, 69, 70, 74, 75, 77]  # re menor con la segunda menor (mi bemol) para dar tensión
    t = 4.0
    while t < secs:  # campanitas sueltas con eco
        if rng.random() < 0.4:
            f = hz(int(rng.choice(escala))); tk = np.arange(int(3 * sr), dtype=np.float32) / sr
            c = np.minimum(1, tk * 200) * np.exp(-tk * 1.6) * (np.sin(2 * np.pi * f * tk) + 0.3 * np.sin(2 * np.pi * 2.76 * f * tk) * np.exp(-tk * 4))
            for retraso, a in ((0, 0.09), (beat * 0.75, 0.035), (beat * 1.5, 0.015)): pon(t + retraso, a * c)
        t += beat * 2
    ruido = rng.standard_normal(n).astype(np.float32)  # viento: ruido muy filtrado que sube y baja
    for _ in range(3): ruido = np.convolve(ruido, np.ones(40, dtype=np.float32) / 40, mode='same')
    buf[:n] += 0.25 * ruido * (0.5 + 0.5 * np.sin(2 * np.pi * 0.03 * tt + 1))
    buf = buf[:n]; buf /= max(1e-6, float(np.abs(buf).max()))
    i = np.arange(n); env = np.minimum(1, np.minimum(i / (2 * sr), (n - i) / (4 * sr)))
    with wave.open(ruta, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((buf * env * 0.7 * 32767).astype('<i2').tobytes())


PRIMERA_IMG = []  # primera foto del vídeo (para la miniatura de los largos)
LISTAS = {('Belleza Ancestral', 'short'): 'Recetas de belleza natural en 1 minuto',
          ('Belleza Ancestral', 'largo'): 'La vuelta al mundo de la belleza ancestral',
          ('CasaClic Oficial', 'short'): 'Recetas sanas y caseras',
          ('Ciencia y Porqués', 'largo'): 'Historia y ciencia explicadas',
          ('Ciencia y Porqués', 'short'): 'Ciencia en 1 minuto'}


def miniatura(ficha, canal, color, ruta):
    """Miniatura 1280x720: foto del vídeo, franja de color y título grande (pocas palabras, mucho contraste)."""
    import io
    if PRIMERA_IMG:
        im = Image.open(io.BytesIO(PRIMERA_IMG[0])).convert('RGB')
        r = max(1280 / im.width, 720 / im.height); im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1))
        x, y = (im.width - 1280) // 2, (im.height - 720) // 2; im = im.crop((x, y, x + 1280, y + 720))
    else:
        im = Image.new('RGB', (1280, 720), color[0])
    d = ImageDraw.Draw(im, 'RGBA')
    d.rectangle((0, 0, 720, 720), fill=color[0] + (228,))
    texto = ficha.get('miniatura_texto') or yt_extra.limpia_titulo(ficha['titulo']).split(':')[0]
    for tam in (92, 84, 76, 68, 60, 54):
        f = fuente(tam); lineas, ln = [], ''
        for pal in texto.upper().split():
            prueba = (ln + ' ' + pal).strip()
            if d.textlength(prueba, font=f) + 8 <= 630: ln = prueba
            else: lineas.append(ln); ln = pal
        lineas.append(ln)
        if len(lineas) <= 4 and all(d.textlength(x, font=f) + 8 <= 630 for x in lineas): break
    yy = 360 - len(lineas) * (f.size + 14) // 2
    for ln in lineas:
        d.text((48, yy), ln, font=f, fill=color[1], stroke_width=4, stroke_fill=(0, 0, 0)); yy += f.size + 14
    d.text((48, 650), canal.upper(), font=fuente(30), fill=(255, 255, 255))
    im.save(ruta, quality=90)
    return ruta


# ---------- Montaje ----------
def fabricar(ficha):
    global W, H
    os.makedirs(TMP, exist_ok=True)
    largo = ficha.get('formato') == 'largo'
    W, H = (1280, 720) if largo else (720, 1280)
    doc = largo and ficha.get('estilo') == 'documental'; DOC['activo'] = doc; DOC['mixto'] = ficha.get('fotos') == 'mixto'
    PIXA['orient'] = 'horizontal' if largo else 'vertical'
    if doc:  # documental: una foto por frase (cada frase trae su búsqueda) y un gancho al principio
        ficha['escenas'] = [dict(texto=g['texto'], imagen=g.get('imagen'), rotulo=None, audio=g.get('audio')) for g in ficha.get('gancho', [])]
        for sec in ficha['secciones']:
            for j, fr in enumerate(sec['frases']):
                fr = fr if isinstance(fr, dict) else dict(texto=fr, imagen=sec.get('imagen') if j == 0 else None)
                ficha['escenas'].append(dict(texto=fr['texto'], imagen=fr.get('imagen'), rotulo=sec.get('rotulo') if j == 0 else None, audio=fr.get('audio')))
    elif 'secciones' in ficha:  # vídeo largo: una foto por sección, una frase por plano
        ficha['escenas'] = [dict(texto=fr, rotulo=sec.get('rotulo') if j == 0 else None, imagen=sec.get('imagen') if j == 0 else None)
                            for sec in ficha['secciones'] for j, fr in enumerate(sec['frases'])]
    canal = ficha['canal']; color = COLORES.get(canal, ((40, 40, 40), (255, 220, 120)))
    voz = None if ficha.get('voz_propia') else preparar_voz(); usadas = set(ficha.get('evitar', [])); creditos = []; partes = []; fotos = []; previo = None
    escenas = ficha['escenas'] + ([dict(texto=ficha['cierre'], rotulo=ficha.get('rotulo_cierre', 'Suscríbete'), imagen=None)] if ficha.get('cierre') else [])
    ultima_img = None
    cab = cabecera(ficha) if largo else None  # 23/12/2026: cabecera de 4 s después del gancho (solo vídeos largos)
    pos_cab = len(ficha.get('gancho', [])) if doc else 1
    for i, e in enumerate(escenas):
        if cab and i == pos_cab:
            partes.append((cab, 4.0)); previo = None; log('Cabecera:', cab)
        wav = f'{TMP}/v{i}.wav'
        if e.get('audio'):  # 23/12/2026: voz grabada por Jose Miguel (un trozo por plano)
            raiz = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(raiz, e['audio']), '-ac', '1', '-ar', '44100', wav], check=True)
            with wave.open(wav) as wf: dur = wf.getnframes() / wf.getframerate() + 0.15
        else:
            dur = hablar(voz, e['texto'], wav) + 0.35
        img = None
        if e.get('imagen'):
            img, cred = buscar_imagen(e['imagen'], usadas)
            if cred: creditos.append(cred)
            if img: ultima_img = img
            if img and not PRIMERA_IMG: PRIMERA_IMG.append(img)
            if doc:
                titulo = (cred or 'SIN FOTO: ' + e['imagen'][0]).rsplit(' — ', 1)[0]  # 28/12/2026: rsplit, hay títulos con « — » (Official Views…)
                fijada = all(str(q).startswith(('File:', 'pixabay:')) for q in e['imagen'])
                cara = bool(img) and hay_cara(img)
                if img: CONTROL['elegidas'][i] = ('pixabay:' + titulo.split()[1]) if titulo.startswith('Pixabay ') else 'File:' + titulo
                if cara: CONTROL['caras'].append((i, titulo, fijada))
                fotos.append((i, img, ('¿CARA? ' if cara else '') + titulo))
        if doc:
            fondo, capa, mp4 = f'{TMP}/b{i}.png', f'{TMP}/c{i}.png', f'{TMP}/p{i}.mp4'
            fondo_doc(img or ultima_img, fondo, color); capa_doc(e.get('rotulo'), e['texto'], canal, capa, color)
            previo = plano_doc(i, fondo, capa, wav, dur, mp4, previo)
            partes.append((mp4, dur)); continue
        png = f'{TMP}/f{i}.png'; fotograma(img or ultima_img, e.get('rotulo'), e['texto'], canal, png, color)
        mp4 = f'{TMP}/p{i}.mp4'; fr = int(dur * 30)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-i', png, '-i', wav, '-filter_complex',
                        f"[0:v]scale={W*2}:{H*2},zoompan=z='min(zoom+0.0007,1.06)':d={fr}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={W}x{H}:fps=30,format=yuv420p[v];"
                        f"[1:a]apad=pad_dur=0.35,aresample=44100[a]",
                        '-map', '[v]', '-map', '[a]', '-t', f'{dur:.2f}', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '26',
                        '-c:a', 'aac', '-b:a', '128k', '-ac', '1', mp4], check=True)
        partes.append((mp4, dur))
    lst = f'{TMP}/lista.txt'; open(lst, 'w').write(''.join(f"file '{p}'\n" for p, _ in partes))
    total = sum(d for _, d in partes); mus = f'{TMP}/m.wav'; (musica_misterio if ficha.get('musica') == 'misterio' else musica)(mus, total + 1, la=432)
    os.makedirs(f'{TMP}/final', exist_ok=True); final = f"{TMP}/final/{ficha.get('id', 'short')}.mp4"
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-i', mus, '-filter_complex',
                    f'[1:a]volume={ficha.get("volumen_musica", 0.08 if largo else 0.13)}[m];[0:a][m]amix=inputs=2:duration=first:dropout_transition=0' + (',loudnorm=I=-16:TP=-1.5:LRA=11' if ficha.get('voz_propia') else '') + '[a]',
                    '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', final], check=True)
    log(f'Vídeo: {final} · {total:.1f} s · {os.path.getsize(final)//1024} KB')
    if doc:
        for r in hoja_fotos(fotos, final[:-4]): log('Hoja de fotos:', r)
        sin = [f for f in fotos if not f[1]]
        log(f'Fotos: {len(fotos) - len(sin)} encontradas, {len(sin)} sin foto (repiten la anterior): ' + ', '.join(str(f[0]) for f in sin))
        CONTROL['sin'] = [f[0] for f in sin]
    CONTROL['segundos'] = total
    return final, total, creditos


def cabecera(ficha):
    """Cabecera de la serie (ideas/cabeceras/<clave>.mp4, hechas con herramientas/cabeceras.py).
    La ficha puede decir "cabecera": "tartaria"; si no, se deduce del canal y del id."""
    clave = ficha.get('cabecera')
    if not clave:
        id_ = ficha.get('id', '').lower(); canal = ficha.get('canal', '')
        clave = ('tartaria' if 'tartaria' in id_ else 'bulo' if 'bulo' in id_ else
                 {'Ciencia y Porqués': 'ciencia', 'Belleza Ancestral': 'belleza', 'CasaClic Oficial': 'casaclic',
                  'Archivo Desclasificado': 'archivo'}.get(canal))
    ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cabeceras', f'{clave}.mp4') if clave else None
    return ruta if ruta and os.path.exists(ruta) else None


def fijar_fotos(ficha, ruta_ficha):
    """Prueba en seco de un documental: deja en la ficha el nombre exacto de cada foto encontrada (regla 38),
    para que la subida use esas mismas fotos. Las frases sin foto conservan sus búsquedas."""
    i = 0; cambios = 0
    for g in ficha.get('gancho', []):
        if i in CONTROL['elegidas']: g['imagen'] = [CONTROL['elegidas'][i]]; cambios += 1
        i += 1
    for sec in ficha['secciones']:
        for fr in sec['frases']:
            if isinstance(fr, dict) and i in CONTROL['elegidas']: fr['imagen'] = [CONTROL['elegidas'][i]]; cambios += 1
            i += 1
    limpia = {k: v for k, v in ficha.items() if k not in ('escenas', 'resultado')}
    json.dump(limpia, open(ruta_ficha, 'w'), ensure_ascii=False, indent=1)
    log(f'Fotos fijadas en la ficha: {cambios}')


def controles(ficha, desc):
    """Controles antes de subir (21/12/2026). Devuelve la lista de problemas; si hay alguno, NO se sube."""
    p = []
    doc = ficha.get('formato') == 'largo' and ficha.get('estilo') == 'documental'
    if doc and CONTROL.get('sin'):
        p.append(f"{len(CONTROL['sin'])} frases sin foto: " + ', '.join(map(str, CONTROL['sin'][:40])))
    if doc:  # 23/12/2026: regla 47, ninguna foto repetida en un documental
        vistas = {}
        for n, t in CONTROL['elegidas'].items(): vistas.setdefault(t, []).append(n)
        rep = {t: ns for t, ns in vistas.items() if len(ns) > 1}
        if rep:
            p.append(f'{len(rep)} fotos repetidas: ' + '; '.join(f"{t[5:45]} ({','.join(map(str, ns))})" for t, ns in list(rep.items())[:15]))
    if CONTROL.get('detector_roto'):
        p.append('el detector de caras no ha funcionado: no se puede comprobar la regla 37')
    nuevas = [c for c in CONTROL['caras'] if not c[2]]  # las fotos fijadas a mano ya se revisaron
    if nuevas:
        p.append('posible cara en fotos sin revisar: ' + '; '.join(f'{n}: {t[:50]}' for n, t, _ in nuevas[:20]))
    if doc:
        mn, mx = ficha.get('duracion_seg', [600, 2400])
        if not mn <= CONTROL.get('segundos', 0) <= mx:
            p.append(f"duración {CONTROL.get('segundos', 0):.0f} s fuera de {mn}-{mx} s")
    if len(desc) > 5000:
        p.append(f'descripción de {len(desc)} caracteres (máximo 5.000)')
    return p


def credito_corto(c):
    return c.replace('.jpg', '').replace('.JPG', '').replace('.png', '').replace('.jpeg', '')


def descripcion(ficha, creditos):
    """Descripción de YouTube. Créditos sin repetir y en una sola línea (regla 36). Si no caben en 5.000
    caracteres, van en una página propia con todos los autores y licencias, y la descripción lleva el enlace."""
    unicos = list(dict.fromkeys(creditos))
    pixa = sum(c.startswith('Pixabay') for c in unicos); wiki = len(unicos) - pixa
    origen = 'Pixabay' if not wiki else ('Wikimedia Commons' if not pixa else 'Pixabay y Wikimedia Commons')
    base = yt_extra.primera_frase(ficha['titulo'], ficha['descripcion'])
    cola = ('\n\nNarración: Jose Miguel. Música original.' if ficha.get('voz_propia') else '\n\nVoz generada por ordenador. Música original.') + ('' if ficha.get('formato') == 'largo' else '\n\n#Shorts')
    linea = f'\n\nImágenes de {origen}: ' + ' · '.join(credito_corto(c) for c in unicos)
    if len(base + linea + cola) <= 4900:
        return base + linea + cola, None
    url = PAGINA_CREDITOS + ficha.get('id', 'video') + '.html'
    html = ('<!DOCTYPE html><html lang="es"><meta charset="utf-8"><title>Créditos de las imágenes</title>'
            '<body style="font-family:sans-serif;max-width:900px;margin:auto"><h1>Créditos de las imágenes</h1>'
            f'<p>Vídeo: {ficha["titulo"]} ({ficha["canal"]})</p><ol>' +
            ''.join('<li><a href="https://commons.wikimedia.org/wiki/File:' + urllib.parse.quote(c.split(' — ')[0].replace(' ', '_')) +
                    '">' + c.split(' — ')[0] + '</a> — ' + ' — '.join(c.split(' — ')[1:]) + '</li>' if not c.startswith('Pixabay') else f'<li>{c}</li>'
                    for c in unicos) + '</ol></body></html>')
    os.makedirs('creditos', exist_ok=True); open(f"creditos/{ficha.get('id', 'video')}.html", 'w').write(html)
    base = base.replace('(créditos abajo)', '(créditos en el enlace de abajo)')
    return base + f'\n\nImágenes de {origen}, con autor y licencia de cada una: {url}' + cola, url


# ---------- Subida (en PRIVADO) ----------
def conectar(ficha):
    """Devuelve (yt, nombre del canal) o (None, None) si no hay token para el canal de la ficha."""
    var = TOKENS.get(ficha['canal'])
    if not var or not os.environ.get(var):
        return None, None
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    cr = Credentials(None, refresh_token=os.environ[var], token_uri='https://oauth2.googleapis.com/token',
                     client_id=os.environ['YT_CLIENT_ID'], client_secret=os.environ['YT_CLIENT_SECRET'])
    yt = build('youtube', 'v3', credentials=cr, cache_discovery=False)
    nombre = yt.channels().list(part='snippet', mine=True).execute()['items'][0]['snippet']['title']
    if nombre.replace(' ', '').lower() != ficha['canal'].replace(' ', '').lower():  # 27/12: YouTube muestra «ArchivoDesclasificado» sin espacio
        raise SystemExit(f"ERROR: el token es de «{nombre}», no de «{ficha['canal']}». No se sube nada.")
    return yt, nombre


def subir(ruta, ficha, creditos):
    yt, nombre = conectar(ficha)
    if not yt:
        log(f"SIN TOKEN para «{ficha['canal']}»: vídeo fabricado pero no subido."); return None
    from googleapiclient.http import MediaFileUpload
    repetido = yt_extra.ya_en_canal(yt, ficha['titulo'])
    if repetido:
        log(f"NO SE SUBE: ya está en el canal (https://youtu.be/{repetido})."); return None
    desc, _ = descripcion(ficha, creditos)
    if ficha['canal'].strip().lower() == 'belleza ancestral':
        desc = yt_extra.con_telegram_ba(desc)
        if ficha.get('voz_propia'):
            desc = yt_extra.con_libro_ba(desc)
    body = {'snippet': {'title': ficha['titulo'][:100], 'description': desc[:5000], 'tags': ficha.get('tags', [])[:15],
                        'categoryId': ficha.get('categoria', '26'), 'defaultLanguage': 'es', 'defaultAudioLanguage': 'es'},
            'status': {'privacyStatus': ficha.get('privacidad', 'private'), 'selfDeclaredMadeForKids': False, **yt_extra.SINTETICO}}
    hora = ficha.get('hora_publicacion')  # p. ej. "19:00" (hora de España): se sube en privado y YouTube lo publica solo a esa hora
    if ficha.get('privacidad') == 'public' and hora:
        import datetime as dt
        from zoneinfo import ZoneInfo
        ahora = dt.datetime.now(ZoneInfo('Europe/Madrid')); h, m = map(int, hora.split(':'))
        cuando = ahora.replace(hour=h, minute=m, second=0, microsecond=0)
        if ficha.get('fecha_publicacion'):  # 27/12/2026: publicar otro día ("AAAA-MM-DD"), no solo hoy
            y_, mo_, d_ = map(int, ficha['fecha_publicacion'].split('-')); cuando = cuando.replace(year=y_, month=mo_, day=d_)
        if cuando - ahora > dt.timedelta(minutes=20):
            body['status'].update(privacyStatus='private', publishAt=cuando.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'))
            log('Se publicará solo a las', hora)
    ruta = yt_extra.archivo_con_titulo(ruta, ficha['titulo'])
    req = yt.videos().insert(part='snippet,status', body=body, media_body=MediaFileUpload(ruta, mimetype='video/mp4', resumable=True))
    resp = None
    while resp is None: _, resp = req.next_chunk()
    formato = 'largo' if ficha.get('formato') == 'largo' else 'short'
    if formato == 'largo':
        try:
            mini = miniatura(ficha, ficha['canal'], COLORES.get(ficha['canal'], ((40, 40, 40), (255, 220, 120))), f'{TMP}/miniatura.jpg')
            yt.thumbnails().set(videoId=resp['id'], media_body=MediaFileUpload(mini, mimetype='image/jpeg')).execute()
            log('Miniatura puesta')
        except Exception as e:
            log('AVISO miniatura:', str(e)[:300])
    lista = ficha.get('lista') or LISTAS.get((ficha['canal'], formato))
    if lista:
        yt_extra.a_lista(yt, resp['id'], lista)
    log(f"SUBIDO ({ficha.get('privacidad', 'private')}): https://youtube.com/shorts/{resp['id']}  ({nombre})")
    return resp['id']


if __name__ == '__main__':
    ruta_ficha = sys.argv[1]; ficha = json.load(open(ruta_ficha))
    hoy = time.strftime('%Y-%m-%d')
    if ficha.get('subir_desde', '') > hoy and os.environ.get('FORZAR') != '1':
        log(f"Ficha {ruta_ficha}: toca el {ficha['subir_desde']}. Hoy no."); sys.exit(0)
    libre = ficha.get('voz_propia') and (os.environ.get('DRY_RUN') == '1' or ficha.get('aprobado') is True)  # 23/12/2026
    # 28/12/2026 (Jose Miguel): vuelven los Shorts de Belleza Ancestral con voz de robot; los largos de voz robot siguen parados.
    if ficha.get('canal', '').strip().lower() == 'belleza ancestral' and ficha.get('formato', 'short') != 'largo': libre = True
    if ficha.get('canal', '').strip().lower() in PAUSADOS and not libre:
        log(f"CANAL EN PAUSA: «{ficha['canal']}» (20/12/2026). No se fabrica ni se sube la ficha {ruta_ficha}."); sys.exit(0)
    # Regla del 11/12/2026: si ya está en el canal, ni se fabrica ni se sube (ahorra tiempo y cupo).
    if os.environ.get('DRY_RUN') != '1':
        yt0, _ = conectar(ficha)
        repetido = yt_extra.ya_en_canal(yt0, ficha['titulo']) if yt0 else None
        if repetido:
            log(f"REPETIDO: «{ficha['titulo']}» ya está en el canal (https://youtu.be/{repetido}). No se fabrica ni se sube.")
            ficha['resultado'] = dict(video_id=None, repetido_de=repetido, fecha=time.strftime('%Y-%m-%d %H:%M'))
            os.makedirs('ideas/fichas/hechas', exist_ok=True)
            json.dump(ficha, open(os.path.join('ideas/fichas/hechas', os.path.basename(ruta_ficha)), 'w'), ensure_ascii=False, indent=1)
            os.remove(ruta_ficha)
            gs = os.environ.get('GITHUB_STEP_SUMMARY')
            if gs: open(gs, 'a').write(f"### {ficha['titulo']}\n\nNo subido: ya está en el canal (https://youtu.be/{repetido}).\n\n")
            sys.exit(0)
    video, secs, cred = fabricar(ficha)
    desc_prueba, _ = descripcion(ficha, cred)
    problemas = controles(ficha, desc_prueba)
    gs = os.environ.get('GITHUB_STEP_SUMMARY')
    open(video[:-4] + '_control.txt', 'w').write('\n'.join(problemas) or 'Todo bien: sin problemas.')
    for x in problemas: log('CONTROL:', x)
    if not problemas: log('CONTROL: todo bien.')
    doc_ficha = ficha.get('formato') == 'largo' and ficha.get('estilo') == 'documental'
    if os.environ.get('DRY_RUN') == '1' and doc_ficha:
        fijar_fotos(ficha, ruta_ficha)
    if problemas and os.environ.get('DRY_RUN') != '1':
        if gs: open(gs, 'a').write(f"### NO SUBIDO: {ficha['titulo']}\n\n" + '\n'.join('- ' + x for x in problemas) + '\n\n')
        log('NO SE SUBE por los controles. La ficha se queda en pendientes.'); sys.exit(1)
    vid = None if os.environ.get('DRY_RUN') == '1' else subir(video, ficha, cred)
    # TikTok: los Shorts de CasaClic también van como borrador a @casaclic_oficial (Jose Miguel pulsa «Publicar»).
    # Si TikTok falla, YouTube ya está subido y no se toca.
    if vid and ficha['canal'] == 'CasaClic Oficial' and os.environ.get('TT_CLIENT_KEY'):
        try:
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tiktok'))
            import tiktok_api
            tiktok_api.subir_borrador(video)
            texto_tt = re.sub(r'\s*#Shorts', '', ficha['titulo']) + ' Recetario: enlace en el perfil 🎁 #recetasfaciles #comidasana #cocinasaludable'
            gs = os.environ.get('GITHUB_STEP_SUMMARY')
            if gs: open(gs, 'a').write(f"TikTok: borrador enviado a casaclic_oficial. Texto para publicar: {texto_tt}\n\n")
        except BaseException as e:
            log('AVISO TikTok:', repr(e))
    ficha['resultado'] = dict(video_id=vid, segundos=round(secs, 1), creditos=cred, fecha=time.strftime('%Y-%m-%d %H:%M'))
    os.makedirs('ideas/fichas/hechas', exist_ok=True)
    json.dump(ficha, open(os.path.join('ideas/fichas/hechas', os.path.basename(ruta_ficha)), 'w'), ensure_ascii=False, indent=1)
    if os.environ.get('DRY_RUN') != '1': os.remove(ruta_ficha)
    gs = os.environ.get('GITHUB_STEP_SUMMARY')
    if gs: open(gs, 'a').write(f"### {ficha['titulo']}\n\n{('https://youtube.com/shorts/' + vid) if vid else 'No subido'} · {secs:.0f} s · privado\n\n")
