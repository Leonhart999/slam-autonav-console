#!/usr/bin/env python3
"""User-owned isolated vision runtime; no system Python or driver modifications."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import venv
from vision_model import load_manifest


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--profile', required=True)
    parser.add_argument('--install', choices=['cpu', 'gpu'])
    args = parser.parse_args()
    manifest_path = Path(__file__).resolve().parent.parent / 'vendor/vision/manifest.json'
    load_manifest(manifest_path)
    root = Path(args.profile) / 'vision-runtime'
    python = root / 'bin/python'
    if args.install:
        venv.EnvBuilder(with_pip=True).create(root)
        runtime = 'onnxruntime-gpu[cuda,cudnn]==1.22.0' if args.install == 'gpu' else 'onnxruntime==1.22.0'
        # CPU and GPU wheels must never coexist in the same environment.
        subprocess.run([str(python), '-m', 'pip', 'uninstall', '-y', 'onnxruntime', 'onnxruntime-gpu'], check=True)
        subprocess.run([str(python), '-m', 'pip', 'install', runtime,
                        'numpy==1.26.4', 'opencv-python-headless==4.11.0.86'], check=True)
    if not python.exists():
        print(json.dumps({'ready': False, 'message': '尚未安装视觉识别环境'}))
        return
    code = "import cv2,onnxruntime as ort,json; print(json.dumps({'ready':True,'providers':ort.get_available_providers(),'message':'YOLO26 环境已安装：GPU 使用 YOLO26s，CPU 使用 YOLO26n；实际设备以模型启动结果为准'},ensure_ascii=False))"
    subprocess.run([str(python), '-c', code], check=True)


if __name__ == '__main__':
    main()
