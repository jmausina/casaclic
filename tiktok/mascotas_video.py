"""Free-369 Mascotas (@369jma): consejos útiles para perros y gatos que llevan a dos productos de afiliado de Hotmart
(recetas caseras y peluquería canina). 1 vídeo al día, alternando recetas y peluquería, como BORRADOR en TikTok.
Carteles dibujados (sin fotos: no hay fotos repetidas ni licencias). Voz Piper y música propia.
Uso: flujo mascotas-tiktok.yml. VIDEO=<id> elige uno; DRY_RUN=1 fabrica sin enviar y sin avanzar el turno."""
import os, subprocess, wave, json, sys, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
CREMA = (255, 243, 224); MARRON = (59, 31, 14); NARANJA = (255, 138, 61); VERDE = (62, 124, 90)
AZUL = (70, 140, 200); ROJO = (200, 50, 40); BLANCO = (255, 253, 249)
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
OUT = os.environ.get("OUT_DIR", "/tmp/mascotas")
os.makedirs(OUT, exist_ok=True)
VOZ = os.path.join(OUT, "voz.onnx")
_BASE = "https://huggingface.co/rhasspy/piper-voices/resolve/main/es/es_ES/sharvard/medium/es_ES-sharvard-medium.onnx"
if not os.path.exists(VOZ):
    urllib.request.urlretrieve(_BASE, VOZ); urllib.request.urlretrieve(_BASE + ".json", VOZ + ".json")
AQUI = os.path.dirname(os.path.abspath(__file__))
GUIONES = json.load(open(os.path.join(AQUI, "mascotas_guiones.json"), encoding="utf-8"))
POR_ID = {g["id"]: g for g in GUIONES}
ESTADO_F = os.path.join(AQUI, "mascotas_estado.json")
estado = json.load(open(ESTADO_F)) if os.path.exists(ESTADO_F) else {"hechos": {}, "usados": []}
HOY = datetime.now(ZoneInfo("Europe/Madrid")).strftime("%Y-%m-%d")
VIDEO = (os.environ.get("VIDEO") or "").strip()
AUTO = not VIDEO
DRY = os.environ.get("DRY_RUN", "0") == "1"


def resumen(txt):
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        open(os.environ["GITHUB_STEP_SUMMARY"], "a").write(txt + "\n")


if AUTO:
    if HOY in estado["hechos"] and not DRY:
        print(f"Hoy ({HOY}) ya se hizo: {estado['hechos'][HOY]}. No hago nada."); sys.exit(0)
    usados = set(estado.get("usados", [])) | set(estado["hechos"].values())
    libres = [g for g in GUIONES if g["id"] not in usados]
    print(f"Guiones nuevos que quedan: {len(libres)}")
    if not libres:
        aviso = "NO QUEDAN GUIONES NUEVOS para @369jma. No se repite ninguno: hay que añadir guiones a tiktok/mascotas_guiones.json."
        resumen("## " + aviso); sys.exit(aviso)
    # Alterna: si el último fue de recetas, toca peluquería (y al revés).
    ultimo = POR_ID.get(sorted(estado["hechos"].items())[-1][1], {}).get("tipo") if estado["hechos"] else None
    preferidos = [g for g in libres if g["tipo"] != ultimo] or libres
    VIDEO = preferidos[0]["id"]
if VIDEO not in POR_ID:
    sys.exit(f"Vídeo desconocido: {VIDEO}. Hay: {', '.join(POR_ID)}")
G = POR_ID[VIDEO]


def f(sz, b=True):
    return ImageFont.truetype(BOLD if b else REG, sz)


def texto_centrado(d, y, txt, font, fill, maxw=940):
    palabras, lineas, l = txt.split(), [], ""
    for p in palabras:
        t = (l + " " + p).strip()
        if d.textlength(t, font=font) > maxw and l:
            lineas.append(l); l = p
        else:
            l = t
    lineas.append(l)
    for ln in lineas:
        d.text(((W - d.textlength(ln, font=font)) / 2, y), ln, font=font, fill=fill)
        y += font.size + 18
    return y


def huella(d, cx, cy, k, col=NARANJA):
    d.ellipse([cx - 130 * k, cy - 60 * k, cx + 130 * k, cy + 150 * k], fill=col)
    for dx, dy in ((-170, -120), (-70, -230), (70, -230), (170, -120)):
        d.ellipse([cx + (dx - 50) * k, cy + (dy - 65) * k, cx + (dx + 50) * k, cy + (dy + 65) * k], fill=col)


def icono(d, clave, cy=900):
    cx = W / 2
    if clave.startswith("num:"):
        t = clave[4:]
        d.ellipse([cx - 220, cy - 220, cx + 220, cy + 220], fill=NARANJA)
        d.text((cx - d.textlength(t, font=f(260)) / 2, cy - 160), t, font=f(260), fill=MARRON)
    elif clave == "huella":
        huella(d, cx, cy + 120, 1.15)
    elif clave == "cuenco":
        d.chord([cx - 320, cy - 220, cx + 320, cy + 260], 0, 180, fill=NARANJA, outline=MARRON, width=10)
        d.rectangle([cx - 340, cy + 10, cx + 340, cy + 50], fill=MARRON)
        for x in (-150, 0, 150):
            d.ellipse([cx + x - 70, cy - 90, cx + x + 70, cy + 20], fill=(170, 110, 60))
        huella(d, cx, cy + 150, 0.35, CREMA)
    elif clave == "cepillo":
        d.rounded_rectangle([cx - 330, cy - 170, cx + 130, cy + 30], 40, fill=NARANJA, outline=MARRON, width=10)
        for i in range(9):
            x = cx - 300 + i * 50
            d.line([x, cy + 30, x, cy + 140], fill=MARRON, width=12)
        d.rounded_rectangle([cx + 110, cy - 110, cx + 380, cy - 30], 30, fill=MARRON)
    elif clave == "tijeras":
        d.ellipse([cx - 300, cy + 60, cx - 120, cy + 240], outline=NARANJA, width=34)
        d.ellipse([cx + 120, cy + 60, cx + 300, cy + 240], outline=NARANJA, width=34)
        d.line([cx - 150, cy + 90, cx + 160, cy - 300], fill=MARRON, width=40)
        d.line([cx + 150, cy + 90, cx - 160, cy - 300], fill=MARRON, width=40)
        d.ellipse([cx - 25, cy - 130, cx + 25, cy - 80], fill=NARANJA)
    elif clave == "ducha":
        d.rounded_rectangle([cx - 380, cy + 20, cx + 380, cy + 260], 60, fill=BLANCO, outline=MARRON, width=10)
        for x, y in ((-200, -180), (-60, -260), (90, -190), (220, -270), (0, -120)):
            d.ellipse([cx + x - 40, cy + y - 60, cx + x + 40, cy + y + 40], fill=AZUL)
        huella(d, cx, cy + 150, 0.4, NARANJA)
    elif clave == "agua":
        d.polygon([(cx, cy - 330), (cx - 230, cy + 20), (cx + 230, cy + 20)], fill=AZUL)
        d.ellipse([cx - 230, cy - 210, cx + 230, cy + 250], fill=AZUL)
        d.ellipse([cx - 130, cy - 60, cx - 60, cy + 60], fill=(200, 225, 245))
    elif clave == "reloj":
        d.ellipse([cx - 280, cy - 280, cx + 280, cy + 280], fill=BLANCO, outline=MARRON, width=16)
        d.line([cx, cy, cx, cy - 190], fill=MARRON, width=20)
        d.line([cx, cy, cx + 140, cy + 60], fill=NARANJA, width=20)
        t = "7 días"
        d.text((cx - d.textlength(t, font=f(70)) / 2, cy + 300), t, font=f(70), fill=MARRON)
    elif clave == "check":
        d.ellipse([cx - 260, cy - 260, cx + 260, cy + 260], fill=VERDE)
        d.line([(cx - 130, cy), (cx - 30, cy + 110), (cx + 150, cy - 110)], fill=BLANCO, width=50, joint="curve")
    elif clave == "cruz":
        d.ellipse([cx - 260, cy - 260, cx + 260, cy + 260], fill=ROJO)
        d.line([cx - 120, cy - 120, cx + 120, cy + 120], fill=BLANCO, width=50)
        d.line([cx + 120, cy - 120, cx - 120, cy + 120], fill=BLANCO, width=50)
    else:
        raise SystemExit(f"Icono desconocido: {clave}")


def cartel(clave, titulo, sub):
    im = Image.new("RGB", (W, H), CREMA)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 300], fill=MARRON)
    t = "Free-369 Mascotas"
    d.text(((W - d.textlength(t, font=f(56))) / 2, 185), t, font=f(56), fill=NARANJA)
    tam = 84
    while tam > 60 and texto_centrado(ImageDraw.Draw(Image.new("RGB", (W, 10))), 0, titulo, f(tam), MARRON) > 2 * (tam + 18):
        tam -= 6  # el título cabe en 2 líneas y no pisa el dibujo
    texto_centrado(d, 350, titulo, f(tam), MARRON)
    icono(d, clave)
    texto_centrado(d, 1340, sub, f(60, False), MARRON, maxw=900)
    t = "@369jma"
    d.text(((W - d.textlength(t, font=f(44, False))) / 2, 1520), t, font=f(44, False), fill=NARANJA)
    return im


def musica(seg, ruta):
    sr = 22050; t = np.arange(int(seg * sr)) / sr
    acordes = [(261.6, 329.6, 392.0), (196.0, 246.9, 293.7), (220.0, 261.6, 329.6), (174.6, 220.0, 261.6)]
    # 30/12/2026 (Jose Miguel): toda la música a 432 Hz y el orden de los acordes cambia cada día
    import datetime as _dt; k = _dt.date.today().toordinal() % 4; acordes = acordes[k:] + acordes[:k]
    acordes = [tuple(f * 432 / 440 for f in a) for a in acordes]
    y = np.zeros_like(t)
    for i, ac in enumerate(acordes * int(seg // 8 + 1)):
        a, b = i * 2.0, i * 2.0 + 2.2
        m = (t >= a) & (t < b)
        env = np.sin(np.pi * (t[m] - a) / 2.2)
        for fr in ac:
            y[m] += env * np.sin(2 * np.pi * fr * t[m]) / 3
    y = (y / np.abs(y).max() * 0.12 * 32767).astype(np.int16)
    with wave.open(ruta, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(y.tobytes())


partes = []
for i, (clave, tit, sub, voz) in enumerate(G["escenas"]):
    png, wav, mp4 = f"{OUT}/{i}.png", f"{OUT}/{i}.wav", f"{OUT}/{i}.mp4"
    cartel(clave, tit, sub).save(png)
    # 31/12/2026: si ya está la voz clonada de Jose Miguel (generada por Claude), se usa; si no, Piper.
    propia = os.path.join(AQUI, "mascotas_voz", G["id"], f"{i+1:02d}.m4a")
    if os.path.exists(propia):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", propia, "-ac", "1", "-ar", "44100",
                        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", wav], check=True)
        print("Voz clonada:", propia)
    else:
        subprocess.run(["python3", "-m", "piper", "-m", VOZ, "-f", wav, "--length-scale", "1.2", "--speaker", "1"],
                       input=voz.encode(), check=True, capture_output=True)
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                         "-of", "csv=p=0", wav])) + 0.5
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", png, "-i", wav,
                    "-vf", f"zoompan=z='1+0.0006*on':d={int(dur*30)}:s={W}x{H}:fps=30",
                    "-t", f"{dur}", "-af", "apad", "-c:v", "libx264", "-preset", "veryfast",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "44100", "-ac", "2", mp4], check=True)
    partes.append(mp4)

with open(f"{OUT}/lista.txt", "w") as fl:
    fl.writelines(f"file '{p}'\n" for p in partes)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{OUT}/lista.txt",
                "-c", "copy", f"{OUT}/voz.mp4"], check=True)
total = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                       "-of", "csv=p=0", f"{OUT}/voz.mp4"]))
musica(total + 1, f"{OUT}/musica.wav")
final = os.path.join(OUT, f"mascotas_{VIDEO}.mp4")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{OUT}/voz.mp4", "-i", f"{OUT}/musica.wav",
                "-filter_complex", "[0:a][1:a]amix=inputs=2:duration=first:normalize=0[a]",
                "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "28",
                "-vf", "scale=720:1280", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", final], check=True)
sys.path.insert(0, os.path.dirname(AQUI))
import yt_extra
if yt_extra.con_margen(final, final + ".margen.mp4"):
    os.replace(final + ".margen.mp4", final)
print(json.dumps({"video": VIDEO, "duracion": round(total, 1), "MB": round(os.path.getsize(final) / 1e6, 2)}))

if not DRY:
    os.environ["TT_CUENTA"] = "369jma"
    sys.path.insert(0, AQUI)
    import tiktok_api, textos_guardar
    pid = tiktok_api.subir_borrador(final)
    print("Borrador enviado a @369jma:", pid)
    textos_guardar.guardar("369jma", G["texto"])
    if AUTO:
        estado["hechos"][HOY] = VIDEO
        estado["usados"] = sorted(set(estado.get("usados", [])) | {VIDEO})
        estado["hechos"] = dict(sorted(estado["hechos"].items())[-60:])
        json.dump(estado, open(ESTADO_F, "w"), ensure_ascii=False, indent=1)
resumen(f"## Free-369 Mascotas · {VIDEO} ({G['tipo']})\n\nTexto para pegar en TikTok:\n\n{G['texto']}\n")
