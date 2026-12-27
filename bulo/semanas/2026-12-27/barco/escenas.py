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
def barco(d, x, yb, s=1.0, a=1.0):
    # yb = línea de flotación
    c = lambda col: fa(col, a)
    d.polygon([(x - 150 * s, yb - 60 * s), (x + 170 * s, yb - 60 * s), (x + 120 * s, yb), (x - 120 * s, yb)], fill=c((200, 70, 60)))
    d.rectangle([x - 70 * s, yb - 120 * s, x + 60 * s, yb - 60 * s], fill=c((235, 235, 240)))
    d.rectangle([x - 50 * s, yb - 105 * s, x - 25 * s, yb - 80 * s], fill=c(MARO))
    d.rectangle([x + 5 * s, yb - 105 * s, x + 30 * s, yb - 80 * s], fill=c(MARO))
    d.line([(x, yb - 120 * s), (x, yb - 300 * s)], fill=c((235, 235, 240)), width=max(2, int(8 * s)))
    d.polygon([(x, yb - 300 * s), (x + 70 * s, yb - 280 * s), (x, yb - 260 * s)], fill=c(AM))
def mar(d, y, a=1.0, x0=0, x1=W, y1=1680):
    d.rectangle([x0, y, x1, y1], fill=fa(MAR, a))
    d.line([(x0, y), (x1, y)], fill=fa(BL2, a), width=4)
def scene(i, lt, img, d):
    a = ease(lt / 0.5)
    if i == 0:
        T(d, 270, '¿POR QUÉ EL BARCO', 96, AM, a)
        T(d, 380, 'SE ESCONDE', 110, AM, a)
        T(d, 500, 'POR ABAJO?', 110, AM, a)
        bajada = 120 * ease((lt - 0.8) / 2.5)
        barco(d, W / 2, 1150 + bajada, 1.4, a)
        mar(d, 1150, a)
        T(d, 1350, '¿curvatura o ilusión?', 60, fa(BL, ease((lt - 1.5) / 0.5)))
    elif i == 1:
        T(d, 270, 'SI EL MAR', 110, AM, a)
        T(d, 380, 'FUERA PLANO…', 110, AM, a)
        p = ease((lt - 0.8) / 4.5)
        s = 1.3 * (1 - p) + 0.06 * p
        mar(d, 1100, a)
        barco(d, W / 2, 1100, s, a)
        T(d, 1300, 'solo se haría pequeño', 64, fa(BL, ease((lt - 1.5) / 0.5)))
        T(d, 1400, 'hasta ser un punto', 64, fa(BL, ease((lt - 3.5) / 0.5)))
    elif i == 2:
        T(d, 270, 'PERO SE HUNDE', 100, AM, a)
        T(d, 380, 'TRAS EL HORIZONTE', 92, AM, a)
        p = ease((lt - 0.6) / 4.5)
        barco(d, W / 2, 1050 + 330 * p, 1.1, a)
        mar(d, 1050, a)
        T(d, 1180, 'primero el casco', 62, fa(BL, ease((lt - 1.4) / 0.5)))
        T(d, 1280, 'al final, el mástil', 62, fa(AM, ease((lt - 3.8) / 0.5)))
        fuente(d, 1500, 'Fuente: LibreTexts (CK-12) · Star Walk', lt, 4.5)
    elif i == 3:
        T(d, 270, 'ES LA', 100, AM, a)
        T(d, 380, 'CURVATURA', 120, AM, a)
        cx, cy, R = W / 2, 2350, 1500
        d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=fa(MAR, a), outline=fa(BL2, a), width=6)
        top = cy - R
        # persona en la orilla (izquierda)
        px = 260; py = cy - math.sqrt(R * R - (px - cx) ** 2)
        d.ellipse([px - 18, py - 120, px + 18, py - 84], fill=fa(BL, a))
        d.line([(px, py - 84), (px, py - 10)], fill=fa(BL, a), width=10)
        b = ease((lt - 1.2) / 0.8)
        if b > 0:
            hx = cx; hy = top
            d.line([(px, py - 100), (px + (hx + 250 - px) * b, py - 100 + (hy - 4 - py + 100) * b * (hx + 250 - px) / (hx - px))], fill=fa(AM, b), width=6)
            d.ellipse([hx - 14, hy - 14, hx + 14, hy + 14], fill=fa(AM, b))
        c = ease((lt - 2.4) / 0.5)
        if c > 0:
            T(d, 640, 'horizonte a ≈ 5 km', 72, fa(BL, c))
            barco(d, 880, top + 95, 0.75, c)
            d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=fa(BL2, c), width=6)
            T(d, 1300, 'lo de detrás, tapado', 64, fa(AM, ease((lt - 5) / 0.5)))
        # tapar el barco con el mar (curva)
        if c > 0:
            ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
            od.ellipse([cx - R, cy - R, cx + R, cy + R], fill=MAR + (255,))
            img.paste(ov, (0, 0), ov)
            d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=fa(BL2, a), width=6)
            d.ellipse([px - 18, py - 120, px + 18, py - 84], fill=fa(BL, a))
            d.line([(px, py - 84), (px, py - 10)], fill=fa(BL, a), width=10)
            T(d, 1300, 'lo de detrás, tapado', 64, fa(AM, ease((lt - 5) / 0.5)))
        img.paste(BG.crop((0, 1690, W, H)), (0, 1690))
        ctext(d, 1730, 'Ciencia y Porqués', F(44), (200, 210, 235))
        fuente(d, 1500, 'Fuente: Baleària («¿Hasta dónde vemos el horizonte?»)', lt, 3)
    elif i == 4:
        T(d, 270, 'MÁS ALTO,', 110, AM, a)
        T(d, 380, 'MÁS LEJOS', 110, AM, a)
        mar(d, 1250, a)
        for k, (h, txt, col, x) in enumerate([(60, '4 m: 7 km', BL, 300), (420, '125 m: 40 km', VE, 760)]):
            b = ease((lt - 0.8 - k * 2.0) / 0.6)
            if b > 0:
                d.rectangle([x - 40, 1250 - h * b, x + 40, 1250], fill=fa((150, 160, 190), b))
                d.polygon([(x - 60, 1250 - h * b), (x + 60, 1250 - h * b), (x, 1250 - h * b - 50)], fill=fa(RO, b))
                chip(d, x, 1320 + k * 130, txt, col, b, n=56)
        fuente(d, 1600, 'Fuente: Rev. Bras. Ens. Fís. (Cyrulies, 2025)', lt, 4)
    elif i == 5:
        T(d, 270, '¿Y LOS', 110, AM, a)
        T(d, 380, 'ESPEJISMOS?', 110, AM, a)
        for k in range(4):
            col = (90, 130, 200) if k % 2 else (200, 120, 90)
            yy = 530 + k * 62
            d.rounded_rectangle([90, yy, 990, yy + 50], 25, fill=fa(col, a * 0.6))
        T(d, 536, 'aire frío', 40, fa(BL, a), b=False)
        T(d, 660, 'aire caliente', 40, fa(BL, a), b=False)
        mar(d, 1200, a)
        fl = 60 * ease((lt - 1) / 1.5) + 10 * math.sin(lt * 2)
        barco(d, W / 2, 1190 - fl, 0.8, a)
        T(d, 1280, 'Fata Morgana', 76, fa(BL2, ease((lt - 2.5) / 0.5)))
        if lt < 5.4:
            T(d, 1380, 'la luz se dobla', 60, fa(BL, ease((lt - 3.2) / 0.5)))
        stamp(img, 'EXCEPCIÓN', AM, max(0, (lt - 5.5) / 0.8), y=1550)
        fuente(d, 790, 'Fuente: Meteored', lt, 4)
    elif i == 6:
        T(d, 270, 'LA SOMBRA', 110, AM, a)
        T(d, 380, 'ES REDONDA', 110, AM, a)
        cx, cy, r = W / 2, 820, 230
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fa((220, 220, 210), a))
        b = ease((lt - 0.6) / 2.0)
        sx = cx - 2 * r + b * r * 1.2
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        od.ellipse([sx - 1.6 * r, cy - 1.6 * r, sx + 1.6 * r, cy + 1.6 * r], fill=(60, 20, 20, 200))
        m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
        img.paste(ov, (0, 0), Image.composite(ov, Image.new('RGBA', (W, H), (0, 0, 0, 0)), m))
        T(d, 1100, 'eclipse de Luna', 64, fa(BL, ease((lt - 1.5) / 0.5)))
        fuente(d, 1200, 'Fuente: Star Walk · LibreTexts', lt, 2.5)
        cierre(d, lt, 4.2, y=1340)
