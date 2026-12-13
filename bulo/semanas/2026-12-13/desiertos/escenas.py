# utilidades comunes (se pegan al principio de cada escenas.py)
GR = (200, 210, 235)
def T(d, y, s, n, col, a=1.0, b=True, maxw=960):
    f = F(n, b)
    while d.textlength(s, font=f) > maxw and n > 20:
        n -= 4; f = F(n, b)
    ctext(d, y, s, f, col, a)
def fa(col, a): return tuple(int(v * max(0, min(1, a))) for v in col)
def cierre(d, lt, t0, y=1420):
    c = ease((lt - t0) / 0.5)
    if c > 0:
        d.rounded_rectangle([140, y, 940, y + 190], 40, fill=fa(RO, c))
        T(d, y + 48, '¿Y TÚ QUÉ CREES?', 76, fa(BL, c))
import random
ARE, MAR, ROC = (226, 186, 110), (120, 85, 50), (130, 135, 150)
def dunas(d, y0, a=1.0, y1=1690):
    pts = [(0, y1)] + [(x, y0 + 40 * math.sin(x / 140) + 25 * math.sin(x / 57)) for x in range(0, W + 20, 20)] + [(W, y1)]
    d.polygon(pts, fill=fa(ARE, a))
def grano_angular(d, cx, cy, r, col, seed=3):
    rnd = random.Random(seed); pts = []
    for k in range(7):
        an = k * 2 * math.pi / 7 + rnd.uniform(-0.3, 0.3); rr = r * rnd.uniform(0.6, 1.1)
        pts.append((cx + rr * math.cos(an), cy + rr * math.sin(an)))
    d.polygon(pts, fill=col, outline=BL, width=5)
def scene(i, lt, img, d):
    a = ease(lt / 0.5)
    if i == 0:
        T(d, 290, '¿DESIERTOS HECHOS', 92, AM, a)
        T(d, 400, 'DE ÁRBOLES?', 110, AM, a)
        b = ease((lt - 0.6) / 1.2)
        h = int(560 * b)
        d.rectangle([380, 1330 - h, 700, 1330], fill=MAR)
        for x in range(400, 700, 45): d.line([(x, 1330 - h), (x, 1330)], fill=(95, 65, 40), width=6)
        if b > 0.95: d.ellipse([380, 1330 - h - 30, 700, 1330 - h + 30], fill=(160, 120, 80))
        dunas(d, 1330)
        T(d, 1440, 'árboles de silicio', 62, (70, 45, 20), ease((lt - 2) / 0.5))
        T(d, 1520, 'de kilómetros de altura', 52, (95, 65, 40), ease((lt - 2.3) / 0.5), b=False)
    elif i == 1:
        T(d, 290, 'LO QUE DICE', 100, AM, a)
        T(d, 400, 'EL VÍDEO', 100, AM, a)
        b = ease((lt - 0.8) / 0.5)
        d.rounded_rectangle([110, 640, 470, 820], 30, fill=fa(MAR, b))
        T(d, 0 + 690, '', 10, BL)
        d.text((150, 690), 'ÁRBOL', font=F(80), fill=fa(BL, b))
        arrow(d, 500, 730, 610, 730, fa(AM, ease((lt - 1.5) / 0.4)))
        c = ease((lt - 2.0) / 0.5)
        d.rounded_rectangle([630, 640, 980, 820], 30, fill=fa(ARE, c))
        d.text((665, 690), 'ARENA', font=F(80), fill=fa((60, 40, 20), c))
        e = ease((lt - 4.0) / 0.5)
        for k in range(5):
            grano_angular(d, 230 + k * 155, 1060, 55, fa((220, 220, 230), e), seed=k + 1)
        T(d, 1180, 'granos con aristas', 64, fa(BL, e))
        T(d, 1270, '= ¿triturados hace poco?', 58, fa(GR, e), b=False)
    elif i == 2:
        T(d, 290, 'EL CUARZO VIENE', 96, AM, a)
        T(d, 400, 'DE LAS ROCAS', 96, AM, a)
        dunas(d, 1130, 1, y1=1250)
        b = ease((lt - 3.0) / 2.0)
        rnd = random.Random(7)
        base = [(330, 1090), (420, 700), (640, 650), (760, 820), (740, 1090)]
        if b <= 0:
            d.polygon(base, fill=ROC, outline=BL, width=5)
            for k in range(40):
                x, y = rnd.uniform(420, 710), rnd.uniform(770, 1050)
                d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(245, 245, 250))
        else:
            for k in range(40):
                x0, y0 = rnd.uniform(330, 760), rnd.uniform(680, 1060)
                x = x0 + (rnd.uniform(-250, 250)) * b
                y = y0 + (1130 - y0) * b
                r = 16 * (1 - 0.4 * b)
                d.ellipse([x - r, y - r, x + r, y + r], fill=(245, 240, 228) if k % 3 else ROC)
        c = ease((lt - 1.0) / 0.5)
        for k in range(5):
            x0 = 120 + k * 40; arrow(d, x0, 560 + k * 30, x0 + 110, 600 + k * 30, fa(BL2, c), w=8)
        T(d, 1330, 'agua + viento + tiempo', 62, fa(BL, c))
        T(d, 1430, 'el cuarzo resiste', 58, fa(VE, ease((lt - 5.0) / 0.5)))
        T(d, 1510, 'y queda como arena', 58, fa(VE, ease((lt - 5.0) / 0.5)))
    elif i == 3:
        T(d, 290, 'ARENA DEL', 100, AM, a)
        T(d, 400, 'DESIERTO', 100, AM, a)
        b = ease((lt - 0.5) / 0.5)
        grano_angular(d, 290, 800, 150, fa((210, 210, 220), b))
        T(d, 0, '', 10, BL)
        d.text((150, 990), 'lo que dice', font=F(50, False), fill=fa(GR, b))
        d.text((170, 1050), 'el vídeo', font=F(50, False), fill=fa(GR, b))
        c = ease((lt - 2.0) / 0.6)
        d.ellipse([640, 660, 920, 930], fill=fa((235, 222, 195), c), outline=fa(BL, c), width=5)
        for k in range(30):
            rnd = random.Random(k); x, y = rnd.uniform(680, 880), rnd.uniform(700, 890)
            d.point((x, y), fill=fa((200, 185, 160), c))
        d.text((640, 990), 'lo que se ve', font=F(50, False), fill=fa(GR, c))
        T(d, 1180, 'redondeados y mates', 70, fa(BL, ease((lt - 3.0) / 0.5)))
        T(d, 1270, 'por los choques con el viento', 54, fa(GR, ease((lt - 3.3) / 0.5)), b=False)
        stamp(img, 'REDONDOS', VE, (lt - 4.5) / 0.6, y=1500, rot=6)
    elif i == 4:
        T(d, 290, '¿TODO ES', 100, AM, a)
        T(d, 400, 'ARENA?', 100, AM, a)
        b = ease((lt - 0.8) / 1.5)
        cx, cy, r = W / 2, 860, 280
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(110, 115, 130))
        d.pieslice([cx - r, cy - r, cx + r, cy + r], -90, -90 + 72 * b, fill=ARE)
        if b > 0.9:
            d.text((cx + 70, cy - 210), '20 %', font=F(64), fill=(60, 40, 20))
        c = ease((lt - 3.0) / 0.5)
        d.rounded_rectangle([120, 1200, 160, 1240], 8, fill=fa(ARE, c)); d.text((185, 1185), 'dunas: solo un 20 %', font=F(56), fill=fa(BL, c))
        d.rounded_rectangle([120, 1300, 160, 1340], 8, fill=fa((110, 115, 130), c)); d.text((185, 1285), 'resto: roca y grava', font=F(56), fill=fa(BL, c))
    elif i == 5:
        T(d, 290, '¿Y LOS', 100, AM, a)
        T(d, 400, 'ÁRBOLES?', 100, AM, a)
        for k, s in enumerate(['raíces', 'anillos', 'corteza']):
            c = ease((lt - 0.8 - k * 1.0) / 0.5)
            y = 640 + k * 190
            d.rounded_rectangle([170, y, 910, y + 150], 30, fill=fa((35, 50, 95), c), outline=fa(RO, c), width=6)
            d.text((230, y + 35), s, font=F(70), fill=fa(BL, c))
            d.line([(790, y + 40), (860, y + 110)], fill=fa(RO, c), width=14)
            d.line([(860, y + 40), (790, y + 110)], fill=fa(RO, c), width=14)
        stamp(img, 'NI RASTRO', RO, (lt - 4.5) / 0.6, y=1400)
    elif i == 6:
        T(d, 300, 'ROCA + AGUA', 96, BL, a)
        T(d, 410, '+ VIENTO', 96, BL, a)
        T(d, 560, '+ MUCHÍSIMO TIEMPO', 76, BL2, ease((lt - 1.2) / 0.5))
        T(d, 720, '= ARENA', 120, VE, ease((lt - 2.4) / 0.5))
        T(d, 900, 'no una tala', 80, RO, ease((lt - 3.4) / 0.5))
        dunas(d, 1560, 1)
        cierre(d, lt, 4.8, y=1150)
