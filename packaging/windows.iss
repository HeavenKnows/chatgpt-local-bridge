[Setup]
AppName=ChatGPT Local Bridge
AppVersion=0.2.0
DefaultDirName={localappdata}\ChatGPTLocalBridge
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\..\artifacts
OutputBaseFilename=ChatGPT-Local-Bridge-Windows-x64
Uninstallable=yes
[Files]
Source: "..\..\dist\localbridge-host.exe"; DestDir: "{app}"
Source: "..\..\dist\localbridge-setup.exe"; DestDir: "{app}"
Source: "..\..\extension\*"; DestDir: "{app}\extension"; Flags: recursesubdirs
[Icons]
Name: "{userprograms}\ChatGPT Local Bridge"; Filename: "{app}\localbridge-setup.exe"
[Run]
Filename: "{app}\localbridge-setup.exe"; Flags: postinstall nowait skipifsilent
