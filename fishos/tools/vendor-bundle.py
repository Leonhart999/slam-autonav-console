#!/usr/bin/python3
"""Verify and prepare pinned local installer resources. Never access the network."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import tarfile
import tempfile


ROOT = Path(__file__).resolve().parent.parent


def resource(name):
    entries = json.loads((ROOT / "vendor/sources.lock.json").read_text())["sources"]
    entry = next((item for item in entries if item["name"] == name), None)
    if entry is None:
        raise ValueError(f"随包资源未登记：{name}")
    archive = ROOT / "vendor" / entry["archive"]
    if archive.parent != ROOT / "vendor" or not archive.is_file():
        raise ValueError(f"随包资源缺失：{name}")
    if hashlib.sha256(archive.read_bytes()).hexdigest() != entry["sha256"]:
        raise ValueError(f"随包资源校验失败：{name}")
    return entry, archive


def extract(name, target):
    entry, archive = resource(name)
    target = Path(target).absolute()
    identity = {key: entry[key] for key in ("name", "commit", "sha256")}
    marker = target / ".fanmao-bundled-source.json"
    if target.exists() or target.is_symlink():
        if not target.is_symlink() and marker.is_file():
            if json.loads(marker.read_text()) == identity:
                return target
        if (target / ".git").exists() and not target.is_symlink():
            revision = subprocess.run(
                ["git", "-C", str(target), "rev-parse", "HEAD"],
                capture_output=True, text=True, check=True,
            ).stdout.strip()
            if revision == entry["commit"]:
                return target
        raise ValueError(f"现有源码 {target} 版本不同或非受管目录，未修改它；请指定新的工作区。")
    # Upstream codeload archives have one top-level directory. Reject links,
    # traversal and special files before extracting any content.
    with tarfile.open(archive) as source:
        members = source.getmembers()
        roots = {PurePosixPath(member.name).parts[0] for member in members}
        if len(roots) != 1:
            raise ValueError(f"归档根目录无效：{name}")
        for member in members:
            path = PurePosixPath(member.name)
            if path.is_absolute() or ".." in path.parts or not (member.isfile() or member.isdir()):
                raise ValueError(f"归档包含不安全路径或文件：{member.name}")
    target.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=".fanmao-extract-", dir=target.parent))
    try:
        subprocess.run(
            ["tar", "-xzf", str(archive), "--strip-components=1", "--no-same-owner", "-C", str(staging)],
            check=True,
        )
        (staging / marker.name).write_text(json.dumps(identity, indent=2) + "\n")
        # Refuse a destination that appeared while extracting.
        if target.exists() or target.is_symlink():
            raise ValueError(f"源码目录被另一进程创建：{target}")
        staging.rename(target)
    finally:
        if staging.exists():
            shutil.rmtree(staging)
    return target


def rosdep_root():
    entry, _ = resource("rosdistro")
    return Path(os.environ.get("XDG_CACHE_HOME", str(Path.home() / ".cache"))) / "fanmao" / f"rosdep-{entry['commit']}"


def prepare_rosdep(target):
    import yaml

    target = Path(target).absolute()
    source = extract("rosdistro", target / "source")
    index = yaml.safe_load((source / "index-v4.yaml").read_text())
    humble = index["distributions"]["humble"]
    # rosdep needs only release package declarations and metadata. Exclude
    # build/cache URLs, so no network request can be triggered by this index.
    distribution = {
        key: humble[key]
        for key in ("distribution_status", "distribution_type", "python_version")
    }
    distribution["distribution"] = [(source / "humble/distribution.yaml").as_uri()]
    index = {"type": "index", "version": 4, "distributions": {"humble": distribution}}
    sources = target / "sources.list.d"
    sources.mkdir(parents=True, exist_ok=True)
    for path, text in (
        (target / "index-v4.yaml", yaml.safe_dump(index)),
        (sources / "20-bundled.list", "".join(
            f"yaml {(source / 'rosdep' / (name + '.yaml')).as_uri()}\n"
            for name in ("base", "python", "ruby")
        )),
    ):
        temporary = path.with_suffix(".tmp")
        temporary.write_text(text)
        temporary.replace(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("verify", "path", "extract", "rosdep", "rosdep-root"))
    parser.add_argument("arguments", nargs="*")
    args = parser.parse_args()
    if args.action == "verify" and not args.arguments:
        for entry in json.loads((ROOT / "vendor/sources.lock.json").read_text())["sources"]:
            resource(entry["name"])
        print("随包环境资源 SHA-256 校验通过")
    elif args.action == "path" and len(args.arguments) == 1:
        print(resource(args.arguments[0])[1])
    elif args.action == "extract" and len(args.arguments) == 2:
        extract(*args.arguments)
    elif args.action == "rosdep" and len(args.arguments) == 1:
        prepare_rosdep(args.arguments[0])
    elif args.action == "rosdep-root" and not args.arguments:
        print(rosdep_root())
    else:
        parser.error("参数数量错误")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        raise SystemExit(str(error))
