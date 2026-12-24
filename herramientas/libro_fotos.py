# Fotos del libro «Historias de Belleza Ancestral» (Pixabay, regla 33/38).
# Modo hoja (por defecto): 6 candidatas por búsqueda de libro/fotos.json, 4 búsquedas por hoja, con su número.
# Modo bajar: ELEGIDAS="clave:id,clave:id" -> baja cada foto (1280 px) como /tmp/libro_fotos/<clave>.jpg y creditos.json.
import os, io, json, time, requests
from PIL import Image, ImageDraw, ImageFont
key = os.environ['PIXABAY_KEY']; F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 16)
NO = {'woman','man','girl','boy','people','person','model','child','face','portrait','lady','female','male','baby','nude','sexy','bikini'}
out = '/tmp/libro_fotos'; os.makedirs(out, exist_ok=True)
api = lambda **p: requests.get('https://pixabay.com/api/', params={'key': key, 'image_type': 'photo', 'safesearch': 'true', **p}, timeout=30).json().get('hits', [])
eleg = os.environ.get('ELEGIDAS', '').strip()
if eleg:
    cred = {}
    for par in eleg.split(','):
        k, i = par.strip().split(':'); h = api(id=i)[0]
        Image.open(io.BytesIO(requests.get(h['largeImageURL'], timeout=60, headers={'User-Agent': 'Mozilla/5.0'}).content)).convert('RGB').save(f'{out}/{k}.jpg', quality=88)
        cred[k] = f"Pixabay {h['id']} — {h['user']}"; print(k, h['id'], h['tags'])
    json.dump(cred, open(f'{out}/creditos.json', 'w'), ensure_ascii=False, indent=1)
else:
    q = json.load(open(os.environ.get('FOTOS') or 'libro/fotos.json')); claves = list(q)
    tw, th = 260, 175
    for n in range(0, len(claves), 4):
        grupo = claves[n:n + 4]; hoja = Image.new('RGB', (tw * 6, (th + 48) * len(grupo)), 'white'); d = ImageDraw.Draw(hoja)
        for r, k in enumerate(grupo):
            y0 = r * (th + 48); d.text((4, y0 + 2), f'{k}: {q[k]}', fill='black', font=F)
            hits = [h for h in api(q=q[k], orientation='horizontal', per_page=30) if not (set(h['tags'].replace(',', ' ').split()) & NO)]
            for i, h in enumerate(hits[:6]):
                im = None
                for intento in range(4):
                    try:
                        r = requests.get(h['webformatURL'], timeout=30, headers={'User-Agent': 'Mozilla/5.0'}); r.raise_for_status()
                        im = Image.open(io.BytesIO(r.content)).convert('RGB'); break
                    except Exception as e:
                        print('reintento', k, h['id'], e); time.sleep(2 + intento * 3)
                if im is None: continue
                time.sleep(0.4)
                im.thumbnail((tw - 6, th)); x = i * tw; hoja.paste(im, (x, y0 + 22)); d.text((x + 4, y0 + 24 + th), str(h['id']), fill='red', font=F)
                print(k, '|', h['id'], '|', h['tags'])
        hoja.save(f'{out}/hoja_{n // 4:02d}.jpg', quality=80)
