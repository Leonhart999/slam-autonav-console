; Inno Setup 6 script for SLAM and AutoNav Console Windows Installer
; Built locally or via GitHub Actions (windows-latest with preinstalled ISCC.exe).
;
; Command-line overrides:
;   ISCC /DMyAppVersion=0.7.0 /DLauncherExe=..\dist\SLAM-AutoNav-Console.exe slam-autonav-console.iss

#ifndef MyAppVersion
  #define MyAppVersion "0.7.0"
#endif

#ifndef LauncherExe
  #define LauncherExe "..\dist\SLAM-AutoNav-Console.exe"
#endif

#define MyAppName "SLAM and AutoNav Console"
#define MyAppPublisher "Leonhart999"
#define MyAppURL "https://github.com/Leonhart999/slam-autonav-console"
#define MyAppExeName "SLAM-AutoNav-Console.exe"

[Setup]
AppId={{8F9C3A42-5E1B-4D7E-A914-7B8A2C6D504E}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} v{#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}/issues
AppUpdatesURL={#MyAppURL}/releases
DefaultDirName={localappdata}\Programs\SLAMAutoNavConsole
DefaultGroupName={#MyAppName}
AllowNoIcons=yes
LicenseFile=..\..\LICENSE
OutputDir=..\dist
OutputBaseFilename=SLAM-AutoNav-Console-Setup-{#MyAppVersion}-x64
SetupIconFile=..\assets\console.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
CloseApplications=yes

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "chinesesimplified"; MessagesFile: "compiler:Languages\ChineseSimplified.isl"

[CustomMessages]
english.DesktopIcon=Create a &desktop shortcut
chinesesimplified.DesktopIcon=创建桌面快捷方式(&D)
english.UseCNMirror=Use mainland China mirrors (--cn: TUNA / USTC / npmmirror / ghfast)
chinesesimplified.UseCNMirror=使用中国大陆镜像加速（--cn：清华 / 中科大 / npmmirror / GitHub 镜像）
english.RunWSLSetup=Run WSL2 + ROS 2 Humble environment setup now (recommended on first install)
chinesesimplified.RunWSLSetup=立即运行 WSL2 + ROS 2 Humble 环境安装向导（首次安装推荐）
english.ShortcutStop=Stop Console
chinesesimplified.ShortcutStop=停止控制台
english.ShortcutRestart=Restart Console
chinesesimplified.ShortcutRestart=重启控制台
english.ShortcutLogs=Open Logs Folder
chinesesimplified.ShortcutLogs=打开日志目录
english.ShortcutSetup=Setup or Repair WSL Environment
chinesesimplified.ShortcutSetup=安装或修复 WSL 环境

[Tasks]
Name: "desktopicon"; Description: "{cm:DesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"
Name: "cnmirror"; Description: "{cm:UseCNMirror}"; GroupDescription: "Network / 网络:"; Flags: unchecked

[Files]
Source: "{#LauncherExe}"; DestDir: "{app}"; DestName: "{#MyAppExeName}"; Flags: ignoreversion
Source: "bootstrap-wsl.ps1"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\assets\console.ico"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\console.ico"
Name: "{group}\{cm:ShortcutStop}"; Filename: "{app}\{#MyAppExeName}"; Parameters: "--action stop"; IconFilename: "{app}\console.ico"
Name: "{group}\{cm:ShortcutRestart}"; Filename: "{app}\{#MyAppExeName}"; Parameters: "--action restart"; IconFilename: "{app}\console.ico"
Name: "{group}\{cm:ShortcutLogs}"; Filename: "{app}\{#MyAppExeName}"; Parameters: "--action logs"; IconFilename: "{app}\console.ico"
Name: "{group}\{cm:ShortcutSetup}"; Filename: "{app}\{#MyAppExeName}"; Parameters: "--action setup"; IconFilename: "{app}\console.ico"
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename: "{app}\console.ico"; Tasks: desktopicon

[Run]
Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\bootstrap-wsl.ps1"" -CN"; Description: "{cm:RunWSLSetup}"; Flags: postinstall nowait skipifsilent; Tasks: cnmirror
Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -File ""{app}\bootstrap-wsl.ps1"""; Description: "{cm:RunWSLSetup}"; Flags: postinstall nowait skipifsilent; Tasks: not cnmirror

[Code]
procedure CurStepChanged(CurStep: TSetupStep);
var
  CfgText: String;
  UseCN: String;
begin
  if CurStep = ssPostInstall then
  begin
    if WizardIsTaskSelected('cnmirror') then
      UseCN := 'true'
    else
      UseCN := 'false';

    CfgText :=
      '{' + #13#10 +
      '  "distro": "Ubuntu-22.04",' + #13#10 +
      '  "workspace": "$HOME/ros2_ws",' + #13#10 +
      '  "port": 8000,' + #13#10 +
      '  "use_cn": ' + UseCN + ',' + #13#10 +
      '  "repo_url": "https://github.com/Leonhart999/slam-autonav-console.git"' + #13#10 +
      '}' + #13#10;
    SaveStringToFile(ExpandConstant('{app}\config.json'), CfgText, False);
  end;
end;
