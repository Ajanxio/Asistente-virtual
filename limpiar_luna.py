"""Uso: python limpiar_luna.py tu_archivo.py
Crea luna_limpio.py junto al original (el original no se modifica)."""
import ast, os, sys

REPETIDAS = {"hablar", "oir_callar", "conversar", "traer_ventana", "buscar_youtube",
             "poner_ventanita", "paginas_web", "ofertas_steam", "steam", "consultar_ia"}
SIN_USO = {"buscar_juego", "elegir_modelo"}

HABLAR = '''def hablar(texto):
    global ultimo_dicho
    ultimo_dicho = texto
    archivo = os.path.join(CASA, "lua_voz.txt")
    with open(archivo, "w", encoding="utf-8") as f:
        f.write(texto)
    py, txt, mp3 = (r.replace("'", "\'\'") for r in
                    (sys.executable, archivo, os.path.join(CASA, "lua_voz.mp3")))
    orden = f"""
Remove-Item '{mp3}' -ErrorAction SilentlyContinue
& '{py}' -m edge_tts --voice {VOCES[genero_actual()]} -f '{txt}' --write-media '{mp3}'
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
        hablar(resumir(texto))'''

def limpiar(codigo):
    cuerpo = ast.parse(codigo).body
    ultima = {n.name: n for n in cuerpo if isinstance(n, ast.FunctionDef)}
    cambios, imports = [], set()
    for n in cuerpo:
        texto = ast.unparse(n)
        quitar = False
        if isinstance(n, ast.FunctionDef):
            quitar = n.name in SIN_USO or (n.name in REPETIDAS and n is not ultima[n.name])
            if n.name == "hablar" and not quitar:
                cambios.append((n.lineno, n.end_lineno, HABLAR))
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            quitar = texto in imports or texto == "import pyttsx3"
            imports.add(texto)
        elif isinstance(n, ast.Assign):
            quitar = texto.startswith("JUEGOS =")
        elif isinstance(n, ast.Expr) and texto.startswith(("menu.add_command(", "menu.delete(")):
            quitar = (texto.startswith("menu.delete(") or "command=elegir_modelo" in texto
                      or "command=volver_original" in texto)
        if quitar:
            cambios.append((n.lineno, n.end_lineno, None))
    lineas = codigo.split("\n")
    for inicio, fin, nuevo in sorted(cambios, key=lambda c: c[0], reverse=True):
        lineas[inicio - 1:fin] = [] if nuevo is None else nuevo.split("\n")
    salida = "\n".join(lineas)
    while "\n\n\n\n" in salida:
        salida = salida.replace("\n\n\n\n", "\n\n\n")
    compile(salida, "luna_limpio.py", "exec")
    return salida

if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8-sig") as f:
        original = f.read()
    limpio = limpiar(original)
    destino = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), "luna_limpio.py")
    with open(destino, "w", encoding="utf-8") as f:
        f.write(limpio)
    print("Listo:", destino)
    print("Líneas antes:", original.count("\n"), "- después:", limpio.count("\n"))
