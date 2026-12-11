; Instalador de BrandGate (Inno Setup 6). Lo invoca packaging/build_windows.py.
#ifndef AppVersion
  #define AppVersion "0.0.2"
#endif
#ifndef SourceDir
  #define SourceDir "..\dist\BrandGate"
#endif

[Setup]
AppId={{C49B82F2-0970-4426-B632-37111C1560E0}
AppName=BrandGate
AppVersion={#AppVersion}
AppPublisher=BrandGate
; Instalación por usuario: no pide permisos de administrador.
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
DefaultDirName={autopf}\BrandGate
DefaultGroupName=BrandGate
DisableProgramGroupPage=yes
OutputDir=..\dist
OutputBaseFilename=BrandGate-Setup-{#AppVersion}
SetupIconFile=brandgate.ico
UninstallDisplayIcon={app}\BrandGate.exe
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "{#SourceDir}\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{autoprograms}\BrandGate"; Filename: "{app}\BrandGate.exe"; WorkingDir: "{app}"
Name: "{autoprograms}\BrandGate - Diagnóstico"; Filename: "{app}\Diagnóstico.cmd"; WorkingDir: "{app}"
Name: "{autodesktop}\BrandGate"; Filename: "{app}\BrandGate.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\BrandGate.exe"; Description: "{cm:LaunchProgram,BrandGate}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
; Cachés que Python crea al ejecutarse.
Type: filesandordirs; Name: "{app}\python"
Type: filesandordirs; Name: "{app}\app"

; La carpeta de la persona (%USERPROFILE%\BrandGate: ajustes, auditoría y modelo) NO se borra al desinstalar.
