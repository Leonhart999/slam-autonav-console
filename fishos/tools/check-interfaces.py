#!/usr/bin/env python3
"""Verify interface sources and, optionally, loaded generated type support.

No ROS node is initialized. --installed accepts merged or isolated colcon installs.
"""
import argparse
import hashlib
import json
import importlib
from pathlib import Path

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--firmware', type=Path)
parser.add_argument('--installed', type=Path, help='Expected colcon install directory, already sourced')
args = parser.parse_args()
manifest = json.loads((root/'dependencies/interfaces.lock.json').read_text())
for name, expected in manifest.items():
    source = root/'robot_ws/src'/name
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    if digest != expected:
        raise SystemExit(f'接口校验不匹配：{source}；如有意升级协议，请更新兼容报告和锁文件')
    if args.firmware and name.startswith('fishbot_interfaces/'):
        firmware = args.firmware/'extra_packages'/name
        if firmware.read_bytes() != source.read_bytes():
            raise SystemExit(f'固件接口不同：{firmware}；请显式同步并重编译，不能混用版本')

if args.installed:
    from ament_index_python.packages import get_package_share_directory
    from rclpy.serialization import deserialize_message, serialize_message
    from rosidl_runtime_py.utilities import get_service

    prefix = args.installed.expanduser().resolve()
    for name, expected in manifest.items():
        package, _, filename = name.split('/')
        share = Path(get_package_share_directory(package)).absolute()
        module = importlib.import_module(package + '.srv')
        module_path = Path(module.__file__).absolute()
        # --symlink-install intentionally links generated Python files into the
        # build directory. Verify the import entry in this install, then validate
        # its schema and fields below; do not reject legitimate colcon links.
        def from_prefix(path):
            return path.is_relative_to(prefix) or path.resolve().is_relative_to(prefix)
        if not from_prefix(share) or not from_prefix(module_path):
            raise SystemExit(f'加载了其他来源的接口 {package}：{module_path}（资源：{share}），预期位于 {prefix}')
        installed = share/'srv'/filename
        if not installed.is_file() or hashlib.sha256(installed.read_bytes()).hexdigest() != expected:
            raise SystemExit(f'已安装接口与当前协议不符：{installed}；请重新构建接口')
        service = get_service(f'{package}/srv/{Path(filename).stem}')
        fields = [{}, {}]
        section = 0
        for line in (root/'robot_ws/src'/name).read_text().splitlines():
            line = line.split('#', 1)[0].strip()
            if line == '---':
                section = 1
            elif line:
                kind, field = line.split(maxsplit=1)
                if '=' not in field:
                    fields[section][field] = {'bool': 'boolean'}.get(kind, kind)
        for message, expected_fields in zip((service.Request, service.Response), fields):
            if dict(message.get_fields_and_field_types()) != expected_fields:
                raise SystemExit(f'生成类型与当前协议不符：{package}/{message.__name__}；请重新构建接口')
            original = message()
            if deserialize_message(serialize_message(original), message) != original:
                raise SystemExit(f'接口序列化验证失败：{package}/{message.__name__}')
        print(f'接口类型支持已验证：{package} → {module_path}')
print('接口源文件和兼容校验通过')
