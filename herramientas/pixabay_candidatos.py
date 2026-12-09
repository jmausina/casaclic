# Enseña las primeras fotos de Pixabay para cada búsqueda (hoja de contactos con su número), para elegirlas a mano.
# Uso: CONSULTAS="rosemary sprig|hair washing" ORIENT=vertical python3 herramientas/pixabay_candidatos.py
# Luego, en la ficha, la foto elegida se pone como "pixabay:NUMERO".
import os, io, requests
from PIL import Image, ImageDraw, ImageFont
key = os.environ['PIXABAY_KEY']; orient = os.environ.get('ORIENT', 'vertical')
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
os.makedirs('/tmp/candidatos', exist_ok=True)
for n, q in enumerate([c.strip() for c in os.environ['CONSULTAS'].split('|') if c.strip()]):
    hits = requests.get('https://pixabay.com/api/', params={'key': key, 'q': q, 'image_type': 'photo', 'safesearch': 'true',
                        'per_page': 12, 'orientation': orient}, timeout=30).json().get('hits', [])
    tw, th = (200, 300) if orient == 'vertical' else (300, 200)
    hoja = Image.new('RGB', (tw * 6, (th + 26) * 2 + 30), 'white'); d = ImageDraw.Draw(hoja); d.text((5, 5), q, fill='black', font=F)
    for i, h in enumerate(hits[:12]):
        try:
            im = Image.open(io.BytesIO(requests.get(h['previewURL'], timeout=30).content)).convert('RGB')
        except Exception:
            continue
        im.thumbnail((tw, th)); x, y = (i % 6) * tw, 30 + (i // 6) * (th + 26)
        hoja.paste(im, (x, y)); d.text((x + 4, y + th + 2), str(h['id']), fill='red', font=F)
        print(q, '|', h['id'], '|', h['tags'])
    hoja.save(f'/tmp/candidatos/{n:02d}.jpg', quality=85)
