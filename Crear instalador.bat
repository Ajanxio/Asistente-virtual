@echo off
rem Se usa solo en TU PC, para crear LunaSetup.exe
cd /d "%~dp0"
if not exist luna.py goto falta
if not exist Lua.ico goto falta
if not exist aspectos\Luna\cerrada.png goto falta

set "PY=python"
py -3 -c "import tkinter" >nul 2>&1 && set "PY=py -3"

echo Instalando lo necesario para construir...
%PY% -m pip install --upgrade pyinstaller PyAudioWPatch SpeechRecognition comtypes Pillow pycaw edge-tts tkinterdnd2
if errorlevel 1 goto error

echo Creando Luna.exe...
%PY% -m PyInstaller --noconfirm --clean --onedir --noconsole --name Luna --icon Lua.ico --add-data "aspectos;aspectos" --collect-all tkinterdnd2 --collect-all speech_recognition --collect-all comtypes --collect-all pycaw --collect-all edge_tts luna.py
if errorlevel 1 goto error

call :buscar
if not defined ISCC winget install -e --id JRSoftware.InnoSetup
if not defined ISCC call :buscar
if not defined ISCC goto error

"%ISCC%" instalador.iss
if errorlevel 1 goto error
echo.
echo LISTO: comparte el archivo LunaSetup.exe
pause
exit /b

:buscar
set "ISCC="
for %%R in ("%ProgramFiles(x86)%" "%ProgramFiles%" "%LOCALAPPDATA%\Programs") do if exist "%%~R\Inno Setup 6\ISCC.exe" set "ISCC=%%~R\Inno Setup 6\ISCC.exe"
exit /b

:falta
echo Pon este archivo junto a luna.py Lua.ico y la carpeta aspectos.
pause
exit /b 1

:error
echo Algo fallo. Copia el texto de esta ventana para revisarlo.
pause
exit /b 1
