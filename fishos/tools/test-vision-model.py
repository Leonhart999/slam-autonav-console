#!/usr/bin/env python3
"""Offline conversion, corruption and GPU fallback regression; no camera or robot."""
import hashlib
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import numpy as np
from vision_model import create_session, detections, load_manifest, preprocess


class VisionModelTest(unittest.TestCase):
    def test_rgb_normalization_and_centered_letterbox(self):
        image = np.zeros((480, 640, 3), dtype=np.uint8)
        image[:] = [0, 128, 255]
        tensor, transform = preprocess(image)
        self.assertEqual(tensor.shape, (1, 3, 640, 640))
        self.assertEqual(tensor.dtype, np.float32)
        self.assertEqual(transform, (1, 0, 80))
        np.testing.assert_allclose(tensor[0, :, 80, 0], [1, 128 / 255, 0])
        np.testing.assert_allclose(tensor[0, :, 0, 0], [114 / 255] * 3)
        output = np.array([[[64, 128, 320, 320, .8, 0]]])
        box = detections(output, transform, 640, 480)[0]['box']
        np.testing.assert_allclose(box, [.1, .1, .4, .4])

    def test_portrait_inverse_and_clipping(self):
        _, transform = preprocess(np.zeros((1280, 640, 3), dtype=np.uint8))
        self.assertEqual(transform, (.5, 160, 0))
        box = detections(np.array([[[100, -30, 600, 700, .9, 16]]]), transform, 640, 1280)[0]
        self.assertEqual(box['label'], '狗')
        np.testing.assert_allclose(box['box'], [0, 0, 1, 1])

    def test_invalid_candidates_and_limit(self):
        rows = [[10, 10, 20, 20, .9, 0]] * 60 + [
            [10, 10, 20, 20, np.nan, 0], [10, 10, 20, 20, .8, 80],
            [10, 10, 20, 20, .8, 1.5], [10, 10, 20, 20, .1, 0],
            [20, 20, 10, 10, .8, 0], [10, 10, 20, 20, 1.1, 0],
        ]
        result = detections(np.array([rows]), (1, 0, 0), 640, 640)
        self.assertEqual(len(result), 50)
        self.assertEqual([d['id'] for d in result], list(range(50)))
        with self.assertRaisesRegex(ValueError, '输出格式'):
            detections(np.zeros((1, 84, 8400)), (1, 0, 0), 640, 640)

    def test_model_hash_and_filename_guard(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'model.onnx').write_bytes(b'model')
            model = dict(name='YOLO26s', file='model.onnx', inputSize=640,
                         outputFormat='xyxy_score_class', sha256=hashlib.sha256(b'model').hexdigest())
            manifest = dict(schemaVersion=2, models={'gpu': model, 'cpu': model.copy()})
            path = root / 'manifest.json'
            path.write_text(json.dumps(manifest))
            self.assertEqual(load_manifest(path)['schemaVersion'], 2)
            (root / 'model.onnx').write_bytes(b'corrupt')
            with self.assertRaisesRegex(ValueError, '校验失败'):
                load_manifest(path)
            model['file'] = '../model.onnx'
            path.write_text(json.dumps(manifest))
            with self.assertRaisesRegex(ValueError, '配置无效'):
                load_manifest(path)

    def test_auto_falls_back_to_nano_but_explicit_gpu_fails(self):
        manifest = {'models': {role: {'name': name, 'file': name + '.onnx'}
                               for role, name in [('gpu', 'YOLO26s'), ('cpu', 'YOLO26n')]}}
        loaded = []

        def inference(path, **kwargs):
            loaded.append(Path(path).name)
            return SimpleNamespace(get_inputs=lambda: [SimpleNamespace(shape=[1, 3, 640, 640])],
                                   get_outputs=lambda: [SimpleNamespace(shape=[1, 300, 6])],
                                   get_providers=lambda: ['CPUExecutionProvider'])
        ort = SimpleNamespace(SessionOptions=SimpleNamespace, InferenceSession=inference,
                              get_available_providers=lambda: ['CUDAExecutionProvider', 'CPUExecutionProvider'])
        with patch('vision_model.load_manifest', return_value=manifest), patch.dict('sys.modules', onnxruntime=ort):
            _, device, model = create_session('/models/manifest.json', 'auto')
            self.assertEqual((device, model), ('CPU', 'YOLO26n'))
            self.assertEqual(loaded, ['YOLO26s.onnx', 'YOLO26n.onnx'])
            loaded.clear()
            with self.assertRaisesRegex(RuntimeError, 'GPU 推理不可用'):
                create_session('/models/manifest.json', 'gpu')
            self.assertEqual(loaded, ['YOLO26s.onnx'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
