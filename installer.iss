; Jenkins compiles this script from the checked-out source directory.
#ifndef MyAppVersion
  #define MyAppVersion "4.0.0"
#endif

#define MyAppName "Combine Test Tools"
#define MyAppExeName "CombineTestToolsMain.exe"

[Setup]
AppId={{AC64D321-9B93-4F56-835F-A376043CD912}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher=Aefun
DefaultDirName={localappdata}\Programs\CombineTestToolsApplication
DefaultGroupName=CombineTestToolsApplication
PrivilegesRequired=lowest
ArchitecturesAllowed=x64
ArchitecturesInstallIn64BitMode=x64
OutputDir=..\installer
OutputBaseFilename=CombineTestToolsSetup
Compression=lzma
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes
UninstallDisplayIcon={app}\{#MyAppExeName}

[Files]
; The Jenkins build copies dist\CombineTestTools.exe here before compiling.
Source: "CombineTestToolsMain.exe"; DestDir: "{app}"; Flags: ignoreversion

; Keep the resource paths on the Jenkins Windows machine.
Source: "D:\PythonPJ\test_tools_info\scrcpy\*"; DestDir: "{app}\scrcpy"; Flags: ignoreversion recursesubdirs createallsubdirs onlyifdoesntexist
Source: "D:\PythonPJ\platform-tools-latest-windows\platform-tools\*"; DestDir: "{app}\adb"; Flags: ignoreversion recursesubdirs createallsubdirs onlyifdoesntexist
Source: "D:\PythonPJ\test_tools_info\java\*"; DestDir: "{app}\java"; Flags: ignoreversion recursesubdirs createallsubdirs onlyifdoesntexist
Source: "D:\PythonPJ\test_tools_info\aab_file\*"; DestDir: "{app}\aab_file"; Flags: ignoreversion recursesubdirs createallsubdirs onlyifdoesntexist
Source: "D:\PythonPJ\test_tools_info\JsonFilesTemp\*"; DestDir: "{app}\JsonFilesTemp"; Flags: ignoreversion recursesubdirs createallsubdirs onlyifdoesntexist
Source: "D:\PythonPJ\test_tools_info\aab_to_apk_outFloder\*"; DestDir: "{app}\aab_to_apk_outFloder"; Flags: ignoreversion recursesubdirs createallsubdirs onlyifdoesntexist
Source: "D:\PythonPJ\test_tools_info\bundletool\*"; DestDir: "{app}\bundletool"; Flags: ignoreversion recursesubdirs createallsubdirs onlyifdoesntexist
Source: "D:\PythonPJ\test_tools_info\disposeRes\*"; DestDir: "{app}\disposeRes"; Flags: ignoreversion recursesubdirs createallsubdirs onlyifdoesntexist

[Dirs]
Name: "{app}\aab_file"
Name: "{app}\JsonFilesTemp"
Name: "{app}\aab_to_apk_outFloder"
Name: "{app}\disposeRes"

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "chinesesimplified"; MessagesFile: "compiler:Languages\ChineseSimplified.isl"

[Registry]
Root: HKCU; Subkey: "Software\CombinTestInfo"; ValueType: string; ValueName: "InstallPath"; ValueData: "{app}"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\CombinTestInfo"; ValueType: string; ValueName: "ScrcpyPath"; ValueData: "{app}\scrcpy"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\CombinTestInfo"; ValueType: string; ValueName: "AdbPath"; ValueData: "{app}\adb"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\CombinTestInfo"; ValueType: string; ValueName: "AabFilePath"; ValueData: "{app}"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\CombinTestInfo"; ValueType: string; ValueName: "JavaPath"; ValueData: "{app}\java"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\CombinTestInfo"; ValueType: string; ValueName: "BundletoolPath"; ValueData: "{app}\bundletool"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\CombinTestInfo"; ValueType: string; ValueName: "AabToApkOutFloderPath"; ValueData: "{app}\aab_to_apk_outFloder"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\CombinTestInfo"; ValueType: string; ValueName: "JsonFilesTemp"; ValueData: "{app}\JsonFilesTemp"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\CombinTestInfo"; ValueType: string; ValueName: "DisposeRes"; ValueData: "{app}\disposeRes"; Flags: uninsdeletevalue

[Icons]
Name: "{group}\Combine Test Tools"; Filename: "{app}\{#MyAppExeName}"; WorkingDir: "{app}"
Name: "{userdesktop}\Combine Test Tools"; Filename: "{app}\{#MyAppExeName}"; WorkingDir: "{app}"

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Launch Combine Test Tools"; Flags: nowait postinstall skipifsilent

[Code]
procedure CurStepChanged(CurStep: TSetupStep);
var
  LogsPath: String;
begin
  if CurStep = ssPostInstall then
  begin
    LogsPath := ExpandConstant('{app}\logs.txt');
    if not FileExists(LogsPath) then
      SaveStringToFile(LogsPath, '', False);
  end;
end;
