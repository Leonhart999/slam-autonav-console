#!/usr/bin/env python3
"""Export pinned official YOLO26 weights; only needed by model maintainers."""
import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import shutil
import urllib.request

VERSION = '8.4.174'
SOURCE = 'https://github.com/ultralytics/assets/releases/download/v8.4.0/'
WEIGHTS = {
    'gpu': ('yolo26s', '646f8bc3fe0a656803d95c294f7852321748cb29d13466a1af8862e2db384a1b'),
    'cpu': ('yolo26n', '9b09cc8bf347f0fc8a5f7657480587f25db09b34bf33b0652110fb03a8ad4fef'),
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--weights-dir', type=Path, required=True)
    parser.add_argument('--output', type=Path, default=Path(__file__).resolve().parent.parent / 'vendor/vision')
    args = parser.parse_args()
    if importlib.metadata.version('ultralytics') != VERSION:
        raise ValueError(f'请安装 ultralytics=={VERSION} 后导出')
    from ultralytics import YOLO
    import onnx
    args.weights_dir.mkdir(parents=True, exist_ok=True)
    args.output.mkdir(parents=True, exist_ok=True)
    manifest = {'schemaVersion': 2, 'library': f'ultralytics=={VERSION}', 'license': 'AGPL-3.0',
                'export': {'imgsz': 640, 'batch': 1, 'opset': 17, 'dynamic': False,
                           'half': False, 'simplify': False, 'nms': False, 'end2end': True},
                'models': {}}
    for role, (name, expected) in WEIGHTS.items():
        weight = args.weights_dir / f'{name}.pt'
        if not weight.exists():
            urllib.request.urlretrieve(SOURCE + weight.name, weight)
        if digest(weight) != expected:
            raise ValueError(f'官方权重校验失败：{weight.name}')
        model = YOLO(str(weight))
        exported = Path(model.export(format='onnx', device='cpu', **manifest['export']))
        graph = onnx.load(str(exported))
        onnx.checker.check_model(graph)
        shape = [d.dim_value for d in graph.graph.output[0].type.tensor_type.shape.dim]
        if shape != [1, 300, 6]:
            raise ValueError(f'{name} 必须导出 end2end 输出 [1,300,6]，实际 {shape}')
        destination = args.output / f'{name}.onnx'
        if exported.resolve() != destination.resolve():
            shutil.copyfile(exported, destination)
        manifest['models'][role] = {
            'name': name.replace('yolo', 'YOLO'),
            'file': destination.name, 'source': SOURCE + weight.name, 'weightsSha256': expected,
            'sha256': digest(destination), 'inputSize': 640, 'outputFormat': 'xyxy_score_class',
        }
    (args.output / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
