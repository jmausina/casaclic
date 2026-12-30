"""Carrusel de Instagram de Belleza Ancestral (1080x1350): fondo noche, texto grande, estilo «tuit».
Uso: python3 ig_ba/carrusel.py ig_ba/carruseles/<nombre>.json  -> ig_ba/carruseles/<nombre>/NN.jpg"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
G = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts") + "/"
def F(n, s): return ImageFont.truetype(G + n, s)
NOCHE, LINO, AZ, SAL, BL = (34, 48, 79), (237, 238, 232), (217, 162, 27), (95, 127, 106), (251, 251, 248)
W, H = 1080, 1350
def wrap(d, t, f, w):
    out, l = [], ""
    for p in t.split():
        x = (l + " " + p).strip()
        if d.textlength(x, font=f) <= w: l = x
        else: out.append(l); l = p
    return out + [l] if l else out
src = sys.argv[1]; data = json.load(open(src))
out = src[:-5]; os.makedirs(out, exist_ok=True)
n = len(data["laminas"])
for i, lam in enumerate(data["laminas"], 1):
    im = Image.new("RGB", (W, H), NOCHE); d = ImageDraw.Draw(im)
    d.ellipse((90, 110, 190, 210), fill=AZ)
    d.text((140, 160), "BA", font=F("Poppins-Medium.ttf", 40), fill=NOCHE, anchor="mm")
    d.text((215, 122), "Belleza Ancestral", font=F("Poppins-Medium.ttf", 40), fill=BL)
    d.text((215, 172), "@bellezaancestralsana", font=F("Poppins-Regular.ttf", 30), fill=(170, 180, 200))
    y = 360
    if lam.get("etiqueta"):
        d.text((90, y), lam["etiqueta"], font=F("Poppins-Medium.ttf", 40), fill=AZ); y += 80
    ft = F("Lora-Variable.ttf", 92 if lam.get("grande") else 80)
    for l in wrap(d, lam["titulo"], ft, W - 180): d.text((90, y), l, font=ft, fill=BL); y += int(ft.size * 1.25)
    y += 30
    fb = F("Poppins-Regular.ttf", 50)
    for par in lam.get("texto", []):
        for l in wrap(d, par, fb, W - 180): d.text((90, y), l, font=fb, fill=LINO); y += 70
        y += 26
    if lam.get("remate"):
        y += 10; fr = F("Poppins-Medium.ttf", 50)
        for l in wrap(d, lam["remate"], fr, W - 180): d.text((90, y), l, font=fr, fill=AZ); y += 70
    assert y < H - 140, f"La lámina {i} no cabe ({y}px)"
    for k in range(n):
        x = W // 2 - (n - 1) * 15 + k * 30
        d.ellipse((x - 7, H - 87, x + 7, H - 73), fill=BL if k == i - 1 else (90, 105, 135))
    if i < n: d.text((W - 90, H - 80), "Desliza >", font=F("Poppins-Regular.ttf", 30), fill=(170, 180, 200), anchor="rm")
    im.save(f"{out}/{i:02d}.jpg", quality=92)
print(out, n)
