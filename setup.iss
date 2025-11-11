; setup.iss - installer script for DesktopPet
[Setup]
AppName=DesktopPet
AppVersion=1.0
DefaultDirName={pf}\DesktopPet
DefaultGroupName=DesktopPet
OutputBaseFilename=DesktopPetSetup
Compression=lzma
SolidCompression=yes
SetupIconFile=release\app.ico

[Files]
; Main executable built by PyInstaller (windowed, onefile)
Source: "release\main.exe"; DestDir: "{app}"; Flags: ignoreversion
; Optional assets folder (pets, gifs, etc.)
Source: "release\assets\*"; DestDir: "{app}\assets"; Flags: recursesubdirs createallsubdirs
Source: "release\README.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "release\reminders.json"; DestDir: "{app}"; Flags: ignoreversion
Source: "release\app.ico"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\DesktopPet"; Filename: "{app}\main.exe"; IconFilename: "{app}\app.ico"; WorkingDir: "{app}"
Name: "{commondesktop}\DesktopPet"; Filename: "{app}\main.exe"; Tasks: desktopicon; IconFilename: "{app}\app.ico"; WorkingDir: "{app}"

[Tasks]
Name: desktopicon; Description: "Create a &desktop icon"; GroupDescription: "Additional icons:"; Flags: unchecked

[Run]
Filename: "{app}\main.exe"; Description: "Launch DesktopPet"; Flags: nowait postinstall skipifsilent

[Registry]
; Per-user run on startup (removed on uninstall)
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "DesktopPet"; ValueData: """{app}\main.exe"""; Flags: uninsdeletevalue

[UninstallDelete]
Type: files; Name: "{app}\reminders.json"
