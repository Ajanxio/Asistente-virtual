import os, sys, re, json, time, subprocess, unicodedata
from ctypes import windll
import pyaudiowpatch
sys.modules["pyaudio"] = pyaudiowpatch
import speech_recognition as sr

AQUI = os.path.dirname(os.path.abspath(__file__))
# primero la Luna instalada; si no está, la recién construida en tu proyecto
RUTAS = [os.path.join(os.environ.get("LOCALAPPDATA", ""), r"Programs\Luna\Luna.exe"),
         os.path.join(AQUI, r"dist\Luna\Luna.exe")]
LUNA = next((r for r in RUTAS if os.path.exists(r)), None)
if not LUNA:
    windll.user32.MessageBoxW(0, "No encontré Luna.exe. Instala Luna primero.",
                              "Despertador", 0x10)
    sys.exit(1)
CASA = os.path.dirname(LUNA)  # ahí guarda Luna el personaje que elegiste

def sin_tildes(texto):
    texto = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in texto if not unicodedata.combining(c))

def nombre_ia():
    try:
        with open(os.path.join(CASA, "lua_modelo.json"), encoding="utf-8") as f:
            ruta = json.load(f)["img"]
        if os.path.basename(ruta).lower() == "cerrada.png":
            nombre = sin_tildes(os.path.basename(os.path.dirname(ruta)))
            return "gato" if "gato" in nombre else nombre
    except (OSError, ValueError, KeyError):
        pass
    return "luna"

def luna_abierta():
    h = windll.kernel32.OpenMutexW(0x100000, False, "LunaAbierta")
    if h:
        windll.kernel32.CloseHandle(h)
    return bool(h)

oido = sr.Recognizer()
oido.pause_threshold = 0.5  # corta antes cuando dejas de hablar
try:
    with sr.Microphone() as micro:
        oido.adjust_for_ambient_noise(micro, duration=1)  # mide el ruido
except Exception as e:
    print("No pude medir el ruido:", repr(e))
while True:
    if luna_abierta():
        time.sleep(2)
        continue
    try:
        with sr.Microphone() as micro:
            audio = oido.listen(micro, timeout=3, phrase_time_limit=5)
        dicho = sin_tildes(oido.recognize_google(audio, language="es-CL"))
        print("Oí:", dicho)
        if re.match(rf"(oye|oie|hoy) {re.escape(nombre_ia())}\b.*\bactivate\b", dicho):
            import winsound
            winsound.Beep(1200, 200)  # pitido: te escuché
            subprocess.Popen([LUNA], cwd=CASA)
            time.sleep(10)  # espera a que termine de abrir
    except (sr.WaitTimeoutError, sr.UnknownValueError):
        pass
    except Exception as e:
        print("Error:", repr(e))
        time.sleep(5)