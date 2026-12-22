import base64
from dataclasses import replace
from pathlib import Path
import struct
import tempfile
import unittest
import zlib

from fanmao_navigation.map_store import Snapshot, save_snapshot


class MapStoreTests(unittest.TestCase):
    def setUp(self):
        self.map = Snapshot(3, 2, 0.05, -1.5, 2.0, 0.3, bytes([0, 25, 255, 65, 100, 50]))

    def test_export_orientation_thresholds_and_origin(self):
        with tempfile.TemporaryDirectory() as root:
            saved = save_snapshot(root, '办公室_1', self.map)
            path = Path(saved['path'])
            self.assertEqual(path.read_text(), 'image: map.pgm\nmode: trinary\nresolution: 0.05\n'
                             'origin: [-1.5, 2.0, 0.3]\nnegate: 0\noccupied_thresh: 0.65\nfree_thresh: 0.25\n')
            self.assertEqual(path.with_suffix('.pgm').read_bytes().split(b'255\n', 1)[1],
                             bytes([0, 0, 128, 254, 254, 128]))
            self.assertEqual(saved['contentId'], self.map.content_id())
            before = path.read_bytes()
            with self.assertRaisesRegex(ValueError, '已存在'):
                save_snapshot(root, '办公室_1', replace(self.map, x=3))
            self.assertEqual(path.read_bytes(), before)

    def test_preview_preserves_probabilities_and_export_orientation(self):
        preview = self.map.preview(7)
        png = base64.b64decode(preview['image'].split(',')[1])
        self.assertEqual(png[:8], b'\x89PNG\r\n\x1a\n')
        self.assertEqual(struct.unpack('!II', png[16:24]), (3, 2))
        length = struct.unpack('!I', png[33:37])[0]
        self.assertEqual(zlib.decompress(png[41:41+length]), bytes([0, 89, 0, 127, 0, 254, 190, 205]))
        self.assertEqual(preview['origin']['yaw'], 0.3)
        self.assertEqual(preview['revision'], 7)
        self.assertNotEqual(self.map.content_id(), replace(self.map, yaw=0).content_id())

    def test_reject_paths_invalid_cells_and_partial_data(self):
        with tempfile.TemporaryDirectory() as root:
            for name in ('../escape', '/tmp/escape', '.', '', ' a', 'a ', 'a/b', 'a'*65):
                with self.subTest(name=name), self.assertRaises(ValueError):
                    save_snapshot(root, name, self.map)
            self.assertEqual(list(Path(root).iterdir()), [])
        for invalid in (replace(self.map, cells=b'\0'), replace(self.map, resolution=float('nan')),
                        replace(self.map, cells=bytes([101]*6)), replace(self.map, width=-3)):
            with self.assertRaises(ValueError):
                invalid.preview(1)


if __name__ == '__main__':
    unittest.main()
