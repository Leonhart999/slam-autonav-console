<#
.SYNOPSIS
    Guided Windows WSL2 + Ubuntu 22.04 + ROS 2 Humble + SLAM and AutoNav Console installer.
.DESCRIPTION
    Called by the Inno Setup installer (or "Setup / Repair Environment" in the Start Menu).
    Checks Windows/WSL2 prerequisites, installs Ubuntu-22.04 if missing, clones or updates the
    repository (with optional mainland China mirror fallback), and runs robot_console/install/install.sh.
#>
[CmdletBinding()]
param(
    [string]$Distro = "Ubuntu-22.04",
    [string]$Workspace = "`$HOME/ros2_ws",
    [string]$RepoUrl = "https://github.com/Leonhart999/slam-autonav-console.git",
    [string]$GitHubMirror = "https://ghfast.top/",
    [string]$Version = "main",
    [switch]$CN,
    [switch]$SkipLaunch
)

$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

function Write-Step($msg) {
    Write-Host ""
    Write-Host "==> $msg" -ForegroundColor Cyan
}

function Write-Info($msg) {
    Write-Host "    $msg" -ForegroundColor Gray
}

function Write-Warn($msg) {
    Write-Host "    WARNING: $msg" -ForegroundColor Yellow
}

function Pause-Exit([int]$code = 0) {
    Write-Host ""
    if ($code -eq 0) {
        Write-Host "Done. Press Enter to close this window..." -ForegroundColor Green
    } else {
        Write-Host "Setup stopped with exit code $code. Press Enter to close this window..." -ForegroundColor Red
    }
    try { Read-Host | Out-Null } catch {}
    exit $code
}

function Get-WSLDistros {
    $raw = & wsl.exe -l -q 2>$null
    if ($LASTEXITCODE -ne 0) { return @() }
    return ($raw -split "`r?`n" | ForEach-Object { ($_ -replace "`0", "").Trim() } | Where-Object { $_ -ne "" })
}

function Test-IsAdmin {
    $id = [Security.Principal.WindowsIdentity]::GetCurrent()
    $p = New-Object Security.Principal.WindowsPrincipal($id)
    return $p.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  SLAM and AutoNav Console - Windows Environment Setup" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Info "Target WSL Distro : $Distro"
Write-Info "Mainland CN Mirror: $($CN.IsPresent)"

# 1. Check architecture & OS
Write-Step "Checking Windows prerequisites"
if (-not [Environment]::Is64BitOperatingSystem) {
    Write-Host "ERROR: 64-bit Windows 10/11 (x64) is required." -ForegroundColor Red
    Pause-Exit 1
}
$osVer = [System.Environment]::OSVersion.Version
Write-Info "Windows version: $($osVer.Major).$($osVer.Minor).$($osVer.Build)"

# 2. Check WSL2 availability
Write-Step "Checking WSL2 and $Distro"
$wslCmd = Get-Command wsl.exe -ErrorAction SilentlyContinue
if (-not $wslCmd) {
    Write-Host "WSL2 (wsl.exe) was not found. Windows 10 2004+ or Windows 11 is required." -ForegroundColor Red
    Pause-Exit 1
}

$distros = Get-WSLDistros
$matched = $distros | Where-Object { $_ -ieq $Distro } | Select-Object -First 1
if (-not $matched) {
    $matched = $distros | Where-Object { $_.ToLower().Contains("ubuntu-22.04") } | Select-Object -First 1
}

if (-not $matched) {
    Write-Warn "WSL distribution '$Distro' is not installed yet."
    Write-Host "    Installing WSL2 + Ubuntu-22.04 (this may ask for Administrator permission and require a reboot)..." -ForegroundColor Yellow
    if (-not (Test-IsAdmin)) {
        $argList = @("--install", "-d", $Distro)
        $proc = Start-Process -FilePath "wsl.exe" -ArgumentList $argList -Verb RunAs -PassThru -Wait
        if ($proc.ExitCode -ne 0) {
            Write-Host "ERROR: 'wsl --install -d $Distro' exited with code $($proc.ExitCode)." -ForegroundColor Red
            Write-Host "       If Windows just enabled WSL2 features, please reboot Windows and run 'Setup / Repair Environment' from the Start Menu." -ForegroundColor Yellow
            Pause-Exit 1
        }
    } else {
        & wsl.exe --install -d $Distro
        if ($LASTEXITCODE -ne 0) {
            Write-Host "ERROR: 'wsl --install -d $Distro' exited with code $LASTEXITCODE." -ForegroundColor Red
            Write-Host "       If Windows just enabled WSL2 features, please reboot Windows and run 'Setup / Repair Environment' again." -ForegroundColor Yellow
            Pause-Exit 1
        }
    }

    $distros = Get-WSLDistros
    $matched = $distros | Where-Object { $_ -ieq $Distro -or $_.ToLower().Contains("ubuntu-22.04") } | Select-Object -First 1
    if (-not $matched) {
        Write-Host ""
        Write-Host "WSL2 has been enabled, but Windows needs a restart before Ubuntu-22.04 can finish initializing." -ForegroundColor Yellow
        Write-Host "After rebooting:" -ForegroundColor Yellow
        Write-Host "  1. Finish creating your Ubuntu Linux username/password when prompted." -ForegroundColor Yellow
        Write-Host "  2. Launch 'Setup / Repair Environment' from the Start Menu." -ForegroundColor Yellow
        Pause-Exit 0
    }
}

$Distro = $matched
Write-Info "Using WSL distro: $Distro"

# Verify default user is non-root (install.sh requires a normal user with sudo)
$wslUser = (& wsl.exe -d $Distro -- whoami 2>$null | Out-String).Trim()
if ($LASTEXITCODE -ne 0 -or [string]::IsNullOrWhiteSpace($wslUser)) {
    Write-Host "ERROR: Could not run commands inside '$Distro'." -ForegroundColor Red
    Write-Host "       Please open Ubuntu 22.04 once from the Start Menu to finish creating your Linux user, then re-run Setup." -ForegroundColor Yellow
    Pause-Exit 1
}
if ($wslUser -eq "root") {
    Write-Host "ERROR: Default user in '$Distro' is root." -ForegroundColor Red
    Write-Host "       Please configure a normal sudo user in Ubuntu 22.04 first, then re-run Setup." -ForegroundColor Yellow
    Pause-Exit 1
}
Write-Info "WSL user: $wslUser"

# Save launcher config into %APPDATA%\SLAMAutoNavConsole\config.json
$cfgDir = Join-Path $env:APPDATA "SLAMAutoNavConsole"
New-Item -ItemType Directory -Force -Path $cfgDir | Out-Null
$cfgObj = [ordered]@{
    distro    = $Distro
    user      = $wslUser
    workspace = '$HOME/ros2_ws'
    port      = 8000
    use_cn    = [bool]$CN
    repo_url  = $RepoUrl
    mirror    = $(if ($CN) { $GitHubMirror } else { "" })
}
$cfgObj | ConvertTo-Json -Depth 4 | Set-Content -Encoding UTF8 (Join-Path $cfgDir "config.json")
Write-Info "Saved launcher configuration to $(Join-Path $cfgDir 'config.json')"

# 3. Clone or update the repository inside WSL and run install.sh
Write-Step "Fetching source and running ROS 2 Humble + Console installer inside WSL"
Write-Info "You may be prompted once for your Ubuntu sudo password."

$cnFlag = if ($CN) { "--cn" } else { "" }
$ghMirrorEnv = if ($CN -and $GitHubMirror) { $GitHubMirror } else { "" }

# Pass bootstrap script cleanly through stdin to avoid quoting / CRLF issues
$bashBootstrap = @'
set -euo pipefail
WS="${ROS2_WS:-$HOME/ros2_ws}"
SRC="$WS/src"
REPO_DIR="$SRC/slam-autonav-console"
REPO_URL="__REPO_URL__"
GH_MIRROR="__GH_MIRROR__"
CN_FLAG="__CN_FLAG__"

mkdir -p "$SRC"

# Detect existing dev or release checkout
INSTALL_SH=""
for candidate in \
    "$REPO_DIR/robot_console/install/install.sh" \
    "$SRC/robot_console/install/install.sh"; do
    if [ -f "$candidate" ]; then
        INSTALL_SH="$candidate"
        break
    fi
done

if [ -z "$INSTALL_SH" ]; then
    if ! command -v git >/dev/null 2>&1; then
        echo "==> Installing git inside WSL..."
        sudo apt-get update -qq && sudo apt-get install -y git curl ca-certificates
    fi
    CLONE_URL="$REPO_URL"
    if [ -n "$GH_MIRROR" ]; then
        MIRROR_URL="${GH_MIRROR%/}/${REPO_URL}"
        echo "==> Cloning via mirror: $MIRROR_URL"
        if ! git clone --depth 1 "$MIRROR_URL" "$REPO_DIR"; then
            echo "    Mirror clone failed, falling back to direct GitHub: $REPO_URL"
            rm -rf "$REPO_DIR"
            git clone --depth 1 "$REPO_URL" "$REPO_DIR"
        fi
    else
        echo "==> Cloning: $CLONE_URL"
        git clone --depth 1 "$CLONE_URL" "$REPO_DIR"
    fi
    INSTALL_SH="$REPO_DIR/robot_console/install/install.sh"
else
    echo "==> Existing checkout found: $INSTALL_SH"
    if [ -d "$REPO_DIR/.git" ]; then
        echo "    Updating repository (fast-forward if clean)..."
        git -C "$REPO_DIR" pull --ff-only 2>/dev/null || echo "    Skipped auto-pull (local changes or offline)."
    fi
fi

# When CN mirror is enabled, allow install.sh to fall back through the GitHub mirror for pinned GitHub archives
export GITHUB_MIRROR="$GH_MIRROR"
bash "$INSTALL_SH" $CN_FLAG
'@

$bashBootstrap = $bashBootstrap.Replace("__REPO_URL__", $RepoUrl).Replace("__GH_MIRROR__", $ghMirrorEnv).Replace("__CN_FLAG__", $cnFlag)
$bashBootstrap = $bashBootstrap -replace "`r`n", "`n"

$tmpSh = [System.IO.Path]::GetTempFileName()
try {
    [System.IO.File]::WriteAllText($tmpSh, $bashBootstrap, (New-Object System.Text.UTF8Encoding($false)))
    $wslTmp = (& wsl.exe -d $Distro -- wslpath -u "$tmpSh" | Out-String).Trim()
    & wsl.exe -d $Distro -- bash "$wslTmp"
    $installExit = $LASTEXITCODE
} finally {
    Remove-Item -Force $tmpSh -ErrorAction SilentlyContinue
}

if ($installExit -ne 0) {
    Write-Host ""
    Write-Host "ERROR: WSL installation script failed (exit code $installExit)." -ForegroundColor Red
    Write-Host "       Steps that already completed are cached. Re-run 'Setup / Repair Environment' from the Start Menu to resume." -ForegroundColor Yellow
    Pause-Exit $installExit
}

Write-Step "Installation complete"
Write-Host "    You can now launch 'SLAM and AutoNav Console' from the Desktop or Start Menu." -ForegroundColor Green

if (-not $SkipLaunch) {
    $launcher = Join-Path $PSScriptRoot "SLAM-AutoNav-Console.exe"
    if (Test-Path $launcher) {
        Write-Info "Launching SLAM and AutoNav Console..."
        Start-Process -FilePath $launcher
    }
}

Pause-Exit 0
