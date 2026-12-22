"""Pinned YOLO26 ONNX models and exact-frame input/output conversion."""
import hashlib
import json
from pathlib import Path

LABELS = '人,自行车,汽车,摩托车,飞机,公交车,火车,卡车,船,交通灯,消防栓,停车标志,停车计时器,长椅,鸟,猫,狗,马,羊,牛,大象,熊,斑马,长颈鹿,背包,雨伞,手提包,领带,行李箱,飞盘,滑雪板,单板滑雪板,球,风筝,棒球棒,棒球手套,滑板,冲浪板,网球拍,瓶子,酒杯,杯子,叉子,刀,勺子,碗,香蕉,苹果,三明治,橙子,西兰花,胡萝卜,热狗,披萨,甜甜圈,蛋糕,椅子,沙发,盆栽,床,餐桌,马桶,电视,笔记本电脑,鼠标,遥控器,键盘,手机,微波炉,烤箱,烤面包机,水槽,冰箱,书,时钟,花瓶,剪刀,泰迪熊,吹风机,牙刷'.split(',')


def load_manifest(path):
    path = Path(path)
    manifest = json.loads(path.read_text())
    if manifest.get('schemaVersion') != 2:
        raise ValueError('识别模型清单版本无效，请使用配套客户端资源')
    for role in ('gpu', 'cpu'):
        model = manifest['models'][role]
        name = model['file']
        if Path(name).name != name or model.get('inputSize') != 640 or model.get('outputFormat') != 'xyxy_score_class':
            raise ValueError('识别模型配置无效')
        if hashlib.sha256((path.parent / name).read_bytes()).hexdigest() != model['sha256']:
            raise ValueError(f"识别模型校验失败：{model['name']}，请重新安装客户端")
    return manifest


def preprocess(image, size=640):
    import cv2
    import numpy as np
    height, width = image.shape[:2]
    ratio = min(size / width, size / height)
    resized_width, resized_height = max(1, round(width * ratio)), max(1, round(height * ratio))
    resized = cv2.resize(image, (resized_width, resized_height))
    left = round((size - resized_width) / 2 - .1)
    top = round((size - resized_height) / 2 - .1)
    canvas = np.full((size, size, 3), 114, dtype=np.uint8)
    canvas[top:top + resized_height, left:left + resized_width] = resized
    # Ultralytics uses centered letterbox, RGB and 0..1; YOLOX preprocessing differs.
    tensor = np.ascontiguousarray(canvas[:, :, ::-1].transpose(2, 0, 1), dtype=np.float32)[None] / 255
    return tensor, (ratio, left, top)


def detections(output, transform, width, height, threshold=.15):
    import numpy as np
    rows = np.asarray(output)
    if rows.ndim != 3 or rows.shape[0] != 1 or rows.shape[2] != 6:
        raise ValueError('YOLO26 模型输出格式不匹配，请重新导出配套 ONNX 模型')
    rows = rows[0]
    ratio, left, top = transform
    valid = np.isfinite(rows).all(axis=1) & (rows[:, 4] >= threshold) & (rows[:, 4] <= 1)
    valid &= (rows[:, 5] == np.floor(rows[:, 5])) & (rows[:, 5] >= 0) & (rows[:, 5] < len(LABELS))
    rows = rows[valid]
    rows = rows[np.argsort(rows[:, 4])[::-1]]
    result = []
    for x1, y1, x2, y2, score, category in rows:
        x1, x2 = np.clip((np.array([x1, x2]) - left) / ratio, 0, width)
        y1, y2 = np.clip((np.array([y1, y2]) - top) / ratio, 0, height)
        if x2 <= x1 or y2 <= y1:
            continue
        result.append(dict(id=len(result), label=LABELS[int(category)], score=float(score),
                           box=[float(x1 / width), float(y1 / height),
                                float((x2 - x1) / width), float((y2 - y1) / height)]))
        if len(result) == 50:
            break
    return result


def create_session(manifest_path, requested):
    import contextlib
    import sys
    import onnxruntime as ort
    manifest = load_manifest(manifest_path)
    options = ort.SessionOptions()
    options.intra_op_num_threads = 2

    def load(role, providers):
        model = manifest['models'][role]
        with contextlib.redirect_stdout(sys.stderr):
            session = ort.InferenceSession(str(Path(manifest_path).parent / model['file']),
                                           sess_options=options, providers=providers)
        if session.get_inputs()[0].shape != [1, 3, 640, 640] or session.get_outputs()[0].shape != [1, 300, 6]:
            raise ValueError('YOLO26 模型输入输出尺寸不匹配')
        return session, model['name']

    if requested != 'cpu':
        try:
            if hasattr(ort, 'preload_dlls'):
                with contextlib.redirect_stdout(sys.stderr):
                    ort.preload_dlls(directory='')
            if 'CUDAExecutionProvider' not in ort.get_available_providers():
                raise RuntimeError('CUDA 推理环境未安装')
            session, model = load('gpu', ['CUDAExecutionProvider', 'CPUExecutionProvider'])
            if session.get_providers()[0] != 'CUDAExecutionProvider':
                raise RuntimeError('CUDA 初始化失败')
            return session, 'GPU', model
        except Exception as error:
            if requested == 'gpu':
                raise RuntimeError(f'GPU 推理不可用，请检查 GPU 环境或选择自动/CPU：{error}') from error
            print(f'GPU 不可用，切换 YOLO26n CPU：{error}', file=sys.stderr)
    session, model = load('cpu', ['CPUExecutionProvider'])
    return session, 'CPU', model
