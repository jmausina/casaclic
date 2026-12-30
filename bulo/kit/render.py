# Kit de Shorts «Bulo a bulo» (Ciencia y Porqués). Uso:
#   S=<carpeta del short> python3 bulo/kit/render.py
# La carpeta debe tener: dur.json y l0.wav… (de voz.py) y escenas.py con una función scene(i, lt, img, d)
# que puede usar las utilidades de aquí (F, ctext, arrow, balance, stamp, ease, colores AM BL RO VE BL2, W, H).
import json, math, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 25
S = os.environ['S']
KIT = os.path.dirname(os.path.abspath(__file__))
FB = os.environ.get('FONT_B', os.path.join(KIT, '../../chollos/fonts/Poppins-Bold.ttf'))
FR = os.environ.get('FONT_R', os.path.join(KIT, '../../chollos/fonts/Poppins-Medium.ttf'))
if not os.path.exists(FR):
    FR = FB
def F(n, b=True): return ImageFont.truetype(FB if b else FR, n)

GAP = float(os.environ.get('PAUSA', '0.55'))  # pausa entre frases (grabación de referencia: ~0,5 s)
dur = json.load(open(f'{S}/dur.json'))
starts, t = [], 0.6
for d in dur:
    starts.append(t); t += d + GAP
TOTAL = t + 0.6

AM, BL, RO, VE, BL2 = (255, 196, 61), (255, 255, 255), (235, 64, 64), (70, 205, 120), (120, 190, 255)

# fondo
yy = np.linspace(0, 1, H)[:, None]
bgarr = np.zeros((H, W, 3), np.uint8)
bgarr[..., 0] = (14 + 10 * yy).astype(np.uint8)
bgarr[..., 1] = (22 + 18 * yy).astype(np.uint8)
bgarr[..., 2] = (52 + 40 * yy).astype(np.uint8)
BG = Image.fromarray(bgarr)

def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3

def ctext(d, y, s, f, col, a=1.0):
    w = d.textlength(s, font=f)
    c = tuple(int(v * a) for v in col)
    d.text(((W - w) / 2, y), s, font=f, fill=c)

def arrow(d, x1, y1, x2, y2, col, w=14):
    d.line([(x1, y1), (x2, y2)], fill=col, width=w)
    ang = math.atan2(y2 - y1, x2 - x1)
    L = 40
    p1 = (x2 - L * math.cos(ang - 0.5), y2 - L * math.sin(ang - 0.5))
    p2 = (x2 - L * math.cos(ang + 0.5), y2 - L * math.sin(ang + 0.5))
    d.polygon([(x2, y2), p1, p2], fill=col)

def header(d):
    d.rounded_rectangle([300, 120, 780, 200], 40, fill=(235, 64, 64))
    ctext(d, 128, 'BULO A BULO', F(48), BL)
    ctext(d, 1730, 'Ciencia y Porqués', F(44), (200, 210, 235))

def balance(d, cy, ang, lt, rt, fl, fr, col=BL):
    cx = W / 2
    d.polygon([(cx, cy), (cx - 70, cy + 330), (cx + 70, cy + 330)], fill=(90, 110, 160))
    d.rectangle([cx - 160, cy + 320, cx + 160, cy + 350], fill=(90, 110, 160))
    L = 310
    dx, dy = L * math.cos(ang), L * math.sin(ang)
    ax, ay, bx, by = cx - dx, cy - dy, cx + dx, cy + dy
    d.line([(ax, ay), (bx, by)], fill=(200, 210, 235), width=16)
    d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=AM)
    for (px, py, txt, f) in ((ax, ay, lt, fl), (bx, by, rt, fr)):
        d.line([(px, py), (px, py + 120)], fill=(200, 210, 235), width=6)
        d.rounded_rectangle([px - 175, py + 120, px + 175, py + 270], 24, fill=(35, 50, 95), outline=col, width=6)
        lines = txt.split('\n')
        hh = len(lines) * (f.size + 8)
        for k, ln in enumerate(lines):
            w = d.textlength(ln, font=f)
            d.text((px - w / 2, py + 195 - hh / 2 + k * (f.size + 8)), ln, font=f, fill=BL)

def stamp(img, txt, col, a, y=1450, rot=-10):
    if a <= 0: return
    f = F(96)
    tmp = Image.new('RGBA', (900, 220), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    td.rounded_rectangle([10, 10, 890, 210], 30, outline=col + (255,), width=14)
    while td.textlength(txt, font=f) > 840: f = F(f.size - 6)
    w = td.textlength(txt, font=f)
    td.text(((900 - w) / 2, 110 - f.size * 0.65), txt, font=f, fill=col + (255,))
    sc = 1.6 - 0.6 * ease(a * 1.5)
    tmp = tmp.rotate(rot, expand=True, resample=Image.BICUBIC)
    tmp = tmp.resize((int(tmp.width * sc), int(tmp.height * sc)), Image.BICUBIC)
    al = tmp.split()[3].point(lambda v: int(v * min(1, a * 2)))
    tmp.putalpha(al)
    img.paste(tmp, (int(W / 2 - tmp.width / 2), int(y - tmp.height / 2)), tmp)


exec(open(os.path.join(S, 'escenas.py'), encoding='utf-8').read())

os.makedirs(f'{S}/fr', exist_ok=True)
N = int(TOTAL * FPS)
for n in range(N):
    tt = n / FPS
    i = 0
    for k, s0 in enumerate(starts):
        if tt >= s0 - 0.2: i = k
    lt = tt - starts[i]
    img = BG.copy()
    d = ImageDraw.Draw(img)
    header(d)
    scene(i, max(lt, 0), img, d)
    img.save(f'{S}/fr/{n:05d}.png', compress_level=1)

# audio: voz + música propia
SR = 44100
voice = np.zeros(int(TOTAL * SR) + SR)
import wave
for k, s0 in enumerate(starts):
    with wave.open(f'{S}/l{k}.wav') as w:
        sr = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    x = np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x)
    a = int(s0 * SR); voice[a:a + len(x)] += x
tt = np.arange(len(voice)) / SR
mus = np.zeros_like(tt)
chords = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 246.94, 293.66], [164.81, 207.65, 246.94]]
import datetime as _dt; _k = _dt.date.today().toordinal() % 4; chords = chords[_k:] + chords[:_k]   # el orden cambia cada día
chords = [[f * 432 / 440 for f in c] for c in chords]   # 30/12/2026: música a 432 Hz
for ci in range(int(TOTAL / 4) + 2):
    seg = (tt >= ci * 4) & (tt < ci * 4 + 4.5)
    env = np.clip(np.minimum((tt - ci * 4) / 0.8, (ci * 4 + 4.5 - tt) / 0.8), 0, 1)
    for fq in chords[ci % 4]:
        mus += seg * env * (np.sin(2 * np.pi * fq * tt) + 0.3 * np.sin(4 * np.pi * fq * tt))
pulse = (np.sin(2 * np.pi * 1.5 * tt) > 0.98) * np.sin(2 * np.pi * 55 * tt)
mus = mus / np.abs(mus).max() * 0.07 + pulse * 0.05
fade = np.clip((TOTAL - tt) / 1.0, 0, 1)
mix = (voice + mus) * fade
mix = mix[:int(TOTAL * SR)]
mix = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
with wave.open(f'{S}/mix.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(mix.tobytes())
out = os.environ.get('OUT', f'{S}/short.mp4')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', f'{S}/fr/%05d.png', '-i', f'{S}/mix.wav',
                '-af', 'loudnorm=I=-14:TP=-1.5', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-b:a', '160k', '-ar', '44100', '-shortest', out], check=True)
print('OK', round(TOTAL, 2), starts)
