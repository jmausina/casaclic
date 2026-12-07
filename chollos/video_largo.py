# Vídeo largo semanal de «Chollos de Belleza» (30/11/2026, aprobado por Jose Miguel).
# Uso: python3 video_largo.py plan.json carpeta_salida
#   plan.json = {"rango": "24 – 30 nov", "ofertas": [{n, nombre, corto, frase, precio, antes, pct, visto, cat}, ...]}
#   (ofertas ya ordenadas de la nº 1, la de más descuento, a la última)
# Fabrica: video.mp4 (1920x1080, 25 fps), miniatura.jpg (1280x720), capitulos.json y fotogramas de control.
# Todo es propio: animaciones dibujadas por código, voz Piper (CC BY 3.0) y música sintetizada aquí.
# Nunca inventa datos: solo usa lo que trae plan.json (que sale del canal de Telegram).
import json, math, os, re, subprocess, sys, wave, shutil, urllib.request
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(AQUI, 'fonts')
W, H, FPS = 1920, 1080, 25
SR = 44100
VOZ_DIR = os.environ.get('VOZ_DIR', '/tmp/chollos_voz')
VOZ_BASE = 'https://huggingface.co/rhasspy/piper-voices/resolve/main/es/es_ES/sharvard/medium/'
VOZ = os.path.join(VOZ_DIR, 'es_ES-sharvard-medium.onnx')

VINO = (122, 31, 61)
VINO_OSC = (84, 18, 42)
ROSA = (247, 196, 212)
DORADO = (255, 214, 102)
BLANCO = (255, 255, 255)
TINTA = (68, 34, 50)
GRIS = (140, 120, 128)
VERDE = (30, 140, 90)
CATS = {  # categoría: (color, palabras clave)
    'PERFUME': ((150, 90, 200), ['perfume', 'eau de', 'edt', 'edp', 'colonia', 'parfum', 'fragancia', 'body mist']),
    'CABELLO': ((214, 120, 40), ['champú', 'champu', 'acondicionador', 'cabello', 'pelo', 'capilar', 'secador',
                                 'plancha', 'cepillo', 'rizador', 'tinte', 'coloración', 'keratina']),
    'MAQUILLAJE': ((220, 60, 110), ['barra de labios', 'labial', 'lápiz de labios', 'pestañas', 'rímel', 'rimel', 'máscara de', 'base de maquillaje', 'corrector',
                                    'sombra', 'eyeliner', 'delineador', 'maquillaje', 'colorete', 'polvos', 'gloss',
                                    'bronceador en polvo', 'iluminador', 'cejas', 'brochas', 'pintalabios']),
    'UÑAS': ((90, 140, 220), ['uñas', 'esmalte', 'manicura', 'pedicura']),
    'PIEL': ((40, 160, 150), ['crema', 'sérum', 'serum', 'facial', 'hidratante', 'spf', 'protector solar', 'limpiador',
                              'tónico', 'contorno', 'antiarrugas', 'antimanchas', 'retinol', 'niacinamida', 'ácido',
                              'mascarilla', 'exfoliante', 'agua micelar', 'loción', 'aceite', 'piel', 'bálsamo']),
    'CUIDADO PERSONAL': ((110, 120, 140), ['desodorante', 'gel de', 'jabón', 'cuchilla', 'afeitar', 'depil', 'cepillo de dientes',
                                           'dental', 'colutorio', 'toallitas']),
}


# ---------------- utilidades ----------------
_fc = {}


def F(peso, tam):
    k = (peso, tam)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(os.path.join(FONTS, f'Poppins-{peso}.ttf'), tam)
    return _fc[k]


def categoria(nombre, frase=''):
    t = (nombre + ' ' + frase).lower()
    nom = nombre.lower()
    for cat, (_, claves) in CATS.items():  # primero solo el nombre
        if any(c in nom for c in claves):
            return cat
    for cat, (_, claves) in CATS.items():
        if any(c in t for c in claves):
            return cat
    return 'BELLEZA'


def color_cat(cat):
    return CATS.get(cat, ((200, 80, 130), []))[0]


def ease_out(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def ease_back(x):
    x = max(0.0, min(1.0, x))
    c1 = 1.9
    return 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2


def euros(s):
    return float(s.replace('€', '').replace('.', '').replace(',', '.').strip())


def fmt_eur(v):
    return f'{v:,.2f} €'.replace(',', 'X').replace('.', ',').replace('X', '.')


def wrap(texto, fuente, ancho, max_lineas=3):
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    palabras, lineas, cur = texto.split(), [], ''
    for p in palabras:
        t = (cur + ' ' + p).strip()
        if d.textlength(t, font=fuente) <= ancho:
            cur = t
        else:
            if cur:
                lineas.append(cur)
            cur = p
    if cur:
        lineas.append(cur)
    if len(lineas) > max_lineas:
        lineas = lineas[:max_lineas]
        while d.textlength(lineas[-1] + '…', font=fuente) > ancho and ' ' in lineas[-1]:
            lineas[-1] = lineas[-1].rsplit(' ', 1)[0]
        lineas[-1] = lineas[-1].rstrip(' ,;:.–-') + '…'
    return lineas


def capa_texto(lineas, fuente, color, interlinea=1.18, sombra=False, trazo=0, color_trazo=None, centrar=False):
    """Devuelve una imagen RGBA con el texto (varias líneas)."""
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    asc, desc = fuente.getmetrics()
    alto_l = int((asc + desc) * interlinea)
    ancho = int(max(d.textlength(l, font=fuente) for l in lineas)) + 2 * trazo + 16
    alto = alto_l * len(lineas) + 2 * trazo + 16
    im = Image.new('RGBA', (ancho, alto), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    for i, l in enumerate(lineas):
        x = trazo + 8 + ((ancho - 16 - 2 * trazo - d.textlength(l, font=fuente)) / 2 if centrar else 0)
        y = trazo + 8 + i * alto_l
        if sombra:
            dd.text((x + 4, y + 5), l, font=fuente, fill=(60, 10, 30, 90), stroke_width=trazo, stroke_fill=(60, 10, 30, 90))
        dd.text((x, y), l, font=fuente, fill=color, stroke_width=trazo, stroke_fill=color_trazo or color)
    return im


def pastilla(texto, fuente, fondo, color=BLANCO, padx=34, pady=14):
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    tw = d.textlength(texto, font=fuente)
    asc, desc = fuente.getmetrics()
    w, h = int(tw + 2 * padx), int(asc + desc + 2 * pady)
    im = Image.new('RGBA', (w + 12, h + 14), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    dd.rounded_rectangle([6, 10, w + 6, h + 10], radius=h // 2, fill=(60, 10, 30, 70))
    dd.rounded_rectangle([0, 0, w, h], radius=h // 2, fill=fondo)
    dd.text((padx, pady - 2), texto, font=fuente, fill=color)
    return im


def con_alpha(capa, a):
    if a >= 0.999:
        return capa
    c = capa.copy()
    al = c.getchannel('A').point(lambda v: int(v * max(0.0, a)))
    c.putalpha(al)
    return c


def poner(fr, capa, x, y, a=1.0, escala=1.0, ancla='lt'):
    if a <= 0.01 or escala <= 0.01:
        return
    c = capa
    if abs(escala - 1) > 0.005:
        c = c.resize((max(1, int(c.width * escala)), max(1, int(c.height * escala))), Image.BILINEAR)
    if ancla == 'c':
        x, y = x - c.width / 2, y - c.height / 2
    elif ancla == 'rt':
        x = x - c.width
    c = con_alpha(c, a)
    fr.alpha_composite(c, (int(x), int(y)))


# ---------------- fondo animado (degradado + destellos suaves) ----------------
def fondo_grande():
    BW, BH = W + 400, H + 300
    y = np.linspace(0, 1, BH)[:, None]
    x = np.linspace(0, 1, BW)[None, :]
    t = np.clip(0.65 * y + 0.35 * x, 0, 1)
    arr = np.zeros((BH, BW, 3), np.float32)
    arriba, abajo = np.array([253, 236, 242], np.float32), np.array([241, 170, 196], np.float32)
    arr[:] = arriba * (1 - t[..., None]) + abajo * t[..., None]
    base = Image.fromarray(arr.astype(np.uint8)).convert('RGBA')
    luces = Image.new('RGBA', (BW, BH), (255, 240, 246, 0))  # transparente pero claro: el desenfoque no ensucia
    d = ImageDraw.Draw(luces)
    rng = np.random.default_rng(11)
    for _ in range(26):
        r = int(rng.integers(40, 170))
        cx, cy = int(rng.integers(0, BW)), int(rng.integers(0, BH))
        col = [(255, 255, 255, 70), (255, 220, 235, 80), (255, 236, 180, 60)][int(rng.integers(0, 3))]
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    luces = luces.filter(ImageFilter.GaussianBlur(28))
    base.alpha_composite(luces)
    return base


FONDO = None


def fondo(t):
    dx = 200 + 160 * math.sin(t * 0.13)
    dy = 150 + 110 * math.cos(t * 0.11)
    return FONDO.crop((int(dx), int(dy), int(dx) + W, int(dy) + H)).copy()


def tarjeta(w, h, radio=44, color=BLANCO):
    im = Image.new('RGBA', (w + 60, h + 70), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([30, 44, w + 30, h + 44], radius=radio, fill=(110, 20, 60, 70))
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    im.alpha_composite(sh)
    ImageDraw.Draw(im).rounded_rectangle([30, 30, w + 30, h + 30], radius=radio, fill=color)
    return im


# ---------------- escenas ----------------
class Escena:
    def __init__(self, tipo, dur, voz=None, datos=None, titulo=''):
        self.tipo, self.dur, self.voz, self.datos, self.titulo = tipo, dur, voz, datos or {}, titulo


def k_fade(t, D, entra=0.35, sale=0.35):
    return max(0.0, min(1.0, t / entra, (D - t) / sale))


def cabecera(fr, plan, k, pos=None, total=None):
    poner(fr, plan['_cap_cab'], 70, 42, k)
    if pos is not None:
        d = ImageDraw.Draw(fr)
        x0 = W - 70 - total * 46
        for i in range(total):
            n = total - i  # cuenta atrás: Nº total ... Nº 1
            cx, cy = x0 + i * 46 + 16, 70
            if n == pos:
                d.rounded_rectangle([cx - 22, cy - 16, cx + 22, cy + 16], radius=16, fill=VINO + (int(255 * k),))
                tx = str(n)
                d.text((cx - d.textlength(tx, font=F('Bold', 22)) / 2, cy - 16), tx, font=F('Bold', 22),
                       fill=(255, 255, 255, int(255 * k)))
            else:
                hecho = n > pos
                col = (VINO if hecho else (255, 255, 255)) + (int((200 if hecho else 230) * k),)
                d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=col)


def escena_intro(fr, t, e, plan):
    D, k = e.dur, k_fade(t, e.dur)
    n, mx = len(plan['ofertas']), max(o['pct'] for o in plan['ofertas'])
    c = plan['_intro']
    s1 = ease_back((t - 0.15) / 0.7)
    poner(fr, c['top'], W / 2, 300, k * min(1, s1 * 1.5), 0.4 + 0.6 * s1, 'c')
    a2 = ease_out((t - 0.7) / 0.6)
    poner(fr, c['titulo'], W / 2, 500 + 40 * (1 - a2), k * a2, 1, 'c')
    a3 = ease_out((t - 1.1) / 0.6)
    poner(fr, c['sub'], W / 2, 610 + 30 * (1 - a3), k * a3, 1, 'c')
    a4 = ease_out((t - 1.5) / 0.5)
    poner(fr, c['rango'], W / 2, 740, k * a4, 1, 'c')
    s5 = ease_back((t - 2.0) / 0.6)
    lat = 1 + 0.04 * math.sin(t * 5) if t > 2.6 else 1
    poner(fr, c['badge'], W / 2, 880, k * min(1, s5 * 2), max(0.01, s5) * lat, 'c')
    poner(fr, c['aviso'], W / 2, 1010, k * ease_out((t - 2.5) / 0.6), 1, 'c')


def escena_oferta(fr, t, e, plan):
    o, D = e.datos, e.dur
    k = k_fade(t, D)
    c = o['_capas']
    total = len(plan['ofertas'])
    cabecera(fr, plan, k, o['n'], total)
    # columna izquierda
    a = ease_out((t - 0.05) / 0.55)
    poner(fr, c['num'], 100 - 120 * (1 - a), 120, k * a)
    a = ease_out((t - 0.35) / 0.5)
    poner(fr, c['cat'], 112, c['y_cat'] + 30 * (1 - a), k * a)
    if c['top1'] is not None:
        s1 = ease_back((t - 0.5) / 0.5)
        poner(fr, c['top1'], 112 + c['cat'].width + 14, c['y_cat'], k * min(1, s1 * 2), max(0.01, s1))
    a = ease_out((t - 0.55) / 0.55)
    poner(fr, c['nombre'], 104 - 60 * (1 - a), c['y_nombre'], k * a)
    a = ease_out((t - 0.9) / 0.6)
    poner(fr, c['frase'], 108, c['y_frase'] + 25 * (1 - a), k * a)
    # tarjeta de precio
    a = ease_out((t - 0.3) / 0.6)
    CX0 = 1110 + 160 * (1 - a)
    poner(fr, plan['_tarjeta'], CX0 - 30, 180 - 30, k * a)
    cx = CX0 + 340  # centro de la tarjeta (680 de ancho)
    poner(fr, plan['_lbl_antes'], cx, 245, k * a, 1, 'c')
    poner(fr, c['antes'], cx, 320, k * a, 1, 'c')
    # tachado animado
    ts = ease_out((t - 1.2) / 0.5)
    if ts > 0:
        d = ImageDraw.Draw(fr)
        wa = c['antes'].width - 30
        d.line([(cx - wa / 2, 314), (cx - wa / 2 + wa * ts, 306)], fill=(220, 40, 80, int(255 * k)), width=8)
    a2 = ease_out((t - 1.5) / 0.4)
    poner(fr, plan['_lbl_ahora'], cx, 420, k * a2, 1, 'c')
    # contador de precio: de «antes» a «ahora»
    p0, p1 = euros(o['antes']), euros(o['precio'])
    x = ease_out((t - 1.6) / 1.4)
    if t >= 1.6:
        v = p1 if x >= 0.999 else p0 + (p1 - p0) * x
        txt = o['precio'] if x >= 0.999 else fmt_eur(v)
        fp = c['f_precio']
        cap = capa_texto([txt], fp, VINO, sombra=True)
        sc = 1 + 0.06 * ease_back((t - 3.0) / 0.35) * (1 - ease_out((t - 3.35) / 0.4))
        poner(fr, cap, cx, 545, k * a2, sc, 'c')
    s = ease_back((t - 3.1) / 0.55)
    if t > 3.1:
        lat = 1 + 0.035 * math.sin((t - 3.6) * 4.5) if t > 3.7 else 1
        poner(fr, c['pct'], cx, 720, k, max(0.01, s) * lat, 'c')
    a3 = ease_out((t - 3.7) / 0.5)
    poner(fr, c['ahorro'], cx, 838, k * a3, 1, 'c')
    # barra inferior
    a4 = ease_out((t - 0.8) / 0.5)
    yb = 960 + 120 * (1 - a4)
    ImageDraw.Draw(fr).rectangle([0, yb, W, H], fill=VINO + (int(235 * k),))
    poner(fr, c['barra'], W / 2, yb + 60, k * a4, 1, 'c')


def escena_resumen(fr, t, e, plan):
    D, k = e.dur, k_fade(t, e.dur)
    poner(fr, plan['_res_tit'], W / 2, 120, k * ease_out(t / 0.5), 1, 'c')
    ofs = plan['ofertas']
    cols = 4
    filas = math.ceil(len(ofs) / cols)
    cw, ch, gx, gy = 410, 340, 36, 40
    x0 = (W - (cols * cw + (cols - 1) * gx)) / 2
    y0 = 220 if filas == 2 else 380
    for i, o in enumerate(ofs):
        s = ease_back((t - 0.4 - i * 0.18) / 0.5)
        if s <= 0:
            continue
        r, col = divmod(i, cols)
        cx = x0 + col * (cw + gx) + cw / 2
        cy = y0 + r * (ch + gy) + ch / 2
        poner(fr, o['_capas']['mini'], cx, cy, k * min(1, s * 2), max(0.01, s), 'c')
    poner(fr, plan['_res_pie'], W / 2, 1000, k * ease_out((t - 2.0) / 0.6), 1, 'c')


def escena_final(fr, t, e, plan):
    D, k = e.dur, k_fade(t, e.dur, sale=0.8)
    c = plan['_final']
    poner(fr, c['l1'], W / 2, 250, k * ease_out(t / 0.6), 1, 'c')
    poner(fr, c['l2'], W / 2, 380, k * ease_out((t - 0.4) / 0.6), 1, 'c')
    s = ease_back((t - 0.8) / 0.6)
    lat = 1 + 0.03 * math.sin(t * 4) if t > 1.4 else 1
    poner(fr, c['tg'], W / 2, 530, k * min(1, s * 2), max(0.01, s) * lat, 'c')
    poner(fr, c['l3'], W / 2, 690, k * ease_out((t - 1.4) / 0.6), 1, 'c')
    poner(fr, c['aviso'], W / 2, 960, k * ease_out((t - 1.8) / 0.6), 1, 'c')


PINTA = {'intro': escena_intro, 'oferta': escena_oferta, 'resumen': escena_resumen, 'final': escena_final}


# ---------------- preparar capas (una vez) ----------------
def preparar(plan):
    ofs = plan['ofertas']
    n, mx = len(ofs), max(o['pct'] for o in ofs)
    plan['_cap_cab'] = capa_texto([f"CHOLLOS DE BELLEZA  ·  TOP DE LA SEMANA  ·  {plan['rango'].upper()}"], F('SemiBold', 28), VINO)
    plan['_intro'] = {
        'top': capa_texto([f'TOP {n}'], F('Black', 250), DORADO, trazo=10, color_trazo=VINO, sombra=True),
        'titulo': capa_texto(['CHOLLOS DE BELLEZA'], F('Black', 110), VINO, sombra=True),
        'sub': capa_texto(['de la semana en Amazon'], F('Medium', 58), TINTA),
        'rango': pastilla(plan['rango'], F('SemiBold', 44), VINO),
        'badge': pastilla(f'HASTA -{mx}%', F('Black', 70), DORADO, VINO, padx=50, pady=16),
        'aviso': capa_texto(['Los precios cambian rápido: te decimos el día en que vimos cada uno.'], F('Medium', 30), GRIS),
    }
    plan['_tarjeta'] = tarjeta(680, 760)
    plan['_lbl_antes'] = capa_texto(['ANTES'], F('SemiBold', 34), GRIS)
    plan['_lbl_ahora'] = capa_texto(['AHORA'], F('Bold', 40), VINO)
    for o in ofs:
        cat = o['cat']
        fn = F('Bold', 64)
        lin = wrap(o['nombre'], fn, 900, 3)
        if len(lin) == 3:
            fn = F('Bold', 54)
            lin = wrap(o['nombre'], fn, 900, 3)
        cap_nom = capa_texto(lin, fn, TINTA, interlinea=1.08)
        cap_fr = capa_texto(wrap(o['frase'], F('Medium', 36), 880, 3), F('Medium', 36), (110, 70, 88), interlinea=1.2) \
            if o['frase'] else Image.new('RGBA', (1, 1))
        y_cat = 405
        y_nom = y_cat + 84
        y_fra = y_nom + cap_nom.height + 18
        precio_txt = o['precio']
        fp = F('Black', 150)
        dd = ImageDraw.Draw(Image.new('L', (1, 1)))
        if dd.textlength(fmt_eur(euros(o['antes'])), font=fp) > 600:
            fp = F('Black', 120)
        ahorro = euros(o['antes']) - euros(precio_txt)
        mini = tarjeta(410 - 60, 340 - 70, 30)
        md = ImageDraw.Draw(mini)
        md.rounded_rectangle([30, 30, 30 + 350, 30 + 18], radius=9, fill=color_cat(cat))
        md.text((52, 64), f"Nº {o['n']}", font=F('Black', 34), fill=VINO)
        yy = 112
        for l in wrap(o['corto'], F('SemiBold', 27), 310, 2):
            md.text((52, yy), l, font=F('SemiBold', 27), fill=TINTA)
            yy += 36
        md.text((52, 196), o['precio'], font=F('Black', 50), fill=VINO)
        pp = pastilla(f"-{o['pct']}%", F('Black', 30), DORADO, VINO, padx=18, pady=6)
        mini.alpha_composite(pp, (mini.width - pp.width - 36, 206))
        o['_capas'] = {
            'num': capa_texto([f"Nº {o['n']}"], F('Black', 230), VINO, sombra=True),
            'cat': pastilla(cat, F('SemiBold', 34), color_cat(cat)),
            'top1': pastilla('EL MEJOR CHOLLO DE LA SEMANA', F('Black', 34), DORADO, VINO) if o['n'] == 1 else None,
            'nombre': cap_nom, 'frase': cap_fr, 'y_cat': y_cat, 'y_nombre': y_nom, 'y_frase': y_fra,
            'antes': capa_texto([o['antes']], F('SemiBold', 76), GRIS),
            'f_precio': fp,
            'pct': pastilla(f"-{o['pct']}%", F('Black', 96), DORADO, VINO, padx=56, pady=10),
            'ahorro': capa_texto([f'Ahorras {fmt_eur(ahorro)}'], F('SemiBold', 44), VERDE),
            'barra': capa_texto([f"Enlace nº {o['n']} en la descripción   ·   Precio visto el {o['visto']} en nuestro Telegram, puede haber cambiado"],
                                F('Medium', 30), BLANCO),
            'mini': mini,
        }
    plan['_res_tit'] = capa_texto(['RESUMEN DE LA SEMANA'], F('Black', 84), VINO, sombra=True)
    plan['_res_pie'] = capa_texto(['Todos los enlaces, numerados, en la descripción'], F('SemiBold', 40), TINTA)
    plan['_final'] = {
        'l1': capa_texto(['¿Quieres chollos de belleza cada día?'], F('Black', 82), VINO, sombra=True),
        'l2': capa_texto(['Únete gratis a nuestro canal de Telegram'], F('Medium', 54), TINTA),
        'tg': pastilla('t.me/ChollosBellezaES', F('Black', 76), VINO, padx=60, pady=18),
        'l3': capa_texto(['Y suscríbete: cada domingo, el top de la semana'], F('SemiBold', 50), TINTA),
        'aviso': capa_texto(['Como Afiliado de Amazon, obtenemos ingresos por las compras adscritas que cumplen los requisitos aplicables.',
                             'Precios vistos en la fecha indicada; pueden cambiar en cualquier momento.'],
                            F('Medium', 26), GRIS, centrar=True),
    }


# ---------------- voz ----------------
MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']


def para_voz(s):
    s = re.sub(r'(\d+)[.,](\d{2})\s*€', lambda m: f"{int(m.group(1))} euros" + ('' if m.group(2) == '00' else f" con {int(m.group(2))}"), s)
    s = re.sub(r'(\d+)\s*€', r'\1 euros', s)
    s = re.sub(r'(\d)\s*[x×]\s*(\d)', r'\1 por \2', s)
    s = re.sub(r'(\d)\s*ml\b', r'\1 mililitros', s, flags=re.I)
    s = re.sub(r'(\d)\s*g\b', r'\1 gramos', s)
    s = re.sub(r'\bSPF\s*(\d+)', r'factor de protección \1', s, flags=re.I)
    for a, b in [(r'\beau de parfum\b', 'o de parfán'), (r'\beau de toilette\b', 'o de tualet'), (r'\bedp\b', 'o de parfán'),
                 (r'\bedt\b', 'o de tualet'), (r"\bl'or[ée]al\b", 'Loreal'), (r'\b(\d+)\s*in\s*1\b', r'\1 en 1'),
                 (r'\bW\b', 'vatios')]:
        s = re.sub(a, b, s, flags=re.I)
    s = s.replace('%', ' por ciento').replace('&', ' y ').replace('+', ' más ')
    s = re.sub(r'\s[–—-]\s', ', ', s)
    s = re.sub(r'[«»"“”()\[\]#*_]', '', s)
    s = re.sub(r'\b([A-ZÁÉÍÓÚÑ]{4,})\b', lambda m: m.group(1).capitalize(), s)
    return re.sub(r'\s+', ' ', s).strip()


def fecha_voz(visto):  # "28/11" -> "28 de noviembre"
    d, m = visto.split('/')
    return f'{int(d)} de {MESES[int(m) - 1]}'


def preparar_voz():
    os.makedirs(VOZ_DIR, exist_ok=True)
    for f in ['es_ES-sharvard-medium.onnx', 'es_ES-sharvard-medium.onnx.json']:
        p = os.path.join(VOZ_DIR, f)
        if not os.path.exists(p) or os.path.getsize(p) < 1000:
            urllib.request.urlretrieve(VOZ_BASE + f, p)


def hablar(texto, ruta):
    r = subprocess.run([sys.executable, '-m', 'piper', '-m', VOZ, '-s', '1', '--length-scale', '1.28',
                        '--sentence-silence', '0.55', '-f', ruta], input=texto, capture_output=True, text=True, timeout=300)
    if r.returncode != 0 or not os.path.exists(ruta):
        raise RuntimeError('Piper falló: ' + r.stderr[-400:])
    w = wave.open(ruta)
    sr, nfr = w.getframerate(), w.getnframes()
    a = np.frombuffer(w.readframes(nfr), np.int16).astype(np.float32) / 32768
    if w.getnchannels() == 2:
        a = a.reshape(-1, 2).mean(1)
    if sr != SR:
        a = np.interp(np.linspace(0, len(a) - 1, int(len(a) * SR / sr)), np.arange(len(a)), a)
    return a


def textos_voz(plan):
    ofs = plan['ofertas']
    n, mx = len(ofs), max(o['pct'] for o in ofs)
    v = {'intro': f'¡Hola! Estos son los {n} mejores chollos de belleza de la semana en Amazon, con descuentos de hasta el {mx} por ciento. '
                  f'Ojo, que los precios cambian rápido: te decimos el día en que vimos cada uno. Empezamos por el número {n}.'}
    for o in ofs:
        frase = o['frase'].rstrip('.') + '. ' if o['frase'] else ''
        v[f"o{o['n']}"] = para_voz(
            f"Número {o['n']}. {o['corto']}. {frase}"
            f"El {fecha_voz(o['visto'])} lo vimos a {o['precio']}, cuando antes costaba {o['antes']}. "
            f"Un {o['pct']}% menos. Tienes el enlace número {o['n']} en la descripción.")
    v['resumen'] = 'Y este es el resumen de la semana. Tienes todos los enlaces en la descripción, con el mismo número.'
    v['final'] = ('Si quieres chollos de belleza cada día, únete gratis a nuestro canal de Telegram. '
                  'Y suscríbete, que cada domingo te traemos el top de la semana. ¡Hasta el domingo que viene!')
    return v


# ---------------- música propia (numpy) ----------------
def musica(segundos):
    n = int(segundos * SR)
    out = np.zeros(n, np.float32)
    bpm = 100
    beat = 60 / bpm
    prog = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]  # Am F C G
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)

    def nota(t0, dur, f, amp, dec, armon=0.25):
        s0 = int(t0 * SR)
        ln = min(int(dur * SR), n - s0)
        if ln <= 0:
            return
        tt = np.arange(ln) / SR
        env = np.exp(-tt * dec) * np.minimum(1, tt * 300)
        ph = 2 * np.pi * f * tt
        out[s0:s0 + ln] += amp * env * (np.sin(ph) + armon * np.sin(2 * ph) + 0.1 * np.sin(3 * ph))

    rng = np.random.default_rng(5)
    t, compas = 0.0, 0
    while t < segundos:
        ch = prog[compas % 4]
        for m in ch:  # colchón suave
            nota(t, beat * 4, hz(m), 0.05, 0.35, 0.1)
        nota(t, beat * 2, hz(ch[0] - 12), 0.16, 1.4)
        nota(t + beat * 2, beat * 2, hz(ch[0] - 12), 0.13, 1.4)
        patron = [0, 1, 2, 1, 2, 1, 0, 2] if compas % 2 == 0 else [2, 1, 0, 1, 2, 0, 1, 2]
        for i, p in enumerate(patron):  # arpegio de «campanitas»
            nota(t + i * beat / 2, beat * 0.9, hz(ch[p] + 12), 0.055, 5.0, 0.05)
        for i in range(4):  # bombo suave
            nota(t + i * beat, 0.2, 58, 0.22 if i % 2 == 0 else 0.12, 22, 0)
        for i in range(8):  # hi-hat
            s0 = int((t + i * beat / 2 + beat / 4) * SR)
            ln = min(int(0.035 * SR), n - s0)
            if ln > 0:
                out[s0:s0 + ln] += 0.018 * rng.uniform(-1, 1, ln).astype(np.float32) * np.linspace(1, 0, ln)
        t += beat * 4
        compas += 1
    out /= max(1e-6, np.abs(out).max())
    fade = np.ones(n, np.float32)
    fi, fo = int(1.0 * SR), int(3.0 * SR)
    fade[:fi] = np.linspace(0, 1, fi)
    fade[-fo:] = np.linspace(1, 0, fo)
    return out * fade


# ---------------- miniatura ----------------
def miniatura(plan, ruta):
    global FONDO
    ofs = plan['ofertas']
    n, mx = len(ofs), max(o['pct'] for o in ofs)
    im = fondo(1.0).resize((1280, 720), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    d.polygon([(760, 0), (1280, 0), (1280, 720), (620, 720)], fill=VINO + (255,))
    top = capa_texto([f'TOP {n}'], F('Black', 200), DORADO, trazo=8, color_trazo=VINO_OSC, sombra=True)
    poner(im, top, 30, 10)
    poner(im, capa_texto(['CHOLLOS', 'DE BELLEZA'], F('Black', 96), VINO, interlinea=0.98, sombra=True), 40, 250)
    poner(im, pastilla('ESTA SEMANA', F('Black', 44), VINO), 50, 560)
    b = pastilla(f'-{mx}%', F('Black', 150), DORADO, VINO, padx=40, pady=6)
    b = b.rotate(-8, expand=True, resample=Image.BICUBIC)
    poner(im, b, 1000, 300, 1, 1, 'c')
    poner(im, capa_texto(['HASTA'], F('Black', 64), BLANCO), 1000, 140, 1, 1, 'c')
    poner(im, capa_texto(['en Amazon'], F('Bold', 58), BLANCO), 1000, 500, 1, 1, 'c')
    im.convert('RGB').save(ruta, quality=92)


# ---------------- principal ----------------
def fabricar(plan_ruta, out_dir):
    global FONDO
    plan = json.load(open(plan_ruta))
    os.makedirs(out_dir, exist_ok=True)
    FONDO = fondo_grande()
    preparar(plan)
    preparar_voz()
    voces = textos_voz(plan)
    escenas = [Escena('intro', 0, 'intro', titulo='Intro')]
    for o in plan['ofertas']:
        escenas.append(Escena('oferta', 0, f"o{o['n']}", o, titulo=f"Nº {o['n']} · {o['corto']}"))
    escenas.append(Escena('resumen', 0, 'resumen', titulo='Resumen de la semana'))
    escenas.append(Escena('final', 0, 'final', titulo='Chollos cada día en Telegram'))
    # voz por escena y duración
    pistas = []
    for e in escenas:
        a = hablar(voces[e.voz], os.path.join(out_dir, f'voz_{e.voz}.wav'))
        inicio_voz = {'intro': 0.6, 'oferta': 0.7, 'resumen': 0.5, 'final': 0.4}[e.tipo]
        minimo = {'intro': 6.5, 'oferta': 9.0, 'resumen': 6.5, 'final': 7.0}[e.tipo]
        e.dur = max(minimo, inicio_voz + len(a) / SR + 0.9)
        pistas.append((inicio_voz, a))
    total = sum(e.dur for e in escenas)
    print(f'Duración total: {total:.1f} s', flush=True)
    # audio: voz + música con «ducking»
    nT = int(total * SR) + SR
    voz = np.zeros(nT, np.float32)
    t0 = 0.0
    caps = []
    for e, (iv, a) in zip(escenas, pistas):
        caps.append((round(t0), e.titulo))
        s = int((t0 + iv) * SR)
        voz[s:s + len(a)] += a[:max(0, nT - s)]
        e.t0 = t0
        t0 += e.dur
    mus = musica(nT / SR)
    envol = np.convolve(np.abs(voz), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode='same')
    duck = np.clip(envol / 0.02, 0, 1)
    gan = 0.16 - 0.10 * duck
    mezcla = voz / max(1e-6, np.abs(voz).max()) * 0.85 + mus * gan
    mezcla = np.clip(mezcla, -1, 1)
    ruta_wav = os.path.join(out_dir, 'audio.wav')
    with wave.open(ruta_wav, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mezcla * 32767).astype(np.int16).tobytes())
    # vídeo: fotogramas a ffmpeg
    FF = shutil.which('ffmpeg')
    ruta_mp4 = os.path.join(out_dir, 'video.mp4')
    cmd = [FF, '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-i', ruta_wav, '-c:v', 'libx264', '-preset', os.environ.get('X264_PRESET', 'veryfast'), '-crf', '20',
           '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-ar', str(SR), '-ac', '2', '-shortest',
           '-movflags', '+faststart', ruta_mp4]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    nfr = int(total * FPS)
    control = {int(FPS * (e.t0 + min(e.dur - 0.5, 4.5))) for e in escenas} | {int(FPS * 1.5), int(FPS * (escenas[1].t0 + 2.0))}
    shutil.rmtree(os.path.join(out_dir, 'fotogramas'), ignore_errors=True)
    os.makedirs(os.path.join(out_dir, 'fotogramas'), exist_ok=True)
    idx = 0
    for i in range(nfr):
        tg = i / FPS
        while idx < len(escenas) - 1 and tg >= escenas[idx].t0 + escenas[idx].dur:
            idx += 1
        e = escenas[idx]
        fr = fondo(tg)
        PINTA[e.tipo](fr, tg - e.t0, e, plan)
        rgb = fr.convert('RGB')
        if i in control:
            rgb.save(os.path.join(out_dir, 'fotogramas', f'f{i:05d}.jpg'), quality=85)
        pr.stdin.write(rgb.tobytes())
        if i % (FPS * 30) == 0:
            print(f'  fotograma {i}/{nfr}', flush=True)
    pr.stdin.close()
    if pr.wait() != 0:
        raise RuntimeError('ffmpeg falló')
    miniatura(plan, os.path.join(out_dir, 'miniatura.jpg'))
    json.dump({'duracion': total, 'capitulos': caps}, open(os.path.join(out_dir, 'capitulos.json'), 'w'), ensure_ascii=False, indent=1)
    print('ok', ruta_mp4, flush=True)


if __name__ == '__main__':
    fabricar(sys.argv[1], sys.argv[2])
