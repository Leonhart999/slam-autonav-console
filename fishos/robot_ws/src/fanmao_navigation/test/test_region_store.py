import copy
import json
import math
from pathlib import Path
import tempfile
import unittest

from fanmao_navigation.map_store import Snapshot, save_snapshot
from fanmao_navigation.region_store import load_document, load_map, save_document, validate_regions, database_path
from fanmao_navigation.map_geometry import check_target


class RegionStoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        cells = bytearray([0]*1600)
        cells[10*40+10] = 100
        cells[10*40+30] = 255
        saved = save_snapshot(self.tmp.name, 'map-test', Snapshot(40, 40, 0.1, -2., -2., 0., bytes(cells)))
        self.path = Path(saved['path'])
        self.document = load_document(self.path)
        self.region = dict(id='draft', name='工作区', polygon=[[-1.5, -1.5], [1.5, -1.5], [1.5, 1.5], [-1.5, 1.5]],
                           target=dict(x=0., y=0., yaw=math.pi/2))

    def save(self, regions, document=None):
        return save_document({**(document or self.document), 'regions': regions})

    def test_roundtrip_rename_edit_delete_and_navigation_format(self):
        saved = self.save([self.region])
        file = Path(saved['regionsPath'])
        data = json.loads(file.read_text())
        self.assertEqual(set(data), {'version', 'frame_id', 'map_sha256', 'regions'})
        self.assertEqual(data['regions']['工作区']['target']['yaw'], math.pi/2)
        self.assertNotEqual(saved['revision'], 'missing')
        changed = {**self.region, 'name': '门口', 'target': None}
        saved = self.save([changed], saved)
        self.assertEqual([r['name'] for r in load_document(self.path)['regions']], ['门口'])
        self.assertEqual(self.save([], saved)['regions'], [])

    def test_stale_documents_and_map_changes_do_not_overwrite(self):
        saved = self.save([self.region])
        content = Path(saved['regionsPath']).read_bytes()
        with self.assertRaisesRegex(ValueError, '其他程序修改'):
            self.save([])
        self.assertEqual(Path(saved['regionsPath']).read_bytes(), content)
        self.path.write_text(self.path.read_text().replace('resolution: 0.1', 'resolution: 0.2'))
        with self.assertRaisesRegex(ValueError, '地图文件已被修改'):
            self.save([], saved)
        self.assertEqual(Path(saved['regionsPath']).read_bytes(), content)
        with self.assertRaisesRegex(ValueError, '指纹不匹配'):
            load_document(self.path)

    def test_invalid_polygon_names_and_targets(self):
        cases = [
            {'name': ''}, {'name': ' 工作区'},
            {'polygon': [[0, 0], [1, 1], [0, 1], [1, 0]]},
            {'polygon': [[0, 0], [0, 0], [1, 1]]},
            {'polygon': [[0, 0], [0.5, 0], [1, 0], [1, 1]]},
            {'polygon': [[0, 0], [5, 0], [0, 1]]},
            {'target': dict(x=1.8, y=1.8, yaw=0)},
            {'target': dict(x=-0.85, y=-0.95, yaw=0)},  # obstacle square within 10 cm
            {'target': dict(x=1.1, y=-.95, yaw=0)},  # unknown cell
            {'target': dict(x=0, y=0, yaw=float('nan'))},
        ]
        for change in cases:
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.save([{**self.region, **change}])
        with self.assertRaisesRegex(ValueError, '名称重复'):
            self.save([self.region, self.region])
        self.assertFalse(Path(self.document['regionsPath']).exists())

    def test_ten_centimeter_clearance_for_obstacles_unknown_cells_and_edges(self):
        _, grid, _, _ = load_map(self.path)
        # Both occupied and unknown cell squares end 15 cm from these targets.
        for x in (-0.75, 1.25):
            with self.subTest(x=x):
                check_target(grid, x, -0.95)
                with self.assertRaisesRegex(ValueError, '20 cm'):
                    check_target(grid, x, -0.95, clearance=0.20)
        for x in (-0.85, 1.15):
            with self.subTest(x=x), self.assertRaisesRegex(ValueError, '10 cm'):
                check_target(grid, x, -0.95)
        check_target(grid, 1.85, 0.)
        with self.assertRaisesRegex(ValueError, '地图边缘'):
            check_target(grid, 1.95, 0.)

    def test_rotated_map_coordinates_and_grayscale_orientation(self):
        text = self.path.read_text().replace('origin: [-2.0, -2.0, 0.0]', f'origin: [10.0, 20.0, {math.pi/2}]')
        self.path.write_text(text)
        _, grid, _, _ = load_map(self.path)
        self.assertEqual(grid.data[10*40+10], 100)
        self.assertEqual(grid.data[10*40+30], -1)
        rotated = copy.deepcopy(self.region)
        rotated['polygon'] = [[10-(y+2), 20+(x+2)] for x, y in rotated['polygon']]
        rotated['target'] = dict(x=8, y=22, yaw=math.pi)
        validate_regions([rotated], grid)
        rotated['target'] = dict(x=9.05, y=21.1, yaw=0)
        with self.assertRaisesRegex(ValueError, '障碍'):
            validate_regions([rotated], grid)

    def test_malformed_existing_file_and_flat_map_sidecar(self):
        file = Path(self.document['regionsPath'])
        file.write_text('{broken')
        with self.assertRaises(ValueError): self.save([])
        self.assertEqual(file.read_text(), '{broken')
        self.assertEqual(database_path(Path('/maps/office.yaml')), Path('/maps/office.regions.json'))

    def test_legacy_export_warns_and_keeps_unknown_unsafe_without_changing_fingerprint(self):
        image = self.path.with_suffix('.pgm')
        image.write_bytes(image.read_bytes().replace(bytes([128]), bytes([205])))
        document = load_document(self.path)
        self.assertTrue(any('旧版' in message for message in document['issues']))
        _, grid, snapshot, _ = load_map(self.path)
        self.assertEqual(grid.data[10*40+30], 0)  # Exact legacy Nav2 behavior for the fingerprint.
        self.assertEqual(snapshot.cells[10*40+30], 255)  # Conservative preview and target checks.
        before = image.read_bytes()
        with self.assertRaisesRegex(ValueError, '未知'):
            self.save([{**self.region, 'target': dict(x=1.1, y=-.95, yaw=0)}], document)
        self.assertEqual(image.read_bytes(), before)


if __name__ == '__main__':
    unittest.main()
