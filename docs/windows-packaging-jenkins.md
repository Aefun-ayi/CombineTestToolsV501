# 测试工具箱 v4.0：Windows EXE 与 Jenkins 安装包方案

检查日期：2026-11-11。本文基于当前仓库源码检查；尚未执行 EXE 打包、安装包编译或安装验证。

## 1. 项目是什么

这是一个面向安卓应用测试人员的 **Windows 桌面测试工具箱**，使用 Python + PyQt5 开发。主入口是 `CombineTestToolsMain.py`，窗口标题为“测试工具箱 v4.0”。它不是安卓 App，本身运行在 Windows 上，通过 ADB 操作安卓设备，通过 HTTP 接口访问业务平台和 Jenkins。

| 模块 | 从源码确认的用途 |
| --- | --- |
| 安卓设备控制 | 枚举设备与应用，安装、卸载、启动、停止、清理应用，投屏、录屏、截图、保存日志，写入测试配置 |
| 在线配置查询 | 查询业务平台配置、广告配置并展示解析结果 |
| 新增测试配置 | 添加、删除测试配置，支持定时清理 |
| Jenkins 相关 | 查询构建、触发重打、下载 APK/AAB、提取 AAR 版本，调用外部工具加固 APK、将 AAB 转 APK |
| 加密解密配置 | Base64、AES、配置字段映射和明文转换 |
| 正式配置验收 | 登录后查询正式配置，展示与搜索结果 |
| 其他与设置 | 测试目录创建、文本差异比较、通知配置处理、保存工具设置 |

`*Frame.py` 主要是由 Qt Designer 的 `.ui` 文件生成的界面代码；`*Main.py` 主要处理交互；`Worker*.py` 用工作线程执行设备和平台任务。主窗口还有动态导入和页面预加载。

注意：应用中已有的 `Jenkins*.py` 是“工具箱访问 Jenkins”的业务代码。自动发布工具箱需要另建一个 Jenkins Pipeline 作业。

## 2. 推荐的构建流程

```text
Git 提交 / 手动 Build Now
  → Jenkins 调度 Windows 构建节点
  → 拉取源码和固定版本的外部运行资源
  → 建立 Python 虚拟环境、安装固定依赖
  → 检查源码语法和运行资源
  → PyInstaller 生成 CombineTestTools.exe
  → Inno Setup 打包 EXE、外部工具和默认配置
  → 验证安装、启动、升级和核心功能
  → Jenkins 归档 CombineTestTools-Setup-版本号.exe
```

按你提出的单个程序 EXE 需求，下文使用 PyInstaller `--onefile --windowed`。EXE 会内置 Python 和 Python 库，用户电脑不需要安装 Python。

**单个程序 EXE 仍然需要外部工具和可写配置。** ADB、scrcpy、Java、bundletool 不能因为生成了 EXE 就自动消失。Inno Setup 把它们一起安装，最终交付给用户的是一个安装程序 EXE。

如果更重视启动速度，也可以使用 `--onedir`；此时 Inno Setup 应递归收集整个 `dist/CombineTestTools/`，不能只收集其中的 EXE。

构建节点必须是 Windows；Jenkins 控制器可以运行在 Linux。PyInstaller 常规构建不支持在 Linux 上直接生成 Windows EXE。

## 3. 当前仓库必须补齐的内容

### 3.1 构建配置和依赖

仓库目前没有 `requirements.txt`、PyInstaller `.spec`、Inno Setup `.iss` 或 `Jenkinsfile`。

源码使用的主要第三方依赖为：

```text
PyQt5
QtAwesome
qt-material
requests
pycryptodome
beautifulsoup4
lxml
pyinstaller
```

上面的列表可作为首次配置 `requirements-build.txt` 的起点；**它不是已经验证的版本锁文件**。首次在独立虚拟环境中验证后，把直接依赖和传递依赖固定到具体版本，后续 Jenkins 使用同一个锁文件。`Crypto` 对应安装包 `pycryptodome`，不要用名为 `Crypto` 的其他包代替。

`.idea` 中记录的是 Python 3.9，仓库没有可以证明真实运行环境的依赖锁。建议单独验证 Python 3.11 x64 和当前依赖组合，再固定用于构建的 Python 版本；不要直接把升级解释器当作已验证的兼容变更。

### 3.2 外部资源

建议准备一个固定版本的资源目录，存放在内部制品库，或先放在 Windows 节点的 `C:\ci-assets\CombineTestTools`。Jenkins 在构建时复制为工作区下的 `runtime/`：

```text
runtime/
  scrcpy/
    adb.exe
    AdbWinApi.dll
    AdbWinUsbApi.dll
    scrcpy.exe
    ...完整 scrcpy 发布目录中的 DLL 和 scrcpy-server 等文件...
    aapt.exe
    aapt_arm_pie
    device_info.json
    setting_info.json
    custom_info.json
  java/
    jdk-11/
      bin/java.exe
      ...完整 Java 运行环境...
  bundletool/
    bundletool.jar
```

ADB 可以统一放在这里的 `scrcpy/`，使 `AdbPath` 与 `ScrcpyPath` 指向同一目录。不要只复制 `scrcpy.exe` 或 `java.exe`。

当前仓库仅有上面配置文件中的 `custom_info.json`。其他二进制、`setting_info.json` 和 `device_info.json` 都需要提供。`device_info.json` 至少要满足源码读取的 `RECORDS` 数组结构；真实设备名称映射按业务补齐。

`setting_info.json` 至少包含这些顶层字段：

```text
apk_stronge_path、logcat_path、screen_video、screen_img、
test_online_time、checkbox_info、gba_info
```

`checkbox_info` 还被不同页面用于主题和业务下拉列表，例如 `color`、`obs`、`aab`。应从确认可正常运行的配置制作默认模板，而不是只创建一个空 JSON。

### 3.3 启动依赖注册表

`FindPathForTools.py` 读取的是：

```text
HKEY_CURRENT_USER\Software\CombinTestInfo
```

这里的拼写就是源码中的 `CombinTestInfo`。注册表值保存的是**目录路径**：

| 注册表值 | 安装后的示例 | 代码在目录后追加的内容 |
| --- | --- | --- |
| InstallPath | `{app}` | `logs.txt` |
| AdbPath | `{app}\scrcpy` | `adb.exe` |
| ScrcpyPath | `{app}\scrcpy` | scrcpy、aapt、几个 JSON 配置文件 |
| JavaPath | `{app}\java` | `jdk-11\bin\java.exe` |
| BundletoolPath | `{app}\bundletool` | `bundletool.jar` |
| AabToApkOutFloderPath | `{app}\work\apks` | 不追加 |
| DisposeRes | `{app}\work\dispose` | 不追加 |
| AabFilePath | `{app}\work` | `aab_file` |
| JsonFilesTemp | `{app}\work\json` | 不追加 |

启动时就读取主题配置，安卓页面初始化时还读取设备配置。因此缺少这些配置会导致主窗口启动失败；不是只有点击某项功能才需要。

因为当前代码使用 HKCU，下面脚本采用当前用户安装。若要全机器安装，必须设计每个用户的初始化或调整代码查找方式，不能只改成写 HKLM。

### 3.4 发布前要处理的源码问题

1. `JenkinsObsApk.py` 和 `JenkinsGetApk.py` 使用固定 `D:\Obs`；加固 JAR 和规则文件固定为 `E:\android\...`。这些路径要改为应用配置或安装资源目录，Java 调用也应使用配置中的完整路径。否则新电脑上的加固功能无法正常工作。加固 JAR、规则文件应在此修改后加入资源清单。
2. `WorkerMaiLiang.py` 把临时文件写到当前工作目录；设置页会修改 `setting_info.json`。安装位置和工作目录必须可写。长期建议将可写配置、缓存、日志统一迁移到用户数据目录。
3. 部分 ADB 命令使用字符串拼接、`shell=True` 或 `cmd.split()`，路径中有空格时可能失败。应改成 `subprocess` 参数列表；验收时必须测试含空格的安装路径。
4. Jenkins 交互源码存在硬编码账号、口令或 Token。EXE 打包不会保护这些值。发布前应移出源码，通过用户配置或认证流程提供；构建所需的 Git/制品库凭据放 Jenkins Credentials。将 Token 在构建时塞回 EXE 仍然会把它发给所有安装用户。

## 4. PyInstaller 的项目特有配置

`CombineTestToolsMain.py` 的 `PAGE_IMPORTS` 使用 `importlib.import_module()` 加载页面。PyInstaller 无法可靠地仅靠静态分析发现这些页面，所以要显式加入以下隐藏导入：

```text
OnlineSelectMain
AddOnlineConfigMain
AboutJenkinsMain
ConfigurationParsingMain
FormalConfigAcceptanceMain
ExclusiveAefunMain
SettingConfigMain
```

还应收集 `qtawesome` 的字体/图标和 `qt_material` 的主题资源。下面 Pipeline 用 `--collect-all` 处理；实际构建后检查 PyInstaller 警告，并用功能验收确认加密库和 Qt 插件等被正确收集。

界面使用已生成的 Python 文件，未发现运行时 `uic.loadUi()`；`loading.gif` 已由 `LoadingGifQrc.py` 作为 Qt 资源注册，因此不需要仅为了这些界面再把全部 `.ui` 文件塞进安装目录。

## 5. Jenkinsfile 示例

把以下内容保存为仓库根目录 `Jenkinsfile`。先把 `requirements-build.txt` 和下一节的 `ci/installer.iss` 保存好，并准备完整的资源目录。

下面的 Python、ISCC 路径和 `windows-package` 标签是需要按你的节点设置的值；这些工具不是仓库当前已经存在的配置。

```groovy
pipeline {
    agent { label 'windows-package' }
    options {
        skipDefaultCheckout(true)
        disableConcurrentBuilds()
        timestamps()
        timeout(time: 45, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '20'))
    }
    environment {
        PYTHON_EXE = 'C:\\ci\\Python311\\python.exe'
        ISCC_EXE = 'C:\\Program Files (x86)\\Inno Setup 6\\ISCC.exe'
        RUNTIME_SOURCE = 'C:\\ci-assets\\CombineTestTools'
    }
    stages {
        stage('Checkout') {
            steps {
                // 只用于本作业专属的 Jenkins 工作区。
                deleteDir()
                checkout scm
                script { env.APP_VERSION = "4.0.${env.BUILD_NUMBER}" }
            }
        }
        stage('Prepare') {
            steps {
                powershell '''
                    $ErrorActionPreference = 'Stop'
                    foreach ($toolPath in @($env:PYTHON_EXE, $env:ISCC_EXE)) {
                        if (!(Test-Path -LiteralPath $toolPath)) {
                            throw "Build tool missing: $toolPath"
                        }
                    }
                    if (!(Test-Path -LiteralPath $env:RUNTIME_SOURCE)) {
                        throw 'Runtime asset directory is missing'
                    }
                    Copy-Item -LiteralPath $env:RUNTIME_SOURCE -Destination 'runtime' -Recurse
                    $requiredAssets = @(
                        'scrcpy/adb.exe', 'scrcpy/AdbWinApi.dll',
                        'scrcpy/AdbWinUsbApi.dll', 'scrcpy/scrcpy.exe',
                        'scrcpy/scrcpy-server', 'scrcpy/aapt.exe',
                        'scrcpy/aapt_arm_pie', 'scrcpy/device_info.json',
                        'scrcpy/setting_info.json', 'scrcpy/custom_info.json',
                        'java/jdk-11/bin/java.exe', 'bundletool/bundletool.jar'
                    )
                    foreach ($asset in $requiredAssets) {
                        if (!(Test-Path -LiteralPath (Join-Path 'runtime' $asset))) {
                            throw "Runtime asset missing: $asset"
                        }
                    }
                    & $env:PYTHON_EXE -m venv .venv
                    if ($LASTEXITCODE -ne 0) { throw 'venv failed' }
                    & ./.venv/Scripts/python.exe -m pip install -r requirements-build.txt
                    if ($LASTEXITCODE -ne 0) { throw 'dependency installation failed' }
                    & ./.venv/Scripts/python.exe -m pip check
                    if ($LASTEXITCODE -ne 0) { throw 'dependency check failed' }
                '''
            }
        }
        stage('Syntax check') {
            steps {
                powershell '''
                    $ErrorActionPreference = 'Stop'
                    $sources = @(Get-ChildItem -File -Filter '*.py' | ForEach-Object { $_.FullName })
                    & ./.venv/Scripts/python.exe -m py_compile @sources
                    if ($LASTEXITCODE -ne 0) { throw 'syntax check failed' }
                '''
            }
        }
        stage('Build EXE') {
            steps {
                powershell '''
                    $ErrorActionPreference = 'Stop'
                    $packageArgs = @(
                        '--noconfirm', '--clean', '--onefile', '--windowed',
                        '--name', 'CombineTestTools', '--icon', '工具箱.ico',
                        '--collect-all', 'qtawesome',
                        '--collect-all', 'qt_material'
                    )
                    $pages = @(
                        'OnlineSelectMain', 'AddOnlineConfigMain',
                        'AboutJenkinsMain', 'ConfigurationParsingMain',
                        'FormalConfigAcceptanceMain', 'ExclusiveAefunMain',
                        'SettingConfigMain'
                    )
                    foreach ($page in $pages) {
                        $packageArgs += @('--hidden-import', $page)
                    }
                    & ./.venv/Scripts/python.exe -m PyInstaller @packageArgs CombineTestToolsMain.py
                    if ($LASTEXITCODE -ne 0) { throw 'PyInstaller failed' }
                    if (!(Test-Path -LiteralPath 'dist/CombineTestTools.exe')) {
                        throw 'Application EXE is missing'
                    }
                '''
            }
        }
        stage('Build installer') {
            steps {
                powershell '''
                    $ErrorActionPreference = 'Stop'
                    & $env:ISCC_EXE "/DAppVersion=$env:APP_VERSION" 'ci/installer.iss'
                    if ($LASTEXITCODE -ne 0) { throw 'Inno Setup failed' }
                    $setupPath = "installer/CombineTestTools-Setup-$env:APP_VERSION.exe"
                    if (!(Test-Path -LiteralPath $setupPath)) {
                        throw 'Installer EXE is missing'
                    }
                '''
            }
        }
        stage('Archive') {
            steps {
                archiveArtifacts artifacts: 'installer/*.exe', fingerprint: true
            }
        }
    }
}
```

这是“构建并归档”的骨架，资源文件存在和 Python 语法通过不代表应用能正常运行。首次发布前按第 7 节验收；流程稳定后，在隔离的 Windows 测试环境中加入安装和功能验证阶段，并放在归档/发布前。不要把运行 GUI 并等待人为关窗作为构建步骤。

## 6. Inno Setup 脚本示例

保存为 `ci/installer.iss`，目录位置要与上一节命令一致。这里的 AppId 是首次配置示例；如果已有历史安装包，应使用旧包的 AppId，才能识别为同一产品升级。

此方案采用当前用户目录安装以适配现有 HKCU 和可写配置。安装前应将默认 `setting_info.json` 中的输出目录改成适配目标电脑的值；可在默认模板中用 `{APP_DIR}` 和 `{WORK_DIR}` 占位，下面安装代码会替换为 JSON 转义后的实际路径。

```ini
#ifndef AppVersion
  #define AppVersion "4.0.0"
#endif

[Setup]
AppId={{AC64D321-9B93-4F56-835F-A376043CD912}
AppName=测试工具箱
AppVersion={#AppVersion}
DefaultDirName={localappdata}\CombineTestTools
DefaultGroupName=测试工具箱
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\installer
OutputBaseFilename=CombineTestTools-Setup-{#AppVersion}
SetupIconFile=..\工具箱.ico
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes

[Files]
Source: "..\dist\CombineTestTools.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\runtime\*"; DestDir: "{app}"; Excludes: "setting_info.json,custom_info.json"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\runtime\scrcpy\setting_info.json"; DestDir: "{app}\scrcpy"; Flags: onlyifdoesntexist uninsneveruninstall
Source: "..\runtime\scrcpy\custom_info.json"; DestDir: "{app}\scrcpy"; Flags: onlyifdoesntexist uninsneveruninstall

[Dirs]
Name: "{app}\work\apks"
Name: "{app}\work\aab_file"
Name: "{app}\work\dispose"
Name: "{app}\work\json"
Name: "{app}\work\apk"
Name: "{app}\work\logs"
Name: "{app}\work\videos"
Name: "{app}\work\images"

[Registry]
Root: HKCU; Subkey: "Software\CombinTestInfo"; ValueType: string; ValueName: "InstallPath"; ValueData: "{app}"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\CombinTestInfo"; ValueType: string; ValueName: "AdbPath"; ValueData: "{app}\scrcpy"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\CombinTestInfo"; ValueType: string; ValueName: "ScrcpyPath"; ValueData: "{app}\scrcpy"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\CombinTestInfo"; ValueType: string; ValueName: "JavaPath"; ValueData: "{app}\java"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\CombinTestInfo"; ValueType: string; ValueName: "BundletoolPath"; ValueData: "{app}\bundletool"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\CombinTestInfo"; ValueType: string; ValueName: "AabToApkOutFloderPath"; ValueData: "{app}\work\apks"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\CombinTestInfo"; ValueType: string; ValueName: "DisposeRes"; ValueData: "{app}\work\dispose"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\CombinTestInfo"; ValueType: string; ValueName: "AabFilePath"; ValueData: "{app}\work"; Flags: uninsdeletevalue
Root: HKCU; Subkey: "Software\CombinTestInfo"; ValueType: string; ValueName: "JsonFilesTemp"; ValueData: "{app}\work\json"; Flags: uninsdeletevalue

[Icons]
Name: "{group}\测试工具箱"; Filename: "{app}\CombineTestTools.exe"; WorkingDir: "{app}\work"
Name: "{userdesktop}\测试工具箱"; Filename: "{app}\CombineTestTools.exe"; WorkingDir: "{app}\work"

[Code]
function JsonPath(Value: String): String;
begin
  StringChangeEx(Value, '\', '\\', True);
  StringChangeEx(Value, '"', '\"', True);
  Result := Value;
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  ConfigPath: String;
  ConfigText: AnsiString;
  OriginalText: String;
  ExpandedText: String;
begin
  if CurStep = ssPostInstall then
  begin
    ConfigPath := ExpandConstant('{app}\scrcpy\setting_info.json');
    if not LoadStringFromFile(ConfigPath, ConfigText) then
      RaiseException('Cannot read setting_info.json');
    OriginalText := UTF8Decode(ConfigText);
    ExpandedText := OriginalText;
    StringChangeEx(ExpandedText, '{APP_DIR}', JsonPath(ExpandConstant('{app}')), True);
    StringChangeEx(ExpandedText, '{WORK_DIR}', JsonPath(ExpandConstant('{app}\work')), True);
    if ExpandedText <> OriginalText then
      if not SaveStringToUTF8File(ConfigPath, ExpandedText, False) then
        RaiseException('Cannot initialize setting_info.json');
    if not FileExists(ExpandConstant('{app}\logs.txt')) then
      if not SaveStringToFile(ExpandConstant('{app}\logs.txt'), '', False) then
        RaiseException('Cannot initialize logs.txt');
  end;
end;
```

例如 JSON 模板中的 `"screen_video": "{WORK_DIR}\\videos"` 会在安装后变成目标电脑上的真实路径。模板请保存为无 BOM 的 UTF-8，并在目标机器验证中文内容和路径。安装默认配置使用 `onlyifdoesntexist`，升级会保留用户已有设置；后续增加配置字段还需要应用提供配置迁移/默认值，不能依靠覆盖用户 JSON 完成。

不要用 `[UninstallDelete]` 递归删除整个用户工作目录；其中可能包含导出的 APK、录屏和日志。

上述 Inno Setup 语法按较新的 6.x 编译器编写；在节点上固定同一个已验证的编译器版本。

## 7. 在 Jenkins 中怎么配置和验收

1. 准备 Windows x64 节点，安装 Git、固定版本 Python 和 Inno Setup 6，打上 `windows-package` 标签；保证 Jenkins Agent 运行账号可访问这些程序和内部资源。
2. 在 Jenkins 安装/启用 Pipeline 和 Git 相关插件；使用 Git 凭据添加一个“Pipeline script from SCM”作业，仓库地址指向此项目，Script Path 填 `Jenkinsfile`。
3. 补齐默认配置和外部资源，并处理第 3.4 节的发布问题。在此之前，可以验证构建机制，但不能把生成的安装包视为已经可完整交付。
4. 首次手动点击 Build Now；根据真实报错修正依赖版本、Qt/PyInstaller 资源收集和 Inno 脚本。检查 `build/CombineTestTools/warn-CombineTestTools.txt`，结合运行验证判断告警是否有影响。
5. 在没有 Python、没有旧注册表的干净 Windows 环境安装：验证主窗口及全部页面、设置保存、ADB 设备识别、APK 安装/卸载、scrcpy 投屏、录屏/日志、AAB 转 APK。业务接口和加固功能在具备相应网络/资源的环境验证。
6. 验证含空格和中文的路径、普通用户权限、卸载，以及“旧版本修改配置 → 安装新版本 → 用户设置保留”。不要只确认安装程序能打开。
7. 成功后从 Jenkins 本次构建的 Artifacts 下载 `CombineTestTools-Setup-4.0.构建号.exe`。后续通过仓库对应的 Webhook 触发，或使用 Multibranch Pipeline 按分支/Tag 构建。

当前检查环境没有可直接调用的 Python，也没有默认路径下的 ISCC 和应用注册表，因此本文提供的是经过源码核对的实施方案和配置示例，尚不能声称安装包已经构建或验收通过。
