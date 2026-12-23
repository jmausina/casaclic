"""Cabeceras de 4 segundos para cada serie (23/12/2026).
Se dibujan con código (sin plantillas compradas) y llevan un sonido propio sintetizado (sin derechos).
Salen en ideas/cabeceras/<clave>.mp4 con el mismo formato que los planos de los documentales
(1280x720, 30 fps, H.264, AAC mono 44,1 kHz) para poder unirlas sin volver a codificar.
Uso: python3 herramientas/cabeceras.py [clave ...]
"""
import math, os, subprocess, sys, wave
import numpy as np
import cairocffi as cairo

W, H, FPS, SEG = 1280, 720, 30, 4.0
SALIDA = os.path.join(os.path.dirname(__file__), '..', 'ideas', 'cabeceras')
SERIF, SANS = 'DejaVu Serif', 'DejaVu Sans'

# clave: (título, subtítulo, fondo, acento, emblema, afinación del «la» en Hz)
SERIES = {
    'ciencia':  ('Ciencia y Porqués', 'Historia y ciencia explicadas', (20, 52, 94), (255, 214, 102), 'pregunta', 440),
    'bulo':     ('Bulo a bulo', 'Ciencia y Porqués', (28, 40, 64), (120, 220, 160), 'lupa', 440),
    'tartaria': ('Tartaria', 'Lo que dice la historia', (46, 36, 28), (214, 170, 100), 'cupula', 440),
    'archivo':  ('Archivo Desclasificado', 'Documentos oficiales, verificados', (24, 24, 26), (214, 56, 48), 'carpeta', 440),
    'belleza':  ('Belleza Ancestral', 'La vuelta al mundo de la belleza natural', (92, 58, 33), (232, 196, 120), 'loto', 432),
    'casaclic': ('CasaClic', 'Comida sana casera', (15, 107, 92), (255, 122, 89), 'casa', 440),
}


def suave(t, a, b):
    """0 antes de a, 1 después de b, curva suave en medio."""
    x = min(1, max(0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


def rgb(c, a=1.0):
    return (c[0] / 255, c[1] / 255, c[2] / 255, a)


def emblema(cx, tipo, acento, p):
    """Dibuja el emblema; p (0-1) controla cuánto está dibujado."""
    cx.save(); cx.translate(W / 2, 270); s = 0.85 + 0.15 * p; cx.scale(s, s)
    cx.set_line_width(7); cx.set_line_cap(cairo.LINE_CAP_ROUND); cx.set_line_join(cairo.LINE_JOIN_ROUND)
    cx.set_source_rgba(*rgb(acento, p))
    if tipo == 'pregunta':
        cx.arc(0, 0, 95, -math.pi / 2, -math.pi / 2 + 2 * math.pi * p); cx.stroke()
        cx.set_line_width(3); cx.save(); cx.scale(1, 0.35); cx.arc(0, 0, 135, 0, 2 * math.pi * p); cx.restore(); cx.stroke()
        cx.select_font_face(SERIF, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cx.set_font_size(120)
        xb, yb, ew, eh = cx.text_extents('?')[:4]; cx.move_to(-ew / 2 - xb, -yb / 2 - 4); cx.show_text('?')
    elif tipo == 'lupa':
        cx.arc(-15, -15, 70, 0, 2 * math.pi * p); cx.stroke()
        cx.set_line_width(14); cx.move_to(35, 35); cx.line_to(35 + 55 * p, 35 + 55 * p); cx.stroke()
        if p > 0.6:
            cx.set_line_width(9); q = (p - 0.6) / 0.4
            cx.move_to(-48, -15); cx.line_to(-48 + 25 * min(1, q * 2), -15 + 25 * min(1, q * 2))
            if q > 0.5: cx.line_to(-23 + 50 * (q - 0.5) * 2, 10 - 55 * (q - 0.5) * 2)
            cx.stroke()
    elif tipo == 'cupula':
        cx.move_to(-130, 95); cx.line_to(-130 + 260 * p, 95); cx.stroke()
        for k in range(5):
            x = -100 + k * 50
            if p > 0.15 * k: cx.move_to(x, 95); cx.line_to(x, 95 - 80 * min(1, (p - 0.15 * k) * 3)); cx.stroke()
        if p > 0.5: cx.arc(0, 15, 105, math.pi, math.pi + math.pi * (p - 0.5) * 2); cx.stroke()
        if p > 0.9: cx.move_to(0, -90); cx.line_to(0, -125); cx.stroke()
    elif tipo == 'carpeta':
        cx.move_to(-130, -60); cx.line_to(-60, -60); cx.line_to(-40, -40); cx.line_to(130, -40); cx.line_to(130, 90)
        cx.line_to(-130, 90); cx.close_path(); cx.stroke()
        if p > 0.5:
            q = (p - 0.5) * 2; cx.save(); cx.rotate(-0.18); cx.scale(1.6 - 0.6 * q, 1.6 - 0.6 * q)
            cx.set_source_rgba(*rgb(acento, q)); cx.set_line_width(4); cx.rectangle(-105, -5, 210, 52); cx.stroke()
            cx.select_font_face(SANS, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cx.set_font_size(30)
            xb, _, ew, _ = cx.text_extents('DESCLASIFICADO')[:4]; cx.move_to(-ew / 2 - xb, 32); cx.show_text('DESCLASIFICADO'); cx.restore()
    elif tipo == 'loto':
        for k in range(7):
            a = (k - 3) * 0.42; q = min(1, max(0, p * 7 - abs(k - 3) * 1.6))
            if q <= 0: continue
            cx.save(); cx.translate(0, 80); cx.rotate(a); cx.scale(1, q)
            cx.move_to(0, 0); cx.curve_to(-38, -60, -26, -130, 0, -165); cx.curve_to(26, -130, 38, -60, 0, 0); cx.restore(); cx.stroke()
        cx.move_to(-150, 100); cx.curve_to(-60, 85 + 10 * p, 60, 85 + 10 * p, 150, 100); cx.stroke()
    elif tipo == 'casa':
        cx.move_to(-110, -10); cx.line_to(0, -110 * p - 10 * (1 - p)); cx.line_to(110, -10); cx.stroke()
        cx.rectangle(-85, -10, 170, 110 * p); cx.stroke()
        if p > 0.6:
            q = (p - 0.6) / 0.4; cx.move_to(0, 85); cx.curve_to(-45 * q, 40, -25 * q, 0, 0, 5 - 10 * q)
            cx.curve_to(25 * q, 0, 45 * q, 40, 0, 85); cx.stroke()
    cx.restore()


def texto(cx, t, tam, y, color, alfa, fuente=SERIF, peso=cairo.FONT_WEIGHT_BOLD, espacio=0):
    cx.select_font_face(fuente, cairo.FONT_SLANT_NORMAL, peso); cx.set_font_size(tam)
    letras = list(t); anchos = [cx.text_extents(c)[4] + espacio for c in letras]; x = W / 2 - sum(anchos) / 2
    cx.set_source_rgba(*rgb(color, alfa))
    for c, a in zip(letras, anchos):
        cx.move_to(x, y); cx.show_text(c); x += a


IMGS = {}


def imagen_fondo(clave):
    """23/12/2026: si hay un emblema hecho con IA en ideas/cabeceras/img/<clave>.jpg, se usa en vez del dibujo."""
    if clave not in IMGS:
        ruta = os.path.join(SALIDA, 'img', clave + '.jpg'); IMGS[clave] = None
        if os.path.exists(ruta):
            import cv2
            im = cv2.cvtColor(cv2.imread(ruta), cv2.COLOR_BGR2BGRA); im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)
            IMGS[clave] = cairo.ImageSurface.create_for_data(bytearray(im.tobytes()), cairo.FORMAT_RGB24, W, H)
    return IMGS[clave]


def fotograma(clave, t):
    titulo, sub, fondo, acento, tipo, _ = SERIES[clave]
    sup = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); cx = cairo.Context(sup)
    img = imagen_fondo(clave)
    if img:  # emblema de IA: entra con un zoom lento y el texto va debajo
        z = 1.18 - 0.06 * suave(t, 0, SEG); cx.save(); cx.translate(W / 2, H / 2 - 40); cx.scale(z, z)
        cx.set_source_surface(img, -W / 2, -H / 2); cx.paint_with_alpha(suave(t, 0.0, 1.2)); cx.restore()
        cx.set_source_rgba(*rgb(acento, 0.8 * suave(t, 1.0, 1.8))); cx.set_line_width(2)
        lw = 260 * suave(t, 1.0, 1.8); cx.move_to(W / 2 - lw, 628); cx.line_to(W / 2 + lw, 628); cx.stroke()
        texto(cx, titulo, 60 if len(titulo) < 18 else 52, 604, (255, 255, 255), suave(t, 0.8, 1.6), espacio=2)
        texto(cx, sub, 26, 670, acento, suave(t, 1.5, 2.2), fuente=SANS, peso=cairo.FONT_WEIGHT_NORMAL, espacio=1)
        a = 1 - suave(t, SEG - 0.5, SEG)
        if a < 1: cx.set_source_rgba(0, 0, 0, 1 - a); cx.paint()
        buf = np.frombuffer(sup.get_data(), np.uint8).reshape(H, W, 4)
        return np.ascontiguousarray(buf[:, :, [2, 1, 0]])
    g = cairo.RadialGradient(W / 2, 300, 50, W / 2, 360, 760)
    claro = tuple(min(255, int(v * 1.55 + 12)) for v in fondo)
    g.add_color_stop_rgb(0, *rgb(claro)[:3]); g.add_color_stop_rgb(1, *rgb(tuple(int(v * 0.45) for v in fondo))[:3])
    cx.set_source(g); cx.paint()
    entra = suave(t, 0.0, 0.5); sale = 1 - suave(t, SEG - 0.5, SEG)
    emblema(cx, tipo, acento, suave(t, 0.1, 1.4))
    cx.set_source_rgba(*rgb(acento, 0.8 * suave(t, 1.0, 1.8))); cx.set_line_width(2)
    lw = 260 * suave(t, 1.0, 1.8); cx.move_to(W / 2 - lw, 498); cx.line_to(W / 2 + lw, 498); cx.stroke()
    texto(cx, titulo, 66 if len(titulo) < 18 else 56, 470, (255, 255, 255), suave(t, 0.8, 1.6), espacio=2)
    texto(cx, sub, 28, 548, acento, suave(t, 1.5, 2.2), fuente=SANS, peso=cairo.FONT_WEIGHT_NORMAL, espacio=1)
    a = min(entra, sale)
    if a < 1:
        cx.set_source_rgba(0, 0, 0, 1 - a); cx.paint()
    buf = np.frombuffer(sup.get_data(), np.uint8).reshape(H, W, 4)
    return np.ascontiguousarray(buf[:, :, [2, 1, 0]])  # BGRA de cairo → rgb24


def sonido(ruta, la, sr=44100):
    """Golpe suave + acorde que crece + campanita. La afinación sale del «la» (440 o 432 Hz)."""
    n = int(SEG * sr); t = np.arange(n) / sr; s = np.zeros(n)
    hz = lambda m: la * 2 ** ((m - 69) / 12)
    s += 0.5 * np.sin(2 * np.pi * hz(33) * t) * np.exp(-t * 3)                       # golpe grave
    env = np.minimum(1, t / 1.2) * np.exp(-np.maximum(0, t - 1.2) * 0.9)
    for m, amp in ((57, .16), (60, .12), (64, .12), (69, .08)):                          # acorde de la menor
        s += amp * env * (np.sin(2 * np.pi * hz(m) * t) + 0.3 * np.sin(4 * np.pi * hz(m) * t))
    for t0, m in ((0.9, 81), (1.25, 88), (1.6, 93)):                                     # campanitas
        k = t >= t0; tt = t[k] - t0; s[k] += 0.12 * np.exp(-tt * 4) * np.sin(2 * np.pi * hz(m) * tt)
    s *= np.minimum(1, (SEG - t) / 0.5); s /= np.abs(s).max(); s *= 0.7
    with wave.open(ruta, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((s * 32767).astype('<i2').tobytes())


def hacer(clave):
    os.makedirs(SALIDA, exist_ok=True)
    wav, mp4 = f'/tmp/cab_{clave}.wav', os.path.join(SALIDA, clave + '.mp4')
    sonido(wav, SERIES[clave][5])
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-i', wav, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', '30',
                          '-c:a', 'aac', '-b:a', '128k', '-ac', '1', '-ar', '44100', '-shortest', mp4], stdin=subprocess.PIPE)
    for i in range(int(SEG * FPS)):
        p.stdin.write(fotograma(clave, i / FPS).tobytes())
    p.stdin.close(); p.wait()
    print('Cabecera:', mp4)


if __name__ == '__main__':
    for c in (sys.argv[1:] or SERIES):
        hacer(c)
