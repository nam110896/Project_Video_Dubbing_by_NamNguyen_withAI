[Setup]
AppId=VietnameseSubtitleAIDubberPro
AppName=Vietnamese Subtitle AI Dubber Pro
AppVersion=2.2.0
DefaultDirName={localappdata}\Programs\VietnameseSubtitleAIDubberPro
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputDir=..\dist
OutputBaseFilename=VietnameseSubtitleAIDubberPro_Setup
SetupIconFile=..\assets\app.ico
UninstallDisplayIcon={app}\VietnameseSubtitleAIDubberPro.exe
WizardStyle=modern
Compression=lzma2
SolidCompression=yes
DisableProgramGroupPage=yes
UsePreviousAppDir=yes

[Files]
Source: "..\dist\VietnameseSubtitleAIDubberPro\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{userdesktop}\Vietnamese Subtitle AI Dubber Pro"; Filename: "{app}\VietnameseSubtitleAIDubberPro.exe"
Name: "{userprograms}\Vietnamese Subtitle AI Dubber Pro"; Filename: "{app}\VietnameseSubtitleAIDubberPro.exe"

[Run]
Filename: "{app}\VietnameseSubtitleAIDubberPro.exe"; Description: "Open Vietnamese Subtitle AI Dubber Pro"; Flags: nowait postinstall skipifsilent
