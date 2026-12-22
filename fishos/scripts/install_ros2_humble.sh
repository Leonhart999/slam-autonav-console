#!/usr/bin/env bash

set -Eeuo pipefail

BRAND_NAME_CN="凡猫学院"
BRAND_NAME_EN="FANMAO ACADEMY"
INSTALLER_VERSION="1.3.1-cn"
OUTPUT_IS_TTY=0
[[ -t 1 ]] && OUTPUT_IS_TTY=1

MIRROR="ustc"
DO_UPGRADE=1
INSTALL_OPTIONAL=1
DO_ROSDEP=1
DO_SMOKE_TEST=1
CHECK_ONLY=0
TARGET_USER_OVERRIDE=""
ROS_APT_SOURCE_FALLBACK_VERSION="1.2.0"
BUNDLED=0
INSTALLER_ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)

usage() {
  cat <<'USAGE'
凡猫学院 / FANMAO ACADEMY
ROS 2 Humble 自动安装工具 for Ubuntu 22.04 (Jammy)

Usage:
  sudo bash scripts/install_ros2_humble.sh [options]

Options:
  --mirror ustc|official  Package mirror. Default: ustc
  --minimal               Install ROS desktop and dev tools only; skip Nav2/TurtleBot3
  --skip-upgrade          Skip apt upgrade (useful when cloud vendor agents must not restart)
  --skip-rosdep           Skip rosdep initialization and update
  --skip-smoke-test       Skip Talker/Listener and turtlesim smoke tests
  --bundled               Use verified bundled ROS source package and local rosdep index
  --check-only            Do not install; verify an existing environment
  --user USER             Update the rosdep cache for USER; shell startup files are not modified
  -h, --help              Show this help

Examples:
  sudo bash scripts/install_ros2_humble.sh
  sudo bash scripts/install_ros2_humble.sh --mirror official --minimal
  sudo bash scripts/install_ros2_humble.sh --check-only --user ubuntu

The default installation includes:
  ros-humble-desktop, ros-dev-tools, turtlesim, demo nodes,
  rqt_graph, RViz2, Navigation2, Nav2 Bringup, and TurtleBot3 Gazebo.
USAGE
}

print_brand_banner() {
  local blue="${C_BLUE:-}"
  local reset="${C_RESET:-}"

  printf '\n%s%s / %s%s\n' "$blue" "$BRAND_NAME_CN" "$BRAND_NAME_EN" "$reset"
  printf 'ROS 2 Humble 自动安装工具 v%s\n\n' "$INSTALLER_VERSION"
}

preflight_os_check() {
  local os_id="unknown"
  local os_version="unknown"
  local os_codename="unknown"
  local os_pretty="unknown operating system"

  if [[ -r /etc/os-release ]]; then
    os_id="$(. /etc/os-release; printf '%s' "${ID:-unknown}")"
    os_version="$(. /etc/os-release; printf '%s' "${VERSION_ID:-unknown}")"
    os_codename="$(. /etc/os-release; printf '%s' "${UBUNTU_CODENAME:-${VERSION_CODENAME:-unknown}}")"
    os_pretty="$(. /etc/os-release; printf '%s' "${PRETTY_NAME:-unknown operating system}")"
  fi

  if [[ "$os_id" != "ubuntu" || "$os_version" != "22.04" || "$os_codename" != "jammy" ]]; then
    print_brand_banner
    printf '[UNSUPPORTED OS] 凡猫学院 ROS 2 Humble 安装器仅支持 Ubuntu 22.04 LTS (Jammy)。\n' >&2
    printf '当前系统：%s；ID=%s；VERSION_ID=%s；CODENAME=%s。\n' \
      "$os_pretty" "$os_id" "$os_version" "$os_codename" >&2
    printf '安装尚未开始，APT 软件源和系统文件均未修改。\n' >&2
    printf '请安装 Ubuntu 22.04 LTS，或使用与当前系统匹配的 ROS 2 发行版。\n' >&2
    return 1
  fi

  return 0
}

while (($# > 0)); do
  case "$1" in
    --mirror)
      [[ $# -ge 2 ]] || { echo "ERROR: --mirror requires a value" >&2; exit 2; }
      MIRROR="$2"
      shift 2
      ;;
    --minimal)
      INSTALL_OPTIONAL=0
      shift
      ;;
    --skip-upgrade)
      DO_UPGRADE=0
      shift
      ;;
    --skip-rosdep)
      DO_ROSDEP=0
      shift
      ;;
    --skip-smoke-test)
      DO_SMOKE_TEST=0
      shift
      ;;
    --bundled)
      BUNDLED=1
      shift
      ;;
    --check-only)
      CHECK_ONLY=1
      shift
      ;;
    --user)
      [[ $# -ge 2 ]] || { echo "ERROR: --user requires a value" >&2; exit 2; }
      TARGET_USER_OVERRIDE="$2"
      shift 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "ERROR: unknown option: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

if [[ "$MIRROR" != "ustc" && "$MIRROR" != "official" ]]; then
  echo "ERROR: --mirror must be 'ustc' or 'official'" >&2
  exit 2
fi

# Check compatibility before sudo, package-source backup, logging, or any write.
preflight_os_check

if ((BUNDLED)); then
  # Verify before sudo, APT source changes or any other installation side effect.
  /usr/bin/python3 "$INSTALLER_ROOT/tools/vendor-bundle.py" path ros2-apt-source >/dev/null
  /usr/bin/python3 "$INSTALLER_ROOT/tools/vendor-bundle.py" path rosdistro >/dev/null
fi

if ((EUID != 0)); then
  if command -v sudo >/dev/null 2>&1; then
    echo "[INFO] Re-running with sudo..."
    ELEVATED_ARGS=(--mirror "$MIRROR")
    ((INSTALL_OPTIONAL == 0)) && ELEVATED_ARGS+=(--minimal)
    ((DO_UPGRADE == 0)) && ELEVATED_ARGS+=(--skip-upgrade)
    ((DO_ROSDEP == 0)) && ELEVATED_ARGS+=(--skip-rosdep)
    ((DO_SMOKE_TEST == 0)) && ELEVATED_ARGS+=(--skip-smoke-test)
    ((CHECK_ONLY == 1)) && ELEVATED_ARGS+=(--check-only)
    ((BUNDLED == 1)) && ELEVATED_ARGS+=(--bundled)
    [[ -n "$TARGET_USER_OVERRIDE" ]] && ELEVATED_ARGS+=(--user "$TARGET_USER_OVERRIDE")
    exec sudo -E bash "$0" "${ELEVATED_ARGS[@]}"
  fi
  echo "ERROR: run this script as root or install sudo" >&2
  exit 1
fi

STAMP="$(date +%Y%m%d-%H%M%S)"
LOG_FILE="/var/log/ros2-humble-install-${STAMP}.log"
BACKUP_DIR="/var/backups/ros2-humble-installer/${STAMP}"
REPORT_FILE="/var/log/ros2-humble-doctor-${STAMP}.txt"
STEP_NUMBER=0
TOTAL_STEPS=10
SMOKE_PIDS=()

mkdir -p "$(dirname "$LOG_FILE")"
touch "$LOG_FILE"
chmod 600 "$LOG_FILE"
exec > >(tee -a "$LOG_FILE") 2>&1

if command -v flock >/dev/null 2>&1; then
  exec 9>/var/lock/ros2-humble-installer.lock
  if ! flock -n 9; then
    echo "ERROR: another installer instance is already running"
    exit 1
  fi
fi

if ((OUTPUT_IS_TTY)); then
  C_BLUE=$'\033[1;34m'
  C_GREEN=$'\033[1;32m'
  C_YELLOW=$'\033[1;33m'
  C_RED=$'\033[1;31m'
  C_RESET=$'\033[0m'
else
  C_BLUE=""
  C_GREEN=""
  C_YELLOW=""
  C_RED=""
  C_RESET=""
fi

info() { printf '%s[INFO]%s %s\n' "$C_BLUE" "$C_RESET" "$*"; }
ok() { printf '%s[ OK ]%s %s\n' "$C_GREEN" "$C_RESET" "$*"; }
warn() { printf '%s[WARN]%s %s\n' "$C_YELLOW" "$C_RESET" "$*"; }
die() { printf '%s[FAIL]%s %s\n' "$C_RED" "$C_RESET" "$*" >&2; exit 1; }

step() {
  STEP_NUMBER=$((STEP_NUMBER + 1))
  printf '\n%s[%02d/%02d]%s %s\n' "$C_BLUE" "$STEP_NUMBER" "$TOTAL_STEPS" "$C_RESET" "$*"
}

on_error() {
  local line="$1"
  local command="$2"
  local rc="$3"
  printf '\n%s[FAIL]%s line %s, exit %s: %s\n' "$C_RED" "$C_RESET" "$line" "$rc" "$command" >&2
  printf '%s[FAIL]%s Full log: %s\n' "$C_RED" "$C_RESET" "$LOG_FILE" >&2
  exit "$rc"
}

cleanup_smoke_processes() {
  local pid
  for pid in "${SMOKE_PIDS[@]:-}"; do
    if [[ -n "$pid" ]] && kill -0 "$pid" 2>/dev/null; then
      kill "$pid" 2>/dev/null || true
    fi
  done
  for pid in "${SMOKE_PIDS[@]:-}"; do
    [[ -n "$pid" ]] && wait "$pid" 2>/dev/null || true
  done
  SMOKE_PIDS=()
}

trap 'on_error "$LINENO" "$BASH_COMMAND" "$?"' ERR
trap cleanup_smoke_processes EXIT

retry() {
  local max_attempts="$1"
  shift
  local attempt=1
  until "$@"; do
    if ((attempt >= max_attempts)); then
      return 1
    fi
    warn "Command failed (attempt ${attempt}/${max_attempts}); retrying in 3 seconds: $*"
    sleep 3
    attempt=$((attempt + 1))
  done
}

APT_OPTIONS=(
  --no-remove
  -o Acquire::Retries=3
  -o Dpkg::Use-Pty=1
  -o DPkg::Lock::Timeout=300
)

apt_do() {
  DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a \
    apt-get "${APT_OPTIONS[@]}" "$@"
}

run_as_target_user() {
  if [[ "$TARGET_USER" == "root" ]]; then
    env HOME="$TARGET_HOME" "$@"
  else
    runuser -u "$TARGET_USER" -- env HOME="$TARGET_HOME" "$@"
  fi
}

detect_platform() {
  [[ -r /etc/os-release ]] || die "/etc/os-release is missing"
  # shellcheck disable=SC1091
  . /etc/os-release
  [[ "${ID:-}" == "ubuntu" ]] \
    || die "仅支持 Ubuntu 22.04；当前系统 ID：${ID:-unknown}"
  [[ "${VERSION_ID:-}" == "22.04" ]] \
    || die "仅支持 Ubuntu 22.04；当前版本：${VERSION_ID:-unknown}"
  CODENAME="${UBUNTU_CODENAME:-${VERSION_CODENAME:-}}"
  [[ "$CODENAME" == "jammy" ]] \
    || die "Ubuntu 代号必须为 jammy；当前代号：${CODENAME:-unknown}"

  ARCH="$(dpkg --print-architecture)"
  case "$ARCH" in
    amd64)
      USTC_UBUNTU_URI="https://mirrors.ustc.edu.cn/ubuntu"
      ;;
    arm64)
      USTC_UBUNTU_URI="https://mirrors.ustc.edu.cn/ubuntu-ports"
      ;;
    *)
      die "Unsupported architecture: $ARCH (supported: amd64, arm64)"
      ;;
  esac

  if [[ -n "$TARGET_USER_OVERRIDE" ]]; then
    TARGET_USER="$TARGET_USER_OVERRIDE"
  elif [[ -n "${SUDO_USER:-}" && "${SUDO_USER:-}" != "root" ]]; then
    TARGET_USER="$SUDO_USER"
  else
    TARGET_USER="root"
  fi

  id "$TARGET_USER" >/dev/null 2>&1 || die "Target user does not exist: $TARGET_USER"
  TARGET_HOME="$(getent passwd "$TARGET_USER" | awk -F: '{print $6}')"
  [[ -n "$TARGET_HOME" && -d "$TARGET_HOME" ]] || die "Target home is invalid: $TARGET_HOME"

  ok "Platform: Ubuntu ${VERSION_ID} (${CODENAME}), architecture ${ARCH}"
  ok "Target user: ${TARGET_USER} (${TARGET_HOME})"
  info "Mirror: $MIRROR"
  info "Log: $LOG_FILE"
}

backup_apt_configuration() {
  mkdir -p "$BACKUP_DIR"
  if [[ -f /etc/apt/sources.list ]]; then
    cp -a /etc/apt/sources.list "$BACKUP_DIR/sources.list"
  fi
  if [[ -d /etc/apt/sources.list.d ]]; then
    cp -a /etc/apt/sources.list.d "$BACKUP_DIR/sources.list.d"
  fi
  ok "APT configuration backed up to $BACKUP_DIR"
}

configure_ustc_ubuntu_mirror() {
  local deb822_file="/etc/apt/sources.list.d/ubuntu.sources"
  if [[ -f "$deb822_file" ]]; then
    sed -i -E \
      "s#https?://[^[:space:]]+/(ubuntu|ubuntu-ports)#${USTC_UBUNTU_URI}#g" \
      "$deb822_file"
    ok "Updated $deb822_file to USTC"
    return
  fi

  cat > /etc/apt/sources.list <<EOF
deb ${USTC_UBUNTU_URI} jammy main restricted universe multiverse
deb ${USTC_UBUNTU_URI} jammy-updates main restricted universe multiverse
deb ${USTC_UBUNTU_URI} jammy-backports main restricted universe multiverse
deb ${USTC_UBUNTU_URI} jammy-security main restricted universe multiverse
EOF
  ok "Wrote USTC Ubuntu sources to /etc/apt/sources.list"
}

disable_existing_ros_repositories_for_bootstrap() {
  local file=""
  local source_file=""
  local source_link="/etc/apt/sources.list.d/ros2.sources"
  local disabled_count=0
  local one_line_files=(
    /etc/apt/sources.list
    /etc/apt/sources.list.d/*.list
  )

  # A stale ROS entry can make the very first apt update fail before this
  # installer reaches the step that writes the selected ROS mirror. Temporarily
  # disable active one-line ROS 2 entries; the canonical source is recreated
  # after curl, GnuPG, and CA certificates are available.
  for file in "${one_line_files[@]}"; do
    [[ -f "$file" ]] || continue
    if grep -Eq \
      '^[[:space:]]*deb([[:space:]]+\[[^]]*\])?[[:space:]]+https?://[^[:space:]]+/ros2/ubuntu' \
      "$file"; then
      sed -i -E \
        '/^[[:space:]]*deb([[:space:]]+\[[^]]*\])?[[:space:]]+https?:\/\/[^[:space:]]+\/ros2\/ubuntu/ s/^/# ROS2-INSTALLER-DISABLED /' \
        "$file"
      disabled_count=$((disabled_count + 1))
      info "Temporarily disabled an existing ROS 2 entry in $file"
    fi
  done

  # ros2-apt-source uses a dedicated DEB822 file (usually a symlink). Disable
  # it for the bootstrap update too; configure_ustc_ros_repository() or
  # configure_ros_mirror() enables it again with the host architecture only.
  if [[ -e "$source_link" ]]; then
    source_file="$(readlink -f "$source_link")"
    [[ -f "$source_file" ]] || die "ROS source target does not exist: $source_file"
    if grep -Eq '^URIs:.*\/ros2\/ubuntu' "$source_file"; then
      if grep -q '^Enabled:' "$source_file"; then
        sed -i 's/^Enabled:.*$/Enabled: no/' "$source_file"
      else
        sed -i '/^URIs:.*\/ros2\/ubuntu/a Enabled: no' "$source_file"
      fi
      disabled_count=$((disabled_count + 1))
      info "Temporarily disabled existing $source_link"
    fi
  fi

  if ((disabled_count == 0)); then
    ok "No active legacy ROS 2 repository needed temporary disabling"
  fi
}

set_deb822_field() {
  local file="$1"
  local field="$2"
  local value="$3"

  if grep -q "^${field}:" "$file"; then
    sed -i "s|^${field}:.*$|${field}: ${value}|" "$file"
  else
    sed -i "/^URIs:/a ${field}: ${value}" "$file"
  fi
}

install_ros_apt_source() {
  if ((BUNDLED)); then
    local bundled_deb
    bundled_deb=$(/usr/bin/python3 "$INSTALLER_ROOT/tools/vendor-bundle.py" path ros2-apt-source)
    info "Installing verified bundled ros2-apt-source (no GitHub request)"
    apt_do install -y "$bundled_deb"
    dpkg-query -W ros2-apt-source >/dev/null
    return
  fi
  # Official-mode bootstrap. This intentionally uses the upstream GitHub Release.
  # The default USTC mode bypasses this function and never contacts GitHub.
  # Do not silently substitute an unofficial Gitee fork for a signed upstream
  # release package; no ROS-maintained Gitee release mirror is available.
  local api_json=""
  local version=""
  local deb_path="/tmp/ros2-apt-source.deb"
  local deb_url=""

  if api_json="$(curl -fsSL --connect-timeout 8 --max-time 30 --retry 3 \
    https://api.github.com/repos/ros-infrastructure/ros-apt-source/releases/latest)"; then
    # Parse in Bash instead of an early-exit pipeline. With `set -o pipefail`,
    # `printf | awk '...; exit'` can make printf receive SIGPIPE (exit 141).
    if [[ "$api_json" =~ \"tag_name\"[[:space:]]*:[[:space:]]*\"([^\"]+)\" ]]; then
      version="${BASH_REMATCH[1]}"
    fi
  fi

  if [[ -z "$version" ]]; then
    version="$ROS_APT_SOURCE_FALLBACK_VERSION"
    warn "Could not read the latest ros-apt-source version; using fallback $version"
  fi

  deb_url="https://github.com/ros-infrastructure/ros-apt-source/releases/download/${version}/ros2-apt-source_${version}.${CODENAME}_all.deb"
  info "Downloading ros2-apt-source ${version} from GitHub (official mirror mode)"
  retry 3 curl -fL --connect-timeout 8 --max-time 120 --retry 3 -o "$deb_path" "$deb_url"
  apt_do install -y "$deb_path"
  rm -f "$deb_path"

  dpkg-query -W ros2-apt-source >/dev/null
  ok "Installed ros2-apt-source ${version}"
}

configure_ustc_ros_repository() {
  local source_link="/etc/apt/sources.list.d/ros2.sources"
  local source_file=""
  local key_tmp="/tmp/ros-archive-keyring.key"
  local keyring="/usr/share/keyrings/ros-archive-keyring.gpg"
  local list_file="/etc/apt/sources.list.d/ros2.list"
  local ustc_ros_uri="https://mirrors.ustc.edu.cn/ros2/ubuntu"
  local ustc_rosdistro_base="https://mirrors.ustc.edu.cn/rosdistro"

  # If ros2-apt-source was installed previously, reuse its DEB822 source file
  # and simply point it at USTC. This avoids duplicate ROS repository entries.
  if [[ -e "$source_link" ]]; then
    source_file="$(readlink -f "$source_link")"
    [[ -f "$source_file" ]] || die "ROS source target does not exist: $source_file"

    set_deb822_field "$source_file" "Types" "deb"
    set_deb822_field "$source_file" "URIs" "$ustc_ros_uri"
    set_deb822_field "$source_file" "Architectures" "$ARCH"
    set_deb822_field "$source_file" "Enabled" "yes"

    rm -f "$list_file"
    grep -qx 'Types: deb' "$source_file" \
      || die "USTC ROS source must use 'Types: deb'"
    grep -qx "URIs: ${ustc_ros_uri}" "$source_file" \
      || die "USTC ROS source URL was not applied"
    grep -qx "Architectures: ${ARCH}" "$source_file" \
      || die "USTC ROS source architecture was not restricted to ${ARCH}"
    grep -qx 'Enabled: yes' "$source_file" \
      || die "USTC ROS source was not re-enabled"
    ok "Configured existing ros2.sources to USTC; GitHub Release download is not needed"
    grep -E '^(Types|URIs|Suites|Components|Architectures|Enabled):' "$source_link"
    return
  fi

  # Fresh installation in mainland China: bootstrap both the signing key and
  # repository metadata from USTC. No GitHub or Gitee access is required.
  mkdir -p /usr/share/keyrings /etc/apt/sources.list.d
  info "Downloading ROS signing key from USTC rosdistro mirror"
  retry 3 curl -fL --connect-timeout 8 --max-time 60 --retry 3 \
    -o "$key_tmp" \
    "${ustc_rosdistro_base}/ros.key"
  gpg --batch --yes --dearmor -o "$keyring" "$key_tmp"
  rm -f "$key_tmp"

  cat > "$list_file" <<EOF
deb [arch=${ARCH} signed-by=${keyring}] ${ustc_ros_uri} ${CODENAME} main
EOF

  grep -qF "${ustc_ros_uri} ${CODENAME} main" "$list_file" \
    || die "USTC ROS 2 repository was not written correctly"
  ok "Configured USTC ROS 2 repository without downloading ros2-apt-source from GitHub"
  cat "$list_file"
}

report_failed_services() {
  local failed_units=""
  command -v systemctl >/dev/null 2>&1 || return 0

  failed_units="$(systemctl --failed --no-legend --plain 2>/dev/null || true)"
  if [[ -n "$failed_units" ]]; then
    warn "One or more systemd services are in a failed state after the package upgrade:"
    printf '%s\n' "$failed_units"
    warn "These services are not automatically treated as a ROS installation failure."
    warn "Inspect a unit with: systemctl status UNIT && journalctl -xeu UNIT"
  else
    ok "No failed systemd services detected"
  fi
}

configure_ros_mirror() {
  local source_link="/etc/apt/sources.list.d/ros2.sources"
  local source_file=""
  [[ -e "$source_link" ]] || die "$source_link was not created by ros2-apt-source"
  source_file="$(readlink -f "$source_link")"
  [[ -f "$source_file" ]] || die "ROS source target does not exist: $source_file"

  set_deb822_field "$source_file" "Types" "deb"
  set_deb822_field "$source_file" "Architectures" "$ARCH"
  set_deb822_field "$source_file" "Enabled" "yes"

  grep -qx "Architectures: ${ARCH}" "$source_file" \
    || die "Official ROS source architecture was not restricted to ${ARCH}"
  grep -qx 'Enabled: yes' "$source_file" \
    || die "Official ROS source was not re-enabled"
  ok "Keeping and enabling the official ROS 2 repository for ${ARCH}"

  grep -E '^(Types|URIs|Suites|Components|Architectures|Enabled):' "$source_link"
}

show_manual_environment_notice() {
  local bashrc="$TARGET_HOME/.bashrc"
  local persistent_setup_found=0

  ok "No ROS environment settings were written to shell startup files"
  printf '  每次打开新终端，请先手动执行：\n'
  printf '    source /opt/ros/humble/setup.bash\n'

  if [[ -f /etc/profile.d/ros2-humble.sh ]]; then
    persistent_setup_found=1
    warn "Existing file detected: /etc/profile.d/ros2-humble.sh"
  fi
  if [[ -f "$bashrc" ]] \
    && grep -qxF 'source /opt/ros/humble/setup.bash' "$bashrc"; then
    persistent_setup_found=1
    warn "Existing ROS setup line detected in ${bashrc}"
  fi

  if ((persistent_setup_found)); then
    warn "The entries above may come from an older installer or a manual configuration."
    warn "This installer leaves existing user configuration unchanged; review it manually if removal is desired."
  fi
}

update_rosdep() {
  if ((BUNDLED)); then
    # Use the target user's isolated cache, without replacing system rosdep rules.
    run_as_target_user bash -c 'set -e; source "$1/scripts/runtime/bundled-rosdep.sh"; prepare_bundled_rosdep "$1"; rosdep update --rosdistro humble' bash "$INSTALLER_ROOT"
    ok "rosdep initialized from the bundled Humble snapshot"
    return
  fi
  local rosdep_env=()
  local rosdep_sources="/etc/ros/rosdep/sources.list.d/20-default.list"
  local ustc_rosdistro_base="https://mirrors.ustc.edu.cn/rosdistro"

  if [[ "$MIRROR" == "ustc" ]]; then
    rosdep_env+=(ROSDISTRO_INDEX_URL=${ustc_rosdistro_base}/index-v4.yaml)

    mkdir -p /etc/ros/rosdep/sources.list.d
    if [[ ! -f "$rosdep_sources" ]]; then
      info "Initializing rosdep from USTC rosdistro mirror"
      retry 3 curl -fL --connect-timeout 8 --max-time 60 --retry 3 \
        -o "$rosdep_sources" \
        "${ustc_rosdistro_base}/rosdep/sources.list.d/20-default.list"
    else
      info "rosdep is already initialized"
    fi

    # Migrate both the upstream GitHub Raw paths and paths written by an older
    # TUNA-based version of this installer to the USTC rosdistro mirror.
    sed -i -E \
      -e "s#https?://raw\.githubusercontent\.com/ros/rosdistro/(master|main)#${ustc_rosdistro_base}#g" \
      -e "s#https?://mirrors\.tuna\.tsinghua\.edu\.cn/github-raw/ros/rosdistro/(master|main)#${ustc_rosdistro_base}#g" \
      "$rosdep_sources"
  else
    if [[ ! -f "$rosdep_sources" ]]; then
      rosdep init
    else
      info "rosdep is already initialized"
    fi
  fi

  if retry 3 run_as_target_user env "${rosdep_env[@]}" \
    bash -c 'source /opt/ros/humble/setup.bash && rosdep update'; then
    ok "rosdep cache updated for $TARGET_USER"
  else
    warn "rosdep update failed; ROS 2 is installed, but source-workspace dependency resolution needs attention"
  fi
}

verify_installation() {
  [[ -f /opt/ros/humble/setup.bash ]] || die "/opt/ros/humble/setup.bash is missing"

  # shellcheck disable=SC1091
  set +u
  source /opt/ros/humble/setup.bash
  set -u
  [[ "${ROS_DISTRO:-}" == "humble" ]] || die "ROS_DISTRO is not humble"
  command -v ros2 >/dev/null || die "ros2 command is unavailable"

  local required_packages=(
    demo_nodes_cpp
    rqt_graph
    rviz2
    turtlesim
  )
  if ((INSTALL_OPTIONAL)); then
    required_packages+=(nav2_bringup turtlebot3_gazebo)
  fi

  local package
  for package in "${required_packages[@]}"; do
    ros2 pkg prefix "$package" >/dev/null \
      || die "Required ROS package is missing: $package"
    ok "Package available: $package"
  done

  ros2 doctor --report | tee "$REPORT_FILE" >/dev/null
  [[ -s "$REPORT_FILE" ]] || die "ros2 doctor report is empty"
  ok "ros2 doctor report: $REPORT_FILE"
}

run_smoke_tests() {
  # shellcheck disable=SC1091
  set +u
  source /opt/ros/humble/setup.bash
  set -u
  export ROS_DOMAIN_ID=$((80 + RANDOM % 100))
  export ROS_LOG_DIR="/tmp/ros2-humble-install-smoke-${STAMP}"
  mkdir -p "$ROS_LOG_DIR"

  ros2 daemon stop >/dev/null 2>&1 || true
  ros2 daemon start >/dev/null
  sleep 2

  /opt/ros/humble/lib/demo_nodes_cpp/talker >"$ROS_LOG_DIR/talker.log" 2>&1 &
  local talker_pid=$!
  SMOKE_PIDS+=("$talker_pid")
  /opt/ros/humble/lib/demo_nodes_cpp/listener >"$ROS_LOG_DIR/listener.log" 2>&1 &
  local listener_pid=$!
  SMOKE_PIDS+=("$listener_pid")
  sleep 5

  timeout 12 ros2 topic echo --once /chatter >"$ROS_LOG_DIR/chatter.txt"
  grep -q 'Hello World' "$ROS_LOG_DIR/chatter.txt" \
    || die "Talker message was not observed"
  grep -q 'I heard:' "$ROS_LOG_DIR/listener.log" \
    || die "Listener did not receive Talker data"
  ok "Talker/Listener publish-subscribe smoke test passed"

  kill "$talker_pid" "$listener_pid" 2>/dev/null || true
  wait "$talker_pid" "$listener_pid" 2>/dev/null || true
  SMOKE_PIDS=()

  QT_QPA_PLATFORM=offscreen \
    /opt/ros/humble/lib/turtlesim/turtlesim_node >"$ROS_LOG_DIR/turtlesim.log" 2>&1 &
  local turtlesim_pid=$!
  SMOKE_PIDS+=("$turtlesim_pid")
  sleep 5

  timeout 12 ros2 topic echo --once /turtle1/pose >"$ROS_LOG_DIR/turtle_pose.txt"
  grep -q '^x:' "$ROS_LOG_DIR/turtle_pose.txt" \
    || die "turtlesim pose data was not observed"
  ros2 service call /spawn turtlesim/srv/Spawn \
    "{x: 2.0, y: 2.0, theta: 0.0, name: 'install_test_turtle'}" \
    >"$ROS_LOG_DIR/turtle_spawn.txt"
  grep -q "install_test_turtle" "$ROS_LOG_DIR/turtle_spawn.txt" \
    || die "turtlesim spawn service failed"
  ok "Headless turtlesim topic and service smoke test passed"

  kill "$turtlesim_pid" 2>/dev/null || true
  wait "$turtlesim_pid" 2>/dev/null || true
  SMOKE_PIDS=()
  ros2 daemon stop >/dev/null 2>&1 || true
  rm -rf "$ROS_LOG_DIR"
}

print_summary() {
  printf '\n%s凡猫学院 | ROS 2 Humble 安装完成%s\n' "$C_GREEN" "$C_RESET"
  printf '  Installer version : %s\n' "$INSTALLER_VERSION"
  printf '  ROS distribution : Humble\n'
  printf '  Ubuntu            : 22.04 Jammy\n'
  printf '  Mirror            : %s\n' "$MIRROR"
  printf '  Target user       : %s\n' "$TARGET_USER"
  printf '  Full log          : %s\n' "$LOG_FILE"
  printf '  Doctor report     : %s\n' "$REPORT_FILE"
  if ((CHECK_ONLY == 0)); then
    printf '  APT backup        : %s\n' "$BACKUP_DIR"
  fi

  printf '\n重要：本安装器不会把 ROS 环境写入 ~/.bashrc 或 /etc/profile.d。\n'
  printf '每次打开新终端，请先手动执行：\n'
  printf '  source /opt/ros/humble/setup.bash\n'
  printf '然后可以验证：\n'
  printf '  echo "$ROS_DISTRO"\n'
  printf '  ros2 doctor --report\n'

  if [[ -f /var/run/reboot-required ]]; then
    warn "A reboot is recommended: /var/run/reboot-required exists"
  fi
}

print_brand_banner
printf '%s\n' "${BRAND_NAME_CN}（${BRAND_NAME_EN}）机器人测试课程环境"
printf '%s\n' "提示：安装器不会修改 ~/.bashrc；每个新终端需手动 source /opt/ros/humble/setup.bash"
printf '%s\n' "Started: $(date -Iseconds)"

step "Detect platform and target user"
detect_platform

if ((CHECK_ONLY)); then
  STEP_NUMBER=8
  step "Verify existing ROS 2 installation"
  verify_installation
  step "Run smoke tests"
  if ((DO_SMOKE_TEST)); then
    run_smoke_tests
  else
    warn "Smoke tests skipped"
  fi
  print_summary
  exit 0
fi

step "Back up and configure Ubuntu package sources"
backup_apt_configuration
disable_existing_ros_repositories_for_bootstrap
if [[ "$MIRROR" == "ustc" ]]; then
  configure_ustc_ubuntu_mirror
else
  ok "Keeping existing Ubuntu package sources"
fi

step "Refresh APT and install prerequisite tools"
retry 3 apt_do update
apt_do install -y \
  ca-certificates \
  curl \
  gnupg2 \
  locales \
  lsb-release \
  software-properties-common
add-apt-repository -y universe
locale-gen en_US en_US.UTF-8
update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8
export LANG=en_US.UTF-8
export LC_ALL=en_US.UTF-8
ok "Locale configured: ${LANG}"

step "Upgrade Ubuntu packages"
if ((DO_UPGRADE)); then
  retry 3 apt_do upgrade -y
  report_failed_services
else
  warn "APT upgrade skipped"
fi

step "Configure the ROS 2 package repository"
if [[ "$MIRROR" == "ustc" ]]; then
  configure_ustc_ros_repository
else
  install_ros_apt_source
  configure_ros_mirror
fi
retry 3 apt_do update

step "Install ROS 2 Humble and course packages"
ROS_PACKAGES=(
  ros-humble-desktop
  ros-dev-tools
  ros-humble-demo-nodes-cpp
  ros-humble-rqt-graph
  ros-humble-rviz2
  ros-humble-turtlesim
)
if ((INSTALL_OPTIONAL)); then
  ROS_PACKAGES+=(
    ros-humble-navigation2
    ros-humble-nav2-bringup
    ros-humble-turtlebot3-gazebo
  )
fi
retry 3 apt_do install -y "${ROS_PACKAGES[@]}"
DPKG_AUDIT="$(dpkg --audit)"
[[ -z "$DPKG_AUDIT" ]] || die "dpkg audit reported problems: ${DPKG_AUDIT}"
ok "ROS packages installed"

step "Keep ROS environment setup manual"
show_manual_environment_notice

step "Initialize rosdep"
if ((DO_ROSDEP)); then
  update_rosdep
else
  warn "rosdep setup skipped"
fi

step "Verify packages and generate ros2 doctor report"
verify_installation

step "Run Talker/Listener and headless turtlesim smoke tests"
if ((DO_SMOKE_TEST)); then
  run_smoke_tests
else
  warn "Smoke tests skipped"
fi

print_summary
