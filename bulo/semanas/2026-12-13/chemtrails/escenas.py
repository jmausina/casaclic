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
CIE = (90, 150, 220)
def avion(d, x, y, s=1.0, col=BL):
    d.rounded_rectangle([x - 110 * s, y - 16 * s, x + 110 * s, y + 16 * s], int(16 * s), fill=col)
    d.polygon([(x - 10 * s, y), (x + 40 * s, y), (x - 40 * s, y - 95 * s), (x - 70 * s, y - 95 * s)], fill=col)
    d.polygon([(x - 10 * s, y), (x + 40 * s, y), (x - 40 * s, y + 95 * s), (x - 70 * s, y + 95 * s)], fill=col)
    d.polygon([(x - 100 * s, y), (x - 70 * s, y), (x - 110 * s, y - 50 * s), (x - 125 * s, y - 50 * s)], fill=col)
def estela(d, x0, x1, y, w, col=(235, 240, 250)):
    if x1 > x0: d.rounded_rectangle([x0, y - w / 2, x1, y + w / 2], int(w / 2), fill=col)
def cristal(d, cx, cy, r, col):
    for k in range(3):
        an = k * math.pi / 3
        d.line([(cx - r * math.cos(an), cy - r * math.sin(an)), (cx + r * math.cos(an), cy + r * math.sin(an))], fill=col, width=5)
def scene(i, lt, img, d):
    a = ease(lt / 0.5)
    if i == 0:
        T(d, 290, '¿QUÍMICOS', 110, AM, a)
        T(d, 410, 'EN EL CIELO?', 110, AM, a)
        d.rounded_rectangle([60, 620, 1020, 1300], 40, fill=CIE)
        x = 140 + 760 * ease(lt / 4.5)
        estela(d, 90, x - 120, 960, 26)
        avion(d, x, 960, 0.9)
        T(d, 1380, 'esas rayas blancas…', 62, fa(BL, ease((lt - 1.5) / 0.5)))
    elif i == 1:
        T(d, 290, 'LA TEORÍA DE LOS', 84, AM, a)
        T(d, 400, '«CHEMTRAILS»', 110, AM, a)
        b = ease((lt - 0.6) / 0.5)
        for k in range(3):
            x, y = 200 + k * 340, 760
            d.rounded_rectangle([x - 130, y - 200, x + 130, y + 260], 30, fill=fa((35, 50, 95), b), outline=fa(BL2, b), width=6)
            d.ellipse([x - 50, y - 150, x + 50, y - 50], fill=fa(GR, b))
            d.rounded_rectangle([x - 90, y - 20, x + 90, y + 40], 14, fill=fa(GR, b))
            d.rounded_rectangle([x - 90, y + 80, x + 40, y + 120], 14, fill=fa(GR, b))
        T(d, 1150, 'muy compartida', 70, fa(BL, ease((lt - 1.5) / 0.5)))
        T(d, 1250, 'en redes sociales', 70, fa(BL, ease((lt - 1.5) / 0.5)))
    elif i == 2:
        T(d, 290, 'VAPOR + FRÍO', 104, AM, a)
        T(d, 400, '= HIELO', 104, AM, a)
        d.rounded_rectangle([60, 600, 1020, 1100], 40, fill=CIE)
        b = ease((lt - 0.3) / 3)
        x = 820
        for k in range(14):
            xx = x - 140 - k * 45
            if xx < 90: break
            c = ease((lt - 1 - k * 0.12) / 0.4)
            d.ellipse([xx - 12, 850 - 12 - k, xx + 12, 850 + 12 + k], fill=fa((200, 215, 235), c))
        avion(d, x, 850, 0.9)
        d.rounded_rectangle([140, 640, 210, 1060], 30, fill=(240, 240, 250))
        d.rounded_rectangle([158, 860, 192, 1040], 14, fill=BL2)
        e = ease((lt - 3) / 0.5)
        if e > 0:
            d.rounded_rectangle([240, 930, 640, 1080], 24, fill=(25, 40, 85))
            d.text((270, 935), '−35 °C', font=F(70), fill=fa(BL2, e))
            d.text((270, 1015), 'o más frío', font=F(46, False), fill=fa(BL, e))
        c = ease((lt - 5.0) / 0.5)
        for k in range(5): cristal(d, 220 + k * 160, 1200, 40, fa(BL, c))
        T(d, 1290, 'vapor de agua del motor', 58, fa(BL, ease((lt - 1.2) / 0.5)))
        T(d, 1380, 'que se congela en el aire', 58, fa(BL, ease((lt - 6.0) / 0.5)))
    elif i == 3:
        T(d, 290, '¿POR QUÉ UNAS', 96, AM, a)
        T(d, 400, 'DURAN MÁS?', 96, AM, a)
        for k, (tit, larga) in enumerate([('AIRE SECO', False), ('AIRE MUY HÚMEDO', True)]):
            y = 600 + k * 450
            b = ease((lt - 0.5 - k * 3) / 0.5)
            d.rounded_rectangle([60, y, 1020, y + 380], 34, fill=fa(CIE, b))
            d.text((100, y + 25), tit, font=F(56), fill=fa(BL, b))
            if b > 0:
                if larga:
                    estela(d, 100, 860, y + 230, 90 * ease((lt - 3.5) / 3) + 26, (235, 240, 250))
                    avion(d, 900, y + 230, 0.6)
                    d.text((620, y + 300), 'horas', font=F(46), fill=(40, 60, 110))
                else:
                    estela(d, 640, 860, y + 230, 22)
                    avion(d, 900, y + 230, 0.6)
                    d.text((100, y + 290), 'desaparece enseguida', font=F(44, False), fill=fa(BL, b))
        T(d, 1500, 'Fuente: AEMET', 50, fa(GR, ease((lt - 6) / 0.5)), b=False)
    elif i == 4:
        T(d, 290, 'NO ES', 110, AM, a)
        T(d, 410, 'NADA NUEVO', 110, AM, a)
        d.line([(180, 640), (180, 1300)], fill=GR, width=10)
        for k, (yr, t1, t2) in enumerate([('FIN DE LA', '1.ª Guerra Mundial', 'ya se veían'), ('2017', 'la OMM les da', 'nombre de nube')]):
            b = ease((lt - 0.6 - k * 4.0) / 0.5)
            y = 660 + k * 360
            d.ellipse([155, y + 10, 205, y + 60], fill=fa(AM, b))
            d.text((250, y - 10), yr, font=F(74), fill=fa(AM, b))
            d.text((250, y + 85), t1, font=F(58), fill=fa(BL, b))
            d.text((250, y + 160), t2, font=F(52, False), fill=fa(GR, b))
        c = ease((lt - 6.5) / 0.5)
        if c > 0: d.rounded_rectangle([120, 1380, 960, 1540], 34, fill=fa((35, 50, 95), c), outline=fa(VE, c), width=6)
        T(d, 1420, '«cirrus homogenitus»', 66, fa(VE, c))
    elif i == 5:
        T(d, 290, 'ESTUDIO', 104, AM, a)
        T(d, 400, 'DE 2016', 104, AM, a)
        for k in range(77):
            r, c_ = divmod(k, 11)
            b = ease((lt - 0.5 - k * 0.04) / 0.3)
            x, y = 130 + c_ * 82, 600 + r * 82
            col = VE if k < 76 else (150, 150, 160)
            d.ellipse([x - 30, y - 30, x + 30, y + 30], fill=fa(col, b))
        T(d, 1230, '76 de 77 expertos', 80, fa(VE, ease((lt - 4) / 0.5)))
        T(d, 1340, 'no hallaron pruebas', 64, fa(BL, ease((lt - 5) / 0.5)))
        T(d, 1420, 'de un programa secreto', 64, fa(BL, ease((lt - 5) / 0.5)))
    elif i == 6:
        T(d, 290, 'LA AEMET', 100, AM, a)
        T(d, 400, 'RESPONDIÓ', 100, AM, a)
        b = ease((lt - 0.4) / 0.5)
        d.rounded_rectangle([90, 600, 990, 1000], 50, fill=fa(BL, b))
        d.polygon([(220, 1000), (320, 1000), (200, 1090)], fill=fa(BL, b))
        T(d, 650, '«Lamentamos', 72, fa((30, 40, 80), b))
        T(d, 750, 'decepcionarte,', 72, fa((30, 40, 80), b))
        T(d, 860, 'pero es agua»', 80, fa((30, 60, 150), ease((lt - 2) / 0.5)))
        cierre(d, lt, 4.5, y=1250)
