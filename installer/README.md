# Windows Installer & Launcher

This directory builds the Windows desktop installer (`SLAM-AutoNav-Console-Setup-<version>-x64.exe`) and launcher (`SLAM-AutoNav-Console.exe`) for **SLAM and AutoNav Console**.

Because ROS 2 Humble, Gazebo Fortress, Nav2, FAST-LIO2, and GLIM run on Ubuntu 22.04 (WSL2 on Windows 10/11), the installer provides a native Windows installation experience that automates the WSL2 setup and wraps the console lifecycle:

- **`launcher/`** (Go, zero runtime dependencies): builds `SLAM-AutoNav-Console.exe`, which checks WSL2 / Ubuntu-22.04, starts the backend inside WSL without a lingering console window, waits for `http://localhost:<port>/api/stacks`, and opens the UI in Edge App Mode (or the default browser). Supports `--action start | stop | restart | logs | setup | terminal | status`.
- **`setup/bootstrap-wsl.ps1`**: guided PowerShell setup script invoked after installation (or via Start Menu -> *Setup or Repair WSL Environment*). Checks x64 Windows & WSL2, installs Ubuntu 22.04 if missing, clones/updates the repository (with optional mainland China mirror acceleration), and runs `robot_console/install/install.sh`.
- **`setup/slam-autonav-console.iss`**: Inno Setup 6 bilingual (English / Simplified Chinese) installer script that installs the launcher, creates Desktop & Start Menu shortcuts (Start, Stop, Restart, Open Logs, Setup/Repair, Uninstall), writes initial `config.json`, and offers to run the WSL environment setup wizard.
- **`assets/console.ico`**: multi-resolution Windows icon derived from `robot_console/web/public/favicon.svg`.

## Local Build (Windows)

```powershell
# 1. Build the Go launcher
cd installer\launcher
go build -trimpath -ldflags "-H windowsgui -s -w" -o ..\dist\SLAM-AutoNav-Console.exe .

# 2. Build the Inno Setup 6 installer
& "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" /DMyAppVersion=0.7.0 /DLauncherExe=..\dist\SLAM-AutoNav-Console.exe ..\setup\slam-autonav-console.iss
```

Local Inno Setup 6 builds require `Languages\ChineseSimplified.isl` in the Inno Setup installation directory (not bundled with the default Inno Setup 6 installer; CI fetches it from `jrsoftware/issrc`).

## Automated Build (GitHub Actions)

`.github/workflows/windows-installer.yml` builds the launcher and installer on `windows-latest` on every `v*` tag push or manual `workflow_dispatch`, producing:

- `SLAM-AutoNav-Console-Setup-<version>-x64.exe`
- `SLAM-AutoNav-Console-Setup-x64.exe` (stable latest filename)
- `SLAM-AutoNav-Console.exe` (standalone launcher)
- `SHA256SUMS.txt`

Assets are always uploaded as workflow artifacts. They are attached to a GitHub Release on `v*` tag pushes, or on `workflow_dispatch` only when `release_tag` is provided.
