; Business Proof Intelligence - Windows installer (Inno Setup 6)
; Build with:  ISCC.exe /Qp installer\BPI.iss

#define MyAppName "Business Proof Intelligence"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "BPI"
#define MyAppExeName "BPI.exe"
#define MyAppId "{{9A5E2F1C-7B3D-4E11-9F2B-6C8D1A4E7B30}"

[Setup]
AppId={#MyAppId}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppCopyright=Copyright (c) 2026 BPI
DefaultDirName={localappdata}\Programs\Business Proof Intelligence
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
AllowNoIcons=yes
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
OutputDir=..\release
OutputBaseFilename=BPI-Setup-{#MyAppVersion}
SetupIconFile=..\desktop\assets\bpi.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
UninstallDisplayName={#MyAppName} {#MyAppVersion}
WizardStyle=modern
WizardImageFile=..\desktop\assets\wizard-large.bmp
WizardSmallImageFile=..\desktop\assets\wizard-small.bmp
WizardImageStretch=no
Compression=lzma2/max
SolidCompression=yes
LZMAUseSeparateProcess=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0.17763
CloseApplications=yes
RestartApplications=no
AppMutex=Local\BusinessProofIntelligence.Desktop.Singleton
VersionInfoVersion=1.0.0.0
VersionInfoCompany=BPI
VersionInfoDescription=Business Proof Intelligence Installer
VersionInfoProductName={#MyAppName}
VersionInfoProductVersion={#MyAppVersion}
SetupLogging=yes

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "Create a &desktop shortcut"; GroupDescription: "Additional shortcuts:"
Name: "startupicon"; Description: "Launch BPI when I sign in"; GroupDescription: "Startup:"; Flags: unchecked

[Files]
Source: "..\build\dist\BPI\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs; Excludes: "portable.flag"
Source: "..\docs\WINDOWS-README.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\THIRD-PARTY-NOTICES.txt"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; WorkingDir: "{app}"
Name: "{group}\Windows README"; Filename: "{app}\WINDOWS-README.txt"
Name: "{group}\Uninstall {#MyAppName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; WorkingDir: "{app}"; Tasks: desktopicon
Name: "{userstartup}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; WorkingDir: "{app}"; Tasks: startupicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Launch {#MyAppName}"; Flags: nowait postinstall skipifsilent

[Registry]
Root: HKCU; Subkey: "Software\BPI\Business Proof Intelligence"; ValueType: string; ValueName: "InstallPath"; ValueData: "{app}"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\BPI\Business Proof Intelligence"; ValueType: string; ValueName: "Version"; ValueData: "{#MyAppVersion}"; Flags: uninsdeletekey

[UninstallDelete]
Type: filesandordirs; Name: "{app}\_internal"

[Code]
function WebView2Installed(): Boolean;
begin
  Result :=
    RegKeyExists(HKLM, 'SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}') or
    RegKeyExists(HKLM, 'SOFTWARE\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}') or
    RegKeyExists(HKCU, 'Software\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}');
end;

procedure InitializeWizard();
begin
  if not WebView2Installed() then
    MsgBox('Microsoft Edge WebView2 was not detected.' + #13#10#13#10 +
           'BPI uses the WebView2 runtime to display its desktop window. ' +
           'Windows 11 normally includes it. If the app does not open, install ' +
           'the WebView2 Evergreen Runtime from Microsoft, then start BPI again.',
           mbInformation, MB_OK);
end;
