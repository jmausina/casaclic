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
MET = (170, 180, 200)
def antena(d, cx, by, s=1.0, a=1.0):
    top = by - 520 * s
    d.line([(cx - 120 * s, by), (cx, top)], fill=fa(MET, a), width=int(14 * s))
    d.line([(cx + 120 * s, by), (cx, top)], fill=fa(MET, a), width=int(14 * s))
    for k in range(1, 5):
        y = by - k * 110 * s; hw = 120 * s * (1 - k * 110 / 520)
        d.line([(cx - hw, y), (cx + hw, y)], fill=fa(MET, a), width=int(8 * s))
        if k < 4: d.line([(cx - hw, y), (cx + hw * 0.8, y - 110 * s)], fill=fa(MET, a), width=int(6 * s))
    d.rectangle([cx - 18 * s, top - 60 * s, cx + 18 * s, top + 20 * s], fill=fa(BL, a))
    return top - 20 * s
def ondas(d, cx, cy, lt, s=1.0, a=1.0):
    for k in range(3):
        r = (60 + 70 * k + 30 * (lt % 1)) * s
        for side in (-1, 1):
            st, en = (150, 210) if side < 0 else (-30, 30)
            d.arc([cx - r, cy - r, cx + r, cy + r], st, en, fill=fa(BL2, a), width=int(10 * s))
def virus(d, cx, cy, r, a=1.0, col=(120, 220, 140)):
    for k in range(10):
        an = k * math.pi / 5
        x2, y2 = cx + 1.45 * r * math.cos(an), cy + 1.45 * r * math.sin(an)
        d.line([(cx, cy), (x2, y2)], fill=fa(col, a), width=max(3, int(r / 6)))
        d.ellipse([x2 - r / 5, y2 - r / 5, x2 + r / 5, y2 + r / 5], fill=fa(col, a))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fa(col, a))
def llama(d, cx, by, s, lt, a=1.0):
    for k, (col, sc) in enumerate([((235, 90, 40), 1.0), ((255, 196, 61), 0.6)]):
        w = 90 * s * sc; h = (220 + 30 * math.sin(lt * 9 + k)) * s * sc
        d.polygon([(cx - w, by), (cx - w * 0.6, by - h * 0.5), (cx, by - h), (cx + w * 0.6, by - h * 0.5), (cx + w, by)], fill=fa(col, a))
def scene(i, lt, img, d):
    a = ease(lt / 0.5)
    if i == 0:
        T(d, 290, '¿LAS ANTENAS 5G', 100, AM, a)
        T(d, 400, 'NOS ENFERMAN?', 100, AM, a)
        tp = antena(d, 400, 1450, 1.2)
        ondas(d, 400, tp, lt, 1.2)
        b = ease((lt - 1) / 0.5)
        virus(d, 800, 900, 70, b)
        T(d, 1200, '', 10, BL)
        if b > 0: d.text((770, 1000), '?', font=F(120), fill=fa(AM, b))
    elif i == 1:
        T(d, 290, 'EN PLENA', 110, AM, a)
        T(d, 400, 'PANDEMIA', 110, AM, a)
        b = ease((lt - 0.5) / 0.5)
        antena(d, 540, 1300, 1.1, b)
        llama(d, 540, 1300, 1.6, lt, ease((lt - 1.5) / 0.6))
        T(d, 1380, 'antenas dañadas o quemadas', 60, fa(BL, ease((lt - 2.5) / 0.5)))
        T(d, 1470, 'en varios países de Europa', 60, fa(BL, ease((lt - 2.5) / 0.5)))
        T(d, 1570, 'Fuente: Noticias ONU (2020)', 42, fa(GR, ease((lt - 4) / 0.5)), b=False)
    elif i == 2:
        T(d, 290, 'LA OMS', 120, AM, a)
        T(d, 410, 'LO DEJÓ CLARO', 96, AM, a)
        tp = antena(d, 230, 1200, 0.8)
        ondas(d, 230, tp, lt, 0.9)
        b = ease((lt - 1.2) / 0.5)
        virus(d, 800, 850, 60, b)
        if b > 0:
            d.ellipse([680, 730, 920, 970], outline=fa(RO, b), width=14)
            d.line([(705, 945), (895, 755)], fill=fa(RO, b), width=14)
        T(d, 1300, 'Los virus NO viajan', 72, fa(BL, ease((lt - 2.5) / 0.5)))
        T(d, 1400, 'por ondas de radio', 72, fa(BL, ease((lt - 2.5) / 0.5)))
        T(d, 1500, 'ni por redes móviles', 72, fa(BL, ease((lt - 3.2) / 0.5)))
    elif i == 3:
        T(d, 290, 'LA PRUEBA', 120, AM, a)
        for k in range(6):
            x = 230 + (k % 3) * 310; y = 650 + (k // 3) * 380
            b = ease((lt - 0.4 - k * 0.3) / 0.4)
            if b > 0:
                d.rounded_rectangle([x - 130, y - 130, x + 130, y + 130], 30, fill=fa((35, 50, 95), b), outline=fa(GR, b), width=4)
                virus(d, x, y - 20, 45, b)
                t = 'sin 5G'
                d.text((x - d.textlength(t, font=F(44)) / 2, y + 70), t, font=F(44), fill=fa(AM, b))
        T(d, 1400, 'la covid llegó igual', 72, fa(BL, ease((lt - 2.5) / 0.5)))
        T(d, 1500, 'Fuente: OMS (vía Noticias ONU)', 42, fa(GR, ease((lt - 3.5) / 0.5)), b=False)
    elif i == 4:
        T(d, 290, 'RADIACIÓN', 110, AM, a)
        T(d, 400, 'NO IONIZANTE', 110, AM, a)
        labs = ['radio', 'luz', 'UV', 'rayos X', 'gamma']
        cols = [(80, 160, 255), (120, 220, 140), (190, 120, 255), (255, 140, 60), (235, 64, 64)]
        for k, (s, c) in enumerate(zip(labs, cols)):
            b = ease((lt - 0.4 - k * 0.25) / 0.4)
            x0 = 70 + k * 190
            d.rectangle([x0, 700, x0 + 180, 820], fill=fa(c, b))
            f = F(40); w = d.textlength(s, font=f)
            d.text((x0 + 90 - w / 2, 740), s, font=f, fill=fa((20, 25, 45), b))
        c = ease((lt - 2.0) / 0.5)
        arrow(d, 160, 1000, 160, 840, fa(AM, c))
        d.text((90, 1020), '5G', font=F(80), fill=fa(AM, c))
        d.line([(640, 600), (640, 840)], fill=fa(BL, c), width=8)
        d.text((180, 610), 'no ionizante', font=F(44), fill=fa(BL, c))
        d.text((690, 610), 'ionizante', font=F(44), fill=fa(BL, c))
        T(d, 1250, 'sin energía suficiente', 68, fa(VE, ease((lt - 5) / 0.5)))
        T(d, 1340, 'para dañar el ADN', 68, fa(VE, ease((lt - 5) / 0.5)))
        T(d, 1460, 'Fuente: Gobierno del Reino Unido (UKHSA)', 40, fa(GR, ease((lt - 6.5) / 0.5)), b=False)
    elif i == 5:
        T(d, 290, 'LA QUE SÍ', 110, AM, a)
        T(d, 400, 'ROMPE MOLÉCULAS', 96, AM, a)
        for k, (s, c) in enumerate([('rayos X', (255, 140, 60)), ('rayos gamma', (235, 64, 64))]):
            b = ease((lt - 0.6 - k * 0.8) / 0.5)
            chip(d, W / 2, 620 + k * 170, s, c, b, n=70)
        e = ease((lt - 2.2) / 0.6)
        for k in range(14):
            y = 1050 + k * 30
            if k in (6, 7) and e > 0.5: continue
            x1 = W / 2 + 140 * math.sin(k * 0.7); x2 = W / 2 - 140 * math.sin(k * 0.7)
            d.line([(x1, y), (x2, y)], fill=fa(GR, e), width=6)
            d.ellipse([x1 - 14, y - 14, x1 + 14, y + 14], fill=fa(BL2, e)); d.ellipse([x2 - 14, y - 14, x2 + 14, y + 14], fill=fa(RO, e))
        T(d, 1530, 'Fuente: OMS (vía Chequeado)', 42, fa(GR, ease((lt - 3) / 0.5)), b=False)
    elif i == 6:
        T(d, 320, 'UNA ANTENA', 100, BL, a)
        T(d, 430, 'NO CONTAGIA', 100, VE, ease((lt - 0.6) / 0.5))
        T(d, 540, 'VIRUS', 100, VE, ease((lt - 0.6) / 0.5))
        tp = antena(d, W / 2, 1230, 0.7, ease((lt - 0.3) / 0.5))
        ondas(d, W / 2, tp, lt, 0.7, ease((lt - 0.3) / 0.5))
        cierre(d, lt, 2.4, y=1320)
