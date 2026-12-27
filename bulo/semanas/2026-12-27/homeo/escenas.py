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
AGUA = (110, 180, 240)
def frasco(d, cx, cy, s, a=1.0):
    d.rounded_rectangle([cx - 90 * s, cy - 120 * s, cx + 90 * s, cy + 160 * s], int(30 * s), fill=fa((150, 90, 50), a))
    d.rectangle([cx - 50 * s, cy - 170 * s, cx + 50 * s, cy - 120 * s], fill=fa((230, 230, 235), a))
    d.rectangle([cx - 70 * s, cy - 40 * s, cx + 70 * s, cy + 70 * s], fill=fa((240, 235, 220), a))
def gota(d, cx, cy, r, a=1.0, col=AGUA):
    d.ellipse([cx - r, cy - r * 0.6, cx + r, cy + r * 1.4], fill=fa(col, a))
    d.polygon([(cx - r * 0.85, cy), (cx + r * 0.85, cy), (cx, cy - r * 1.6)], fill=fa(col, a))
def tubo(d, cx, cy, a, nivel=1.0, punto=False):
    d.rounded_rectangle([cx - 28, cy - 110, cx + 28, cy + 110], 28, outline=fa(BL, a), width=4)
    d.rounded_rectangle([cx - 24, cy - 110 + 220 * (1 - nivel * 0.8), cx + 24, cy + 106], 24, fill=fa(AGUA, a * 0.8))
    if punto:
        d.ellipse([cx - 9, cy + 40, cx + 9, cy + 58], fill=fa(RO, a))
def scene(i, lt, img, d):
    a = ease(lt / 0.5)
    if i == 0:
        T(d, 270, '¿FUNCIONA', 120, AM, a)
        T(d, 400, 'LA HOMEOPATÍA?', 100, AM, a)
        frasco(d, W / 2, 950, 1.7, a)
        for k in range(7):
            b = ease((lt - 0.8 - k * 0.15) / 0.3)
            x = 300 + k * 80; y = 1330 + (k % 2) * 30
            d.ellipse([x - 22, y - 22, x + 22, y + 22], fill=fa((245, 245, 245), b))
    elif i == 1:
        T(d, 270, 'LA IDEA:', 110, AM, a)
        T(d, 380, '«MEMORIA DEL AGUA»', 84, AM, a)
        chip(d, W / 2, 560, 'se vende en farmacias', BL2, ease((lt - 0.5) / 0.4))
        gota(d, 430, 1000, 150, ease((lt - 2.0) / 0.5))
        b = ease((lt - 3.0) / 0.5)
        if b > 0:
            for k, (x, y, r) in enumerate([(590, 850, 18), (640, 790, 26)]):
                d.ellipse([x - r, y - r, x + r, y + r], fill=fa(BL, b))
            d.ellipse([620, 560 + 140, 1000, 760 + 60], fill=fa(BL, b))
            d.text((810 - d.textlength('¿recuerdo?', font=F(52)) / 2, 728), '¿recuerdo?', font=F(52), fill=fa((30, 40, 80), b))
        T(d, 1300, 'diluida muchísimas veces', 62, fa(BL, ease((lt - 4.5) / 0.5)))
    elif i == 2:
        T(d, 270, 'DILUCIÓN', 110, AM, a)
        T(d, 380, '6 CH', 140, AM, a)
        b = ease((lt - 0.5) / 0.5)
        d.rounded_rectangle([140, 660, 360, 820], 16, fill=fa((245, 245, 240), b), outline=fa(GR, b), width=4)
        d.text((250 - d.textlength('AZÚCAR', font=F(40)) / 2, 715), 'AZÚCAR', font=F(40), fill=fa((40, 50, 90), b))
        arrow(d, 390, 740, 520, 740, fa(AM, ease((lt - 1.3) / 0.4)))
        c = ease((lt - 1.6) / 0.6)
        d.polygon([(560, 700), (700, 640), (840, 680), (990, 650), (1000, 760), (900, 840), (760, 800), (620, 860), (560, 800)], fill=fa(MAR, c))
        T(d, 960, '1 sobre de azúcar', 66, fa(BL, ease((lt - 1.5) / 0.5)))
        T(d, 1060, 'en todo el Mediterráneo', 66, fa(BL2, ease((lt - 2.6) / 0.5)))
        fuente(d, 1250, 'Fuente: Ministerio de Sanidad (AEMPS, 2026)', lt, 3.5)
    elif i == 3:
        T(d, 270, 'DESDE 12 CH', 110, AM, a)
        T(d, 390, '…NADA', 120, AM, a)
        for k in range(12):
            b = ease((lt - 0.3 - k * 0.2) / 0.3)
            tubo(d, 125 + k * 75, 760, b, nivel=1.0, punto=(k < 3))
        T(d, 950, '1 parte en 100, doce veces', 58, fa(BL, ease((lt - 2.0) / 0.5)))
        stamp(img, 'NI UNA MOLÉCULA', RO, max(0, (lt - 3.6) / 0.8), y=1200)
        T(d, 1380, 'matemáticamente imposible', 58, fa(AM, ease((lt - 5) / 0.5)))
        fuente(d, 1480, 'Fuente: Ministerio de Sanidad (AEMPS, 2026)', lt, 5)
    elif i == 4:
        T(d, 270, 'LA PRUEBA', 110, AM, a)
        T(d, 380, 'EN ESPAÑA', 110, AM, a)
        for k in range(64):
            b = ease((lt - 0.5 - k * 0.04) / 0.2)
            if b > 0:
                x = 160 + (k % 8) * 100; y = 560 + (k // 8) * 70
                d.rounded_rectangle([x, y, x + 60, y + 52], 8, fill=fa((235, 235, 240), b))
                d.line([(x + 10, y + 16), (x + 50, y + 16)], fill=fa(GR, b), width=3)
                d.line([(x + 10, y + 30), (x + 42, y + 30)], fill=fa(GR, b), width=3)
        T(d, 1150, '64 revisiones sistemáticas', 66, fa(BL, ease((lt - 3.2) / 0.5)))
        T(d, 1250, 'publicadas desde 2009', 60, fa(BL2, ease((lt - 6.5) / 0.5)))
        T(d, 1360, 'AEMPS · abril de 2026', 56, fa(AM, ease((lt - 1.5) / 0.5)))
        fuente(d, 1480, 'Fuente: Ministerio de Sanidad · La Moncloa', lt, 4)
    elif i == 5:
        T(d, 270, 'RESULTADO:', 110, AM, a)
        T(d, 380, 'COMO UN PLACEBO', 96, AM, a)
        balance(d, 640, 0.0, 'homeo-\npatía', 'placebo', F(50), F(50), col=AM)
        T(d, 1060, 'en ninguna enfermedad', 60, fa(BL, ease((lt - 1.0) / 0.5)))
        T(d, 1140, 'estudiada lo supera', 60, fa(BL, ease((lt - 1.0) / 0.5)))
        b = ease((lt - 4.2) / 0.5)
        if b > 0:
            d.rounded_rectangle([90, 1240, 990, 1460], 30, fill=fa((35, 50, 95), b), outline=fa(RO, b), width=6)
            T(d, 1265, 'RIESGO: dejar o retrasar', 58, fa(RO, b))
            T(d, 1350, 'un tratamiento que funciona', 58, fa(BL, b))
        fuente(d, 1500, 'Fuente: Ministerio de Sanidad (AEMPS, 2026)', lt, 5.5)
    elif i == 6:
        T(d, 270, 'AUSTRALIA,', 110, AM, a)
        T(d, 380, 'LO MISMO EN 2015', 96, AM, a)
        chip(d, W / 2, 560, 'NHMRC: sin pruebas fiables', BL2, ease((lt - 0.4) / 0.4))
        T(d, 760, 'Habla siempre con tu médico', 54, fa(VE, ease((lt - 1.2) / 0.5)))
        fuente(d, 860, 'Fuente: NHMRC (vía Infobae) · OCU', lt, 1.5)
        cierre(d, lt, 3.3, y=1050)
