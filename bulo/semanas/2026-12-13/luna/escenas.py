# utilidades comunes (se pegan al principio de cada escenas.py)
GR = (200, 210, 235)
def T(d, y, s, n, col, a=1.0, b=True, maxw=960):
    f = F(n, b)
    while d.textlength(s, font=f) > maxw and n > 20:
        n -= 4; f = F(n, b)
    ctext(d, y, s, f, col, a)
def fa(col, a):
    a = max(0, min(1, a)); bg = (20, 32, 72)
    return tuple(int(g + (v - g) * a) for v, g in zip(col, bg))
def cierre(d, lt, t0, y=1420):
    c = ease((lt - t0) / 0.5)
    if c > 0:
        d.rounded_rectangle([140, y, 940, y + 190], 40, fill=fa(RO, c))
        T(d, y + 48, '¿Y TÚ QUÉ CREES?', 76, fa(BL, c))
LU, LUO = (205, 205, 210), (160, 160, 170)
def luna(d, cx, cy, r):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=LU)
    for (dx, dy, rr) in [(-0.35, -0.3, 0.18), (0.3, 0.1, 0.22), (-0.1, 0.4, 0.12), (0.4, -0.4, 0.1)]:
        x, y, q = cx + dx * r, cy + dy * r, rr * r
        d.ellipse([x - q, y - q, x + q, y + q], fill=LUO)
def tierra(d, cx, cy, r):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(50, 120, 220))
    d.ellipse([cx - r * 0.5, cy - r * 0.6, cx + r * 0.1, cy + r * 0.1], fill=VE)
    d.ellipse([cx + r * 0.1, cy + r * 0.1, cx + r * 0.6, cy + r * 0.6], fill=VE)
def espejo(d, cx, cy, s, a=1):
    d.polygon([(cx - 150 * s, cy + 60 * s), (cx + 150 * s, cy + 60 * s), (cx + 110 * s, cy - 90 * s), (cx - 110 * s, cy - 90 * s)], fill=fa((120, 125, 140), a))
    for r_ in range(3):
        for c_ in range(5):
            x = cx - 90 * s + c_ * 45 * s; y = cy - 60 * s + r_ * 40 * s
            d.ellipse([x - 16 * s, y - 16 * s, x + 16 * s, y + 16 * s], fill=fa((230, 230, 240), a))
def scene(i, lt, img, d):
    a = ease(lt / 0.5)
    if i == 0:
        T(d, 290, '¿NUNCA PISAMOS', 98, AM, a)
        T(d, 400, 'LA LUNA?', 110, AM, a)
        luna(d, W / 2, 950, int(320 * (0.8 + 0.2 * ease(lt / 1.5))))
    elif i == 1:
        T(d, 290, '¿TODO EN UN', 104, AM, a)
        T(d, 400, 'ESTUDIO?', 104, AM, a)
        b = ease((lt - 0.4) / 0.5)
        x0, y0 = 250, 700
        d.rectangle([x0, y0 + 120, x0 + 580, y0 + 500], fill=fa((40, 40, 50), b))
        ang = -0.35 * (1 - ease((lt - 1.5) / 0.3)) if lt > 1.5 else -0.35
        for k in range(6):
            xa = x0 + k * 100
            d.polygon([(xa, y0 + 60), (xa + 50, y0 + 60), (xa + 100, y0 + 120), (xa + 50, y0 + 120)], fill=fa(BL, b) if k % 2 == 0 else fa((40, 40, 50), b))
        d.text((x0 + 60, y0 + 220), 'ESCENA: LUNA', font=F(60), fill=fa(BL, b))
        d.text((x0 + 60, y0 + 320), 'TOMA: 1', font=F(60), fill=fa(BL, b))
        T(d, 1300, 'uno de los bulos más antiguos', 58, fa(GR, ease((lt - 1) / 0.5)), b=False)
    elif i == 2:
        T(d, 290, '1969 – 1972', 110, AM, a)
        for k, (num, txt) in enumerate([('6', 'alunizajes'), ('12', 'astronautas caminaron allí'), ('382 kg', 'de rocas, núcleos y polvo')]):
            b = ease((lt - 1.5 - k * 3.2) / 0.5)
            y = 560 + k * 300
            if b > 0:
                d.rounded_rectangle([90, y, 990, y + 250], 30, fill=(35, 50, 95), outline=fa(AM, b), width=6)
                d.text((140, y + 15), num, font=F(110), fill=fa(AM, b))
                d.text((145, y + 160), txt, font=F(56), fill=fa(BL, b))
        T(d, 1500, 'Fuente: NASA (ARES)', 46, fa(GR, ease((lt - 9) / 0.5)), b=False)
    elif i == 3:
        T(d, 290, 'ESPEJOS', 110, AM, a)
        T(d, 400, 'EN LA LUNA', 110, AM, a)
        d.rectangle([60, 1000, 1020, 1200], fill=LU)
        for k, n in enumerate(['Apolo 11', 'Apolo 14', 'Apolo 15']):
            b = ease((lt - 1 - k * 0.8) / 0.5)
            if b > 0:
                espejo(d, 210 + k * 330, 930, 0.75, b)
                d.text((210 + k * 330 - d.textlength(n, font=F(50)) / 2, 1070), n, font=F(50), fill=(40, 45, 60))
        T(d, 1300, 'retrorreflectores', 72, fa(BL, ease((lt - 4) / 0.5)))
    elif i == 4:
        T(d, 290, 'MÁS DE 50 AÑOS', 100, AM, a)
        T(d, 400, 'DESPUÉS…', 100, AM, a)
        luna(d, 820, 680, 130)
        tierra(d, 260, 1320, 170)
        p = (lt % 2.0) / 2.0
        x1, y1, x2, y2 = 330, 1190, 760, 760
        if p < 0.5:
            q = p * 2; d.line([(x1, y1), (x1 + (x2 - x1) * q, y1 + (y2 - y1) * q)], fill=RO, width=10)
        else:
            q = (p - 0.5) * 2; d.line([(x2, y2), (x2 + (x1 - x2) * q, y2 + (y1 - y2) * q)], fill=(255, 120, 120), width=10)
        c = ease((lt - 2.0) / 0.5)
        d.text((520, 1180), 'láser', font=F(64), fill=fa(RO, c))
        d.text((480, 1290), 'Francia · Italia', font=F(52), fill=fa(BL, c))
        d.text((480, 1360), '· EE. UU.', font=F(52), fill=fa(BL, c))
    elif i == 5:
        T(d, 290, '2011 · SONDA', 100, AM, a)
        T(d, 400, 'LRO (NASA)', 100, AM, a)
        d.rectangle([60, 1000, 1020, 1300], fill=LU)
        b = ease((lt - 0.5) / 1)
        x = 200 + 600 * ease(lt / 6)
        d.rectangle([x - 40, 620, x + 40, 680], fill=(220, 180, 60)); d.rectangle([x - 130, 635, x - 45, 665], fill=BL2); d.rectangle([x + 45, 635, x + 130, 665], fill=BL2)
        d.line([(960, 690), (960, 990)], fill=GR, width=4)
        d.text((780, 800), '21 km', font=F(60), fill=fa(BL, b))
        c = ease((lt - 2.5) / 0.5)
        if c > 0:
            d.polygon([(380, 1060), (480, 1060), (500, 1110), (360, 1110)], fill=fa((220, 180, 60), c))
            d.line([(370, 1110), (340, 1150)], fill=fa((90, 90, 100), c), width=8); d.line([(490, 1110), (520, 1150)], fill=fa((90, 90, 100), c), width=8)
        e = ease((lt - 4.0) / 1.5)
        for k in range(int(18 * e)):
            xx = 540 + k * 22; yy = 1150 + 30 * math.sin(k / 3)
            d.ellipse([xx - 5, yy - 5, xx + 5, yy + 5], fill=(80, 80, 95))
        T(d, 1380, 'módulos y caminos de huellas', 60, fa(BL, ease((lt - 3.5) / 0.5)))
        T(d, 1470, 'Fuente: NASA · Planetary Society', 42, fa(GR, ease((lt - 6) / 0.5)), b=False)
    elif i == 6:
        T(d, 330, 'UN ESTUDIO DE CINE', 84, BL, a)
        T(d, 440, 'NO DEJA ESPEJOS', 84, BL, a)
        T(d, 550, 'EN LA LUNA', 100, VE, ease((lt - 1.0) / 0.5))
        espejo(d, W / 2, 860, 1.0, ease((lt - 1.5) / 0.5))
        cierre(d, lt, 3.0, y=1150)
