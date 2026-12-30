#!/usr/bin/env python3
"""Construye el blog «Ciencia y Porqués» (HTML estático) desde blog/articulos/*.md.
Cabecera de cada artículo (líneas «clave: valor» y una línea con ---):
  titulo, fecha (AAAA-MM-DD), resumen, fuente (url), video (id de YouTube), borrador (si/no)
Los artículos con borrador: si salen solo en /borrador/ (con noindex), no en la portada.
Mientras PUBLICO = False, todo el sitio lleva noindex."""
import html, re, pathlib, datetime, sys, json, time, urllib.parse, urllib.request

AQUI = pathlib.Path(__file__).parent
DIST = AQUI / "dist"
NOMBRE = "Ciencia y Porqués"
LEMA = "La ciencia que pasa hoy, explicada sin complicaciones"
PUBLICO = True
URL_YT = "https://www.youtube.com/@CienciayPorques"  # (se confirma antes de abrir)

CSS = """
:root{--t:#1c2733;--s:#5b6b7a;--a:#0b6b5c;--f:#f7f8f5}
*{box-sizing:border-box}body{margin:0;font:20px/1.65 Georgia,'Times New Roman',serif;color:var(--t);background:var(--f)}
header,main,footer{max-width:760px;margin:0 auto;padding:18px 20px}
header{border-bottom:3px solid var(--a)}header a{color:var(--t);text-decoration:none}
h1{font-size:1.9rem;line-height:1.25;margin:.4em 0}h2{font-size:1.4rem;margin:1.6em 0 .4em}
.lema{color:var(--s);font-size:.95rem;margin:0}.meta{color:var(--s);font-size:.9rem}
a{color:var(--a)}nav a{margin-right:16px;font-size:.95rem}
.tarjeta{background:#fff;border:1px solid #dfe4dc;border-radius:10px;padding:14px 18px;margin:16px 0}
.tarjeta h2{margin:.1em 0}.aviso{background:#fff7e0;border-left:5px solid #d9a400;padding:10px 14px;margin:18px 0;font-size:.95rem}
.video{position:relative;padding-bottom:56.25%;height:0;margin:20px 0}.video iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
figure{margin:22px 0}figure img{width:100%;height:auto;border-radius:8px;display:block}figcaption{font-size:.85rem;color:var(--s);margin-top:6px}.cred{display:block;font-size:.78rem}.gancho{font-size:1.25rem;font-style:italic;border-left:4px solid var(--a);padding-left:14px}
footer{color:var(--s);font-size:.85rem;border-top:1px solid #dfe4dc;margin-top:30px}
"""

def esc(t): return html.escape(t, quote=True)

UA = {"User-Agent": "CienciaYPorquesBlog/1.0 (https://github.com/jmausina/casaclic)"}
FOTOS = {}  # título de Wikimedia -> (archivo en dist/img, crédito, página de la foto)

def _get(url, binario=False):
    for k in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                b = r.read(); return b if binario else b.decode("utf-8")
        except Exception as e:
            time.sleep(4 * (k + 1))
    return None

def traer_foto(titulo):
    """Baja una foto concreta de Wikimedia Commons (título «File:...») y guarda su crédito. Devuelve None si falla."""
    if titulo in FOTOS: return FOTOS[titulo]
    q = urllib.parse.urlencode(dict(action="query", format="json", titles=titulo, prop="imageinfo",
                                    iiprop="url|extmetadata|mime", iiurlwidth=1100))
    j = _get("https://commons.wikimedia.org/w/api.php?" + q); time.sleep(1.5)
    if not j: print("AVISO: sin respuesta de Wikimedia para", titulo); return None
    for pg in json.loads(j).get("query", {}).get("pages", {}).values():
        ii = (pg.get("imageinfo") or [{}])[0]
        if not ii.get("thumburl"): continue
        em = ii.get("extmetadata", {})
        lic = em.get("LicenseShortName", {}).get("value", "")
        autor = re.sub(r"<[^>]+>", "", em.get("Artist", {}).get("value", "Autor desconocido")).strip()[:70]
        datos = _get(ii["thumburl"], True); time.sleep(1.5)
        if not datos: print("AVISO: no se pudo bajar", titulo); return None
        ext = ".png" if ii.get("mime") == "image/png" else ".jpg"
        nombre = "img/" + re.sub(r"[^a-z0-9]+", "-", titulo.lower().replace("file:", ""))[:60].strip("-") + ext
        escribir_bin(nombre, datos)
        pagina_foto = "https://commons.wikimedia.org/wiki/" + urllib.parse.quote(pg["title"].replace(" ", "_"))
        FOTOS[titulo] = (nombre, f"{autor} · {lic} · Wikimedia Commons", pagina_foto)
        return FOTOS[titulo]
    print("AVISO: Wikimedia no tiene", titulo); return None

def escribir_bin(ruta, datos):
    p = DIST / ruta; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(datos)

def figura(linea):
    """Línea «@foto: File:Nombre.jpg | texto de la foto»."""
    resto = linea.split(":", 1)[1].strip()
    titulo, _, pie = [x.strip() for x in resto.partition("|")]
    f = traer_foto(titulo)
    if not f: return ""
    return (f'<figure><img src="/{f[0]}" alt="{esc(pie)}" loading="lazy"><figcaption>{esc(pie)} '
            f'<span class="cred">Foto: <a href="{esc(f[2])}" rel="noopener">{esc(f[1])}</a></span></figcaption></figure>')

def inline(t):
    t = esc(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\[(.+?)\]\((https?://[^)\s]+)\)", r'<a href="\2" rel="noopener">\1</a>', t)
    return t

def cuerpo(md):
    out, lista = [], False
    for bloque in re.split(r"\n\s*\n", md.strip()):
        lineas = [l for l in bloque.split("\n") if l.strip()]
        if not lineas: continue
        if lineas[0].startswith("@foto:"):
            out.append(figura(lineas[0]))
        elif lineas[0].startswith("> "):
            out.append('<p class="gancho">' + inline(" ".join(l[2:] for l in lineas)) + "</p>")
        elif all(l.startswith("- ") for l in lineas):
            out.append("<ul>" + "".join(f"<li>{inline(l[2:])}</li>" for l in lineas) + "</ul>")
        elif lineas[0].startswith("## "):
            out.append(f"<h2>{inline(lineas[0][3:])}</h2>")
            resto = " ".join(lineas[1:])
            if resto: out.append(f"<p>{inline(resto)}</p>")
        else:
            out.append(f"<p>{inline(' '.join(lineas))}</p>")
    return "\n".join(out)

def pagina(titulo, contenido, ruta="", noindex=False, desc=""):
    robots = '<meta name="robots" content="noindex,nofollow">' if (noindex or not PUBLICO) else ""
    d = f'<meta name="description" content="{esc(desc)}">' if desc else ""
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(titulo)}</title>{d}{robots}
<style>{CSS}</style></head><body>
<header><a href="/"><strong style="font-size:1.5rem">{NOMBRE}</strong></a><p class="lema">{LEMA}</p>
<nav><a href="/">Noticias</a><a href="/sobre/">Sobre el blog</a><a href="/privacidad/">Privacidad</a><a href="/aviso-legal/">Aviso legal</a></nav></header>
<main>{contenido}</main>
<footer>© {NOMBRE}. Los artículos se escriben con ayuda de una IA y se revisan antes de publicarse. Contenido divulgativo, no es consejo médico.</footer>
<script data-goatcounter="https://cienciayporques.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
</body></html>"""

def escribir(ruta, texto):
    p = DIST / ruta; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(texto, encoding="utf-8")

def leer(f):
    t = f.read_text(encoding="utf-8")
    cab, _, cuerpo_md = t.partition("\n---\n")
    d = {}
    for l in cab.split("\n"):
        if ":" in l:
            k, v = l.split(":", 1); d[k.strip()] = v.strip()
    d["cuerpo"] = cuerpo_md; d["slug"] = f.stem
    return d

def articulo_html(a):
    v = ""
    if a.get("video"):
        v = f'<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/{esc(a["video"])}" title="Vídeo" allowfullscreen loading="lazy"></iframe></div>'
    fuente = f'<p class="meta">Fuente: <a href="{esc(a["fuente"])}" rel="noopener">{esc(a["fuente"])}</a></p>' if a.get("fuente") else ""
    return (f'<article><h1>{esc(a["titulo"])}</h1><p class="meta">{esc(a["fecha"])}</p>{v}'
            f'{cuerpo(a["cuerpo"])}{fuente}</article>')

def main():
    import shutil
    if DIST.exists(): shutil.rmtree(DIST)
    DIST.mkdir(parents=True)
    arts = sorted((leer(f) for f in (AQUI/"articulos").glob("*.md")), key=lambda a: a["fecha"], reverse=True)
    pub = [a for a in arts if a.get("borrador", "si").lower() != "si"]
    bor = [a for a in arts if a.get("borrador", "si").lower() == "si"]
    for a in pub:
        escribir(f"{a['slug']}/index.html", pagina(a["titulo"] + " · " + NOMBRE, articulo_html(a), desc=a.get("resumen", "")))
    for a in bor:
        aviso = '<div class="aviso"><strong>BORRADOR.</strong> Solo lo ves tú. No sale en la portada.</div>'
        escribir(f"borrador/{a['slug']}/index.html", pagina("[Borrador] " + a["titulo"], aviso + articulo_html(a), noindex=True))
    tarjetas = "".join(f'<div class="tarjeta"><p class="meta">{esc(a["fecha"])}</p><h2><a href="/{a["slug"]}/">{esc(a["titulo"])}</a></h2><p>{esc(a.get("resumen",""))}</p></div>' for a in pub)
    if not tarjetas: tarjetas = "<p>Estamos preparando las primeras noticias. Vuelve pronto.</p>"
    escribir("index.html", pagina(NOMBRE, f"<h1>Últimas noticias</h1>{tarjetas}", desc=LEMA))
    sobre = ("<h1>Sobre el blog</h1><p>Contamos las noticias de ciencia más recientes con palabras sencillas. "
             "Cada artículo enlaza a su fuente original y distingue lo que está <strong>comprobado</strong> de lo que son solo <strong>hipótesis</strong>.</p>"
             "<p>Los textos se escriben con ayuda de una inteligencia artificial y una persona los revisa antes de publicarlos. "
             "Si ves un error, avísanos y lo corregimos.</p>")
    escribir("sobre/index.html", pagina("Sobre el blog · " + NOMBRE, sobre))
    priv = ("<h1>Política de privacidad</h1><p>Este blog <strong>no usa cookies</strong>, no tiene formularios y no pide datos personales. Para saber cuántas personas leen cada artículo usa GoatCounter, un contador sin cookies que no guarda tu dirección IP ni te sigue por otras webs: solo cuenta visitas, páginas, país y tipo de dispositivo. "
            "Los vídeos de YouTube se cargan en modo de privacidad mejorada (youtube-nocookie.com): YouTube solo trata datos si pulsas «reproducir».</p>"
            "<p>Si algún día se añaden anuncios, esta página se actualizará antes.</p>")
    escribir("privacidad/index.html", pagina("Privacidad · " + NOMBRE, priv))
    legal = ("<h1>Aviso legal</h1><p>Blog divulgativo de ciencia. Los contenidos son informativos y no sustituyen el consejo de un profesional.</p>"
             "<p><strong>Titular y contacto:</strong> Jose Miguel Ausina. Contacto: infojosemiguel77@gmail.com</p>")
    escribir("aviso-legal/index.html", pagina("Aviso legal · " + NOMBRE, legal))
    escribir("404.html", pagina("No encontrada · " + NOMBRE, "<h1>Página no encontrada</h1><p><a href='/'>Volver a las noticias</a></p>"))
    escribir("robots.txt", "User-agent: *\n" + ("Allow: /\n" if PUBLICO else "Disallow: /\n"))
    print(f"Blog construido: {len(pub)} publicados, {len(bor)} borradores, PUBLICO={PUBLICO}")

if __name__ == "__main__":
    main()
