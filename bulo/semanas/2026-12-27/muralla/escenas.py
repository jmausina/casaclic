# utilidades comunes
GR = (200, 210, 235)
MAR, MARO = (40, 95, 160), (25, 65, 120)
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
def fuente(d, y, s, lt, t0):
    T(d, y, s, 42, fa(GR, ease((lt - t0) / 0.5)), b=False)
TIERRA, TIE2 = (60, 120, 190), (80, 160, 90)
OCRE, OCRE2 = (170, 140, 95), (150, 120, 80)
def tierra(d, cx, cy, r, a=1.0):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fa(TIERRA, a))
    for (dx, dy, w, h) in [(-0.4, -0.3, 0.45, 0.35), (0.2, 0.1, 0.5, 0.4), (-0.2, 0.45, 0.3, 0.2)]:
        d.ellipse([cx + (dx - w / 2) * r, cy + (dy - h / 2) * r, cx + (dx + w / 2) * r, cy + (dy + h / 2) * r], fill=fa(TIE2, a))
def luna(d, cx, cy, r, a=1.0):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fa((220, 220, 210), a))
    for (dx, dy, rr) in [(-0.3, -0.2, 0.18), (0.25, 0.3, 0.14), (0.3, -0.35, 0.1)]:
        d.ellipse([cx + (dx - rr) * r, cy + (dy - rr) * r, cx + (dx + rr) * r, cy + (dy + rr) * r], fill=fa((185, 185, 175), a))
def muralla(d, pts, col, w, a=1.0):
    d.line(pts, fill=fa(col, a), width=w, joint='curve')
def carta(d, cx, cy, a):
    d.rectangle([cx - 200, cy - 130, cx + 200, cy + 130], fill=fa((240, 230, 205), a), outline=fa(OCRE2, a), width=5)
    d.line([(cx - 200, cy - 130), (cx, cy + 10), (cx + 200, cy - 130)], fill=fa(OCRE2, a), width=5)
def libro(d, cx, cy, a):
    d.polygon([(cx - 230, cy - 150), (cx, cy - 120), (cx, cy + 150), (cx - 230, cy + 120)], fill=fa((230, 225, 210), a))
    d.polygon([(cx + 230, cy - 150), (cx, cy - 120), (cx, cy + 150), (cx + 230, cy + 120)], fill=fa((215, 210, 195), a))
    for k in range(5):
        y = cy - 80 + k * 40
        d.line([(cx - 190, y), (cx - 30, y + 8)], fill=fa((150, 150, 150), a), width=5)
        d.line([(cx + 30, y + 8), (cx + 190, y)], fill=fa((150, 150, 150), a), width=5)
def scene(i, lt, img, d):
    a = ease(lt / 0.5)
    if i == 0:
        T(d, 270, '¿LA GRAN MURALLA', 96, AM, a)
        T(d, 380, 'SE VE DESDE', 100, AM, a)
        T(d, 490, 'EL ESPACIO?', 110, AM, a)
        tierra(d, W / 2, 1100, 330, a)
        muralla(d, [(420, 1000), (480, 980), (540, 1010), (600, 985), (660, 1005)], AM, 10, ease((lt - 1) / 0.5))
        T(d, 1500, '¿mito o verdad?', 64, fa(BL, ease((lt - 1.5) / 0.5)))
    elif i == 1:
        T(d, 270, 'LA FRASE', 110, AM, a)
        T(d, 380, 'MÁS REPETIDA', 110, AM, a)
        b = ease((lt - 0.4) / 0.5)
        d.rounded_rectangle([100, 620, 980, 900], 40, fill=fa((35, 50, 95), b), outline=fa(BL2, b), width=6)
        T(d, 660, '«Se ve', 80, fa(BL, b))
        T(d, 770, 'desde el espacio»', 80, fa(BL, b))
        T(d, 1050, '¿La dijo un astronauta?', 64, fa(BL, ease((lt - 1.8) / 0.5)))
        stamp(img, 'NINGUNO', RO, max(0, (lt - 3.0) / 0.8), y=1320)
    elif i == 2:
        T(d, 270, 'TODO EMPEZÓ', 100, AM, a)
        T(d, 380, 'EN 1754', 130, AM, a)
        carta(d, 380, 800, ease((lt - 0.5) / 0.5))
        luna(d, 790, 760, 130, ease((lt - 2) / 0.5))
        T(d, 1010, 'una carta: «se distingue', 58, fa(BL, ease((lt - 2.5) / 0.5)))
        T(d, 1090, 'desde la Luna»', 58, fa(BL, ease((lt - 2.5) / 0.5)))
        b = ease((lt - 6.2) / 0.5)
        if b > 0:
            d.rounded_rectangle([110, 1220, 970, 1420], 30, fill=fa((35, 50, 95), b), outline=fa(RO, b), width=6)
            T(d, 1245, 'faltaban 2 siglos para', 56, fa(BL, b))
            T(d, 1320, 'el primer viaje espacial', 56, fa(RO, b))
        fuente(d, 1500, 'Fuente: Xataka', lt, 3)
    elif i == 3:
        T(d, 270, 'Y EN 1938', 120, AM, a)
        T(d, 400, 'SE REPITIÓ', 100, AM, a)
        libro(d, W / 2, 780, ease((lt - 0.4) / 0.5))
        T(d, 1000, 'un libro de maravillas', 60, fa(BL, ease((lt - 1.2) / 0.5)))
        T(d, 1090, '«lo único visible', 64, fa(AM, ease((lt - 3.5) / 0.5)))
        T(d, 1180, 'desde la Luna»', 64, fa(AM, ease((lt - 3.5) / 0.5)))
        fuente(d, 1500, 'Fuente: Xataka', lt, 4)
    elif i == 4:
        T(d, 270, 'LA NASA', 120, AM, a)
        T(d, 400, 'LO DESMIENTE', 100, AM, a)
        luna(d, 260, 700, 110, a)
        tierra(d, 820, 760, 70, a)
        b = ease((lt - 0.8) / 0.8)
        if b > 0:
            for k in range(8):
                x = 380 + (720 - 380) * k / 7 * b
                d.ellipse([x - 6, 725 - 6 + 0 * k, x + 6, 725 + 6], fill=fa(GR, b))
        stamp(img, 'DESDE LA LUNA, NO', RO, max(0, (lt - 1.8) / 0.8), y=1010)
        T(d, 1180, 'desde la órbita: difícil', 60, fa(BL, ease((lt - 4.0) / 0.5)))
        T(d, 1260, 'o imposible sin objetivo', 60, fa(BL, ease((lt - 4.0) / 0.5)))
        fuente(d, 1400, 'Fuente: NASA (vía National Geographic)', lt, 4.5)
    elif i == 5:
        T(d, 270, 'LARGUÍSIMA,', 110, AM, a)
        T(d, 380, 'PERO DISCRETA', 100, AM, a)
        d.rectangle([60, 600, 1020, 1300], fill=fa(OCRE, a))
        for k in range(14):
            x0 = 80 + (k * 137) % 800; y0 = 640 + (k * 251) % 620
            d.ellipse([x0, y0, x0 + 120, y0 + 50], fill=fa(OCRE2, a))
        b = ease((lt - 0.6) / 2.5)
        pts = [(60 + 960 * t / 30, 950 + 160 * math.sin(t * 0.7)) for t in range(int(30 * b) + 1)]
        if len(pts) > 1:
            muralla(d, pts, (160, 130, 88), 12)
        T(d, 1360, 'más de 20.000 km', 80, fa(BL, ease((lt - 1.2) / 0.5)))
        T(d, 1470, 'se confunde con el paisaje', 58, fa(AM, ease((lt - 2.8) / 0.5)))
        fuente(d, 1570, 'Fuente: Britannica · Futura-Sciences', lt, 3.5)
    elif i == 6:
        T(d, 270, 'LO QUE', 110, AM, a)
        T(d, 380, 'SÍ SE VE', 110, AM, a)
        b = ease((lt - 0.4) / 0.5)
        d.rounded_rectangle([80, 560, 520, 1000], 30, fill=fa((10, 15, 35), b))
        for k in range(60):
            x = 110 + (k * 73) % 380; y = 600 + (k * 131) % 360
            d.ellipse([x, y, x + 10, y + 10], fill=fa(AM, b))
        d.text((300 - d.textlength('ciudades', font=F(44)) / 2, 1020), 'ciudades', font=F(44), fill=fa(BL, b))
        d.text((300 - d.textlength('de noche', font=F(44)) / 2, 1075), 'de noche', font=F(44), fill=fa(BL, b))
        c = ease((lt - 2.0) / 0.5)
        d.rounded_rectangle([560, 560, 1000, 1000], 30, fill=fa(OCRE, c))
        for r in range(6):
            for q in range(4):
                d.rectangle([590 + q * 102, 590 + r * 66, 670 + q * 102, 638 + r * 66], fill=fa((235, 238, 240), c))
        d.text((780 - d.textlength('invernaderos', font=F(44)) / 2, 1020), 'invernaderos', font=F(44), fill=fa(BL, c))
        d.text((780 - d.textlength('de Almería', font=F(44)) / 2, 1075), 'de Almería', font=F(44), fill=fa(BL, c))
        fuente(d, 1170, 'Fuente: Xataka · Futura-Sciences', lt, 2.5)
        cierre(d, lt, 4.0, y=1300)
