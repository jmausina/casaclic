import re, sys, io, urllib.request, xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFont
import os, json, datetime as dt
from zoneinfo import ZoneInfo
G=os.path.join(os.path.dirname(os.path.abspath(__file__)),"fonts")+"/"
def F(n,s): return ImageFont.truetype(G+n,s)
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=30).read()
ns={"a":"http://www.w3.org/2005/Atom","yt":"http://www.youtube.com/xml/schemas/2015","m":"http://search.yahoo.com/mrss/"}
rss=ET.fromstring(get("https://www.youtube.com/feeds/videos.xml?channel_id=UCtFRA8gei8_n6GS8FxpEavw"))
NOCHE,LINO,AZ,SAL,BL=(34,48,79),(237,238,232),(217,162,27),(95,127,106),(251,251,248)
def wrap(d,t,f,w):
    out,l=[],""
    for p in t.split():
        x=(l+" "+p).strip()
        if d.textlength(x,font=f)<=w: l=x
        else: out.append(l); l=p
    return out+[l] if l else out
def frases(t,n): s=re.split(r"(?<=[.!?])\s+",t); return " ".join(s[:n])
hoy=dt.datetime.now(ZoneInfo("Europe/Madrid")).date().isoformat()
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"diario"); os.makedirs(OUT,exist_ok=True)
EST=os.path.join(OUT,"estado.json"); est=json.load(open(EST)) if os.path.exists(EST) else {"usados":{}}
if os.path.exists(os.path.join(OUT,hoy+".jpg")): print("Ya hay tarjeta de hoy"); raise SystemExit(0)
# Títulos corregidos a mano (id del vídeo -> título bueno). Manda sobre el de YouTube.
TIT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"titulos.json")
FIX=json.load(open(TIT)) if os.path.exists(TIT) else {}
def cuenta(idea):
    # Cuenta lo que enumera la primera frase tras «:» (a, b, c y d).
    m=re.search(r":\s*([^.]+)\.",idea)
    if not m: return 0
    return len([x for x in re.split(r",\s*|\s+y\s+",re.sub(r"\([^)]*\)","",m.group(1))) if x.strip()])
def cuadra(tit,idea):
    # Si el título dice «N culturas» y el texto enumera otra cantidad, se corrige el número.
    m=re.search(r"\b(\d+) culturas\b",tit); n=cuenta(idea)
    if m and n>=2 and n!=int(m.group(1)):
        print(f"AVISO título: dice {m.group(1)} culturas y el texto nombra {n}")
        tit=tit.replace(m.group(0),f"{n} culturas")
    return tit
cand=[]
for e in rss.findall("a:entry",ns):
    v=e.find("yt:videoId",ns).text; tit=re.sub(r"\s*#\w+","",e.find("a:title",ns).text).strip()
    desc=e.find("m:group/m:description",ns).text or ""
    parr=[x.strip() for x in desc.split("\n\n") if x.strip()]
    idea=next((x for x in parr if "http" not in x and not x.startswith(tit[:30]) and len(x)>60 and not x.lower().startswith("fuentes")),"")
    aviso=next((x for x in parr if "http" not in x and x!=idea and re.search(r"prueba|alergi|médico|farmac",x,re.I)),"")
    if not idea or "#Shorts" in e.find("a:title",ns).text: continue
    tit=FIX.get(v) or cuadra(tit,idea)
    cand.append((v,tit,idea,aviso))
def tarjeta(v,tit,idea,aviso):
    W,H=1080,1350; im=Image.new("RGB",(W,H),LINO); d=ImageDraw.Draw(im)
    try: th=Image.open(io.BytesIO(get(f"https://i.ytimg.com/vi/{v}/maxresdefault.jpg"))).convert("RGB")
    except Exception: th=Image.open(io.BytesIO(get(f"https://i.ytimg.com/vi/{v}/hqdefault.jpg"))).convert("RGB")
    th=th.resize((W,int(th.height*W/th.width))); y0=0; im.paste(th.crop((0,(th.height-500)//2,W,(th.height-500)//2+500)),(0,0))
    d.rectangle((0,500,W,506),fill=AZ)
    y=535; d.text((70,y),"BELLEZA ANCESTRAL",font=F("Poppins-Medium.ttf",28),fill=SAL); y+=55
    ft=F("Lora-Variable.ttf",54)
    for l in wrap(d,tit,ft,W-140)[:3]: d.text((70,y),l,font=ft,fill=NOCHE); y+=68
    y+=18; fb=F("Poppins-Regular.ttf",31)
    for n in (3,2,1):
        ls=wrap(d,frases(idea,n),fb,W-140)
        if len(ls)<=6: break
    if len(ls)>6: ls=ls[:6]; ls[-1]=ls[-1].rsplit(" ",1)[0]+"…"
    for l in ls: d.text((70,y),l,font=fb,fill=(24,32,46)); y+=44
    if aviso:
        y+=16; fa=F("Poppins-Italic.ttf",25)
        av=re.sub(r"[^\w\s.,;:()«»¿?¡!'-]","",aviso).strip()
        ss=re.split(r"(?<=[.!?])\s+",av); av=next((x for x in ss if re.search(r"prueba|alergi",x,re.I)),ss[0])
        for l in wrap(d,av,fa,W-140)[:3]: d.text((70,y),l,font=fa,fill=SAL); y+=36
    d.rectangle((0,H-110,W,H),fill=NOCHE)
    d.text((W//2,H-55),"Vídeo completo y recetario: enlace en el perfil",font=F("Poppins-Medium.ttf",30),fill=BL,anchor="mm")
    if y>H-130: raise ValueError(f"DESBORDA {v}")
    return im, av if aviso else ""

im=None
for v,tit,idea,aviso in sorted(cand,key=lambda c:(c[0] in est["usados"], est["usados"].get(c[0],""))):
    try: im,av=tarjeta(v,tit,idea,aviso); break
    except ValueError as x: print(x)
if im is None: raise SystemExit("No se pudo hacer ninguna tarjeta")
im.save(os.path.join(OUT,hoy+".jpg"),quality=90)
texto=f"{tit} 🌿\n\n{idea}\n\n"+(f"{av}\n\n" if av else "")+"🎥 Vídeo completo en YouTube y 📖 recetario de 40 recetas: enlace en el perfil.\n\n📩 ¿Quieres la muestra gratis del recetario? Sígueme y comenta RECETA: te la mando por privado (mira también en «Solicitudes» de mensajes)."
open(os.path.join(OUT,hoy+".txt"),"w").write(texto[:2100])
est["usados"][v]=hoy; json.dump(est,open(EST,"w"),indent=1,ensure_ascii=False)
print("Tarjeta",hoy,v,tit)
