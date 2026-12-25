[Setup]
AppName=Luna
AppVersion=1.0
; siempre la misma carpeta, así la versión nueva reemplaza a la anterior
DisableDirPage=yes
; carpeta del usuario: no pide administrador y Luna puede guardar sus datos
DefaultDirName={localappdata}\Programs\Luna
PrivilegesRequired=lowest
DisableProgramGroupPage=yes
OutputDir=.
OutputBaseFilename=LunaSetup
Compression=lzma2
SolidCompression=yes
CloseApplications=yes
SetupIconFile=Lua.ico
UninstallDisplayIcon={app}\Luna.exe

[Languages]
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"

[Tasks]
Name: "escritorio"; Description: "Crear un icono en el escritorio"
Name: "voz"; Description: "Abrir Luna con la voz al encender el PC (el micrófono queda escuchando y el audio se envía a Google)"; Flags: unchecked

; borra los componentes de la versión anterior (no toca tus datos)
[InstallDelete]
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "dist\Luna\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\Luna"; Filename: "{app}\Luna.exe"
Name: "{autodesktop}\Luna"; Filename: "{app}\Luna.exe"; Tasks: escritorio
Name: "{userstartup}\Luna despertador"; Filename: "{app}\Luna.exe"; Parameters: "--despertador"; Tasks: voz

[Run]
Filename: "{app}\Luna.exe"; Parameters: "--despertador"; Flags: nowait; Tasks: voz
Filename: "{app}\Luna.exe"; Description: "Abrir Luna"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: files; Name: "{userstartup}\Luna despertador.lnk"

[UninstallRun]
Filename: "{sys}\taskkill.exe"; Parameters: "/F /IM Luna.exe"; Flags: runhidden; RunOnceId: "CerrarLuna"

[Code]
// cierra Luna y el despertador antes de actualizar
function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  codigo: Integer;
  carpeta: String;
begin
  Exec(ExpandConstant('{sys}\taskkill.exe'), '/F /IM Luna.exe', '', SW_HIDE, ewWaitUntilTerminated, codigo);
  Sleep(1000);
  carpeta := ExpandConstant('{app}');
  if DirExists(carpeta) then
    if SuppressibleMsgBox('Ya hay una versión de Luna en este equipo.' + #13#10#13#10 +
        '¿Quieres borrar también tus datos anteriores (claves de IA, modelos añadidos y configuración) y empezar de cero?' + #13#10#13#10 +
        'Si eliges No, se actualiza Luna y se conservan tus datos.',
        mbConfirmation, MB_YESNO or MB_DEFBUTTON2, IDNO) = IDYES then
    begin
      DelTree(carpeta + '\lua_*', False, True, False);
      DelTree(carpeta + '\mis aspectos', True, True, True);
    end;
  Result := '';
end;
