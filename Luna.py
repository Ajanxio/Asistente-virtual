import os, sys, math, threading, time

# ---------- primera vez: instalar lo que falte ----------
COMPONENTES = {  # nombre al importar: nombre en pip
    "pyaudiowpatch": "PyAudioWPatch",
    "speech_recognition": "SpeechRecognition",
    "comtypes": "comtypes",
    "PIL": "Pillow",
    "pycaw": "pycaw",
    "edge_tts": "edge-tts",
    "tkinterdnd2": "tkinterdnd2",
}

def instalar_componentes():
    import importlib.util, subprocess, ctypes
    faltan = [paquete for modulo, paquete in COMPONENTES.items()
              if importlib.util.find_spec(modulo) is None]
    if not faltan:
        return
    aviso = ctypes.windll.user32.MessageBoxW
    texto = ("Para funcionar en este equipo, Luna necesita instalar:\n\n"
             + "\n".join(faltan) + "\n\nSe necesita internet. ¿Instalar ahora?")
    if aviso(0, texto, "Luna", 4 | 0x20 | 0x40000) != 6:  # 6 = Sí
        sys.exit()
    python = sys.executable.replace("pythonw.exe", "python.exe")  # para ver el avance
    codigo = subprocess.call([python, "-m", "pip", "install", *faltan],
                             creationflags=subprocess.CREATE_NEW_CONSOLE)
    if codigo != 0:
        aviso(0, "No se pudo instalar. Revisa tu internet e inténtalo de nuevo.",
              "Luna", 0x10 | 0x40000)
        sys.exit(1)
    subprocess.Popen([sys.executable, os.path.abspath(__file__), *sys.argv[1:]])  # reinicia
    sys.exit()

if not getattr(sys, "frozen", False):  # el .exe ya trae todo dentro
    instalar_componentes()

import pyaudiowpatch
sys.modules["pyaudio"] = pyaudiowpatch 
import subprocess
import re, webbrowser, json, array
import ctypes
from urllib.parse import quote_plus
from urllib.request import urlopen
import tkinter as tk
from ctypes import windll, byref, wintypes
import comtypes
import speech_recognition as sr

if getattr(sys, "frozen", False) and sys.argv[1:3] == ["-m", "edge_tts"]:
    sys.stdout = sys.stdout or open(os.devnull, "w")
    sys.stderr = sys.stderr or open(os.devnull, "w")
    sys.argv = ["edge-tts"] + sys.argv[3:]
    from edge_tts.cli import main
    main()
    sys.exit()
 
# ---------- despertador: «Oye Luna, actívate» con Luna cerrada ----------
def ruta_despertador():  # acceso en la carpeta Inicio: si existe, está activado
    return os.path.join(os.environ.get("APPDATA", ""),
                        r"Microsoft\Windows\Start Menu\Programs\Startup",
                        "Luna despertador.lnk")

def despertador():
    import unicodedata
    kernel = ctypes.windll.kernel32
    propio = kernel.CreateMutexW(None, False, "LunaDespertador")
    if kernel.GetLastError() == 183:
        return  # ya hay un despertador escuchando
    casa = os.path.dirname(sys.executable if getattr(sys, "frozen", False)
                           else os.path.abspath(__file__))
    abrir = [sys.executable] if getattr(sys, "frozen", False) else [sys.executable,
                                                                  os.path.abspath(__file__)]

    def limpio(texto):
        texto = unicodedata.normalize("NFD", texto.lower())
        return "".join(c for c in texto if not unicodedata.combining(c))

    def nombre_ia():
        try:
            with open(os.path.join(casa, "lua_modelo.json"), encoding="utf-8") as f:
                ruta = json.load(f)["img"]
            if os.path.basename(ruta).lower() == "cerrada.png":
                nombre = limpio(os.path.basename(os.path.dirname(ruta)))
                return "gordo" if "gato" in nombre or "gordo" in nombre else nombre
        except (OSError, ValueError, KeyError):
            pass
        return "luna"

    def luna_abierta():
        h = kernel.OpenMutexW(0x100000, False, "LunaAbierta")
        if h:
            kernel.CloseHandle(h)
        return bool(h)

    oido = sr.Recognizer()
    oido.pause_threshold = 0.5
    medido = False
    while os.path.exists(ruta_despertador()):  # termina si desmarcas la casilla
        if luna_abierta():
            time.sleep(2)
            continue
        try:
            with sr.Microphone() as micro:
                if not medido:
                    oido.adjust_for_ambient_noise(micro, duration=1)
                    medido = True
                audio = oido.listen(micro, timeout=3, phrase_time_limit=5)
            dicho = limpio(oido.recognize_google(audio, language="es-CL"))
            if re.match(rf"(oye|oie|hoy) {re.escape(nombre_ia())}\b.*\bactivate\b", dicho):
                import winsound
                winsound.Beep(1200, 200)  # pitido: te escuché
                subprocess.Popen(abrir, cwd=casa,
                                 env={**os.environ, "PYINSTALLER_RESET_ENVIRONMENT": "1"})
                time.sleep(10)
        except (sr.WaitTimeoutError, sr.UnknownValueError):
            pass
        except Exception:
            time.sleep(5)  # sin micrófono o sin internet

if sys.argv[1:] == ["--despertador"]:
    despertador()
    sys.exit()

MICROFONO = None 

mutex_luna = ctypes_mutex = __import__("ctypes").windll.kernel32.CreateMutexW(None, False, "LunaAbierta")

candado_mic = threading.RLock()

def con_candado(funcion):
    def nueva(*args, **kwargs):
        with candado_mic:
            return funcion(*args, **kwargs)
    return nueva

for metodo in ("__init__", "__enter__", "__exit__"):
    setattr(sr.Microphone, metodo, con_candado(getattr(sr.Microphone, metodo)))
 
estado = "quieta"
grabando = threading.Event()
cerrar_Luna = threading.Event()
ultima = 0  
CASA = os.path.dirname(sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__))
 
PROGRAMAS = {
    "chrome": "Google.Chrome",
    "discord": "Discord.Discord",
    "spotify": "Spotify.Spotify",
    "steam": "Valve.Steam",
    "vlc": "VideoLAN.VLC",
}
 
PAGINAS = {
    "youtube": "https://www.youtube.com",
    "google": "https://www.google.com",
    "gmail": "https://mail.google.com",
    "wikipedia": "https://es.wikipedia.org",
    "netflix": "https://www.netflix.com",
}
 
CANALES = {
    "mister bist": "@MrBeast",
    "rubius": "@elrubius",
    "annie": "AniRap",
    "annie rap": "AniRap",
    "ani rap": "AniRap",
    "anime rap": "AniRap",
}
 
 
videos = []
 
POSICIONES = {"primero": 1, "primer": 1, "uno": 1, "segundo": 2, "dos": 2,
              "tercero": 3, "tercer": 3, "tres": 3, "cuarto": 4, "cuatro": 4,
              "quinto": 5, "cinco": 5}
 
ARCHIVO = os.path.join(CASA, "lua_posiciones.txt")
ARCHIVO_CANALES = os.path.join(CASA, "lua_canales.json")
ARCHIVO_UNIRSE = os.path.join(CASA, "lua_unirse.txt")
CONFIG = os.path.join(CASA, "lua_atajo.txt")
 
CANALES_VOZ = {}
if os.path.exists(ARCHIVO_CANALES):
    with open(ARCHIVO_CANALES, encoding="utf-8") as f:
        CANALES_VOZ = json.load(f)
 
 
# ---------- ventanas, teclado y mouse ----------
 
def vigilar():
    global ultima
    while True:
        h = windll.user32.GetForegroundWindow()
        pid = wintypes.DWORD()
        windll.user32.GetWindowThreadProcessId(h, byref(pid))
        if h and pid.value != os.getpid():
            ultima = h
        time.sleep(0.2)
 
threading.Thread(target=vigilar, daemon=True).start()
 
def titulo_de(ventana_id):
    titulo = ctypes.create_unicode_buffer(300)
    windll.user32.GetWindowTextW(ventana_id, titulo, 300)
    return titulo.value
 
def pulsa(tecla, control=False):
    if control:
        windll.user32.keybd_event(0x11, 0, 0, 0)
    windll.user32.keybd_event(tecla, 0, 0, 0)
    windll.user32.keybd_event(tecla, 0, 2, 0)
    if control:
        windll.user32.keybd_event(0x11, 0, 2, 0)
    time.sleep(0.5)
 
def teclas(control, tecla):
    windll.user32.SetForegroundWindow(ultima)
    time.sleep(0.3)
    windll.user32.keybd_event(control, 0, 0, 0)
    windll.user32.keybd_event(tecla, 0, 1, 0)
    windll.user32.keybd_event(tecla, 0, 3, 0)
    windll.user32.keybd_event(control, 0, 2, 0)
 
def clic(x, y):
    windll.user32.SetCursorPos(x, y)
    windll.user32.mouse_event(2, 0, 0, 0, 0)
    windll.user32.mouse_event(4, 0, 0, 0, 0)
 
def posicion_mouse():
    punto = wintypes.POINT()
    windll.user32.GetCursorPos(byref(punto))
    return punto.x, punto.y
 
def pegar(texto):
    subprocess.run("clip", input=texto.encode("utf-16"),
                   creationflags=subprocess.CREATE_NO_WINDOW)
    pulsa(0x56, control=True)  # Ctrl+V
 
def preguntar(texto):
    # ventana de Sí / No (por defecto: No)
    return windll.user32.MessageBoxW(0, texto, "Luna", 4 | 0x20 | 0x100 | 0x40000) == 6
 
 
# ---------- programas ----------
 
def instalar(frase):
    m = re.search(r"\binstala\w* (?:el programa |la aplicación |el |la )?([\w .+-]+)", frase)
    if not m:
        return "Dime qué programa quieres"
    programa = m.group(1).strip(" .")
    if not preguntar(f"¿Instalar {programa}?"):
        return "Está bien, no instalo nada"
    if programa in PROGRAMAS:
        pedido = ["--id", PROGRAMAS[programa], "--exact"]
    else:
        pedido = ["--name", programa]
    subprocess.Popen(["cmd", "/k", "winget", "install", *pedido, "--source", "winget"],
                     creationflags=subprocess.CREATE_NEW_CONSOLE)
    return "Abrí el instalador de " + programa
 
NAVEGADORES = ("Chrome", "Edge", "Opera", "Firefox", "Brave")

def titulo_pestana(h):
    # quita el nombre del navegador del final del título
    return re.sub(r" [-—] [^-—]*(Chrome|Edge|Opera|Firefox|Brave)[^-—]*$", "",
                  titulo_de(h)).lower()

def ventanas_navegador():
    encontradas = []
    tipo = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def revisar(h, _):
        pid = wintypes.DWORD()
        windll.user32.GetWindowThreadProcessId(h, byref(pid))
        ruta = ctypes.create_unicode_buffer(500)
        largo = wintypes.DWORD(500)
        proceso = windll.kernel32.OpenProcess(0x1000, False, pid.value)
        if proceso:
            windll.kernel32.QueryFullProcessImageNameW(proceso, 0, ruta, byref(largo))
            windll.kernel32.CloseHandle(proceso)
        exe = os.path.basename(ruta.value).lower()
        if (windll.user32.IsWindowVisible(h) and titulo_de(h)
                and exe in ("chrome.exe", "msedge.exe", "opera.exe", "firefox.exe", "brave.exe")):
            encontradas.append(h)
        return True
    windll.user32.EnumWindows(tipo(revisar), 0)
    return encontradas
def buscar_pestana(nombre):
    for h in ventanas_navegador():
        if windll.user32.IsIconic(h):
            windll.user32.ShowWindow(h, 9)
        traer_ventana(h)
        if windll.user32.GetForegroundWindow() != h:
            continue
        primera = titulo_de(h)
        for _ in range(30):
            titulo = titulo_pestana(h)
            # "google" debe ser exacto, para no reemplazar tus búsquedas
            if titulo == nombre or (nombre != "google" and nombre in titulo):
                return True
            pulsa(0x22, control=True)  # Ctrl+AvPág: siguiente pestaña
            if titulo_de(h) == primera:
                break  # ya dio la vuelta
    return False

def abrir_en_pestana(url, nombre):
    if buscar_pestana(nombre):
        pulsa(0x4C, control=True)  # Ctrl+L: barra de direcciones
        pegar(url)
        pulsa(0x0D)                # Enter
    else:
        webbrowser.open(url)

def cerrar_pestana(frase):
    m = re.search(r"\b(?:cierra|cerrar|ci[eé]rrame) (?:todas )?(?:la |las |esta )?"
                  r"pesta[ñn]a(s?)(?: del? )?(.*)", frase)
    if not m:
        return None
    todas = m.group(1) == "s"
    nombres = [n.strip(" .") for n in re.split(r",| y ", m.group(2)) if n.strip(" .")]
    conservar = re.search(r"(menos|excepto|salvo|pero no) (esta|la que)", frase)
    if "todas" in frase and (not nombres or conservar):
        if ultima not in ventanas_navegador():
            return "Primero abre el navegador"
        traer_ventana(ultima)
        def actual():  # título sin el contador de avisos, como (2)
            return re.sub(r"^\(\d+\) ", "", titulo_pestana(ultima))
        mia = actual()
        for _ in range(60):
            if windll.user32.GetForegroundWindow() != ultima:
                break  # cambiaste de ventana: deja de cerrar
            if actual() != mia:
                pulsa(0x57, control=True)  # Ctrl+W
                continue
            pulsa(0x22, control=True)      # pasa a la siguiente pestaña
            if actual() == mia:
                break  # ya no quedan otras
        return "Cerré las demás pestañas"
    if not nombres:  # "cierra la pestaña": la que estás mirando
        if ultima not in ventanas_navegador():
            return "Primero abre el navegador"
        traer_ventana(ultima)
        pulsa(0x57, control=True)  # Ctrl+W
        return "Pestaña cerrada"
    cerradas = []
    for nombre in nombres:
        for _ in range(10 if todas else 1):
            if not buscar_pestana(nombre):
                break
            pulsa(0x57, control=True)
            cerradas.append(nombre)
    if not cerradas:
        return "No encontré esa pestaña"
    return "Cerré " + ", ".join(dict.fromkeys(cerradas))

# ---------- YouTube ----------
 
def buscar_videos(tema):
    url = "https://www.youtube.com/results?search_query=" + quote_plus(tema)
    videos.clear()
    try:
        pagina = urlopen(url, timeout=8).read().decode("utf-8", "ignore")
        patron = r'"videoRenderer":\{"videoId":"([\w-]{11})".*?"title":\{"runs":\[\{"text":("(?:[^"\\]|\\.)*")'
        for codigo, titulo in re.findall(patron, pagina)[:20]:
            videos.append((json.loads(titulo), codigo))
    except OSError:
        pass
    return url
 
def ver(numero):
    titulo, codigo = videos[numero - 1]
    abrir_en_pestana("https://www.youtube.com/watch?v=" + codigo, "youtube")
    return "Abriendo " + titulo
 
def mostrar_lista(url):
    import html, pathlib
    if not videos:
        webbrowser.open(url)
        return
    filas = "".join(
        f'<p><a href="https://www.youtube.com/watch?v={c}">'
        f'<img src="https://i.ytimg.com/vi/{c}/mqdefault.jpg" width="240"> '
        f'{i}. {html.escape(t)}</a></p>'
        for i, (t, c) in enumerate(videos, 1))
    ruta = pathlib.Path.home() / "lua_videos.html"
    ruta.write_text('<meta charset="utf-8">' + filas, encoding="utf-8")
    webbrowser.open(ruta.as_uri())
 
def youtube(frase):
    frase = re.sub(r"\b(?:coloca|colocar|colócame|colocame|ponme|poner|reproducir)\b", "pon", frase)
    frase = frase.replace(" en youtube", "").strip(" .")
    frase = re.sub(r"\b(cloud|clod|clot|clou|claud|clau)\b", "claude", frase)
    m = re.search(r"\bbusca(?:r|me)? (?:en youtube |videos? de )(.+)", frase)
    if m:
        mostrar_lista(buscar_videos(m.group(1)))
        if not videos:
            return "Te muestro los resultados"
        return ". ".join(f"{i}: {t}" for i, (t, c) in enumerate(videos[:3], 1))
 
    m = re.search(r"\b(?:abre|pon|reproduce) (?:el )?(?:video )?(?:número )?(\w+)(?: video)?$", frase)
    if m:
        p = m.group(1)
        numero = int(p) if p.isdecimal() else POSICIONES.get(p)
        if numero:
            if 1 <= numero <= len(videos):
                return ver(numero)
            return portada(frase)
 
    m = re.search(r"\b(?:pon|reproduce|abre(?= (?:el|un) video)) (?:(?:el|un) video (?:de |llamado )?)?(.+)", frase)
    if m:
        pedido = m.group(1)
        for i, (titulo, codigo) in enumerate(videos, 1):
            if pedido in titulo.lower():
                return ver(i)
        url = buscar_videos(pedido)
        if videos:
            return ver(1)
        webbrowser.open(url)
        return "Te muestro los resultados"
    return None
 
def portada(frase):
    frase = re.sub(r"\bvideos\b(?= del inicio| de la portada|$)", "video 2", frase)
    frase = re.sub(r"\b(video|posición|número) (?:do|vos|los)\b", r"\1 2", frase)
    otros = {"sexto": 6, "seis": 6, "séptimo": 7, "siete": 7, "octavo": 8,
             "ocho": 8, "noveno": 9, "nueve": 9, "décimo": 10, "diez": 10}
    numeros = {**POSICIONES, **otros}
    cifra = re.search(r"\d+", frase)
    if cifra:
        numero = int(cifra.group())
    else:
        numero = next((numeros[p.strip(".,")] for p in frase.split()
                       if p.strip(".,") in numeros), None)
    if not numero:
        return "Dime el número del video"
 
    puntos = {}
    if os.path.exists(ARCHIVO):
        with open(ARCHIVO) as f:
            for linea in f:
                n, x, y = map(int, linea.split())
                puntos[n] = (x, y)
 
    if "guarda" in frase:
        time.sleep(5)  # pon el mouse sobre el video
        puntos[numero] = posicion_mouse()
        with open(ARCHIVO, "w") as f:
            for n, (x, y) in puntos.items():
                f.write(f"{n} {x} {y}\n")
        return f"Guardé la posición {numero}"
 
    if numero not in puntos:
        return f"Primero dime: guarda posición {numero}"
    if re.match(r"(\(\d+\) )?YouTube( -| and| y )", titulo_de(ultima)):
        windll.user32.SetForegroundWindow(ultima)  # ya está en el inicio
        time.sleep(0.5)
    else:
        abrir_en_pestana("https://www.youtube.com", "youtube")
        time.sleep(4)
    clic(*puntos[numero])
    return f"Abriendo el video {numero} del inicio"
 
def guardar_seguidas(frase):
    import winsound
    cifra = re.search(r"\d+", frase)
    total = int(cifra.group()) if cifra else 6
    lineas = []
    for n in range(1, total + 1):
        winsound.Beep(800, 200)      # pitido: mueve el mouse al siguiente video
        time.sleep(4)
        x, y = posicion_mouse()
        lineas.append(f"{n} {x} {y}\n")
        winsound.Beep(1400, 200)     # pitido agudo: guardado
        time.sleep(0.5)
    with open(ARCHIVO, "w") as f:
        f.writelines(lineas)
    return f"Guardé {total} posiciones"
 
 
# ---------- Steam ----------
 
 
 
 
# ---------- Discord ----------
 
def abrir_discord():
    os.startfile("discord://")
    for _ in range(20):
        time.sleep(0.5)
        if "Discord" in titulo_de(windll.user32.GetForegroundWindow()):
            return True
    return False
 
def guardar_canal(frase):
    m = re.search(r"\bguarda (?:el )?canal (?:de voz )?(.+)", frase)
    if not m:
        return None
    enlace = subprocess.run(["powershell", "-NoProfile", "-Command", "Get-Clipboard"],
                            capture_output=True, text=True,
                            creationflags=subprocess.CREATE_NO_WINDOW).stdout.strip()
    if not enlace.startswith("https://discord.com/channels/"):
        return "Primero copia el enlace del canal"
    canal = m.group(1).strip(" .")
    CANALES_VOZ[canal] = enlace
    with open(ARCHIVO_CANALES, "w", encoding="utf-8") as f:
        json.dump(CANALES_VOZ, f)
    return "Guardé el canal " + canal
 
def guardar_boton():
    time.sleep(5)  # pon el mouse sobre el botón
    x, y = posicion_mouse()
    with open(ARCHIVO_UNIRSE, "w") as f:
        f.write(f"{x} {y}")
    return "Guardé el botón"
 
def unirse():
    if not os.path.exists(ARCHIVO_UNIRSE):
        return False
    time.sleep(2.5)  # espera a que cargue el canal
    activa = windll.user32.GetForegroundWindow()
    if "Discord" not in titulo_de(activa):
        return False
    windll.user32.ShowWindow(activa, 3)  # maximiza Discord
    time.sleep(1)
    with open(ARCHIVO_UNIRSE) as f:
        x, y = map(int, f.read().split())
    clic(x, y)
    return True
 
def discord(frase):
    entrar = re.search(r"\b(?:entra|métete|metete|únete|unete)\w* (?:al |a |en )?(?:el )?"
                       r"(servidor|canal de voz|canal) (?:de |llamado )?(.+)", frase)
    escribir = re.match(r"escribe (.+)", frase)
    if not (entrar or escribir or re.search(r"\babr\w* (?:el )?discord", frase)):
        return None
    if entrar and entrar.group(1) == "canal de voz":
        canal = entrar.group(2).strip(" .")
        if canal not in CANALES_VOZ:
            return "No tengo el enlace del canal " + canal
        antes_estaba = ultima
        os.startfile(CANALES_VOZ[canal].replace("https://discord.com/", "discord://-/"))
        unido = unirse()
        time.sleep(1)
        windll.user32.keybd_event(0x12, 0, 0, 0)  # Alt: permite cambiar de ventana
        windll.user32.SetForegroundWindow(antes_estaba)
        windll.user32.keybd_event(0x12, 0, 2, 0)
        if unido:
            return "Uniéndome a " + canal
        return "Abrí el canal, pero no pude unirme"
    if escribir and not preguntar(f"¿Enviar «{escribir.group(1)}»?"):
        return "No envié nada"
    if not abrir_discord():
        return "No pude abrir Discord"
    if entrar:
        tipo, destino = entrar.group(1), entrar.group(2).strip(" .")
        marca = {"servidor": "*", "canal": "#"}[tipo]
        pulsa(0x4B, control=True)  # Ctrl+K, buscador de Discord
        pegar(marca + destino)
        time.sleep(1)
        pulsa(0x0D)  # Enter
        return "Entrando a " + destino
    if escribir:
        pegar(escribir.group(1))
        pulsa(0x0D)
        return "Enviado"
    return "Abriendo Discord"
 
 
callar = threading.Event()

def leer_pagina(solo_marcado=False):
    navegadores = ("Chrome", "Edge", "Opera", "Firefox", "Brave")
    if not any(n in titulo_de(ultima) for n in navegadores):
        return "Primero abre la página en el navegador"
    windll.user32.SetForegroundWindow(ultima)
    time.sleep(0.5)
    subprocess.run("clip", input="", text=True, creationflags=subprocess.CREATE_NO_WINDOW)
    if not solo_marcado:
        pulsa(0x41, control=True)  # Ctrl+A
    pulsa(0x43, control=True)      # Ctrl+C
    orden = "[Console]::OutputEncoding=[Text.Encoding]::UTF8; Get-Clipboard -Raw"
    texto = subprocess.run(["powershell", "-NoProfile", "-Command", orden],
                           capture_output=True, encoding="utf-8", errors="ignore",
                           creationflags=subprocess.CREATE_NO_WINDOW).stdout
    if not solo_marcado:
        parrafos = []
        for linea in texto.splitlines():
            linea = linea.strip()
            if parrafos and linea.startswith(("Referencias", "Véase también")):
                break  # lo que sigue ya no interesa
            if len(linea) > 100 and "." in linea:
                parrafos.append(linea)
        texto = " ".join(parrafos)
    texto = re.sub(r"\[[^\]]{1,10}\]", "", texto)  # quita [1], [nota 2]
    return " ".join(texto.split())[:5000] or "No encontré texto para leer"


def word_al_frente():
    return titulo_de(windll.user32.GetForegroundWindow()).endswith("Word")

def dictar_en_word():
    import winsound
    try:
        os.startfile("winword", arguments="/w")  # documento en blanco
    except OSError:
        return "No encontré Word en este computador"
    for _ in range(30):
        time.sleep(0.5)
        if word_al_frente():
            break
    else:
        return "No pude abrir Word"

    oido = sr.Recognizer()
    with sr.Microphone(device_index=MICROFONO) as micro:
        oido.adjust_for_ambient_noise(micro, duration=1)
        winsound.Beep(1200, 250)  # pitido: ya puedes dictar
        while True:
            try:
                audio = oido.listen(micro, timeout=5, phrase_time_limit=15)
                dicho = oido.recognize_google(audio, language="es-CL")
            except (sr.WaitTimeoutError, sr.UnknownValueError):
                continue
            except sr.RequestError:
                return "Se cortó el internet, terminé el dictado"
            print("Dictado:", dicho)
            orden = dicho.lower().strip(" .")
            if "terminar dictado" in orden or "termina el dictado" in orden:
                return "Dictado terminado"
            if not word_al_frente():
                continue  # fuera de Word no escribe nada
            if orden == "nuevo párrafo":
                pulsa(0x0D)  # Enter
            elif orden in ("punto", "coma"):
                pulsa(0x08)  # borra el espacio anterior
                pegar(". " if orden == "punto" else ", ")
            else:
                pegar(dicho + " ")

CONTROL_MEDIA = r"""
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$m = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' } | Select-Object -First 1
function esperar($op, $tipo) { $t = $m.MakeGenericMethod($tipo).Invoke($null, @($op)); $null = $t.Wait(5000); $t.Result }
$gestor = [Windows.Media.Control.GlobalSystemMediaTransportControlsSessionManager,Windows.Media.Control,ContentType=WindowsRuntime]
$s = (esperar ($gestor::RequestAsync()) $gestor).GetSessions() | Where-Object { $_.SourceAppUserModelId -match 'opera|chrome|edge|firefox|brave' } | Select-Object -First 1
if (-not $s) { exit }
if ($accion -eq 'pausa') { $op = $s.TryTogglePlayPauseAsync() }
elseif ($accion -eq 'siguiente') { $op = $s.TrySkipNextAsync() }
else {
    $t = $s.GetTimelineProperties()
    $p = $t.Position
    if ($s.GetPlaybackInfo().PlaybackStatus -eq 'Playing') { $p += [DateTimeOffset]::Now - $t.LastUpdatedTime }
    $n = [Math]::Max(0, $p.Ticks + [int]$accion * 10000000)
    $op = $s.TryChangePlaybackPositionAsync([long]$n)
}
esperar $op ([bool])
"""
def control_media(accion):
    if accion == "pausa":
        pulsa(0xB3)  # tecla multimedia reproducir/pausar
        return True
    salida = subprocess.run(["powershell", "-NoProfile", "-Command",
                             f"$accion = '{accion}'\n" + CONTROL_MEDIA],
                            capture_output=True, text=True, errors="ignore",
                            creationflags=subprocess.CREATE_NO_WINDOW)
    if salida.stderr:
        print("Error multimedia:", salida.stderr[:500])
    return "True" in salida.stdout

def cuanto_saltar(frase):
    palabras = {"un": 1, "una": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5,
                "seis": 6, "siete": 7, "ocho": 8, "nueve": 9, "diez": 10,
                "quince": 15, "veinte": 20, "treinta": 30}
    if "medio minuto" in frase:
        return 30
    cifra = re.search(r"\d+", frase)
    if cifra:
        n = int(cifra.group())
    else:
        n = next((palabras[p] for p in frase.split() if p in palabras), None)
    if n is None:
        return 10  # sin número: 10 segundos
    if "minuto" in frase:
        return n * 60
    if "segundo" in frase:
        return n
    return n * 10  # "3 veces" o solo "3"

ARCHIVO_VENTANITA = os.path.join(CASA, "lua_ventanita.txt")

def guardar_ventanita():
    time.sleep(5)  # deja el mouse sobre el icono
    x, y = posicion_mouse()
    with open(ARCHIVO_VENTANITA, "w") as f:
        f.write(f"{x} {y}")
    return "Guardé la ventanita"

def volver_ventanita():
    if not os.path.exists(ARCHIVO_VENTANITA):
        return "Primero dime: guarda ventanita"
    with open(ARCHIVO_VENTANITA) as f:
        x, y = map(int, f.read().split())
    antes_x, antes_y = posicion_mouse()
    windll.user32.SetCursorPos(x + 20, y + 20)
    time.sleep(0.3)
    windll.user32.SetCursorPos(x, y)
    windll.user32.mouse_event(1, 1, 0, 0, 0)  # mueve un poco: aparecen los botones
    time.sleep(0.5)
    clic(x, y)
    time.sleep(0.3)
    windll.user32.SetCursorPos(antes_x, antes_y)
    return "Video en su tamaño original"

ARCHIVO_FLOTAR = os.path.join(CASA, "lua_flotar.txt")

def guardar_flotar():
    time.sleep(5)  # deja el mouse sobre el botón de ventanita
    x, y = posicion_mouse()
    with open(ARCHIVO_FLOTAR, "w") as f:
        f.write(f"{x} {y}")
    return "Guardé el botón de ventanita"


def traer_ventana(h):
    if windll.user32.GetForegroundWindow() == h:
        return  # ya está al frente
    windll.user32.keybd_event(0x12, 0, 0, 0)  # Alt abajo
    windll.user32.keybd_event(0x11, 0, 0, 0)  # Ctrl: evita que se abra el menú
    windll.user32.keybd_event(0x11, 0, 2, 0)
    windll.user32.SetForegroundWindow(h)
    windll.user32.keybd_event(0x12, 0, 2, 0)  # Alt arriba
    time.sleep(0.5)

def buscar_youtube():
    encontradas = []
    tipo = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def revisar(h, _):
        if windll.user32.IsWindowVisible(h) and "YouTube" in titulo_de(h):
            encontradas.append(h)
        return True
    windll.user32.EnumWindows(tipo(revisar), 0)
    return encontradas[0] if encontradas else None

def poner_ventanita():
    if not os.path.exists(ARCHIVO_FLOTAR):
        return "Primero dime: guarda ventana"
    youtube_abierto = buscar_youtube()
    if not youtube_abierto:
        return "No encuentro YouTube a la vista en el navegador"
    antes = ultima
    if windll.user32.IsIconic(youtube_abierto):
        windll.user32.ShowWindow(youtube_abierto, 9)
    traer_ventana(youtube_abierto)
    with open(ARCHIVO_FLOTAR) as f:
        x, y = map(int, f.read().split())
    windll.user32.SetCursorPos(x, y + 40)
    time.sleep(0.3)
    windll.user32.SetCursorPos(x, y)
    windll.user32.mouse_event(1, 1, 0, 0, 0)
    time.sleep(0.5)
    clic(x, y)
    time.sleep(0.5)
    traer_ventana(antes)
    return "Video en ventana"

APPS = {}

def sin_tildes(texto):
    import unicodedata
    texto = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in texto if not unicodedata.combining(c))

def escanear_apps():
    orden = ("[Console]::OutputEncoding=[Text.Encoding]::UTF8; "
             "Get-StartApps | ConvertTo-Json")
    try:
        salida = subprocess.run(["powershell", "-NoProfile", "-Command", orden],
                                capture_output=True, encoding="utf-8", errors="ignore",
                                creationflags=subprocess.CREATE_NO_WINDOW).stdout
        for app in json.loads(salida):
            nombre_app = sin_tildes(app["Name"])
            if "uninstall" not in nombre_app and "desinstalar" not in nombre_app:
                APPS[nombre_app] = app["AppID"]
        print("Encontré", len(APPS), "aplicaciones")
    except (OSError, ValueError, KeyError, TypeError) as e:
        print("No pude escanear las apps:", repr(e))

threading.Thread(target=escanear_apps, daemon=True).start()

def ventana_de(app):
    encontradas = []
    tipo = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    def revisar(h, _):
        titulo = sin_tildes(titulo_de(h))
        pid = wintypes.DWORD()
        windll.user32.GetWindowThreadProcessId(h, byref(pid))
        if not titulo or not windll.user32.IsWindowVisible(h) or pid.value == os.getpid():
            return True
        ruta = ctypes.create_unicode_buffer(500)
        largo = wintypes.DWORD(500)
        proceso = windll.kernel32.OpenProcess(0x1000, False, pid.value)
        if proceso:
            windll.kernel32.QueryFullProcessImageNameW(proceso, 0, ruta, byref(largo))
            windll.kernel32.CloseHandle(proceso)
        exe = os.path.basename(ruta.value).lower().removesuffix(".exe")
        if exe in app.split() or titulo == app or titulo.endswith("- " + app):
            encontradas.append(h)
        return True

    windll.user32.EnumWindows(tipo(revisar), 0)
    return encontradas[0] if encontradas else None
def abrir_app(frase):
    import difflib
    m = re.search(r"\b(?:abre|abrir|inicia|ejecuta) (?:la aplicación |la app |el programa |el |la )?(.+)", frase)
    if not m:
        return None
    pedido = sin_tildes(m.group(1).strip(" ."))
    if pedido in APPS:
        elegida = pedido
    else:
        parecidas = sorted((a for a in APPS if re.search(rf"\b{re.escape(pedido)}\b", a)), key=len)
        parecidas = parecidas or difflib.get_close_matches(pedido, APPS, n=1, cutoff=0.75)
        if not parecidas:
            return None
        elegida = parecidas[0]
    abierta = ventana_de(elegida)
    if abierta:
        if windll.user32.IsIconic(abierta):
            windll.user32.ShowWindow(abierta, 9)  # la restaura
        traer_ventana(abierta)
        return "Cambiando a " + elegida
    os.startfile("shell:AppsFolder\\" + APPS[elegida])
    return "Abriendo " + elegida

def minimizar(frase):
    m = re.search(r"\bminimi[zs]\w* ?(.*)", frase)
    if not m:
        return None
    pedido = sin_tildes(m.group(1).strip(" ."))
    pedido = re.sub(r"^(la aplicacion |la app |el programa |el |la )", "", pedido)
    if pedido == "todo":
        windll.user32.keybd_event(0x5B, 0, 0, 0)  # tecla Windows
        pulsa(0x4D)                                # M
        windll.user32.keybd_event(0x5B, 0, 2, 0)
        return "Minimicé todo"
    if pedido in ("", "ventana", "esto"):
        windll.user32.ShowWindow(ultima, 6)
        return "Minimizado"
    parecidas = sorted((a for a in APPS if re.search(rf"\b{re.escape(pedido)}\b", a)), key=len)
    abierta = ventana_de(parecidas[0] if parecidas else pedido)
    if not abierta:
        return "No veo abierta " + pedido
    windll.user32.ShowWindow(abierta, 6)
    return "Minimizando " + pedido

def cerrar_app(frase):
    m = re.search(r"\b(?:cierra|cerrar|ciérrame|cierrame) (.+)", frase)
    if not m or re.search(r"\b(modo|ventana|ventanita|flotante)\b", frase):
        return None  # eso es para el video
    pedido = sin_tildes(m.group(1).strip(" ."))
    pedido = re.sub(r"^(la aplicacion |la app |el programa |el |la )", "", pedido)
    parecidas = sorted((a for a in APPS if re.search(rf"\b{re.escape(pedido)}\b", a)), key=len)
    abierta = ventana_de(parecidas[0] if parecidas else pedido)
    if not abierta:
        return "No veo abierta " + pedido
    windll.user32.PostMessageW(abierta, 0x10, 0, 0)  # igual que la X
    return "Cerrando " + pedido

# ---------- clima ----------
ZONAS = {  # la primera es tu zona: (latitud, longitud)
    "Quillota": (-32.88, -71.25),
    "La Cruz": (-32.83, -71.23),
    "La Calera": (-32.79, -71.20),
    "Limache": (-33.00, -71.27),
    "Olmué": (-33.00, -71.19),
    "Valparaíso": (-33.05, -71.62),
    "Santiago": (-33.45, -70.67),
}

def estado_cielo(codigo):
    if codigo == 0:
        return "despejado"
    if codigo <= 2:
        return "parcialmente nublado"
    if codigo == 3:
        return "nublado"
    if codigo <= 48:
        return "con neblina"
    if codigo >= 95:
        return "con tormenta"
    return "con lluvia o nieve"

def lugar_pedido(frase):
    limpia = sin_tildes(frase).strip(" ?¿.!¡")
    limpia = re.sub(r"\b(para hoy|de hoy|hoy|ahora|actual|por favor)\b", "", limpia).strip()
    limpia = re.sub(r"\b((para|de|durante) )?((toda )?(la|esta) )?((proxima|siguiente) )?semana( que viene)?\b", "", limpia)
    limpia = re.sub(r"\b((para|de|durante) )?(los )?((proximos|siguientes) )?([0-9]+ |siete )?dias( siguientes| que vienen)?\b", "", limpia)
    limpia = " ".join(limpia.split())
    m = re.search(r"\ben (.+)", limpia) or re.search(r"\b(?:de|para) (.+)", limpia)
    if not m:
        return None  # no nombró ningún lugar
    lugar = re.sub(r"^(la ciudad de |la comuna de )", "", m.group(1).strip())
    if lugar in ("la zona", "mi zona", "mi ciudad", "las zonas cercanas",
                 "lluvia", "los alrededores", "todos", "todas las zonas"):
        return None
    for nombre_zona, coordenadas in ZONAS.items():  # una de tu lista
        if lugar == sin_tildes(nombre_zona):
            return nombre_zona, coordenadas
    url = ("https://geocoding-api.open-meteo.com/v1/search?count=1&language=es&name="
           + quote_plus(lugar))
    lugares = json.load(urlopen(url, timeout=8)).get("results")
    if not lugares:
        return lugar, None
    elegido = lugares[0]
    completo = ", ".join(x for x in (elegido["name"], elegido.get("country")) if x)
    return completo, (elegido["latitude"], elegido["longitude"])

def clima(frase):
    try:
        pedido = lugar_pedido(frase)
        if pedido and not pedido[1]:
            return "No encontré el lugar " + pedido[0]
        zonas = dict([pedido]) if pedido else ZONAS
        latitudes = ",".join(str(p[0]) for p in zonas.values())
        longitudes = ",".join(str(p[1]) for p in zonas.values())
        url = ("https://api.open-meteo.com/v1/forecast"
               f"?latitude={latitudes}&longitude={longitudes}"
               "&current=temperature_2m,weather_code"
               "&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max"
               "&timezone=auto&forecast_days=1")
        datos = json.load(urlopen(url, timeout=8))
        if isinstance(datos, dict):  # con un solo lugar no llega una lista
            datos = [datos]
        partes = [f"En {lugar}, {round(d['current']['temperature_2m'])} grados, "
                  f"{estado_cielo(d['current']['weather_code'])}"
                  for lugar, d in zip(zonas, datos)]
        hoy = datos[0]["daily"]
        partes.append(f"Hoy en {next(iter(zonas))}, máxima de {round(hoy['temperature_2m_max'][0])}, "
                      f"mínima de {round(hoy['temperature_2m_min'][0])} "
                      f"y {hoy['precipitation_probability_max'][0]} por ciento de probabilidad de lluvia")
        return ". ".join(partes)
    except (OSError, ValueError, KeyError, IndexError, TypeError):
        return "No pude consultar el clima"
    
def pronostico(frase):
    from datetime import date
    nombres = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
    try:
        pedido = lugar_pedido(frase)
        if pedido and not pedido[1]:
            return "No encontré el lugar " + pedido[0]
        # si no nombras una ciudad, usa la primera de ZONAS
        lugar, (latitud, longitud) = pedido or next(iter(ZONAS.items()))
        url = ("https://api.open-meteo.com/v1/forecast"
               f"?latitude={latitud}&longitude={longitud}"
               "&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max"
               "&timezone=auto&forecast_days=8")  # hoy + 7 días
        d = json.load(urlopen(url, timeout=8))["daily"]
        partes = [f"Pronóstico de los próximos días en {lugar}"]
        for i in range(1, len(d["time"])):  # empieza en 1: salta el día de hoy
            dia = date.fromisoformat(d["time"][i])
            texto = (f"El {nombres[dia.weekday()]} {dia.day}, {estado_cielo(d['weather_code'][i])}, "
                     f"máxima {round(d['temperature_2m_max'][i])}, "
                     f"mínima {round(d['temperature_2m_min'][i])}")
            lluvia = d["precipitation_probability_max"][i]
            if lluvia:  # solo la menciona si hay probabilidad
                texto += f", lluvia {lluvia} por ciento"
            partes.append(texto)
        return ". ".join(partes)
    except (OSError, ValueError, KeyError, IndexError, TypeError):
        return "No pude consultar el pronóstico"
    
# ---------- volumen ----------
def cambiar_volumen(frase):
    try:
        from pycaw.pycaw import AudioUtilities
        control = AudioUtilities.GetSpeakers().EndpointVolume
        actual = round(control.GetMasterVolumeLevelScalar() * 100)

        if re.search(r"silencia|mutea|quita el (volumen|sonido)", frase):
            control.SetMute(1, None)
            return "Sonido silenciado"
        if re.search(r"activa|devuelve|pon el sonido", frase):
            control.SetMute(0, None)
            return "Sonido activado"

        cifra = re.search(r"\d+", frase)
        numero = int(cifra.group()) if cifra else None
        sube = re.search(r"\b(sube|subir|súbele|aumenta)", frase)
        baja = re.search(r"\b(baja|bajar|bájale|disminuye)", frase)

        if numero is not None and (re.search(r"\b(a|al) \d+", frase) or not (sube or baja)):
            nuevo = numero                    # "volumen al 50"
        elif sube:
            nuevo = actual + (numero or 10)   # "sube el volumen 20"
        elif baja:
            nuevo = actual - (numero or 10)
        elif "máximo" in frase:
            nuevo = 100
        else:
            return f"El volumen está en {actual} por ciento"

        nuevo = max(0, min(100, nuevo))
        control.SetMute(0, None)
        control.SetMasterVolumeLevelScalar(nuevo / 100, None)
        return f"Volumen en {nuevo} por ciento"
    except Exception as e:
        print("Error de volumen:", repr(e))
        return "No pude cambiar el volumen"
def responder(frase):
    frase = frase.lower()
    frase = re.sub(r"\b(stim|estim|steem|es tim|estín|estin|istim)\b", "steam", frase)
    print("Escuché:", frase)
    respuesta = comandos_extra(frase)
    if respuesta:
        return respuesta
    if re.search(r"\b(crea|activa|pon)\w* (el )?atajo", frase):
        crear_acceso()
        return "Revisa el aviso en la pantalla"
    if re.search(r"\bactiva\w* (la |el )?(activaci[oó]n|voz)|vuelve a escucharme", frase):
        oye_activo.set()
        return "Activé la activación por voz"
    sin_nombre = re.sub(r"\b(oye|Luna|lúa|luna|por favor)\b", "", frase).strip(" .,!¡")
    if re.fullmatch(r"(des ?act[ií]vate|ci[eé]rrate|cierra te|ap[aá]gate|adi[oó]s|cierra|apaga|cerrar)( ya)?", sin_nombre):
        cerrar_Luna.set()
        return "Adiós, hasta luego"
    if re.search(r"deja de escucharme|(desactiva|apaga)\w* (la |el )?(activaci[oó]n|actividad|activar|voz)", frase):
        oye_activo.clear()
        return "Desactivé la activación por voz"
    if (re.search(r"\b(volumen|sonido|silencia|mutea)", frase)
            and not re.search(r"video|busca", frase)):
        return cambiar_volumen(frase)
    if (re.search(r"\b(clima|temperatura|pron[oó]stico|llover[aá]?|llueve)\b", frase)
            and not re.search(r"video|busca", frase)):
        if re.search(r"pron[oó]stico|semana|pr[oó]ximos d[ií]as|siguientes d[ií]as", frase):
            return pronostico(frase)
        return clima(frase)
    if re.search(r"\bres[uú]m", frase) and not re.search(r"video|busca", frase):
        return resumir(ultimo_dicho)
    if re.match(r"(oye |luna |dime )*(pregunta|expl[ií]came|investiga|qui[eé]n|por qu[eé])\b", frase):
        return consultar_ia(frase)
    if re.search(r"pesta[ñn]a", frase):
        frase = re.sub(r"\bcierre\b", "cierra", frase)
        return cerrar_pestana(frase) or "No entendí qué pestaña cerrar"
    respuesta = cerrar_app(frase)
    if respuesta:
        return respuesta
    respuesta = minimizar(frase)
    if respuesta:
        return respuesta
    frase = re.sub(r"\b(cloud|clod|clot|clou|claud)\b", "claude", frase)
    if re.search(r"\bventana\b", frase):
        if "guarda" in frase:
            return guardar_ventanita() if "cierr" in frase else guardar_flotar()
        if re.search(r"cierr|cerr|quita|vuelve|original|saca", frase):
            return volver_ventanita()
        return poner_ventanita()
    if "ventanita" in frase:
        if "guarda" in frase:
            return guardar_flotar() if "modo" in frase else guardar_ventanita()
        if re.search(r"cerrar|cierra|quita|vuelve|original|saca", frase):
            return volver_ventanita()
        return poner_ventanita()
    if re.search(r"\b(abr\w+|dict\w+)\b.*\bword\b", frase):
        return dictar_en_word()
    if (re.search(r"juego|steam|\bofertas\b", frase) and "busca" not in frase
            and re.search(r"ofert|rebaj|descuento|gratis", frase)):
        respuestas = []
        if re.search(r"ofert|rebaj|descuento", frase):
            respuestas.append(ofertas_steam(False))
        if "gratis" in frase:
            respuestas.append(ofertas_steam(True))
        return ". ".join(respuestas)
    if re.search(r"\bl[eé]+(r|me|eme)?\b", frase) and re.search(r"p[aá]gina", frase):
        return leer_pagina()
    if "guarda" in frase and "botón" in frase:
        return guardar_boton()
    respuesta = guardar_canal(frase) or discord(frase)
    if respuesta:
        return respuesta
 
    descarga = re.search(r"\bdescarga\w* (.+)", frase)
    if descarga:
        cosa = descarga.group(1).strip(" .")
        webbrowser.open("https://www.google.com/search?q="
                        + quote_plus(cosa + " descargar sitio oficial"))
        return "Te muestro dónde descargar " + cosa
 
    canal = re.search(r"\b(b[uú]sca|abre)\w* (?:el |un )?(?:canal|canales) (?:de |del )?(.+)", frase)
    if canal:
        pedido = canal.group(2).replace(" en youtube", "").strip(" .")
        pedido = CANALES.get(pedido, pedido)
        if pedido.startswith("@"):
            url = "https://www.youtube.com/" + pedido  # canal exacto
        else:
            url = ("https://www.youtube.com/results?search_query="
                   + quote_plus(pedido) + "&sp=EgIQAg%253D%253D")  # solo canales
        webbrowser.open(url)
        return "Mostrando el canal " + pedido.lstrip("@")
 
    tecla = None
    if re.search(r"\b(paus\w*|detén el video|continúa|continua|reanuda)\b", frase):
        tecla, texto = 0x4B, "Listo"          # K: pausar o continuar
    elif re.search(r"\badelant\w*", frase):
        tecla, texto = 0x4C, "Adelantando"    # L: 10 segundos adelante
    elif re.search(r"retroce|atrasa|devuelve", frase):
        tecla, texto = 0x4A, "Retrocediendo"  # J: 10 segundos atrás
    elif re.search(r"salir de pantalla|quita la pantalla|encoge|encóge|achic|achíc", frase):
        tecla, texto = 0x1B, "Saliendo de pantalla completa"  # Esc
    elif re.search(r"pantalla completa", frase):
        tecla, texto = 0x46, "Pantalla completa"  # F
    elif re.search(r"expand|expánd|agrand|agránd", frase):
        tecla, texto = 0x49, "Expandiendo"        # I: sale de la miniatura
    elif re.search(r"modo cine", frase):
        tecla, texto = 0x54, "Modo cine"          # T
    elif re.search(r"miniatura|mini reproductor", frase):
        tecla, texto = 0x49, "Mini reproductor"   # I
    if "siguiente" in frase:
        return "Siguiente" if control_media("siguiente") else "No pude cambiar de video"
    if tecla in (0x4B, 0x4C, 0x4A):  # sin cambiar de ventana
        accion = "pausa"
        if tecla != 0x4B:
            segundos = cuanto_saltar(frase)
            accion = str(segundos if tecla == 0x4C else -segundos)
        return texto if control_media(accion) else "No pude controlar el video"
    if tecla:
        windll.user32.SetForegroundWindow(ultima)
        time.sleep(0.3)
        windll.user32.keybd_event(tecla, 0, 0, 0)
        windll.user32.keybd_event(tecla, 0, 2, 0)
        return texto
 
    if "posiciones" in frase:
        return guardar_seguidas(frase)
    if "posición" in frase or "del inicio" in frase or (
            "video" in frase and ("inicio" in frase or "portada" in frase)):
        return portada(frase)
    if "sube" in frase or "al inicio" in frase:
        teclas(0x11, 0x24)  # Ctrl + Inicio
        return "Subiendo al inicio"
    if re.search(r"atrás|atras|volver|vuelve|regresa", frase):
        teclas(0x12, 0x25)  # Alt + flecha izquierda
        return "Volviendo atrás"
    if "inicio de youtube" in frase or "portada" in frase:
        abrir_en_pestana("https://www.youtube.com", "youtube")
        return "Abriendo el inicio de YouTube"
 
    respuesta = steam(frase)
    if respuesta:
        return respuesta
    if "programas" in frase:
        return "Puedo instalar " + ", ".join(PROGRAMAS) + " y otros que estén en winget"
    if "instala" in frase:
        return instalar(frase)
 
    respuesta = youtube(frase)
    if respuesta:
        return respuesta
    respuesta = abrir_app(frase)
    if respuesta:
        return respuesta
 
    busqueda = re.search(r"\b(?:busca|buscar|búscame) (.+)", frase)
    if busqueda:
        if "google" in frase or "navegador" in frase:
            webbrowser.open("https://www.google.com/search?q=" + quote_plus(busqueda.group(1)))
            return "Buscando " + busqueda.group(1)
        return buscar_en_internet(busqueda.group(1))
 
    if "abre" in frase or "abrir" in frase:
        for pagina, url in PAGINAS.items():
            if pagina in frase:
                abrir_en_pestana(url, pagina)
                return "Abriendo " + pagina
        return "No tengo esa página en mi lista"
 
    if "hola" in frase:
        return "Hola, soy Luna"
    if "nombre" in frase:
        return "Me llamo Luna"
    return consultar_ia(frase)
 
 
# ---------- micrófono y voz ----------
 
def bajar_volumen():
    try:
        from pycaw.pycaw import AudioUtilities
        volumen = AudioUtilities.GetSpeakers().EndpointVolume
        antes_volumen = volumen.GetMasterVolumeLevelScalar()
        volumen.SetMasterVolumeLevelScalar(min(antes_volumen, 0.10), None)  # baja a 10%
        return lambda: volumen.SetMasterVolumeLevelScalar(antes_volumen, None)
    except Exception as e:
        print("No pude bajar el volumen:", repr(e))
        return lambda: None
 
def escuchar():
    with sr.Microphone(device_index=MICROFONO) as micro:
        trozos = []
        restaurar = bajar_volumen()
        try:
            while grabando.is_set():
                trozos.append(micro.stream.read(micro.CHUNK))
        finally:
            restaurar()
        rate, ancho = micro.SAMPLE_RATE, micro.SAMPLE_WIDTH
 
    muestras = array.array("h", b"".join(trozos))
    nivel = max(map(abs, muestras), default=0)
    print("Nivel de tu voz:", nivel, "de 32767")
    if nivel < 500:
        print("Micrófonos disponibles:")
        for i, n in enumerate(sr.Microphone.list_microphone_names()):
            print(i, n)
        return "Casi no me llega sonido del micrófono"
    ganancia = min(8, 25000 / nivel)  # sube la voz baja
    if ganancia > 1:
        muestras = array.array("h", (int(m * ganancia) for m in muestras))
    audio = sr.AudioData(muestras.tobytes(), rate, ancho)
    with open(os.path.join(CASA, "lua_prueba.wav"), "wb") as f:
        f.write(audio.get_wav_data())  # para revisar lo que escuchó
    return responder(sr.Recognizer().recognize_google(audio, language="es-CL"))


sonando = threading.Event()


def conversar():
    global estado
    comtypes.CoInitialize()
    try:
        try:
            respuesta = escuchar()
        except sr.UnknownValueError:
            respuesta = "No te escuché bien"
        except sr.RequestError:
            respuesta = "Necesito internet para escucharte"
        except Exception as e:
            print("Error:", repr(e))
            respuesta = "Tuve un error"
        print("Luna:", respuesta)
        estado = "hablando"
        hablar(respuesta)
    finally:
        grabando.clear()
        estado = "quieta"

# ---------- IA y resumen ----------
MODELO_IA = "gemini-3.5-flash-lite"
ultimo_dicho = ""
pedir_resumen = threading.Event()


def resumir(texto):
    if not texto:
        return "Todavía no tengo nada que resumir"
    return consultar_ia("Resume solo los puntos importantes de esto: " + texto, False)

def oir_callar(voz, texto):
    oido = sr.Recognizer()
    propio = set(re.findall(r"\w+", sin_tildes(texto)))

    def revisar(audio):
        try:
            dicho = oido.recognize_google(audio, language="es-CL")
        except (sr.UnknownValueError, sr.RequestError):
            return
        print("Mientras hablo oí:", dicho)
        # ignora las palabras que ella misma está diciendo
        for palabra in re.findall(r"\w+", sin_tildes(dicho)):
            if palabra in propio or voz.poll() is not None:
                continue
            if re.fullmatch(r"call\w*|silencio|basta|para|detente|stop", palabra):
                callar.set()
            elif palabra.startswith("resum"):
                pedir_resumen.set()
                callar.set()

    try:
        with sr.Microphone(device_index=MICROFONO) as micro:
            anterior = b""
            while voz.poll() is None and not callar.is_set():
                trozo = oido.record(micro, duration=1.2).frame_data
                audio = sr.AudioData(anterior + trozo, micro.SAMPLE_RATE, micro.SAMPLE_WIDTH)
                anterior = trozo  # se repite para no cortar palabras
                threading.Thread(target=revisar, args=(audio,), daemon=True).start()
    except Exception as e:
        print("No pude escuchar mientras hablo:", repr(e))


        # ---------- varias IAs ----------
def instruccion():
    quien = segun_genero("un asistente", "una asistente")
    genero = segun_genero("masculino", "femenino")
    ejemplo = segun_genero("estoy listo", "estoy lista")
    return (f"Eres {nombre_aspecto_actual()}, {quien} de voz. Habla de ti en género {genero}, "
            f"por ejemplo «{ejemplo}». Responde en español, breve, sin listas "
            "ni símbolos. Si no sabes algo, dilo y no inventes.")

def leer_clave(archivo):
    try:
        with open(os.path.join(CASA, archivo)) as f:
            return f.read().strip()
    except OSError:
        return ""

def enviar(url, datos, cabeceras):
    from urllib.request import Request
    cabeceras = {"Content-Type": "application/json", "User-Agent": "Luna", **cabeceras}
    pedido = Request(url, data=json.dumps(datos).encode("utf-8"), headers=cabeceras)
    return json.load(urlopen(pedido, timeout=30))

def consultar_gemini(pregunta, buscar):
    clave = leer_clave("lua_gemini.txt")
    if not clave:
        return None
    datos = {"system_instruction": {"parts": [{"text": instruccion()}]},
             "contents": [{"parts": [{"text": pregunta}]}]}
    if buscar:
        datos["tools"] = [{"google_search": {}}]
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODELO_IA}:generateContent"
    try:
        r = enviar(url, datos, {"x-goog-api-key": clave})
        return "".join(p.get("text", "") for p in r["candidates"][0]["content"]["parts"]).strip()
    except (OSError, ValueError, KeyError, IndexError) as e:
        print("Error de Gemini:", repr(e))
        return consultar_gemini(pregunta, False) if buscar else None

def consultar_compatible(url, modelo, archivo, pregunta):  # ChatGPT y Groq
    clave = leer_clave(archivo)
    if not clave:
        return None
    datos = {"model": modelo, "messages": [
        {"role": "system", "content": instruccion()},
        {"role": "user", "content": pregunta}]}
    try:
        r = enviar(url, datos, {"Authorization": "Bearer " + clave})
        return r["choices"][0]["message"]["content"].strip()
    except (OSError, ValueError, KeyError, IndexError, AttributeError) as e:
        print("Error en", modelo, repr(e))
        return None

def consultar_claude(pregunta):
    clave = leer_clave("lua_claude.txt")
    if not clave:
        return None
    datos = {"model": "claude-haiku-5-5", "max_tokens": 1000, "system": instruccion(),
             "messages": [{"role": "user", "content": pregunta}]}
    try:
        r = enviar("https://api.anthropic.com/v1/messages", datos,
                   {"x-api-key": clave, "anthropic-version": "2023-06-01"})
        return "".join(b.get("text", "") for b in r["content"]).strip()
    except (OSError, ValueError, KeyError) as e:
        print("Error de Claude:", repr(e))
        return None

def consultar_ia(pregunta, buscar=True):
    ias = {
        "Gemini": lambda: consultar_gemini(pregunta, buscar),
        "Groq": lambda: consultar_compatible(
            "https://api.groq.com/openai/v1/chat/completions",
            "openai/gpt-oss-120b", "lua_groq.txt", pregunta),
        "ChatGPT": lambda: consultar_compatible(
            "https://api.openai.com/v1/chat/completions",
            "gpt-6-luna", "lua_openai.txt", pregunta),
        "Claude": lambda: consultar_claude(pregunta),
    }
    if not buscar:  # para resúmenes basta con una
        respuesta = next((r for r in (f() for f in ias.values()) if r), None)
    else:
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor() as grupo:
            tareas = {n: grupo.submit(f) for n, f in ias.items()}
        respuestas = {n: t.result() for n, t in tareas.items() if t.result()}
        for n, r in respuestas.items():
            print(f"{n} dice: {r}")
        respuesta = next(iter(respuestas.values()), None)
        if len(respuestas) > 1:
            juez = (f"Pregunta: {pregunta}\nRespuestas de varias IAs: "
                    f"{json.dumps(respuestas, ensure_ascii=False)}\n"
                    "Verifica en internet y da una sola respuesta correcta. "
                    "Si no se puede confirmar algo, dilo.")
            respuesta = consultar_gemini(juez, True) or respuesta
    if respuesta:
        return respuesta.replace("*", "")
    if not any(leer_clave(a) for a in ARCHIVOS_IA):
        return "No pude consultar ninguna IA. Conéctame desde el engranaje, en Conectar una IA"
    return "No pude consultar ninguna IA"


def wikipedia(tema):
    from urllib.request import Request
    url = ("https://es.wikipedia.org/w/api.php?action=query&format=json"
           "&generator=search&gsrlimit=1&prop=extracts&exintro=1&explaintext=1"
           "&gsrsearch=" + quote_plus(tema))
    try:
        r = json.load(urlopen(Request(url, headers={"User-Agent": "Luna/1.0"}), timeout=10))
        pagina = next(iter(r["query"]["pages"].values()))
        return [("Wikipedia", pagina["extract"][:1500])]
    except (OSError, ValueError, KeyError, StopIteration):
        return []

def buscar_en_internet(tema):
    fuentes = wikipedia(tema) + paginas_web(tema)
    if not fuentes:
        return "No encontré información en internet"
    print("Fuentes:", ", ".join(n for n, t in fuentes))
    texto = "\n".join(f"{n}: {t}" for n, t in fuentes)
    respuesta = consultar_ia(
        f"Responde sobre '{tema}' usando solo estas fuentes. Da prioridad a lo que "
        f"coincide en varias y avisa si se contradicen.\n{texto}", False)
    if respuesta.startswith("No pude"):  # sin IA: lee lo que encontró
        return ". ".join(f"Según {n}: {t}" for n, t in fuentes[:3])
    return respuesta

# ---------- desplazar y abrir por posición ----------
resultados = []   # (título, enlace) de tu última búsqueda
bajando = threading.Event()
paso = 30

PARAR = (r"\b(para|parar|párate|parate|alto|detente|detén|deten|stop|frena|basta|"
         r"ya|listo|quieta|quieto|suficiente|ahí)\b")

def desplazar():
    oido = sr.Recognizer()

    def revisar(audio):
        try:
            dicho = oido.recognize_google(audio, language="es-CL").lower()
        except (sr.UnknownValueError, sr.RequestError):
            return
        if re.search(PARAR, dicho):
            bajando.clear()

    def oir_parar():
        with sr.Microphone(device_index=MICROFONO) as micro:
            anterior = b""
            while bajando.is_set():
                trozo = oido.record(micro, duration=0.7).frame_data
                audio = sr.AudioData(anterior + trozo, micro.SAMPLE_RATE, micro.SAMPLE_WIDTH)
                anterior = trozo  # se repite para no cortar palabras
                threading.Thread(target=revisar, args=(audio,), daemon=True).start()

    traer_ventana(ultima)
    area_v = wintypes.RECT()
    windll.user32.GetWindowRect(ultima, byref(area_v))
    windll.user32.SetCursorPos((area_v.left + area_v.right) // 2,
                               (area_v.top + area_v.bottom) // 2)
    threading.Thread(target=oir_parar, daemon=True).start()
    fin = time.time() + 120  # se detiene solo a los 2 minutos
    while bajando.is_set() and time.time() < fin:
        if windll.user32.GetAsyncKeyState(0x1B) & 0x8000:  # tecla Esc
            break
        windll.user32.mouse_event(0x0800, 0, 0, -paso, 0)
        time.sleep(0.05)
    bajando.clear()

_buscar_videos = buscar_videos
def buscar_videos(tema):
    url = _buscar_videos(tema)
    resultados[:] = [(t, "https://www.youtube.com/watch?v=" + c) for t, c in videos]
    return url

def mostrar_resultados():
    import html, pathlib
    filas = "".join(f'<p>{i}. <a href="{html.escape(u)}">{html.escape(t)}</a></p>'
                    for i, (t, u) in enumerate(resultados, 1))
    ruta = pathlib.Path.home() / "lua_resultados.html"
    ruta.write_text('<meta charset="utf-8">' + filas, encoding="utf-8")
    webbrowser.open(ruta.as_uri())

def buscar_canales(tema):
    url = ("https://www.youtube.com/results?search_query=" + quote_plus(tema)
           + "&sp=EgIQAg%253D%253D")
    try:
        pagina = urlopen(url, timeout=8).read().decode("utf-8", "ignore")
    except OSError:
        return "No pude buscar canales"
    patron = (r'"channelRenderer":\{"channelId":"([\w-]+)",'
              r'"title":\{"simpleText":("(?:[^"\\]|\\.)*")')
    resultados[:] = [(json.loads(t), "https://www.youtube.com/channel/" + c)
                     for c, t in re.findall(patron, pagina)[:10]]
    if not resultados:
        webbrowser.open(url)
        return "Te muestro los canales"
    mostrar_resultados()
    return ". ".join(f"{i}: {t}" for i, (t, u) in enumerate(resultados[:3], 1))

def paginas_web(tema):
    from urllib.request import Request
    from urllib.parse import unquote
    import html
    url = "https://html.duckduckgo.com/html/?kl=cl-es&q=" + quote_plus(tema)
    try:
        pedido = Request(url, headers={"User-Agent": "Mozilla/5.0"})
        pagina = urlopen(pedido, timeout=10).read().decode("utf-8", "ignore")
    except OSError as e:
        print("Error al buscar:", repr(e))
        return []
    fuentes, enlaces = [], []
    for enlace, texto in re.findall(
            r'class="result__snippet" href="([^"]+)"[^>]*>(.*?)</a>', pagina, re.S):
        real = re.search(r"uddg=([^&]+)", enlace)
        if not real:
            continue
        real = unquote(real.group(1))
        sitio = real.split("/")[2].removeprefix("www.")
        if "duckduckgo.com" in sitio:  # anuncios
            continue
        fuentes.append((sitio, html.unescape(re.sub(r"<[^>]+>", "", texto))))
        enlaces.append((sitio, real))
    resultados[:] = enlaces[:5]
    return fuentes[:5]

def enlaces_de_google():
    import html
    u, k = windll.user32, windll.kernel32
    u.GetClipboardData.restype = ctypes.c_void_p
    k.GlobalLock.restype = ctypes.c_void_p
    k.GlobalLock.argtypes = k.GlobalUnlock.argtypes = k.GlobalSize.argtypes = [ctypes.c_void_p]
    k.GlobalSize.restype = ctypes.c_size_t

    traer_ventana(ultima)
    pulsa(0x41, control=True)  # Ctrl+A
    pulsa(0x43, control=True)  # Ctrl+C
    formato = u.RegisterClipboardFormatW("HTML Format")
    if not u.OpenClipboard(None):
        return []
    datos = b""
    dato = u.GetClipboardData(formato)
    if dato:
        puntero = k.GlobalLock(dato)
        datos = ctypes.string_at(puntero, k.GlobalSize(dato))
        k.GlobalUnlock(dato)
    u.CloseClipboard()

    patron = r'<a\b[^>]*?href="(http[^"]+)"[^>]*>(?:(?!</a>).)*?<h3\b[^>]*>(.*?)</h3>'
    enlaces = []
    for url, titulo in re.findall(patron, datos.decode("utf-8", "ignore"), re.S):
        if "/aclk" not in url:  # salta anuncios
            limpio = html.unescape(re.sub(r"<[^>]+>", "", titulo)).strip()
            enlaces.append((limpio, html.unescape(url)))
    return enlaces

abiertas = []  # (pestaña anterior, pestaña nueva)

def titulo_actual():
    return re.sub(r"^\(\d+\) ", "", titulo_pestana(ultima))  # sin el contador

def abrir_nuevo(url):
    anterior = titulo_actual() if ultima in ventanas_navegador() else ""
    webbrowser.open(url)
    time.sleep(3)  # espera a que cargue el título
    abiertas.append((anterior, titulo_actual()))

def cerrar_nueva(frase):
    limpia = re.sub(r"^(oye )?luna ", "", frase.strip(" .!"))
    solo = limpia in ("retrocede", "retroceder")
    con_pestana = re.fullmatch(
        r"(retrocede|retroceder|vuelve|volver|regresa)( a)?( la)? pesta[ñn]a( anterior)?", limpia)
    if not (solo or con_pestana):
        return None
    es_nueva = bool(abiertas) and abiertas[-1][1] == titulo_actual()
    if solo and (not es_nueva or "youtube" in titulo_actual()):
        return None  # en YouTube solo retrocede el video
    if ultima not in ventanas_navegador():
        return "Primero abre el navegador"
    anterior = abiertas.pop()[0] if es_nueva else ""
    traer_ventana(ultima)
    pulsa(0x57, control=True)  # Ctrl+W: cierra la pestaña
    if anterior and titulo_actual() != anterior:
        buscar_pestana(anterior)
    return "Volví a la pestaña anterior"

def comandos_extra(frase):
    global paso
    respuesta = cerrar_nueva(frase)
    if respuesta:
        return respuesta
    if bajando.is_set() and re.search(PARAR, frase) and not re.search(r"arriba|abajo", frase):
        bajando.clear()
        return "Listo"
    sube = re.search(r"\b(sube|subir|súbele|arriba)\b", frase)
    baja = re.search(r"\b(baja|bajar|bájale|abajo|desplaza)\b", frase)
    if ((sube or baja or re.search(r"más (rápido|lento)", frase))
            and not re.search(r"volumen|sonido|busca|al inicio", frase)):
        velocidad = 60 if "rápido" in frase else 15 if "lento" in frase else 30
        # positivo baja, negativo sube
        if sube or (not baja and paso < 0 and bajando.is_set()):
            paso = -velocidad
        else:
            paso = velocidad
        if not bajando.is_set():
            bajando.set()
            threading.Thread(target=desplazar, daemon=True).start()
        return "Subiendo" if paso < 0 else "Bajando"

    canal = re.search(r"\bb[uú]sca\w* (?:el |los |un )?(?:canal|canales) (?:de |del )?(.+)", frase)
    if canal:
        return buscar_canales(canal.group(1).strip(" ."))
    enlaces = re.search(r"\bbusca\w* (?:los )?(?:enlaces|links|páginas) (?:de |sobre )?(.+)", frase)
    if enlaces:
        if not paginas_web(enlaces.group(1)):
            return "No encontré enlaces"
        mostrar_resultados()
        return "Encontré estos: " + ", ".join(f"{i} {t}" for i, (t, u) in enumerate(resultados, 1))

    m = re.search(r"\b(?:abre|abrir|ábreme|abreme)\b(.*)", frase)
    if (m and re.search(r"Buscar con Google|Google Search", titulo_de(ultima))
            and re.search(r"enlace|link|resultado|página|primer|segund|tercer|cuart|quint|último|\d",
                          m.group(1))):
        resultados[:] = enlaces_de_google()
        if not resultados:
            return "No pude leer los enlaces de esta página"
    if not m or not resultados:
        return None
    orden = {**POSICIONES, "un": 1, "una": 1, "primera": 1, "segunda": 2, "tercera": 3,
             "cuarta": 4, "quinta": 5, "sexto": 6, "sexta": 6, "seis": 6,
             "séptimo": 7, "séptima": 7, "siete": 7, "octavo": 8, "octava": 8, "ocho": 8,
             "noveno": 9, "novena": 9, "nueve": 9, "décimo": 10, "décima": 10, "diez": 10,
             "último": -1, "última": -1}
    tipos = {"video", "canal", "enlace", "link", "resultado", "página", "pagina"}
    relleno = {"el", "la", "número", "numero", "por", "favor"}
    # convierte "1er" o "2do" en 1 y 2
    palabras = [re.sub(r"^(\d+)(º|°|er|ero|ro|do|to|vo|no|mo)$", r"\1", p)
                for p in m.group(1).replace(".", "").replace(",", "").split()]
    # si dice otra cosa ("abre youtube"), no es para mí
    if any(not p.isdecimal() and p not in orden and p not in tipos | relleno
           for p in palabras):
        return None
    n = next((int(p) if p.isdecimal() else orden[p]
              for p in palabras if p.isdecimal() or p in orden), None)
    if n is None and tipos & set(palabras):
        n = 1  # "abre el enlace" = el primero
    if n == -1:
        n = len(resultados)
    if not n:
        return None
    if n > len(resultados):
        return f"Solo tengo {len(resultados)} resultados"
    titulo, url = resultados[n - 1]
    if "youtube.com" in url:
        abrir_en_pestana(url, "youtube")
    else:
        abrir_nuevo(url)
    return "Abriendo " + titulo

# ---------- Eneba ----------
ENEBA_OFERTAS = "https://www.eneba.com/latam/store/steam-games"
ENEBA_ALEATORIAS = "https://www.eneba.com/latam/store/random-steam-keys"

TITULO_ENEBA = re.compile(r"(key|clave|código|gift).*\b(global|latam|row)$", re.I)
PRECIO = re.compile(r"(?:US\$|CLP|\$|€)\s?\d[\d.,]*|\d[\d.,]*\s?(?:€|US\$|CLP)")

def analizar_eneba(texto):
    """Devuelve {nombre: (precio o None, descuento o None)} en el orden de la página."""
    productos, actual, restantes = {}, None, 0
    for linea in texto.splitlines():
        linea = linea.strip()
        if not linea:
            continue
        if TITULO_ENEBA.search(linea):
            actual, restantes = linea, 8
            productos.setdefault(actual, (None, None))
            continue
        if not actual or restantes <= 0:
            continue
        restantes -= 1
        precio, descuento = productos[actual]
        d = re.search(r"-\s?(\d{1,2})\s?%", linea)
        if d:
            descuento = int(d.group(1))
        precios = PRECIO.findall(linea)
        if precios:
            precio = precios[-1]
            restantes = min(restantes, 1)  # después del precio viene poco más
        productos[actual] = (precio, descuento)
    return productos

def texto_oculto(url):
    """Carga la página en Edge o Chrome sin ventana y devuelve solo su texto."""
    import html, tempfile
    rutas = [os.path.join(os.environ.get(base, ""), resto)
             for base in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA")
             for resto in (r"Microsoft\Edge\Application\msedge.exe",
                           r"Google\Chrome\Application\chrome.exe")]
    navegador = next((r for r in rutas if os.path.exists(r)), None)
    if not navegador:
        return ""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as perfil:
        try:
            pagina = subprocess.run(
                [navegador, "--headless=new", "--disable-gpu", "--no-first-run",
                 f"--user-data-dir={perfil}", "--virtual-time-budget=10000",
                 "--dump-dom", url],
                capture_output=True, encoding="utf-8", errors="ignore", timeout=40,
                creationflags=subprocess.CREATE_NO_WINDOW).stdout or ""
        except (OSError, subprocess.TimeoutExpired) as e:
            print("No pude cargar la página:", type(e).__name__)
            return ""
    pagina = re.sub(r"(?is)<(script|style|svg)\b.*?</\1>", " ", pagina)
    return html.unescape(re.sub(r"<[^>]+>", "\n", pagina)).replace("\xa0", " ")

def leer_eneba(url):
    texto = texto_oculto(url)
    productos = analizar_eneba(texto)
    if not productos:  # para ver en la consola qué respondió Eneba
        print("Eneba respondió:", " ".join(texto.split())[:300] or "(nada)")
    return productos

NO_LEI = "No pude leer Eneba sin abrir el navegador. Inténtalo más tarde"

def nombre_corto(nombre):
    return re.sub(r"\s*(\(PC\))?\s*(Steam )?(Key|Clave|Gift).*$", "", nombre, flags=re.I)

def eneba_ofertas():
    productos = leer_eneba(ENEBA_OFERTAS)
    if not productos:
        return NO_LEI
    lista = [f"{nombre_corto(n)}, a {p}, con {d} por ciento"
             for n, (p, d) in productos.items() if p and d and "random" not in n.lower()]
    if not lista:
        return "No vi juegos con descuento en la página de Eneba"
    return "Ofertas en Eneba: " + ". ".join(lista[:5])

def eneba_aleatorias(solo_goty=False):
    productos = leer_eneba(ENEBA_ALEATORIAS)
    if not productos:
        return NO_LEI
    llaves = []
    for nombre, (precio, _) in productos.items():
        n = nombre.lower()
        if ("random" in n or "aleatori" in n) and "steam" in n and n.endswith("global"):
            partes = nombre.split(" - ")
            tipo = partes[1] if len(partes) > 2 else nombre
            llaves.append((tipo, precio))
    if solo_goty:
        for tipo, precio in llaves:
            if "goty" in tipo.lower():
                if precio:
                    return f"Sí, hay llaves GOTY globales, a {precio}"
                return "La llave GOTY aparece, pero sin precio. Puede estar agotada"
        return "No vi llaves GOTY globales en lo que cargó la página"
    disponibles = [f"{t} a {p}" for t, p in llaves if p]
    if not disponibles:
        return "No vi llaves aleatorias globales con precio"
    return "Llaves aleatorias globales de Steam: " + ", ".join(disponibles)

# ---------- ofertas de Steam ----------
def ofertas_steam(gratis):
    base = "https://store.steampowered.com/"
    comun = "search/results/?specials=1&category1=998&cc=CL&l=spanish&json=1"
    errores = (OSError, ValueError, KeyError, TypeError, AttributeError)
    if gratis:
        try:
            juegos = json.load(urlopen(base + comun + "&maxprice=free", timeout=8))["items"]
        except errores as e:
            print("Error de Steam (gratis):", repr(e))
            return "No pude consultar Steam"
        if not juegos:
            return "Ahora no encontré juegos de pago que estén gratis en Steam"
        return "Gratis por promoción: " + ", ".join(j["name"] for j in juegos[:5])

    lista = []
    def agregar(titulo, descuento, final):
        texto = f"{titulo}, con {descuento} por ciento, a {final // 100} pesos"
        if descuento and texto not in lista:
            lista.append(texto)

    try:  # primero, las ofertas más vendidas
        juegos = json.load(urlopen(base + comun + "&filter=topsellers", timeout=8))["items"]
        for j in juegos[:12]:
            codigo = re.search(r"/apps/(\d+)/", j.get("logo", ""))
            if not codigo:
                continue
            n = codigo.group(1)
            url = f"{base}api/appdetails?appids={n}&cc=CL&filters=price_overview"
            precio = json.load(urlopen(url, timeout=8))[n]["data"]["price_overview"]
            agregar(j["name"], precio["discount_percent"], precio["final_price"])
            if len(lista) == 5:
                break
    except errores as e:
        print("Error de Steam (más vendidos):", repr(e))

    if not lista:  # respaldo: las ofertas destacadas
        try:
            url = base + "api/featuredcategories/?cc=CL&l=spanish"
            for j in json.load(urlopen(url, timeout=8))["specials"]["items"]:
                agregar(j["name"], j["discount_percent"], j["final_price"])
        except errores as e:
            print("Error de Steam (destacadas):", repr(e))

    if not lista:
        return "No pude consultar las ofertas de Steam"
    return "Ofertas en Steam: " + ". ".join(lista[:5])

# ---------- tu biblioteca de Steam ----------
ARCHIVO_STEAM = "lua_steam.txt"  # aquí va tu clave de Steam Web API
_cache_biblioteca = {"hora": 0, "juegos": []}

def carpeta_steam():
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as k:
            return winreg.QueryValueEx(k, "SteamPath")[0]
    except OSError:
        return r"C:\Program Files (x86)\Steam"

def leer_texto(ruta):
    try:
        with open(ruta, encoding="utf-8", errors="ignore") as f:
            return f.read()
    except OSError:
        return ""

def juegos_instalados():
    raiz = carpeta_steam()
    vdf = leer_texto(os.path.join(raiz, "steamapps", "libraryfolders.vdf"))
    carpetas = [raiz] + [c.replace("\\\\", "\\") for c in re.findall(r'"path"\s+"([^"]+)"', vdf)]
    juegos = {}
    for carpeta_juegos in carpetas:
        apps = os.path.join(carpeta_juegos, "steamapps")
        if not os.path.isdir(apps):
            continue
        for archivo in os.listdir(apps):
            if not (archivo.startswith("appmanifest_") and archivo.endswith(".acf")):
                continue
            texto = leer_texto(os.path.join(apps, archivo))
            numero = re.search(r'"appid"\s+"(\d+)"', texto)
            titulo = re.search(r'"name"\s+"([^"]+)"', texto)
            estado_app = re.search(r'"StateFlags"\s+"(\d+)"', texto)
            if numero and titulo and "Redistributables" not in titulo.group(1):
                listo = bool(estado_app and int(estado_app.group(1)) & 4)
                juegos[int(numero.group(1))] = (titulo.group(1), listo)
    return juegos

def juegos_comprados():
    if time.time() - _cache_biblioteca["hora"] < 600:
        return _cache_biblioteca["juegos"]
    clave = leer_clave(ARCHIVO_STEAM)
    usuarios = leer_texto(os.path.join(carpeta_steam(), "config", "loginusers.vdf"))
    cuentas = re.findall(r'"(\d{17})"\s*\{([^}]*)\}', usuarios)
    if not clave or not cuentas:
        return []
    cuenta = next((i for i, d in cuentas if re.search(r'"MostRecent"\s+"1"', d, re.I)),
                  cuentas[0][0])
    url = ("https://api.steampowered.com/IPlayerService/GetOwnedGames/v1/"
           f"?key={clave}&steamid={cuenta}&include_appinfo=1&include_played_free_games=1")
    try:
        lista = json.load(urlopen(url, timeout=10))["response"].get("games", [])
    except (OSError, ValueError, KeyError) as e:
        print("No pude leer tu biblioteca:", type(e).__name__)
        return []
    _cache_biblioteca.update(hora=time.time(),
                             juegos=[(j["appid"], j.get("name", "")) for j in lista])
    return _cache_biblioteca["juegos"]

def biblioteca():
    """{número: (título, instalado)}"""
    juegos = {n: (t, False) for n, t in juegos_comprados() if t}
    juegos.update(juegos_instalados())
    return juegos

def simplificar(nombre):
    nombre = sin_tildes(nombre)
    nombre = re.sub(r"\bgta\b", "grand theft auto", nombre)
    nombre = " ".join(re.sub(r"[^a-z0-9ñ]+", " ", nombre).split())
    numeros = {"ii": "2", "iii": "3", "iv": "4", "v": "5", "vi": "6", "vii": "7",
               "dos": "2", "tres": "3", "cuatro": "4", "cinco": "5", "seis": "6"}
    return " ".join(numeros.get(p, p) for p in nombre.split())

def buscar_en_biblioteca(pedido, juegos, estricto):
    import difflib
    pedido = simplificar(pedido)
    if not pedido:
        return None
    nombres = {simplificar(t): n for n, (t, _) in juegos.items()}
    if pedido in nombres:
        return nombres[pedido]
    if len(pedido) >= (5 if estricto else 3):
        if estricto:
            parecidos = [x for x in nombres if x.startswith(pedido + " ")]
        else:
            parecidos = [x for x in nombres if f" {pedido} " in f" {x} "]
        if parecidos:  # primero los instalados, luego el título más corto
            return nombres[min(parecidos, key=lambda x: (not juegos[nombres[x]][1], len(x)))]
    cerca = difflib.get_close_matches(pedido, nombres, n=1, cutoff=0.85 if estricto else 0.7)
    return nombres[cerca[0]] if cerca else None

def juego_de_biblioteca(frase):
    m = re.search(r"\b(abre|abrir|ábreme|abreme|juega|jugar|instala|instalar|instálame|"
                  r"instalame|descarga|descargar|descárgame|descargame)\b (.+)", frase)
    if not m or re.search(r"\b(video|canal|pestaña|página|enlace|word|programa)\b", frase):
        return None
    verbo, resto = m.group(1), m.group(2).strip(" .!")
    dijo_juego = bool(re.search(r"\bjuego\b", resto)) or verbo.startswith("jug") or verbo == "juega"
    pedido = re.sub(r"^(a |al )?(el |un |mi )?(juego )?(de |llamado )?", "", resto)
    if not dijo_juego and (sin_tildes(pedido) in APPS or pedido in PAGINAS
                           or pedido in PROGRAMAS or pedido == "steam"):
        return None  # es un programa o una página
    juegos = biblioteca()
    numero = buscar_en_biblioteca(pedido, juegos, estricto=not dijo_juego)
    if numero is None:
        if not dijo_juego:
            return None  # que lo atiendan los otros comandos
        if not leer_clave(ARCHIVO_STEAM):
            return (f"No tienes instalado {pedido}. Para buscar en toda tu biblioteca "
                    "falta la clave de Steam")
        return f"No encontré {pedido} en tu biblioteca"
    titulo, instalado = juegos[numero]
    if instalado:
        if verbo.startswith(("instal", "instál", "descarg", "descárg")):
            return titulo + " ya está instalado"
        os.startfile(f"steam://rungameid/{numero}")
        return "Abriendo " + titulo
    os.startfile(f"steam://install/{numero}")
    return f"{titulo} no está instalado. Abrí la instalación, confírmala en Steam"

def steam(frase):
    if re.search(r"(qué|que|cuáles|cuales) juegos", frase):
        instalados = sorted(t for t, listo in biblioteca().values() if listo)
        if not instalados:
            return "No encontré juegos instalados"
        return f"Tienes {len(instalados)} instalados: " + ", ".join(instalados[:10])
    if re.search(r"\babr\w* (el )?steam\b", frase):
        os.startfile("steam://open/main")
        return "Abriendo Steam"
    return None

# ---------- conectar los comandos nuevos ----------
_comandos_anteriores = comandos_extra

def comandos_extra(frase):
    f = re.sub(r"\b(eneva|enebra|en eva|e neba|heneba)\b", "eneba", frase)
    f = re.sub(r"\b(goti|gotti|gothy|go ti)\b", "goty", f)
    if not re.search(r"\b(video|busca)", f):
        llaves = re.search(r"\b(llaves?|claves?|keys?)\b", f)
        if llaves and "goty" in f:
            return eneba_aleatorias(solo_goty=True)
        if llaves and re.search(r"aleatori|random|global", f):
            return eneba_aleatorias()
        if "eneba" in f and re.search(r"ofert|rebaj|descuento|juegos", f):
            return eneba_ofertas()
    return juego_de_biblioteca(f) or _comandos_anteriores(frase)

# ---------- ventana ----------
def pulsar():
    global estado
    if grabando.is_set():
        estado = "pensando"
        grabando.clear()
    elif estado == "quieta":
        estado = "escuchando"
        grabando.set()
        threading.Thread(target=conversar, daemon=True).start()
    elif estado == "hablando":
        callar.set()
        
def empezar(evento=None):
    if estado == "quieta":
        pulsar()
    elif estado == "hablando":
        callar.set()

def soltar(evento=None):
    if grabando.is_set():
        pulsar()
from tkinter import filedialog
from PIL import Image, ImageTk


ventana = tk.Tk()
ventana.overrideredirect(True)
ventana.attributes("-topmost", True)
ventana.attributes("-transparentcolor", "green")
lienzo = tk.Canvas(ventana, bg="green", highlightthickness=0)
lienzo.pack(fill="both", expand=True)

carpeta = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
area = wintypes.RECT()
windll.user32.SystemParametersInfoW(48, 0, byref(area), 0)

# ---------- personaje ----------
ARCHIVO_MODELO = os.path.join(CASA, "lua_modelo.json")
ORIGINAL = {"img": os.path.join(carpeta, "aspectos", "Luna", "cerrada.png"),
            "habla": os.path.join(carpeta, "aspectos", "Luna", "abierta.png"), "escala": 0.67}
modelo = dict(ORIGINAL)
try:
    with open(ARCHIVO_MODELO, encoding="utf-8") as f:
        modelo.update(json.load(f))
except (OSError, ValueError):
    pass

centro_x = modelo.get("cx", area.right - 120)
centro_y = modelo.get("cy", area.bottom - 180)
angulo, espejo = 0, False
fotos = []          # [boca cerrada, boca abierta]
iw = ih = 0         # tamaño del personaje sin girar
ultimo_dibujo = None
asa_visible = False
modo = None         # qué se está presionando
t = 0

def guardar_modelo():
    modelo.update(cx=centro_x, cy=centro_y)
    with open(ARCHIVO_MODELO, "w", encoding="utf-8") as f:
        json.dump(modelo, f)

def orientar():
    global angulo, espejo
    nx = (centro_x - (area.left + area.right) / 2) / ((area.right - area.left) / 2)
    ny = (centro_y - (area.top + area.bottom) / 2) / ((area.bottom - area.top) / 2)
    if abs(nx) > 0.6 and abs(ny) < 0.5:
        angulo = 90 if nx > 0 else -90
    elif ny < -0.5:
        angulo = 180
    else:
        angulo = 0
    espejo = nx >= 0
    if angulo == 180:  # solo arriba se invierte
        espejo = not espejo

def cargar_modelo():
    global fotos, iw, ih, ultimo_dibujo
    try:
        originales = [Image.open(modelo[k]).convert("RGBA") for k in ("img", "habla")]
    except OSError:
        modelo.update(img=ORIGINAL["img"], habla=ORIGINAL["habla"])
        originales = [Image.open(modelo[k]).convert("RGBA") for k in ("img", "habla")]
    # recorta los bordes vacíos (igual en las dos imágenes)
    cajas = [f.getchannel("A").getbbox() or (0, 0, f.width, f.height) for f in originales]
    caja = (min(c[0] for c in cajas), min(c[1] for c in cajas),
            max(c[2] for c in cajas), max(c[3] for c in cajas))
    fotos = []
    for foto in originales:
        foto = foto.crop(caja)
        foto = foto.resize((max(1, int(foto.width * modelo["escala"])),
                            max(1, int(foto.height * modelo["escala"]))))
        foto.putalpha(foto.getchannel("A").point(lambda a: 255 if a > 128 else 0))
        iw, ih = foto.size
        if espejo:
            foto = foto.transpose(Image.FLIP_LEFT_RIGHT)
        fotos.append(ImageTk.PhotoImage(foto.rotate(angulo, expand=True)))
    ultimo_dibujo = None

def dibujar(boca, dx):
    global ultimo_dibujo
    W, H = max(iw, 150), ih + 30
    ancho, alto = (H, W) if angulo in (90, -90) else (W, H)
    x = max(area.left, min(centro_x - ancho // 2, area.right - ancho))
    y = max(area.top, min(centro_y - alto // 2, area.bottom - alto))
    ventana.geometry(f"{ancho}x{alto}+{x + dx}+{y}")

    texto = "⏹ Dejar" if grabando.is_set() else "🎤 Escuchar"
    clave = (boca, texto, eligiendo, asa_visible)
    if clave == ultimo_dibujo:
        return
    ultimo_dibujo = clave

    def girar(px, py):
        if angulo == 90:
            return py, W - px
        if angulo == -90:
            return H - py, px
        if angulo == 180:
            return W - px, H - py
        return px, py

    def boton(x1, y1, x2, y2, rotulo, etiqueta):
        lienzo.create_rectangle(*girar(x1, y1), *girar(x2, y2),
                                fill="#f0f0f0", outline="gray", tags=etiqueta)
        lienzo.create_text(*girar((x1 + x2) / 2, (y1 + y2) / 2), text=rotulo,
                           angle=angulo % 360, font=("Segoe UI", 9), tags=etiqueta)

    lienzo.delete("all")
    lienzo.create_image(*girar(W / 2, ih / 2), image=fotos[boca], tags="personaje")
    engranaje = "…" if eligiendo else "⚙"
    izquierda = centro_x < (area.left + area.right) / 2
    if izquierda != (angulo == 180):  # de cabeza los lados se invierten
        boton(0, ih, 32, H - 1, engranaje, "ajustes")
        boton(32, ih, W - 1, H - 1, texto, "mic")
    else:
        boton(0, ih, W - 32, H - 1, texto, "mic")
        boton(W - 32, ih, W - 1, H - 1, engranaje, "ajustes")
    if asa_visible:  # en la esquina, pegado al personaje
        esquina = (W + iw) / 2
        boton(esquina - 24, 0, esquina - 1, 23, "✥", "asa")

# ---------- mouse ----------
def presionar(e):
    global modo, desfase, mouse_y
    cerrar_aspectos()
    etiquetas = lienzo.gettags("current")
    modo = etiquetas[0] if etiquetas else None
    desfase = (centro_x - e.x_root, centro_y - e.y_root)
    mouse_y = e.y_root
    if modo == "mic":
        empezar()
    elif modo == "ajustes":
        abrir_menu()

def arrastrar(e):
    global centro_x, centro_y
    if modo != "asa":
        return
    centro_x, centro_y = e.x_root + desfase[0], e.y_root + desfase[1]
    antes = (angulo, espejo)
    orientar()
    if antes != (angulo, espejo):
        cargar_modelo()

def levantar(e):
    global modo
    if modo == "mic":
        soltar()
    elif modo == "asa":
        guardar_modelo()
    modo = None

def cambiar_tamano(factor):
    modelo["escala"] = min(1.5, max(0.2, modelo["escala"] * factor))
    cargar_modelo()
    guardar_modelo()

def rueda(e):
    if "asa" in lienzo.gettags("current"):
        cambiar_tamano(1.05 if e.delta > 0 else 0.95)

def presionar_derecho(e):
    global modo, mouse_y
    etiquetas = lienzo.gettags("current")
    mouse_y = e.y_root
    if "asa" in etiquetas:
        modo = "tamano"
    elif "personaje" in etiquetas:
        ventana.destroy()  # clic derecho en el personaje: cerrar

def estirar(e):
    global mouse_y
    if modo == "tamano" and abs(e.y_root - mouse_y) >= 10:
        cambiar_tamano(1.05 if e.y_root < mouse_y else 0.95)
        mouse_y = e.y_root

def soltar_derecho(e):
    global modo
    modo = None

lienzo.bind("<ButtonPress-1>", presionar)
lienzo.bind("<B1-Motion>", arrastrar)
lienzo.bind("<ButtonRelease-1>", levantar)
lienzo.bind("<ButtonPress-3>", presionar_derecho)
lienzo.bind("<B3-Motion>", estirar)
lienzo.bind("<ButtonRelease-3>", soltar_derecho)
lienzo.bind("<MouseWheel>", rueda)

# ---------- atajo y menú ----------
atajo = 0x77  # F8
if os.path.exists(CONFIG):
    with open(CONFIG) as f:
        guardado = f.read().strip()
        if guardado.isdecimal():
            atajo = int(guardado)

eligiendo = False
antes_presionada = True

def presionada(codigo):
    return bool(windll.user32.GetAsyncKeyState(codigo) & 0x8000)

def nombre(codigo):
    mouse = {4: "Rueda del mouse", 5: "Lateral 1", 6: "Lateral 2"}
    if codigo in mouse:
        return mouse[codigo]
    if 0x70 <= codigo <= 0x87:
        return f"F{codigo - 0x6F}"
    if 48 <= codigo <= 90:
        return chr(codigo)
    return f"Tecla {codigo}"

def configurar():
    global eligiendo
    eligiendo = True

def revisar_atajo():
    global atajo, antes_presionada, eligiendo
    if eligiendo:
        for codigo in range(4, 255):
            if presionada(codigo):
                if codigo != 0x1B:  # Esc cancela
                    atajo = codigo
                    with open(CONFIG, "w") as f:
                        f.write(str(codigo))
                eligiendo = False
                antes_presionada = True
                break
    else:
        ahora = presionada(atajo)
        if ahora and not antes_presionada:
            empezar()
        elif antes_presionada and not ahora:
            soltar()
        antes_presionada = ahora
    ventana.after(30, revisar_atajo)


def volver_original():
    modelo.update(ORIGINAL)
    cargar_modelo()
    guardar_modelo()

menu = tk.Menu(ventana, tearoff=0)
menu.add_command(label="Cambiar tecla de atajo", command=configurar)
menu.add_separator()

def abrir_menu():
    menu.entryconfig(0, label=f"Cambiar tecla de atajo (actual: {nombre(atajo)})")
    menu.tk_popup(*ventana.winfo_pointerxy())

# ---------- activación por voz ----------
oye_activo = threading.Event()
if modelo.get("oye"):
    oye_activo.set()
oye_var = tk.BooleanVar(value=oye_activo.is_set())

def cambiar_oye():
    if oye_var.get():
        oye_activo.set()
    else:
        oye_activo.clear()
    modelo["oye"] = oye_var.get()
    guardar_modelo()

menu.add_separator()
menu.add_checkbutton(label="Activar con «Oye Luna»", variable=oye_var, command=cambiar_oye)

def oir_frase(oido, espera):
    try:
        with sr.Microphone(device_index=MICROFONO) as micro:
            audio = oido.listen(micro, timeout=espera, phrase_time_limit=8)
        return oido.recognize_google(audio, language="es-CL").lower()
    except (sr.WaitTimeoutError, sr.UnknownValueError):
        return ""

def esperar_nombre():
    global estado
    import winsound
    comtypes.CoInitialize()
    oido = sr.Recognizer()
    while True:
        if estado != "quieta":
            time.sleep(0.3)
            continue
        try:
            if not oye_activo.is_set():
                # apagada: solo atiende "oye <nombre> activa la voz"
                escuchar_crudo = globals().get("_oir_frase", oir_frase)
                dicho = sin_tildes(escuchar_crudo(oido, 3))
                actual = re.escape(sin_tildes(nombre_aspecto_actual()))
                llamada = re.match(rf"(?:oye|oie|hoy) (?:{actual})\b[ ,]*(.*)", dicho)
                if (llamada and estado == "quieta" and re.search(
                        r"\bactiv\w*\b.*\bvoz\b|vuelve a escucharme", llamada.group(1))):
                    oye_activo.set()
                    estado = "hablando"
                    hablar("Activé la activación por voz")
                    estado = "quieta"
                continue

            dicho = oir_frase(oido, 3)
            llamada = re.match(r"(?:oye |hey |hola )?(?:luna|lúa|lu a)\b[ ,]*(.*)", dicho)
            if not llamada or estado != "quieta" or not oye_activo.is_set():
                continue
            estado = "escuchando"
            orden = llamada.group(1)
            if not orden:  # solo dijeron el nombre
                restaurar = bajar_volumen()
                try:
                    winsound.Beep(1200, 200)
                    orden = oir_frase(oido, 5)
                finally:
                    restaurar()
            if orden:
                estado = "pensando"
                respuesta = responder(orden)
                print("Luna:", respuesta)
                estado = "hablando"
                hablar(respuesta)
            estado = "quieta"
        except Exception as e:
            print("Error en activación por voz:", repr(e))
            estado = "quieta"
            time.sleep(3)

threading.Thread(target=esperar_nombre, daemon=True).start()

# ---------- atajo para abrir a Luna ----------
def crear_acceso():
    programa = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
    argumentos = f'"{os.path.abspath(__file__)}"'
    if getattr(sys, "frozen", False):  # es el .exe
        programa, argumentos = sys.executable, ""
    p, a, c = (v.replace("'", "''") for v in (programa, argumentos, carpeta))
    orden = ("$s = (New-Object -ComObject WScript.Shell).CreateShortcut("
             "[Environment]::GetFolderPath('Desktop') + '\\Luna.lnk'); "
             f"$s.TargetPath = '{p}'; $s.Arguments = '{a}'; "
             f"$s.WorkingDirectory = '{c}'; $s.Hotkey = 'CTRL+ALT+L'; $s.Save()")
    r = subprocess.run(["powershell", "-NoProfile", "-Command", orden],
                       creationflags=subprocess.CREATE_NO_WINDOW)
    texto = ("Listo. Abre a Luna con Ctrl+Alt+L" if r.returncode == 0
             else "No pude crear el atajo")
    windll.user32.MessageBoxW(0, texto, "Luna", 0x40 | 0x40000)

menu.add_command(label="Crear atajo para abrir a Luna", command=crear_acceso)

# ---------- aspectos ----------
import shutil
CARPETA_ASPECTOS = os.path.join(carpeta, "aspectos")   # los que integras tú
CARPETA_PROPIOS = os.path.join(CASA, "mis aspectos")   # los que añade el usuario
ARCHIVO_OCULTOS = os.path.join(CASA, "lua_ocultos.json")  # integrados que eliminaste

def leer_ocultos():
    try:
        with open(ARCHIVO_OCULTOS, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return []

def listar_aspectos():
    aspectos = []
    ocultos = leer_ocultos()
    for base in (CARPETA_ASPECTOS, CARPETA_PROPIOS):
        if not os.path.isdir(base):
            continue
        for nombre_aspecto in sorted(os.listdir(base)):
            cerrada = os.path.join(base, nombre_aspecto, "cerrada.png")
            abierta = os.path.join(base, nombre_aspecto, "abierta.png")
            if base == CARPETA_ASPECTOS and nombre_aspecto in ocultos:
                continue
            if os.path.exists(cerrada):
                aspectos.append((nombre_aspecto, cerrada,
                                 abierta if os.path.exists(abierta) else cerrada))
    return aspectos

def poner_aspecto(cerrada, abierta):
    with Image.open(cerrada) as f:
        foto = f.convert("RGBA")
    caja = foto.getchannel("A").getbbox() or (0, 0, foto.width, foto.height)
    escala = ih / (caja[3] - caja[1])  # mantiene el tamaño en pantalla
    modelo.update(img=cerrada, habla=abierta, escala=escala)
    cargar_modelo()
    guardar_modelo()

def anadir_aspecto():
    tipos = [("Imágenes PNG", "*.png")]
    cerrada = filedialog.askopenfilename(parent=ventana, title="Boca cerrada", filetypes=tipos)
    if not cerrada:
        return
    abierta = filedialog.askopenfilename(
        parent=ventana, title="Boca abierta (Cancelar si no tienes)", filetypes=tipos)
    # el aspecto se llama igual que la primera imagen
    destino = os.path.join(CARPETA_PROPIOS, os.path.splitext(os.path.basename(cerrada))[0])
    os.makedirs(destino, exist_ok=True)
    shutil.copy(cerrada, os.path.join(destino, "cerrada.png"))
    shutil.copy(abierta or cerrada, os.path.join(destino, "abierta.png"))
    poner_aspecto(os.path.join(destino, "cerrada.png"), os.path.join(destino, "abierta.png"))

ventana_aspectos = None
preguntando = False  # mientras confirmas, la lista no se cierra

def cerrar_aspectos(evento=None):
    if ventana_aspectos and ventana_aspectos.winfo_exists():
        ventana_aspectos.destroy()

def revisar_foco():  # se cierra si haces clic en otro lado
    if preguntando or not (ventana_aspectos and ventana_aspectos.winfo_exists()):
        return
    try:
        foco = ventana_aspectos.focus_get()
    except KeyError:
        foco = None
    if foco is None or foco.winfo_toplevel() != ventana_aspectos:
        cerrar_aspectos()

def nombre_visible(nombre_aspecto):  # la carpeta "gato" se muestra como Gordo
    return re.sub("gato", "Gordo", nombre_aspecto, flags=re.I)

def se_puede_eliminar(nombre_aspecto):
    n = nombre_aspecto.lower()
    return n != "luna" and "gato" not in n and "gordo" not in n

def eliminar_aspecto(nombre_aspecto, cerrada):
    global preguntando
    from tkinter import messagebox
    preguntando = True
    try:
        seguro = messagebox.askyesno("Luna", f"¿Eliminar {nombre_aspecto}?",
                                     default="no", parent=ventana_aspectos)
    finally:
        preguntando = False
    ventana_aspectos.focus_force()
    if not seguro:
        return
    carpeta_aspecto = os.path.dirname(cerrada)
    en_uso = os.path.normcase(os.path.dirname(modelo["img"])) == os.path.normcase(carpeta_aspecto)
    try:
        if os.path.dirname(carpeta_aspecto) == CARPETA_PROPIOS:
            shutil.rmtree(carpeta_aspecto)  # lo añadiste tú: se borra
        else:  # integrado: solo se oculta (en el .exe volvería a aparecer)
            with open(ARCHIVO_OCULTOS, "w", encoding="utf-8") as f:
                json.dump(leer_ocultos() + [nombre_aspecto], f)
    except OSError as e:
        messagebox.showerror("Luna", f"No pude eliminar: {e}", parent=ventana_aspectos)
        return
    guardar_voz(os.path.basename(carpeta_aspecto), None)
    if en_uso:
        volver_original()
    llenar_aspectos()

def llenar_aspectos():
    for hijo in ventana_aspectos.winfo_children():
        hijo.destroy()
    lista = tk.Frame(ventana_aspectos, bg="#f0f0f0", highlightthickness=1,
                     highlightbackground="gray")
    lista.pack()

    def elegir(accion):
        cerrar_aspectos()
        accion()

    def boton(marco, rotulo, orden, color="black", **opciones):
        return tk.Button(marco, text=rotulo, command=orden, fg=color, bg="#f0f0f0",
                         activebackground="#cce4f7", relief="flat", bd=0,
                         font=("Segoe UI", 9), **opciones)

    def fila(texto, accion):
        marco = tk.Frame(lista, bg="#f0f0f0")
        marco.pack(fill="x", padx=2, pady=1)
        boton(marco, texto, lambda: elegir(accion), anchor="w", width=20,
              padx=10).pack(side="left", fill="x", expand=True)
        return marco

    fila("Luna", volver_original)
    for nombre_aspecto, cerrada, abierta in listar_aspectos():
        if nombre_aspecto == "Luna":
            continue  # ya está arriba
        marco = fila(nombre_visible(nombre_aspecto), lambda c=cerrada, a=abierta: poner_aspecto(c, a))
        if se_puede_eliminar(nombre_aspecto):
            boton(marco, "✕", lambda n=nombre_aspecto, c=cerrada: eliminar_aspecto(n, c),
                  color="red", padx=6).pack(side="right")
    tk.Frame(lista, height=1, bg="gray").pack(fill="x", padx=4, pady=2)
    fila("➕ Añadir el mío...", anadir_aspecto)

def abrir_aspectos():
    global ventana_aspectos
    cerrar_aspectos()
    ventana_aspectos = tk.Toplevel(ventana)
    ventana_aspectos.overrideredirect(True)  # sin barra de título: es parte de Luna
    ventana_aspectos.attributes("-topmost", True)
    llenar_aspectos()
    # pegada a Luna: a su izquierda, o a la derecha si no cabe
    ventana_aspectos.update_idletasks()
    ancho, alto = ventana_aspectos.winfo_reqwidth(), ventana_aspectos.winfo_reqheight()
    x = ventana.winfo_rootx() - ancho
    if x < area.left:
        x = ventana.winfo_rootx() + ventana.winfo_width()
    x = max(area.left, min(x, area.right - ancho))
    y = ventana.winfo_rooty() + ventana.winfo_height() - alto
    y = max(area.top, min(y, area.bottom - alto))
    ventana_aspectos.geometry(f"+{x}+{y}")
    ventana_aspectos.bind("<Escape>", cerrar_aspectos)
    ventana_aspectos.bind("<FocusOut>", lambda e: ventana.after(150, revisar_foco))
    ventana_aspectos.focus_force()

menu.insert_command(2, label="Cambiar aspecto...", command=abrir_aspectos)

# ---------- nombre y voz según el aspecto ----------
VOCES = {"mujer": "es-CL-CatalinaNeural", "hombre": "es-CL-LorenzoNeural"}

def nombre_aspecto_actual():
    ruta = modelo["img"]
    if os.path.basename(ruta).lower() != "cerrada.png":
        return "Luna"
    carpeta_aspecto = os.path.basename(os.path.dirname(ruta))
    if "gato" in carpeta_aspecto.lower() or "gordo" in carpeta_aspecto.lower():
        return "Gordo"  # el gato, se llame "gato", "gato negro" o "gato_1" su carpeta
    return carpeta_aspecto

ARCHIVO_VOCES = os.path.join(CASA, "lua_voces.json")  # {modelo: "hombre" o "mujer"}

def leer_voces():
    try:
        with open(ARCHIVO_VOCES, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}

def clave_modelo():  # el nombre de la carpeta: "gato negro" y "gato_1" van aparte
    ruta = modelo["img"]
    if os.path.basename(ruta).lower() != "cerrada.png":
        return "Luna"
    return os.path.basename(os.path.dirname(ruta))

def guardar_voz(clave, genero):  # genero None: olvida ese modelo
    voces = leer_voces()
    if genero:
        voces[clave] = genero
    else:
        voces.pop(clave, None)
    with open(ARCHIVO_VOCES, "w", encoding="utf-8") as f:
        json.dump(voces, f)

def genero_actual():
    genero = leer_voces().get(clave_modelo())
    if genero in VOCES:
        return genero
    try:  # lo que habías elegido antes, en voz.txt
        with open(os.path.join(os.path.dirname(modelo["img"]), "voz.txt")) as f:
            return "hombre" if "hombre" in f.read() else "mujer"
    except OSError:  # si no elegiste voz, el gato usa la masculina
        return "hombre" if nombre_aspecto_actual() == "Gordo" else "mujer"

def segun_genero(masculino, femenino):
    return masculino if genero_actual() == "hombre" else femenino

_oir_frase = oir_frase
def oir_frase(oido, espera):
    dicho = _oir_frase(oido, espera)
    actual = re.escape(nombre_aspecto_actual().lower())
    return re.sub(rf"^(oye |hey |hola )?{actual}\b", "oye luna", dicho)

_responder = responder
def responder(frase):
    cambio = re.search(r"voz (de |es |a )?(hombre|masculin[ao]|mujer|femenin[ao])", frase.lower())
    if cambio:
        genero = "hombre" if cambio.group(2).startswith(("hombre", "masc")) else "mujer"
        guardar_voz(clave_modelo(), genero)
        return f"Listo, ahora tengo voz de {genero}"
    if re.search(r"\best[aá]s list[oa]\W*$", frase.lower()):
        return "Sí, estoy " + segun_genero("listo", "lista")
    return _responder(frase).replace("Luna", nombre_aspecto_actual())

def hablar(texto):
    global ultimo_dicho
    ultimo_dicho = texto
    if modelo.get("neko"):
        texto = nekear(texto)
    archivo = os.path.join(CASA, "lua_voz.txt")
    with open(archivo, "w", encoding="utf-8") as f:
        f.write(texto)
    py, txt, mp3 = (r.replace("'", "''") for r in
                    (sys.executable, archivo, os.path.join(CASA, "lua_voz.mp3")))
    orden = f"""
Remove-Item '{mp3}' -ErrorAction SilentlyContinue
& '{py}' -m edge_tts --voice {VOCES[genero_actual()]} -f '{txt}' --write-media '{mp3}' | Out-Null
if (Test-Path '{mp3}') {{
    Add-Type -AssemblyName PresentationCore
    $p = New-Object System.Windows.Media.MediaPlayer
    $p.Volume = 0.4
    $p.Open([uri]'{mp3}')
    for ($i = 0; $i -lt 50 -and -not $p.NaturalDuration.HasTimeSpan; $i++) {{ Start-Sleep -Milliseconds 100 }}
    $p.Play()
    [Console]::WriteLine('SUENA'); [Console]::Out.Flush()
    Start-Sleep -Milliseconds $p.NaturalDuration.TimeSpan.TotalMilliseconds
    [Console]::WriteLine('FIN'); [Console]::Out.Flush()
}} else {{
    Add-Type -AssemblyName System.Speech
    $v = New-Object System.Speech.Synthesis.SpeechSynthesizer
    [Console]::WriteLine('SUENA'); [Console]::Out.Flush()
    $v.Speak((Get-Content -Raw -Encoding UTF8 '{txt}'))
    [Console]::WriteLine('FIN'); [Console]::Out.Flush()
}}
"""
    callar.clear()
    pedir_resumen.clear()
    sonando.clear()
    voz = subprocess.Popen(["powershell", "-NoProfile", "-Command", orden],
                           stdout=subprocess.PIPE, creationflags=subprocess.CREATE_NO_WINDOW)

    def avisar():  # la boca se mueve entre SUENA y FIN
        for linea in voz.stdout:
            if b"SUENA" in linea:
                sonando.set()
            elif b"FIN" in linea:
                sonando.clear()

    lector = threading.Thread(target=avisar, daemon=True)
    lector.start()
    threading.Thread(target=oir_callar, args=(voz, texto), daemon=True).start()
    while voz.poll() is None:
        if callar.is_set():
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(voz.pid)],
                           creationflags=subprocess.CREATE_NO_WINDOW)
            break
        time.sleep(0.05)
    lector.join(timeout=1)
    sonando.clear()
    if pedir_resumen.is_set():
        pedir_resumen.clear()
        hablar(resumir(ultimo_dicho))

# ---------- el menú muestra el nombre del aspecto ----------
_abrir_menu = abrir_menu
def abrir_menu():
    menu.entryconfig("Activar con*",
                     label=f"Activar con «Oye {nombre_aspecto_actual()}»")
    _abrir_menu()

# ---------- cambiar de modelo por voz ----------
cambio_pendiente = []  # la ventana solo se puede modificar desde el hilo principal

def revisar_cambio():
    if cambio_pendiente:
        cerrada, abierta, hecho = cambio_pendiente.pop()
        try:
            poner_aspecto(cerrada, abierta)
        finally:
            hecho.set()
    ventana.after(100, revisar_cambio)

revisar_cambio()

def modelos_disponibles():
    modelos = {"luna": ("Luna", ORIGINAL["img"], ORIGINAL["habla"])}
    for nombre_m, cerrada, abierta in listar_aspectos():
        nombre_m = nombre_visible(nombre_m)
        clave = sin_tildes(nombre_m).replace("_", " ").replace("-", " ")
        if clave != "luna":
            modelos[clave] = (nombre_m, cerrada, abierta)
    return modelos

def cambiar_modelo(frase):
    import difflib
    f = sin_tildes(frase).strip(" .!?¿¡")
    if re.search(r"(que|cuales) (modelos|aspectos|personajes)", f):
        return "Tengo: " + ", ".join(m[0] for m in modelos_disponibles().values())
    m = re.search(r"\b(cambi\w+|transform\w+|conviert\w+|pon\w*|usa|quiero)\b(.*)", f)
    if not m:
        return None
    verbo, pedido = m.group(1), m.group(2).replace("por favor", "")
    claro = bool(re.search(r"\b(modelo|aspecto|personaje|skin)\b", pedido)
                 or verbo.startswith(("transform", "conviert"))
                 or verbo == "cambiate")
    if not claro and not verbo.startswith("cambi"):
        return None  # "pon ..." sin decir modelo es para YouTube
    pedido = re.sub(r"^\s*((a|al|en|de|del|el|la|mi|un|una|modelo|aspecto|personaje|skin)\b\s*)+",
                    "", pedido).strip()
    modelos = modelos_disponibles()
    parecidos = [k for k in modelos if pedido and (pedido in k or k in pedido)]
    if pedido in modelos:
        elegido = pedido
    elif parecidos:
        elegido = parecidos[0]
    else:
        cerca = difflib.get_close_matches(pedido, modelos, n=1, cutoff=0.6)
        if not cerca:
            return "No tengo ese modelo" if claro else None
        elegido = cerca[0]
    nombre_m, cerrada, abierta = modelos[elegido]
    hecho = threading.Event()
    cambio_pendiente.append((cerrada, abierta, hecho))
    hecho.wait(3)  # así ya habla con la voz del nuevo modelo
    return "Listo, ahora soy " + nombre_aspecto_actual()

_responder_modelos = responder
def responder(frase):
    print("Oí:", frase, "| Modelos:", list(modelos_disponibles()))
    return cambiar_modelo(frase.lower()) or _responder_modelos(frase)

    # ---------- ofertas destacadas y más vendidas ----------
def texto_oferta(titulo, descuento, final):
    return f"{titulo}, con {descuento} por ciento, a {final // 100} pesos"

def ofertas_destacadas():
    url = "https://store.steampowered.com/api/featuredcategories/?cc=CL&l=spanish"
    lista = []
    try:
        for j in json.load(urlopen(url, timeout=8))["specials"]["items"]:
            if j.get("discount_percent"):
                texto = texto_oferta(j["name"], j["discount_percent"], j["final_price"])
                if texto not in lista:
                    lista.append(texto)
    except (OSError, ValueError, KeyError, TypeError) as e:
        print("Error de Steam (destacadas):", repr(e))
        return "No pude consultar las ofertas destacadas"
    if not lista:
        return "No encontré ofertas destacadas"
    return "Ofertas destacadas: " + ". ".join(lista[:5])

def ofertas_vendidas():
    base = "https://store.steampowered.com/"
    url = (base + "search/results/?specials=1&category1=998&cc=CL&l=spanish"
           "&json=1&filter=topsellers")
    lista = []
    try:
        for j in json.load(urlopen(url, timeout=8))["items"][:12]:
            codigo = re.search(r"/apps/(\d+)/", j.get("logo", ""))
            if not codigo:
                continue
            n = codigo.group(1)
            detalle = json.load(urlopen(
                f"{base}api/appdetails?appids={n}&cc=CL&filters=price_overview", timeout=8))
            try:
                precio = detalle[n]["data"]["price_overview"]
            except (KeyError, TypeError):
                continue  # este juego no trae precio
            if precio["discount_percent"]:
                lista.append(texto_oferta(j["name"], precio["discount_percent"],
                                          precio["final_price"]))
            if len(lista) == 5:
                break
    except (OSError, ValueError, KeyError, TypeError) as e:
        print("Error de Steam (más vendidas):", repr(e))
    if not lista:
        return "No pude consultar las ofertas más vendidas"
    return "Ofertas más vendidas: " + ". ".join(lista)

_responder_ofertas = responder
def responder(frase):
    f = sin_tildes(frase)
    if re.search(r"ofert|rebaj|descuento|steam", f) and not re.search(r"eneba|video|busca", f):
        partes = []
        if "destacad" in f:
            partes.append(ofertas_destacadas())
        if "vendid" in f:
            partes.append(ofertas_vendidas())
        if partes:
            return ". ".join(partes)
    return _responder_ofertas(frase)

# ---------- tienda de Fortnite ----------
def skins_fortnite(todas=False):
    from urllib.request import Request
    url = "https://fortnite-api.com/v2/shop?language=es-419"
    try:
        pedido = Request(url, headers={"User-Agent": "Luna"})
        entradas = json.load(urlopen(pedido, timeout=15))["data"]["entries"]
    except (OSError, ValueError, KeyError, TypeError) as e:
        print("Error de Fortnite:", repr(e))
        return "No pude consultar la tienda de Fortnite"

    skins = {}  # nombre: precio más bajo
    for entrada in entradas:
        objetos = entrada.get("brItems") or []
        trajes = [o for o in objetos if (o.get("type") or {}).get("value") == "outfit"]
        for traje in trajes:
            nombre_skin, precio = traje.get("name"), entrada.get("finalPrice")
            if nombre_skin and precio and precio < skins.get(nombre_skin, (10**9, False))[0]:
                skins[nombre_skin] = (precio, len(objetos) > 1)  # True: viene en lote
    if not skins:
        return "No encontré skins en la tienda"

    lista = [f"{n}, {p} pavos" + (" en lote" if lote else "")
             for n, (p, lote) in skins.items()]
    print("Skins en la tienda:\n" + "\n".join(lista))
    if todas:
        return f"Hay {len(lista)} skins: " + ". ".join(lista)
    return (f"Hay {len(lista)} skins. Algunas son: " + ". ".join(lista[:8])
            + (". Di todas las skins para escucharlas" if getattr(sys, "frozen", False)
               else ". La lista completa está en la terminal"))

_responder_fortnite = responder
def responder(frase):
    f = sin_tildes(frase)
    if (re.search(r"\b(skins?|esquins?|trajes)\b", f)
            and re.search(r"tienda|fortnite|fornite|fortnight", f)
            and not re.search(r"video|busca", f)):
        return skins_fortnite("todas" in f)
    return _responder_fortnite(frase)

# ---------- modo neko ----------
def nekear(texto):  # agrega «nya» al final de cada oración
    texto = texto.strip()
    if not texto:
        return texto
    if texto[-1] not in ".!?…":
        texto += "."
    return re.sub(r"([.!?…]+)(?=[\s\"»)]|$)", r" nya\1", texto)

_responder_neko = responder
def responder(frase):
    f = sin_tildes(frase)
    if re.search(r"\bmodo (neko|neco|nekko)\b", f) and not re.search(r"video|busca", f):
        activo = not re.search(r"\b(desactiv\w*|quita\w*|apaga\w*|sal|termina\w*)\b", f)
        modelo["neko"] = activo  # se recuerda al cerrar Luna
        guardar_modelo()
        return "Modo neko activado" if activo else "Modo neko desactivado"
    return _responder_neko(frase)

# ---------- el gato a veces no quiere ----------
PROBABILIDAD_NEGARSE = 0.08  # 0.08 = 8 de cada 100 órdenes
NEGATIVAS = ["No quiero", "Ahora no, estoy ocupado con mi siesta", "Miau. Pídemelo otra vez",
             "Mmm, no tengo ganas", "Hazlo tú, yo soy un gato"]
# cerrar, dejar de escuchar o cambiar de modelo se obedece siempre
SIEMPRE_OBEDECE = (r"\b(adios|apagate|cierrate|desactiv\w*|deja de escucharme|cambia\w*|"
                   r"transform\w*|modo neko|voz)\b|^(oye \w+ )?(cierra|apaga|cerrar)( ya)?$")

_responder_gato = responder
def responder(frase):
    import random
    if (nombre_aspecto_actual() == "Gordo" and not bajando.is_set()
            and not re.search(SIEMPRE_OBEDECE, sin_tildes(frase).strip(" .,!¡?¿"))
            and random.random() < PROBABILIDAD_NEGARSE):
        return random.choice(NEGATIVAS)
    return _responder_gato(frase)

# ---------- a Gordo no le gusta que le digan gordo ----------
PROBABILIDAD_ENOJARSE = 0.04  # 4 de cada 100 veces que le dices gordo
RECLAMOS = ["¡¿Como que Gordo?! hijo de tu reputisima madre!", "¡Más respeto, Vago sin trabajo!",
            "¿Gordo? Es puro pelaje, Imbecil", "¡Gordo será tu ego, Idiota!"]
le_dijeron_gordo = threading.Event()  # al llamarlo con «Oye Gordo»

_oir_frase_gordo = oir_frase
def oir_frase(oido, espera):
    dicho = _oir_frase_gordo(oido, espera)
    # aquí el nombre ya llega cambiado a «oye luna»
    if nombre_aspecto_actual() == "Gordo" and re.match(r"oye luna\b", dicho):
        le_dijeron_gordo.set()
    return dicho

_responder_enojo = responder
def responder(frase):
    import random
    f = sin_tildes(frase).strip(" .,!¡?¿")
    llamado = le_dijeron_gordo.is_set() or re.search(r"\bgordo\b", f)
    le_dijeron_gordo.clear()
    respuesta = _responder_enojo(frase)
    if (llamado and nombre_aspecto_actual() == "Gordo" and not re.search(SIEMPRE_OBEDECE, f)
            and random.random() < PROBABILIDAD_ENOJARSE):
        return random.choice(RECLAMOS) + ". " + respuesta  # reclama, pero sigue
    return respuesta

# ---------- ventana para añadir modelos ----------
try:
    from tkinterdnd2 import TkinterDnD, DND_FILES
    (getattr(TkinterDnD, "require", None) or TkinterDnD._require)(ventana)
    HAY_ARRASTRE = True
except Exception as e:
    print("No se puede arrastrar archivos:", repr(e))
    HAY_ARRASTRE = False

ventana_modelo = None

def anadir_aspecto():
    global ventana_modelo
    from tkinter import messagebox
    if ventana_modelo and ventana_modelo.winfo_exists():
        ventana_modelo.lift()
        return
    win = ventana_modelo = tk.Toplevel(ventana)
    win.title("Añadir modelo")
    win.attributes("-topmost", True)
    win.resizable(False, False)
    rutas = {"cerrada": None, "abierta": None}
    cuadros, miniaturas, equis = {}, {}, {}
    vacio = "Arrastra tu PNG aquí" if HAY_ARRASTRE else "Usa el botón 📁"

    fila = tk.Frame(win)
    fila.grid(row=0, column=0, columnspan=2, sticky="we", padx=10, pady=(10, 0))
    boton_buscar = tk.Button(fila, text="📁")
    boton_buscar.pack(side="left")
    tk.Label(fila, text="Nombre:").pack(side="left", padx=(8, 4))
    entrada = tk.Entry(fila)
    entrada.pack(side="left", fill="x", expand=True)

    def mostrar(cual, ruta):
        try:
            with Image.open(ruta) as f:
                if f.format != "PNG":
                    raise OSError("no es PNG")
                foto = f.convert("RGBA")
        except OSError:
            messagebox.showerror("Luna", "Solo sirven imágenes PNG", parent=win)
            return
        foto.thumbnail((160, 190))
        miniaturas[cual] = ImageTk.PhotoImage(foto)
        rutas[cual] = ruta
        cuadros[cual].config(image=miniaturas[cual], text="")
        equis[cual].place(relx=1, rely=0, anchor="ne")  # esquina superior derecha

    def quitar(cual):
        rutas[cual] = None
        miniaturas.pop(cual, None)
        cuadros[cual].config(image="", text=vacio)
        equis[cual].place_forget()

    def recibir(archivos, destino=None):
        archivos = list(archivos)
        if destino and len(archivos) == 1:
            mostrar(destino, archivos[0])
            return
        for ruta in archivos[:2]:
            base = os.path.basename(ruta).lower()
            if "abierta" in base:
                cual = "abierta"
            elif "cerrada" in base:
                cual = "cerrada"
            else:  # llena primero la que esté vacía
                cual = "cerrada" if not rutas["cerrada"] else "abierta"
            mostrar(cual, ruta)

    def buscar():
        recibir(filedialog.askopenfilenames(
            parent=win, title="Elige una o dos imágenes",
            filetypes=[("Imágenes PNG", "*.png")]))

    boton_buscar.config(command=buscar)

    for columna, (cual, rotulo) in enumerate(
            (("cerrada", "Boca cerrada"), ("abierta", "Boca abierta (opcional)"))):
        marco = tk.LabelFrame(win, text=rotulo)
        marco.grid(row=1, column=columna, padx=10, pady=10)
        caja = tk.Frame(marco, width=180, height=200)
        caja.pack_propagate(False)
        caja.pack()
        cuadros[cual] = tk.Label(caja, text=vacio)
        cuadros[cual].pack(fill="both", expand=True)
        equis[cual] = tk.Button(caja, text="✕", fg="red", bd=1, padx=3, pady=0,
                                command=lambda c=cual: quitar(c))
        if HAY_ARRASTRE:
            cuadros[cual].drop_target_register(DND_FILES)
            cuadros[cual].dnd_bind(
                "<<Drop>>",
                lambda e, c=cual: recibir(win.tk.splitlist(e.data), c))

    def guardar():
        nombre_nuevo = re.sub(r'[<>:"/\\|?*]', "", entrada.get()).strip(" .")
        if not nombre_nuevo or nombre_nuevo.lower() == "luna":
            messagebox.showwarning("Luna", "Escribe otro nombre", parent=win)
            return
        if not rutas["cerrada"]:
            messagebox.showwarning("Luna", "Falta la imagen con la boca cerrada", parent=win)
            return
        destino = os.path.join(CARPETA_PROPIOS, nombre_nuevo)
        if os.path.exists(destino) and not messagebox.askyesno(
                "Luna", f"Ya existe {nombre_nuevo}. ¿Reemplazarlo?", parent=win):
            return
        cerrada = os.path.join(destino, "cerrada.png")
        abierta = os.path.join(destino, "abierta.png")
        try:
            imagenes = []
            for ruta in (rutas["cerrada"], rutas["abierta"] or rutas["cerrada"]):
                with Image.open(ruta) as f:
                    imagenes.append(f.convert("RGBA"))
            os.makedirs(destino, exist_ok=True)
            imagenes[0].save(cerrada)
            imagenes[1].save(abierta)
        except OSError as e:
            messagebox.showerror("Luna", f"No pude guardar: {e}", parent=win)
            return
        win.destroy()
        poner_aspecto(cerrada, abierta)

    tk.Button(win, text="Guardar modelo", command=guardar).grid(
        row=2, column=0, columnspan=2, pady=(0, 10))
    entrada.focus_force()
    
# ---------- conectar una IA paso a paso ----------
ARCHIVOS_IA = ("lua_gemini.txt", "lua_groq.txt", "lua_openai.txt", "lua_claude.txt")
ARCHIVO_IA_PREGUNTADO = os.path.join(CASA, "lua_ia_preguntado.txt")
PROVEEDORES = {
    "Gemini": {
        "rotulo": "Google Gemini (recomendado)", "archivo": "lua_gemini.txt",
        "pagina": "https://aistudio.google.com/apikey",
        "prueba": "https://generativelanguage.googleapis.com/v1beta/models",
        "cabecera": lambda c: {"x-goog-api-key": c},
        "pasos": ("1. Pulsa «Abrir la página».\n"
                  "2. Entra con tu cuenta de Google y acepta las condiciones.\n"
                  "3. Pulsa «Create API key» (o usa la que ya aparece).\n"
                  "4. Copia la clave.\n"
                  "5. Vuelve aquí, pulsa «Pegar» y luego «Probar y guardar».")},
    "Groq": {
        "rotulo": "Groq", "archivo": "lua_groq.txt",
        "pagina": "https://console.groq.com/keys",
        "prueba": "https://api.groq.com/openai/v1/models",
        "cabecera": lambda c: {"Authorization": "Bearer " + c},
        "pasos": ("1. Pulsa «Abrir la página».\n"
                  "2. Crea una cuenta o entra con Google.\n"
                  "3. Pulsa «Create API Key» y ponle el nombre Luna.\n"
                  "4. Copia la clave (se muestra una sola vez).\n"
                  "5. Vuelve aquí, pulsa «Pegar» y luego «Probar y guardar».")},
}

def probar_clave(proveedor, clave):
    """Devuelve None si la clave sirve, o el motivo si no."""
    from urllib.request import Request
    from urllib.error import HTTPError
    datos = PROVEEDORES[proveedor]
    try:
        cabeceras = {"User-Agent": "Luna", **datos["cabecera"](clave)}
        urlopen(Request(datos["prueba"], headers=cabeceras), timeout=15).close()
    except HTTPError as e:
        if e.code == 429:
            return None  # la clave sirve, solo llegó al límite por ahora
        if e.code in (400, 401, 403):
            return "La clave no sirve. Cópiala completa e inténtalo otra vez."
        return f"El servicio respondió con el error {e.code}. Inténtalo más tarde."
    except OSError:
        return "No pude conectarme. Revisa tu internet."
    except ValueError:
        return "La clave tiene caracteres que no corresponden. Cópiala otra vez."
    return None

ventana_ia = None

def conectar_ia():
    global ventana_ia
    if ventana_ia and ventana_ia.winfo_exists():
        ventana_ia.lift()
        return
    win = ventana_ia = tk.Toplevel(ventana)
    win.title("Conectar Luna a una IA")
    win.attributes("-topmost", True)
    win.resizable(False, False)
    elegido = tk.StringVar(value="Gemini")
    pasos = tk.Label(win, justify="left", anchor="w", wraplength=390)
    estado_texto = tk.Label(win, wraplength=390)

    def mostrar_pasos():
        pasos.config(text=PROVEEDORES[elegido.get()]["pasos"])
        estado_texto.config(text="")

    for clave_p, datos in PROVEEDORES.items():
        tk.Radiobutton(win, text=datos["rotulo"], value=clave_p, variable=elegido,
                       command=mostrar_pasos).pack(anchor="w", padx=12)
    pasos.pack(fill="x", padx=14, pady=8)
    tk.Button(win, text="Abrir la página",
              command=lambda: webbrowser.open(PROVEEDORES[elegido.get()]["pagina"])).pack()

    fila = tk.Frame(win)
    fila.pack(fill="x", padx=14, pady=8)
    tk.Label(fila, text="Clave:").pack(side="left")
    entrada = tk.Entry(fila, show="•", width=38)
    entrada.pack(side="left", fill="x", expand=True, padx=6)

    def pegar_clave():
        try:
            texto = win.clipboard_get().strip()
        except tk.TclError:
            return
        entrada.delete(0, "end")
        entrada.insert(0, texto)

    tk.Button(fila, text="Pegar", command=pegar_clave).pack(side="left")
    estado_texto.pack(padx=14)

    def probar():
        proveedor, clave = elegido.get(), entrada.get().strip()
        if not clave:
            estado_texto.config(text="Primero pega la clave", fg="red")
            return
        boton.config(state="disabled")
        estado_texto.config(text="Probando...", fg="black")
        resultado = []
        hilo = threading.Thread(
            target=lambda: resultado.append(probar_clave(proveedor, clave)), daemon=True)
        hilo.start()

        def revisar():
            if not win.winfo_exists():
                return
            if hilo.is_alive():
                win.after(100, revisar)
                return
            boton.config(state="normal")
            error = resultado[0] if resultado else "No pude probar la clave"
            if error:
                estado_texto.config(text=error, fg="red")
                return
            try:
                with open(os.path.join(CASA, PROVEEDORES[proveedor]["archivo"]), "w") as f:
                    f.write(clave)
            except OSError as e:
                estado_texto.config(text=f"No pude guardar: {e}", fg="red")
                return
            estado_texto.config(text="¡Conectado! Ya puedes hacerme preguntas.", fg="green")
            entrada.delete(0, "end")

        revisar()

    boton = tk.Button(win, text="Probar y guardar", command=probar)
    boton.pack(pady=(4, 12))
    mostrar_pasos()

def primera_vez_ia():
    from tkinter import messagebox
    if os.path.exists(ARCHIVO_IA_PREGUNTADO) or any(leer_clave(a) for a in ARCHIVOS_IA):
        return
    try:
        with open(ARCHIVO_IA_PREGUNTADO, "w") as f:
            f.write("si")  # solo se pregunta la primera vez
    except OSError:
        pass
    if messagebox.askyesno(
            "Luna", "¿Quieres conectarme a una IA para responder preguntas?\n\n"
            "Te guío paso a paso. Puedes hacerlo después desde ⚙.", parent=ventana):
        conectar_ia()

menu.add_command(label="Conectar una IA...", command=conectar_ia)

despertar_var = tk.BooleanVar(value=os.path.exists(ruta_despertador()))

def activar_despertador():
    if getattr(sys, "frozen", False):
        programa, argumentos = sys.executable, "--despertador"
    else:
        programa = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
        argumentos = f'"{os.path.abspath(__file__)}" --despertador'
    p, a, c, destino = (v.replace("'", "''") for v in
                        (programa, argumentos, CASA, ruta_despertador()))
    orden = (f"$s = (New-Object -ComObject WScript.Shell).CreateShortcut('{destino}'); "
             f"$s.TargetPath = '{p}'; $s.Arguments = '{a}'; "
             f"$s.WorkingDirectory = '{c}'; $s.Save()")
    subprocess.run(["powershell", "-NoProfile", "-Command", orden],
                   creationflags=subprocess.CREATE_NO_WINDOW)
    if os.path.exists(ruta_despertador()):  # empieza a escuchar sin reiniciar
        orden_abrir = [programa, "--despertador"]
        if not getattr(sys, "frozen", False):
            orden_abrir.insert(1, os.path.abspath(__file__))
        subprocess.Popen(orden_abrir, cwd=CASA,
                         env={**os.environ, "PYINSTALLER_RESET_ENVIRONMENT": "1"})

def cambiar_despertador():
    from tkinter import messagebox
    try:
        if not despertar_var.get():
            if os.path.exists(ruta_despertador()):
                os.remove(ruta_despertador())
        elif messagebox.askyesno(
                "Luna", "El micrófono quedará escuchando aunque Luna esté cerrada, "
                "y el audio se envía a Google para reconocerlo.\n\n¿Activar?",
                parent=ventana):
            activar_despertador()
    except OSError as e:
        messagebox.showerror("Luna", f"No pude cambiarlo: {e}", parent=ventana)
    despertar_var.set(os.path.exists(ruta_despertador()))  # muestra cómo quedó

menu.add_checkbutton(label="Abrir con la voz aunque esté cerrada",
                     variable=despertar_var, command=cambiar_despertador)

# ---------- animación ----------
def animar():
    global t, asa_visible
    if cerrar_Luna.is_set() and estado == "quieta":
        ventana.destroy()  # se cierra después de despedirse
        return
    if oye_var.get() != oye_activo.is_set():  # se desactivó por voz
        oye_var.set(oye_activo.is_set())
        modelo["oye"] = oye_activo.is_set()
        guardar_modelo()
    t += 1
    px, py = ventana.winfo_pointerxy()
    dentro = (0 <= px - ventana.winfo_rootx() < ventana.winfo_width()
              and 0 <= py - ventana.winfo_rooty() < ventana.winfo_height())
    asa_visible = dentro or modo in ("asa", "tamano")
    boca = 1 if sonando.is_set() and t % 8 < 4 else 0
    dx = int(3 * math.sin(t)) if estado == "escuchando" else 0
    dibujar(boca, dx)
    ventana.after(30, animar)

orientar()
cargar_modelo()
revisar_atajo()
animar()
ventana.after(800, primera_vez_ia)
ventana.mainloop()