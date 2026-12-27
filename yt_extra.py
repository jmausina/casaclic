# Extras comunes para todos los robots de YouTube (24/11/2026, aprobado por Jose Miguel).
# - contenido sintético: marca la casilla «Contenido alterado o sintético» (voz por ordenador).
# - primera_frase: la descripción empieza con una frase parecida al título.
# - a_lista: mete el vídeo en la lista de reproducción del canal (la crea si no existe).
# - archivo_con_titulo: copia el vídeo con un nombre de archivo parecido al título.
# Nada de esto puede romper una subida: si algo falla, avisa y sigue.
import os, re, shutil, unicodedata

SINTETICO = {"containsSyntheticMedia": True}


def limpia_titulo(titulo):
    t = re.sub(r"#\S+", "", titulo)
    t = re.sub(r"[\U0001F000-\U0001FFFF☀-➿️‍]", "", t)
    return re.sub(r"\s+", " ", t).strip(" |-·")


def primera_frase(titulo, descripcion):
    """Pone delante una frase con el título, salvo que la descripción ya empiece así."""
    t = limpia_titulo(titulo)
    if not t:
        return descripcion
    if _norm(descripcion[:len(t) + 5]).startswith(_norm(t)[:40]):
        return descripcion
    if t[-1] not in ".!?…":
        t += "."
    return f"{t}\n{descripcion}"


TELEGRAM_BA = "📲 Una receta gratis cada día en Telegram: https://t.me/BellezaAncestralES"


MUESTRA_BA = "🎁 Prueba gratis 3 recetas del recetario (PDF): https://jmausina.github.io/casaclic/regalo/muestra.pdf"


def con_telegram_ba(descripcion):
    """Belleza Ancestral (aprobado 05/12/2026): mete la línea del canal de Telegram justo debajo del enlace
    del recetario (o, si no hay, debajo de la primera línea). No la repite si ya está."""
    descripcion = con_src_ba(descripcion)
    lineas = descripcion.split("\n")
    pos = next((i + 1 for i, l in enumerate(lineas) if "M108343227O" in l or "casaclic/regalo" in l), 1)
    # 09/12/2026 (aprobado por Jose Miguel): muestra gratis de 3 recetas, justo debajo del recetario
    if "regalo/muestra.pdf" not in descripcion:
        lineas.insert(min(pos, len(lineas)), MUESTRA_BA)
    if "t.me/BellezaAncestralES" not in descripcion:
        lineas.insert(min(pos + 1, len(lineas)), TELEGRAM_BA)
    return "\n".join(lineas)


LIBRO_BA = "📖 Libro «Historias de Belleza Ancestral» (10 viajes, con este y otros rituales): https://jmausina.github.io/casaclic/historias/?src=youtube"


def con_libro_ba(descripcion):
    """27/12/2026 (pedido por Jose Miguel): en los vídeos de Belleza Ancestral con su voz, línea del libro
    «Historias de Belleza Ancestral» justo debajo del enlace del recetario. No la repite si ya está."""
    if "casaclic/historias" in descripcion:
        return descripcion
    lineas = descripcion.split("\n")
    pos = next((i + 1 for i, l in enumerate(lineas) if "M108343227O" in l or "casaclic/regalo" in l), 1)
    lineas.insert(min(pos, len(lineas)), LIBRO_BA)
    return "\n".join(lineas)


def con_src_ba(descripcion):
    """Belleza Ancestral (aprobado 06/12/2026): añade ?src=youtube al enlace de Hotmart del recetario, para que
    Hotmart diga en «Origen de ventas» qué ventas vienen de YouTube. No lo repite si el enlace ya lleva parámetros."""
    import re
    return re.sub(r"(https://go\.hotmart\.com/M108343227O)(?![?&\w])", r"\1?src=youtube", descripcion)


def _norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    return re.sub(r"[^a-z0-9 ]", "", "".join(c for c in s if not unicodedata.combining(c))).strip()


def slug(titulo, maximo=80):
    s = _norm(limpia_titulo(titulo)).replace(" ", "-")
    return re.sub(r"-+", "-", s)[:maximo].strip("-") or "video"


def archivo_con_titulo(ruta, titulo):
    """Copia el vídeo a /tmp/yt_nombre/<titulo>.mp4 y devuelve la ruta nueva (o la original si falla)."""
    try:
        os.makedirs("/tmp/yt_nombre", exist_ok=True)
        nueva = f"/tmp/yt_nombre/{slug(titulo)}.mp4"
        if not con_margen(ruta, nueva):
            shutil.copyfile(ruta, nueva)
        return nueva
    except Exception as e:
        print("AVISO nombre de archivo:", e)
        return ruta


MARGEN = 1.5  # segundos sin voz al principio (pedido por Jose Miguel el 07/12/2026: «empiezan demasiado rápido»)


def con_margen(ruta, salida, segundos=MARGEN):
    """Añade al principio del vídeo `segundos` con la primera imagen quieta y sin sonido, para que en el móvil
    no se pierda la primera frase. Devuelve True si lo ha hecho. Si falta ffmpeg o algo falla, devuelve False
    (se sube el vídeo tal cual). No lo repite si el vídeo ya lo lleva (metadato comment=margen)."""
    import subprocess
    try:
        exe = shutil.which("ffmpeg")
        if exe is None:
            try:
                import imageio_ffmpeg
                exe = imageio_ffmpeg.get_ffmpeg_exe()
            except Exception:
                print("AVISO margen: no hay ffmpeg; se sube sin margen.")
                return False
        info = subprocess.run([exe, "-hide_banner", "-i", ruta], capture_output=True, text=True).stderr
        if "margen" in info:
            return False
        tiene_audio = "Audio:" in info
        ms = int(segundos * 1000)
        cmd = [exe, "-y", "-loglevel", "error", "-i", ruta, "-vf", f"tpad=start_duration={segundos}:start_mode=clone"]
        if tiene_audio:
            cmd += ["-af", f"adelay={ms}:all=1", "-c:a", "aac", "-b:a", "160k"]
        cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                "-metadata", "comment=margen", "-movflags", "+faststart", salida]
        subprocess.run(cmd, check=True, timeout=1200)
        print(f"Margen de {segundos} s añadido al principio.")
        return True
    except Exception as e:
        print("AVISO margen:", e)
        return False


def ya_en_canal(yt, titulo):
    """Regla del 11/12/2026 (Jose Miguel): si un vídeo ya está en el canal, NO se fabrica ni se sube otra vez.
    Mira TODOS los vídeos del canal (públicos, privados y programados) y compara el título sin emojis ni #etiquetas.
    Devuelve el id del vídeo que ya existe, o None. Cupo: 1 unidad por cada 50 vídeos.
    Si no se puede comprobar, para (mejor no subir hoy que subir un repetido).
    Para subir a propósito una versión nueva con el mismo título: PERMITIR_REPETIDO=1 (solo con permiso de Jose Miguel)."""
    if os.environ.get("PERMITIR_REPETIDO") == "1":
        return None
    objetivo = _norm(limpia_titulo(titulo))
    if not objetivo:
        return None
    try:
        ch = yt.channels().list(part="contentDetails", mine=True).execute()["items"][0]
        pid, pt = ch["contentDetails"]["relatedPlaylists"]["uploads"], None
        while True:
            r = yt.playlistItems().list(part="snippet", playlistId=pid, maxResults=50, pageToken=pt).execute()
            for it in r.get("items", []):
                if _norm(limpia_titulo(it["snippet"]["title"])) == objetivo:
                    return it["snippet"]["resourceId"]["videoId"]
            pt = r.get("nextPageToken")
            if not pt:
                return None
    except Exception as e:
        raise SystemExit(f"ERROR: no se pudo comprobar si el vídeo ya está en el canal ({str(e)[:200]}). No se sube nada.")


def a_lista(yt, video_id, nombre, descripcion="", lista_id=None):
    """Añade el vídeo a la lista «nombre» del canal. Cupo: 1 + 50 (+50 si hay que crearla)."""
    try:
        lista = lista_id
        pt = None
        while not lista:
            r = yt.playlists().list(part="snippet", mine=True, maxResults=50, pageToken=pt).execute()
            for it in r.get("items", []):
                if it["snippet"]["title"].strip().lower() == nombre.strip().lower():
                    lista = it["id"]
                    break
            pt = r.get("nextPageToken")
            if lista or not pt:
                break
        if not lista:
            lista = yt.playlists().insert(part="snippet,status", body={
                "snippet": {"title": nombre, "description": descripcion, "defaultLanguage": "es"},
                "status": {"privacyStatus": "public"}}).execute()["id"]
            print("Lista creada:", nombre, lista)
        elif yt.playlistItems().list(part="id", playlistId=lista, videoId=video_id).execute().get("items"):
            print(f"Ya estaba en la lista «{nombre}»")
            return lista
        import time
        for intento in range(4):  # justo después de crear la lista YouTube a veces da 409 pasajero
            try:
                yt.playlistItems().insert(part="snippet", body={"snippet": {
                    "playlistId": lista, "resourceId": {"kind": "youtube#video", "videoId": video_id}}}).execute()
                break
            except Exception as e:
                if intento == 3 or "409" not in str(e)[:40] and "SERVICE_UNAVAILABLE" not in str(e):
                    raise
                time.sleep(5 * (intento + 1))
        print(f"Añadido a la lista «{nombre}»")
        return lista
    except Exception as e:
        print(f"AVISO lista «{nombre}»:", str(e)[:300])
        return None
