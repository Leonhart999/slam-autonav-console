#!/usr/bin/env bash
# Ubuntu 22.04 + existing ROS 2 Humble. Never installs ROS 2 itself.
set -Eeuo pipefail
trap 'rc=$?; printf "\n[失败] 第 %s 行执行失败，退出码 %s。请解决错误后重试；现有工作区保留。\n" "$LINENO" "$rc" >&2; exit "$rc"' ERR

fail() { printf '[错误] %s\n' "$*" >&2; exit 1; }
usage() {
    cat <<'EOF'
用法：bash scripts/install-fishbot.sh [选项]（普通用户运行，不要 sudo 整个脚本）
  --check                 只检查 ROS、系统和源码包，不安装或写文件
  --workspace PATH        独立工作区，默认 ~/fishbot_ws；不接管已有非空目录
  --ros-prefix PATH       已安装 Humble 的前缀，默认 /opt/ros/humble
  --robot-ip IP           小车地址，默认 192.168.123.100
  --port PORT             Agent UDP 端口，默认 8888
  --domain-id ID          ROS Domain ID，默认 0（0..232）
  --jobs N                编译并行数，默认 2；内存不足时用 1
  --skip-system-deps      不运行 apt/rosdep update/install；要求依赖已安装
  -h, --help              显示帮助

必须先安装 ROS 2 Humble。脚本不会安装 ROS 2、烧录或配置小车、
修改防火墙、修改 .bashrc、启动 Agent 或发送运动命令。
缺少 Humble 时，可先执行：sudo bash scripts/install_ros2_humble.sh --minimal
源码来自同目录包内的 vendor/，系统依赖仍需要联网安装。
EOF
}

bundle_root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
workspace="$HOME/fishbot_ws"
ros_prefix=/opt/ros/humble
robot_ip=192.168.123.100
agent_port=8888
domain_id=0
jobs=2
check_only=false
skip_deps=false
while (($#)); do
    case "$1" in
        --check) check_only=true; shift ;;
        --skip-system-deps) skip_deps=true; shift ;;
        --workspace|--ros-prefix|--robot-ip|--port|--domain-id|--jobs)
            (($# >= 2)) || fail "$1 缺少参数"
            case "$1" in
                --workspace) workspace=$2 ;;
                --ros-prefix) ros_prefix=$2 ;;
                --robot-ip) robot_ip=$2 ;;
                --port) agent_port=$2 ;;
                --domain-id) domain_id=$2 ;;
                --jobs) jobs=$2 ;;
            esac
            shift 2 ;;
        -h|--help) usage; exit 0 ;;
        *) fail "未知参数：$1；使用 --help 查看帮助" ;;
    esac
done

# This gate must precede sudo, apt, mkdir and all installation side effects.
if [[ ! -f "$ros_prefix/setup.bash" ]]; then
    printf '[错误] 未检测到 ROS 2 Humble（%s/setup.bash 不存在）。安装已终止，未安装任何软件。\n' "$ros_prefix" >&2
    printf 'Ubuntu 22.04 可使用随包附带的脚本安装 Humble（需要联网和 sudo）：\n' >&2
    printf '  sudo bash %q --minimal\n' "$bundle_root/scripts/install_ros2_humble.sh" >&2
    printf '安装成功后，重新运行本脚本；ROS 安装器默认安装到 /opt/ros/humble。\n' >&2
    printf '若 Humble 已安装到其他位置，请用 --ros-prefix 指定；仅安装 ROS 1 或其他 ROS 2 发行版不满足要求。\n' >&2
    printf '安装器默认使用中科大镜像并执行 apt upgrade；选项及系统变更见：%s/docs/ROS2-Humble-自动安装说明.md\n' "$bundle_root" >&2
    exit 1
fi
[[ -z ${ROS_DISTRO:-} || ${ROS_DISTRO:-} == humble ]] || fail "当前终端已加载 ${ROS_DISTRO}。请打开未加载其他 ROS 版本的新终端，再运行本脚本。"
set +u
source "$ros_prefix/setup.bash"
set -u
[[ ${ROS_VERSION:-} == 2 && ${ROS_DISTRO:-} == humble ]] || fail "指定前缀不是 ROS 2 Humble，安装已终止。"
command -v ros2 >/dev/null || fail "ROS 2 Humble 不完整：找不到 ros2 命令。请先修复 ROS 2 安装。"
ros2 pkg prefix rclpy >/dev/null || fail "ROS 2 缺少 rclpy，请先修复 Humble 安装。"
/usr/bin/python3 -c 'import rclpy' || fail "系统 Python 无法导入 rclpy，请先修复 Humble 安装。"
printf '[通过] 检测到 ROS 2 Humble：%s\n' "$ros_prefix"

source /etc/os-release
[[ $ID == ubuntu && $VERSION_ID == 22.04 ]] || fail "仅支持 Ubuntu 22.04，当前为 $PRETTY_NAME。"
[[ -z ${CONDA_PREFIX:-} && -z ${VIRTUAL_ENV:-} ]] || fail "请先退出 Conda/venv，使用系统 Python 构建。"
[[ $agent_port =~ ^[0-9]{1,5}$ ]] && ((10#$agent_port >= 1024 && 10#$agent_port <= 65535)) || fail '端口必须为 1024..65535。'
[[ $domain_id =~ ^[0-9]{1,3}$ ]] && ((10#$domain_id <= 232)) || fail 'Domain ID 必须为 0..232。'
[[ $jobs =~ ^[1-9][0-9]{0,2}$ ]] || fail 'jobs 必须为 1..999。'
/usr/bin/python3 -c 'import ipaddress,sys; ipaddress.IPv4Address(sys.argv[1])' "$robot_ip" || fail '小车 IP 不是有效 IPv4 地址。'
agent_port=$((10#$agent_port))
domain_id=$((10#$domain_id))
workspace=$(realpath -m -- "$workspace")
ros_prefix=$(realpath -m -- "$ros_prefix")
[[ ! "$workspace" =~ [[:space:]] ]] || fail 'colcon 工作区路径不能包含空格或换行。'
[[ -f "$bundle_root/vendor/SHA256SUMS" ]] || fail '缺少 vendor/SHA256SUMS；请复制整个 fishos 目录。'
(cd "$bundle_root/vendor" && sha256sum --check --strict SHA256SUMS) || fail '源码包缺失或校验失败；请恢复完整 vendor 目录。'
for name in micro_ros_setup micro-ROS-Agent micro_ros_msgs Micro-XRCE-DDS-Agent; do
    [[ -f "$bundle_root/vendor/$name.tar.gz" ]] || fail "缺少源码包 $name.tar.gz"
done
for name in env.sh start-agent.sh teleop.sh stop.sh; do
    [[ -f "$bundle_root/scripts/runtime/$name" ]] || fail "缺少运行脚本 $name"
done
if $check_only; then
    printf '[通过] Ubuntu 22.04、ROS 2 Humble 和本地源码检查完成；未进行安装。\n'
    printf '计划工作区：%s\n小车：%s；端口：%s；Domain：%s\n' "$workspace" "$robot_ip" "$agent_port" "$domain_id"
    printf '此检查不验证 apt 源、编译依赖、防火墙或实车连接。\n'
    exit 0
fi
((EUID != 0)) || fail '请使用普通用户运行；脚本仅在安装系统依赖时调用 sudo。'
[[ "$workspace" != / && "$workspace" != "$HOME" && "$workspace" != "$bundle_root" ]] || fail '请指定独立的工作区子目录。'
if [[ -d "$workspace" && ! -f "$workspace/.fishbot-managed" ]] && [[ -n $(ls -A -- "$workspace") ]]; then
    fail "工作区 $workspace 已存在且非空，不会覆盖。请换一个 --workspace 路径。"
fi
# Keep existing Agent workspace identities when other vendor assets are added.
bundle_hash=$(awk '$2 == "micro_ros_setup.tar.gz" || $2 == "micro-ROS-Agent.tar.gz" || $2 == "micro_ros_msgs.tar.gz" || $2 == "Micro-XRCE-DDS-Agent.tar.gz"' "$bundle_root/vendor/SHA256SUMS" | sha256sum | cut -d ' ' -f 1)
if [[ -f "$workspace/.fishbot-managed" ]]; then
    [[ $(cat "$workspace/.fishbot-managed") == "$bundle_hash" ]] || fail '工作区属于另一套源码版本，请选择新工作区。'
fi

if ! $skip_deps; then
    sudo -v
    sudo apt-get update
    sudo apt-get --no-remove -o DPkg::Lock::Timeout=300 install -y build-essential cmake git curl ca-certificates \
        python3-rosdep python3-colcon-common-extensions python3-vcstool \
        libspdlog-dev libasio-dev libtinyxml2-dev libssl-dev \
        iproute2 iputils-ping tcpdump \
        ros-humble-teleop-twist-keyboard ros-humble-rmw-fastrtps-cpp \
        ros-humble-fastcdr ros-humble-fastrtps ros-humble-fastrtps-cmake-module \
        ros-humble-rosidl-default-generators ros-humble-ament-cmake-gtest
    source "$bundle_root/scripts/runtime/bundled-rosdep.sh"
    prepare_bundled_rosdep "$bundle_root"
    rosdep update --rosdistro humble
fi
for command in cmake colcon rosdep tar; do
    command -v "$command" >/dev/null || fail "缺少 $command；请不用 --skip-system-deps 重新运行。"
done
mkdir -p "$workspace"
# Prevent two installers from writing/building the same workspace concurrently.
exec 9>"$workspace/.fishbot-install.lock"
flock -n 9 || fail '另一个安装进程正在使用此工作区。'
printf '%s\n' "$bundle_hash" > "$workspace/.fishbot-managed"
mkdir -p "$workspace/src" "$workspace/third_party" "$workspace/logs"
log_path="$workspace/logs/install-$(date +%Y%m%d-%H%M%S).log"
exec > >(tee -a "$log_path") 2>&1
printf '[信息] 编译日志：%s\n' "$log_path"

extract_source() {
    local name=$1 target=$2 staging
    if [[ -e "$target" ]]; then
        [[ -f "$target/.fishbot-source" && $(cat "$target/.fishbot-source") == "$bundle_hash" ]] || fail "源码目录 $target 无匹配标记，拒绝覆盖。"
        printf '[保留] %s（不覆盖已有源码修改）\n' "$target"
        return
    fi
    staging=$(mktemp -d "$workspace/.extract.XXXXXX")
    tar -xzf "$bundle_root/vendor/$name.tar.gz" --strip-components=1 --no-same-owner -C "$staging"
    printf '%s\n' "$bundle_hash" > "$staging/.fishbot-source"
    mv -- "$staging" "$target"
}
extract_source micro_ros_setup "$workspace/src/micro_ros_setup"
extract_source micro-ROS-Agent "$workspace/src/micro-ROS-Agent"
extract_source micro_ros_msgs "$workspace/src/micro_ros_msgs"
extract_source Micro-XRCE-DDS-Agent "$workspace/third_party/Micro-XRCE-DDS-Agent"
cp "$bundle_root/vendor/sources.lock.json" "$workspace/sources.lock.json"
if $skip_deps; then
    rosdep check --from-paths "$workspace/src" --ignore-src --rosdistro humble
else
    rosdep install --from-paths "$workspace/src" --ignore-src --rosdistro humble -y
fi

# Build the bundled XRCE source directly. Superbuild is disabled so no hidden
# GitHub clone occurs. Fast DDS/Fast CDR/spdlog come from installed apt packages.
export CMAKE_BUILD_PARALLEL_LEVEL="$jobs"
export MAKEFLAGS="-j$jobs"
cmake -S "$workspace/third_party/Micro-XRCE-DDS-Agent" -B "$workspace/build-xrce" \
    -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX="$workspace/deps" \
    -DCMAKE_INSTALL_LIBDIR=lib \
    -DUAGENT_SUPERBUILD=OFF -DUAGENT_USE_SYSTEM_FASTDDS=ON \
    -DUAGENT_USE_SYSTEM_FASTCDR=ON -DUAGENT_USE_SYSTEM_LOGGER=ON \
    -DUAGENT_CED_PROFILE=OFF -DUAGENT_P2P_PROFILE=OFF \
    -DUAGENT_BUILD_EXECUTABLE=OFF -DUAGENT_BUILD_TESTS=OFF
cmake --build "$workspace/build-xrce" --parallel "$jobs"
cmake --install "$workspace/build-xrce"
export CMAKE_PREFIX_PATH="$workspace/deps${CMAKE_PREFIX_PATH:+:$CMAKE_PREFIX_PATH}"
export LD_LIBRARY_PATH="$workspace/deps/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
cd "$workspace"
colcon build --executor sequential --packages-up-to micro_ros_agent micro_ros_setup \
    --cmake-args -DMICROROSAGENT_SUPERBUILD=OFF -DBUILD_TESTING=OFF \
    -DCMAKE_BUILD_TYPE=Release -DPython3_EXECUTABLE=/usr/bin/python3 \
    -DPYTHON_EXECUTABLE=/usr/bin/python3
set +u
source "$workspace/install/local_setup.bash"
set -u
agent_executable="$workspace/install/micro_ros_agent/lib/micro_ros_agent/micro_ros_agent"
[[ -x "$agent_executable" ]] || fail '编译结束但找不到 Agent 可执行文件。'
if ldd "$agent_executable" | grep -q 'not found'; then
    ldd "$agent_executable"
    fail 'Agent 存在缺失的动态库。'
fi
ros2 pkg prefix micro_ros_agent
ros2 pkg prefix teleop_twist_keyboard

mkdir -p "$workspace/bin"
backup_suffix=$(date +%Y%m%d-%H%M%S-%N)
for name in config.sh env.sh start-agent.sh teleop.sh stop.sh; do
    if [[ -f "$workspace/bin/$name" ]]; then
        cp -p "$workspace/bin/$name" "$workspace/bin/$name.bak.$backup_suffix"
    fi
done
{
    printf '# Generated by install-fishbot.sh; edit these values for this host.\n'
    printf 'FISHBOT_ROS_PREFIX=%q\n' "$ros_prefix"
    printf 'FISHBOT_ROBOT_IP=%q\n' "$robot_ip"
    printf 'FISHBOT_AGENT_PORT=%q\n' "$agent_port"
    printf 'FISHBOT_DOMAIN_ID=%q\n' "$domain_id"
} > "$workspace/bin/config.sh"
for name in env.sh start-agent.sh teleop.sh stop.sh; do
    install -m 755 "$bundle_root/scripts/runtime/$name" "$workspace/bin/$name"
done
printf '\n[完成] Agent 构建成功。尚未启动 Agent，也未发送任何运动命令。\n'
printf '终端 A：%q\n' "$workspace/bin/start-agent.sh"
printf '终端 B：source %q\n' "$workspace/bin/env.sh"
printf '验证话题后，架空车轮遥控：%q\n' "$workspace/bin/teleop.sh"
printf '小车配置：udp_client，端口 %s，Domain %s。\n' "$agent_port" "$domain_id"
ip -4 route get "$robot_ip" || true
printf '把上面 src 后的电脑 IP 写入小车 udpserver_ip；不要写小车自身 IP。\n'
printf '检查防火墙：sudo ufw status；仅已启用且未放行时执行：\n'
printf 'sudo ufw allow from %s to any port %s proto udp\n' "$robot_ip" "$agent_port"
