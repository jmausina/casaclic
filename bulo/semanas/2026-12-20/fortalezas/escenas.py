# utilidades comunes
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
def chip(d, cx, y, s, col, a, n=54):
    f = F(n); w = d.textlength(s, font=f)
    d.rounded_rectangle([cx - w / 2 - 30, y, cx + w / 2 + 30, y + n + 40], 30, fill=fa((35, 50, 95), a), outline=fa(col, a), width=5)
    d.text((cx - w / 2, y + 14), s, font=f, fill=fa(BL, a))
PI_ = (175, 160, 125); PIO = (120, 108, 82); HI = (95, 150, 90); AG = (60, 110, 180)
def estrella(d, cx, cy, R, n=5, a=1.0, foso=True, rot=-math.pi / 2):
    if foso:
        d.ellipse([cx - R * 1.25, cy - R * 1.25, cx + R * 1.25, cy + R * 1.25], fill=fa(AG, a))
        d.ellipse([cx - R * 1.12, cy - R * 1.12, cx + R * 1.12, cy + R * 1.12], fill=fa(HI, a))
    pts = []
    for k in range(n):
        an = rot + k * 2 * math.pi / n
        an2 = an + math.pi / n
        pts += [(cx + R * math.cos(an - 0.12), cy + R * math.sin(an - 0.12)), (cx + R * 1.06 * math.cos(an), cy + R * 1.06 * math.sin(an)),
                (cx + R * math.cos(an + 0.12), cy + R * math.sin(an + 0.12)), (cx + R * 0.62 * math.cos(an2), cy + R * 0.62 * math.sin(an2))]
    d.polygon(pts, fill=fa(PI_, a), outline=fa(PIO, a), width=8)
    r2 = R * 0.45
    d.polygon([(cx + r2 * math.cos(rot + k * 2 * math.pi / n), cy + r2 * math.sin(rot + k * 2 * math.pi / n)) for k in range(n)], fill=fa(HI, a), outline=fa(PIO, a), width=5)
def castillo(d, x0, by, a=1.0, roto=0):
    d.rectangle([x0 + 80, by - 380, x0 + 520, by], fill=fa(PI_, a), outline=fa(PIO, a), width=6)
    for tx in (x0, x0 + 520):
        d.rectangle([tx, by - 520, tx + 100, by], fill=fa(PI_, a), outline=fa(PIO, a), width=6)
        d.pieslice([tx - 10, by - 580, tx + 110, by - 460], 180, 360, fill=fa(RO, a))
    for k in range(6):
        d.rectangle([x0 + 100 + k * 72, by - 420, x0 + 140 + k * 72, by - 380], fill=fa(PI_, a))
    if roto > 0:
        d.polygon([(x0 + 300, by - 380), (x0 + 360, by - 260), (x0 + 310, by - 160), (x0 + 380, by)], fill=None, outline=fa((40, 40, 40), roto))
        d.line([(x0 + 300, by - 380), (x0 + 360, by - 260), (x0 + 310, by - 160), (x0 + 380, by)], fill=fa((40, 40, 40), roto), width=10)
def canon(d, x, y, a=1.0):
    d.ellipse([x - 50, y - 10, x + 50, y + 90], fill=fa((90, 60, 40), a))
    d.polygon([(x - 30, y - 40), (x + 160, y - 110), (x + 175, y - 75), (x - 10, y + 10)], fill=fa((60, 60, 70), a))
def scene(i, lt, img, d):
    a = ease(lt / 0.5)
    if i == 0:
        T(d, 290, '¿OBRA DE UN', 104, AM, a)
        T(d, 400, 'IMPERIO PERDIDO?', 96, AM, a)
        estrella(d, W / 2, 1000, int(300 * (0.85 + 0.15 * ease(lt / 1.5))))
    elif i == 1:
        T(d, 290, 'EN LOS VÍDEOS', 100, AM, a)
        T(d, 400, 'DE TARTARIA…', 100, AM, a)
        estrella(d, W / 2, 920, 230, a=0.9)
        for k, (x, y) in enumerate([(170, 700), (900, 760), (180, 1180), (880, 1200)]):
            b = ease((lt - 0.6 - k * 0.3) / 0.4)
            if b > 0: d.text((x - 30, y - 70), '?', font=F(140), fill=fa(AM, b))
        T(d, 1380, '«nadie sabe quién', 66, fa(BL, ease((lt - 1.8) / 0.5)))
        T(d, 1470, 'las construyó»', 66, fa(BL, ease((lt - 1.8) / 0.5)))
    elif i == 2:
        T(d, 290, 'SIGLO XVI:', 110, AM, a)
        T(d, 400, 'LLEGAN LOS CAÑONES', 84, AM, a)
        castillo(d, 420, 1250, ease((lt - 0.3) / 0.5), roto=ease((lt - 3.5) / 0.5))
        canon(d, 120, 1180, ease((lt - 1.0) / 0.5))
        p = ease((lt - 2.2) / 1.2)
        if 0 < p < 1:
            bx = 300 + (700 - 300) * p; by = 1080 - 120 * math.sin(p * math.pi) + 50 * p
            d.ellipse([bx - 22, by - 22, bx + 22, by + 22], fill=(30, 30, 30))
        T(d, 1380, 'muros altos = blanco fácil', 64, fa(BL, ease((lt - 4.5) / 0.5)))
        T(d, 1480, 'Fuente: Fascinating Spain · EscapadaRural', 40, fa(GR, ease((lt - 6) / 0.5)), b=False)
    elif i == 3:
        T(d, 290, 'LA TRAZA', 110, AM, a)
        T(d, 400, 'ITALIANA', 110, AM, a)
        b = ease((lt - 0.4) / 0.5)
        d.rectangle([140, 640, 260, 1000], fill=fa(PI_, b), outline=fa(PIO, b), width=6)
        d.text((95, 1020), 'antes', font=F(54), fill=fa(BL, b))
        c = ease((lt - 1.6) / 0.5)
        d.polygon([(420, 1000), (520, 820), (880, 820), (980, 1000)], fill=fa(PI_, c), outline=fa(PIO, c))
        d.rectangle([380, 1000, 1020, 1040], fill=fa(AG, c))
        d.text((560, 1060), 'después', font=F(54), fill=fa(VE, c))
        T(d, 1230, 'muros bajos y gruesos', 70, fa(BL, ease((lt - 2.2) / 0.5)))
        T(d, 1330, 'con baluartes en punta', 70, fa(AM, ease((lt - 3.6) / 0.5)))
    elif i == 4:
        T(d, 290, 'FUEGO', 120, AM, a)
        T(d, 410, 'CRUZADO', 120, AM, a)
        cx, cy = W / 2, 1000
        estrella(d, cx, cy, 300, foso=False)
        c = ease((lt - 1.0) / 0.8)
        for k in range(5):
            an = -math.pi / 2 + k * 2 * math.pi / 5
            px, py = cx + 300 * math.cos(an), cy + 300 * math.sin(an)
            for sgn in (-1, 1):
                ang2 = an + sgn * (math.pi / 2 + 0.25)
                L = 260 * c
                d.line([(px, py), (px + L * math.cos(ang2), py + L * math.sin(ang2))], fill=RO, width=6)
        T(d, 1450, 'sin ángulos muertos', 72, fa(VE, ease((lt - 3.5) / 0.5)))
        T(d, 1550, 'Fuente: Universidad de Oxford (Cabinet)', 40, fa(GR, ease((lt - 5) / 0.5)), b=False)
    elif i == 5:
        T(d, 290, 'CIUDADELA', 110, AM, a)
        T(d, 400, 'DE JACA', 110, AM, a)
        estrella(d, W / 2, 900, 260, a=ease((lt - 0.3) / 0.6))
        for k, s in enumerate(['5 baluartes', 'Felipe II', 'finales del siglo XVI']):
            chip(d, W / 2, 1270 + k * 120, s, AM, ease((lt - 2.5 - k * 1.6) / 0.4), n=50)
        T(d, 1640, 'Fuente: Chemins de mémoire · Fascinating Spain', 38, fa(GR, ease((lt - 8) / 0.5)), b=False)
    elif i == 6:
        T(d, 300, 'NO ES UN MISTERIO', 88, BL, a)
        T(d, 410, 'ES INGENIERÍA', 100, VE, ease((lt - 1.0) / 0.5))
        T(d, 520, 'MILITAR', 100, VE, ease((lt - 1.0) / 0.5))
        estrella(d, W / 2, 960, 180, a=ease((lt - 0.3) / 0.5))
        cierre(d, lt, 2.6, y=1250)
