#define MyAppName "Zero Two"
#define MyAppVersion "1.0.0"
[Setup]
AppId=ZeroTwo.LocalAssistant
AppName={#MyAppName}
AppVersion={#MyAppVersion}
DefaultDirName={localappdata}\Programs\Zero Two
DefaultGroupName=Zero Two
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\dist
OutputBaseFilename=ZeroTwo-Setup
SetupIconFile=..\zero_two\assets\zero_two.ico
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\ZeroTwo.exe
DisableProgramGroupPage=yes

[Files]
Source: "..\dist\ZeroTwo\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\Zero Two"; Filename: "{app}\ZeroTwo.exe"
Name: "{autodesktop}\Zero Two"; Filename: "{app}\ZeroTwo.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Criar atalho na area de trabalho"; Flags: unchecked

[Run]
Filename: "{app}\ZeroTwo.exe"; Description: "Abrir Zero Two"; Flags: nowait postinstall skipifsilent
