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
PK, PKO = (232, 150, 170), (180, 100, 125)
ZON = [(-0.5, -0.2), (-0.15, -0.45), (0.25, -0.35), (0.5, 0.0), (0.2, 0.25), (-0.25, 0.2), (-0.55, 0.15), (0.0, -0.05)]
def cerebro(d, cx, cy, s, lit=None, a=1.0, col=AM):
    w, h = 300 * s, 220 * s
    d.ellipse([cx - w, cy - h, cx + w, cy + h], fill=fa(PK, a), outline=fa(PKO, a), width=int(8 * s))
    d.line([(cx, cy - h + 10), (cx, cy + h - 20)], fill=fa(PKO, a), width=int(7 * s))
    for k in range(-2, 3):
        for side in (-1, 1):
            x0 = cx + side * (60 + abs(k) * 20) * s
            d.arc([x0 - 90 * s, cy + k * 70 * s - 40 * s, x0 + 90 * s, cy + k * 70 * s + 40 * s], 200 if side < 0 else -20, 340 if side < 0 else 160, fill=fa(PKO, a), width=int(7 * s))
    if lit:
        for k, (zx, zy) in enumerate(ZON):
            v = lit[k] if k < len(lit) else 0
            if v > 0:
                r = 55 * s
                x, y = cx + zx * w, cy + zy * h * 1.4
                d.ellipse([x - r, y - r, x + r, y + r], fill=fa(col, v * a))
def scene(i, lt, img, d):
    a = ease(lt / 0.5)
    if i == 0:
        T(d, 290, '¿SOLO USAMOS', 100, AM, a)
        T(d, 400, 'EL 10 %', 120, AM, a)
        T(d, 530, 'DEL CEREBRO?', 100, AM, a)
        cerebro(d, W / 2, 1050, 1.3, lit=[ease((lt - 1) / 0.5)])
    elif i == 1:
        T(d, 290, 'LO HAS OÍDO', 100, AM, a)
        T(d, 400, 'MIL VECES', 100, AM, a)
        for k, s in enumerate(['anuncios', 'libros', 'la película «Lucy»']):
            chip(d, W / 2, 600 + k * 150, s, BL2, ease((lt - 0.5 - k * 0.6) / 0.4))
        b = ease((lt - 3.8) / 0.5)
        if b > 0:
            d.rounded_rectangle([110, 1110, 970, 1380], 30, fill=(35, 50, 95), outline=fa(RO, b), width=6)
            T(d, 1140, '¿Lo dijo Einstein?', 64, fa(BL, b))
            T(d, 1250, 'Ni un solo registro', 72, fa(RO, b))
    elif i == 2:
        T(d, 290, 'PEQUEÑO', 110, AM, a)
        T(d, 400, 'PERO CARO', 110, AM, a)
        ang = 0.25 * ease((lt - 2.5) / 1.2)
        balance(d, 780, ang, '2 %\ndel peso', '20 %\nde energía', F(54), F(54), col=AM)
        T(d, 1480, 'Fuente: The Conversation · ABC Color', 42, fa(GR, ease((lt - 4) / 0.5)), b=False)
    elif i == 3:
        T(d, 290, '¿EL 90 %', 110, AM, a)
        T(d, 400, 'APAGADO?', 110, AM, a)
        cerebro(d, W / 2, 900, 1.2, lit=[1], col=AM)
        b = ease((lt - 0.6) / 0.5)
        if b > 0:
            ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
            od.ellipse([W / 2 - 360, 900 - 264, W / 2 + 360, 900 + 264], fill=(10, 15, 35, int(150 * b)))
            img.paste(ov, (0, 0), ov)
            d.ellipse([W / 2 - 0.5 * 360 - 66, 900 - 0.2 * 264 * 1.4 - 66, W / 2 - 0.5 * 360 + 66, 900 - 0.2 * 264 * 1.4 + 66], fill=AM)
        stamp(img, 'NO TIENE SENTIDO', RO, max(0, (lt - 2.2) / 0.8), y=1400)
    elif i == 4:
        T(d, 290, 'TODO EL CEREBRO', 96, AM, a)
        T(d, 400, 'SE ENCIENDE', 96, AM, a)
        lit = [0.8 + 0.2 * math.sin(lt * 3 + k * 1.3) for k in range(8)]
        cerebro(d, W / 2, 870, 1.2, lit=[v * ease((lt - 0.8) / 1) for v in lit], col=(255, 120, 60))
        T(d, 1230, 'resonancia magnética funcional', 56, fa(BL, ease((lt - 1.5) / 0.5)))
        T(d, 1320, 'incluso dormidos', 64, fa(VE, ease((lt - 4.5) / 0.5)))
        T(d, 1410, 'o sin pensar en nada', 64, fa(VE, ease((lt - 6.0) / 0.5)))
        T(d, 1530, 'Fuente: The Conversation · UOC', 42, fa(GR, ease((lt - 7) / 0.5)), b=False)
    elif i == 5:
        T(d, 290, 'UN DAÑO PEQUEÑO', 96, AM, a)
        T(d, 400, 'SE NOTA', 110, AM, a)
        cerebro(d, W / 2, 900, 1.1)
        labs = [('habla', 230, 640, -0.5, -0.2), ('memoria', 820, 640, 0.25, -0.35), ('vista', 850, 1180, 0.5, 0.0), ('movimiento', 260, 1180, -0.25, 0.2)]
        for k, (s, x, y, zx, zy) in enumerate(labs):
            b = ease((lt - 1.2 - k * 0.9) / 0.4)
            if b > 0:
                px, py = W / 2 + zx * 330, 900 + zy * 242 * 1.4
                d.ellipse([px - 30, py - 30, px + 30, py + 30], fill=fa(RO, b))
                d.line([(px, py), (x, y + 30)], fill=fa(RO, b), width=6)
                f = F(56); w = d.textlength(s, font=f)
                d.rounded_rectangle([x - w / 2 - 20, y, x + w / 2 + 20, y + 80], 20, fill=fa((35, 50, 95), b), outline=fa(RO, b), width=4)
                d.text((x - w / 2, y + 6), s, font=f, fill=fa(BL, b))
        T(d, 1400, 'Fuente: ABC Color (neurociencia)', 42, fa(GR, ease((lt - 4.5) / 0.5)), b=False)
    elif i == 6:
        T(d, 300, 'USAMOS EL', 100, BL, a)
        T(d, 410, '100 %', 150, VE, ease((lt - 0.5) / 0.5))
        cerebro(d, W / 2, 870, 0.95, lit=[ease((lt - 1) / 0.5)] * 8, col=VE)
        cierre(d, lt, 2.6, y=1200)
