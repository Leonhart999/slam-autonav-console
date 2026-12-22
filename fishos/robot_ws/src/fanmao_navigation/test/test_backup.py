from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
import json
import math
import shutil
import zipfile

import yaml

from fanmao_navigation import backup
from fanmao_navigation.map_store import Snapshot, save_snapshot
from fanmao_navigation.region_store import load_document, save_document, list_maps


class BackupTests(TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.maps = self.root/'source'
        save_snapshot(self.maps, '中文场地', Snapshot(25, 25, .1, 2., 3., math.pi/2, bytes([0]*625)))
        self.path = self.maps/'中文场地/map.yaml'
        document = load_document(self.path)
        self.doc = save_document(dict(path=str(self.path), mapRevision=document['mapRevision'],
                                     revision=document['revision'], regions=[dict(id='停车区', name='停车区',
                                     polygon=[[.2, 3.2], [1.8, 3.2], [1.8, 4.8], [.2, 4.8]],
                                     target=dict(x=1., y=4., yaw=0.), kind='work')]))
        self.route = dict(id='route-original', name='日常巡检', mapPath=str(self.path),
                          mapRevision=self.doc['mapRevision'], revision=self.doc['revision'],
                          waypoints=[dict(regionId='停车区', name='停车区', dwell=3, capture=True, yaw=.2),
                                     dict(regionId='停车区', name='停车区', dwell=0)],
                          repeat=2, timeout=180, totalTimeout=3600)
        self.archive = self.root/'backup.zip'

    def export(self, routes=None):
        return backup.export_backup([str(self.path)], routes if routes is not None else [self.route], self.archive)

    def rewrite(self, mutate):
        with zipfile.ZipFile(self.archive) as archive:
            files = {n: archive.read(n) for n in archive.namelist()}
        mutate(files)
        with zipfile.ZipFile(self.archive, 'w', zipfile.ZIP_DEFLATED) as archive:
            for name, data in files.items(): archive.writestr(name, data)

    def test_portable_roundtrip_preserves_geometry_and_rebinds_routes(self):
        original = {p: p.read_bytes() for p in self.path.parent.iterdir() if p.is_file()}
        result = self.export()
        self.assertEqual(result['routeCount'], 1)
        preview = backup.preview_backup(self.archive)
        restored = backup.restore_backup(self.archive, preview['digest'], self.root/'other-computer/maps')
        document = load_document(restored['maps'][0])
        self.assertEqual(document['mapSignature'], self.doc['mapSignature'])
        self.assertEqual(document['regions'], self.doc['regions'])
        self.assertEqual(document['frame']['origin'], self.doc['frame']['origin'])
        route = restored['routes'][0]
        self.assertNotEqual(route['id'], self.route['id'])
        self.assertEqual(route['mapPath'], document['path'])
        self.assertEqual(route['mapRevision'], document['mapRevision'])
        self.assertEqual(route['revision'], document['revision'])
        self.assertEqual(route['waypoints'], self.route['waypoints'])
        self.assertEqual(len(list_maps(self.root/'other-computer/maps')), 1)
        self.assertEqual(original, {p: p.read_bytes() for p in original})
        self.assertTrue((Path(restored['directory'])/'restored-routes.json').is_file())

    def test_repeated_restore_is_non_destructive(self):
        self.export()
        digest = backup.preview_backup(self.archive)['digest']
        first = backup.restore_backup(self.archive, digest, self.maps)
        first_bytes = Path(first['maps'][0]).read_bytes()
        second = backup.restore_backup(self.archive, digest, self.maps)
        self.assertNotEqual(first['maps'], second['maps'])
        self.assertEqual(Path(first['maps'][0]).read_bytes(), first_bytes)
        self.assertEqual(len(list_maps(self.maps)), 3)

    def test_multiple_maps_png_and_region_types_keep_their_own_routes(self):
        from PIL import Image
        second = self.maps/'第二场地'
        shutil.copytree(self.path.parent, second)
        config = yaml.safe_load((second/'map.yaml').read_bytes())
        image = second/config['image']
        with Image.open(image) as pixels: pixels.save(second/'map.png')
        image.unlink()
        config['image'] = 'map.png'
        (second/'map.yaml').write_text(yaml.safe_dump(config))
        doc = load_document(second/'map.yaml')
        more = [dict(id='禁行', name='禁行', polygon=[[.3,3.3],[.5,3.3],[.5,3.5],[.3,3.5]],
                     target=None, kind='keepout'),
                dict(id='限速', name='限速', polygon=[[.6,3.3],[.8,3.3],[.8,3.5],[.6,3.5]],
                     target=None, kind='speed', speedPercent=25)]
        doc = save_document(dict(path=doc['path'], mapRevision=doc['mapRevision'], revision=doc['revision'],
                                 regions=doc['regions']+more))
        other = dict(self.route, id='other-route', mapPath=doc['path'], mapRevision=doc['mapRevision'], revision=doc['revision'])
        backup.export_backup([str(self.path), doc['path']], [self.route, other], self.archive)
        preview = backup.preview_backup(self.archive)
        self.assertEqual([m['routes'] for m in preview['maps']], [1, 1])
        result = backup.restore_backup(self.archive, preview['digest'], self.root/'new')
        for route in result['routes']:
            restored = load_document(route['mapPath'])
            self.assertEqual(route['revision'], restored['revision'])
            self.assertEqual(route['mapRevision'], restored['mapRevision'])
        self.assertEqual(load_document(result['maps'][1])['regions'], doc['regions'])
        self.assertEqual(len(list_maps(self.root/'new')), 2)

    def test_stale_routes_are_preserved_but_require_confirmation(self):
        self.route['revision'] = 'old-revision'
        self.export()
        preview = backup.preview_backup(self.archive)
        self.assertEqual(len(preview['warnings']), 1)
        restored = backup.restore_backup(self.archive, preview['digest'], self.root/'restored')
        self.assertEqual(restored['routes'][0]['mapRevision'], '')
        self.assertEqual(restored['routes'][0]['waypoints'], self.route['waypoints'])

    def test_external_image_reference_is_packaged_and_rewritten(self):
        config = yaml.safe_load(self.path.read_bytes())
        image = self.path.parent/config['image']
        image.rename(self.root/'shared.pgm')
        config['image'] = '../../shared.pgm'
        self.path.write_text(yaml.safe_dump(config))
        self.export([])
        preview = backup.preview_backup(self.archive)
        restored = backup.restore_backup(self.archive, preview['digest'], self.root/'new')
        self.assertEqual(load_document(restored['maps'][0])['mapSignature'], self.doc['mapSignature'])
        self.assertEqual(yaml.safe_load(self.path.read_bytes())['image'], '../../shared.pgm')

    def test_maps_without_regions_and_unselected_routes(self):
        self.path.with_name('regions.json').unlink()
        other = dict(self.route, mapPath='/other/map.yaml')
        result = self.export([other])
        self.assertEqual(result['routeCount'], 0)
        preview = backup.preview_backup(self.archive)
        restored = backup.restore_backup(self.archive, preview['digest'], self.root/'new')
        self.assertEqual(load_document(restored['maps'][0])['regions'], [])

    def test_tamper_rejected_without_publishing_a_map(self):
        self.export()
        digest = backup.preview_backup(self.archive)['digest']
        self.rewrite(lambda files: files.update({'maps/0/image.pgm': b'broken'}))
        target = self.root/'new'
        with self.assertRaises(ValueError): backup.restore_backup(self.archive, digest, target)
        self.assertEqual(list(target.iterdir()), [])

    def test_changed_archive_since_preview_rejected(self):
        self.export()
        digest = backup.preview_backup(self.archive)['digest']
        self.route['name'] = '不同巡检'
        self.export()
        with self.assertRaisesRegex(ValueError, '预览后发生变化'):
            backup.restore_backup(self.archive, digest, self.root/'new')
        self.assertEqual(list((self.root/'new').iterdir()), [])

    def test_archive_traversal_absolute_links_and_duplicate_entries(self):
        for name in ('../escape', '/tmp/escape', 'maps\\escape'):
            with self.subTest(name=name):
                self.export()
                self.rewrite(lambda files: files.update({name: b'x'}))
                with self.assertRaises(ValueError): backup.preview_backup(self.archive)
        self.export()
        with zipfile.ZipFile(self.archive, 'a') as archive:
            entry = zipfile.ZipInfo('link')
            entry.create_system = 3
            entry.external_attr = 0o120777 << 16
            archive.writestr(entry, '../escape')
        with self.assertRaises(ValueError): backup.preview_backup(self.archive)
        self.export()
        with zipfile.ZipFile(self.archive, 'a') as archive: archive.writestr('manifest.json', '{}')
        with self.assertRaises(ValueError): backup.preview_backup(self.archive)

    def test_yaml_cannot_read_files_outside_bundle(self):
        self.export()
        def attack(files):
            config = yaml.safe_load(files['maps/0/map.yaml'])
            config['image'] = str(self.root/'shared.pgm')
            files['maps/0/map.yaml'] = yaml.safe_dump(config).encode()
        self.rewrite(attack)
        with self.assertRaisesRegex(ValueError, '图像引用'): backup.preview_backup(self.archive)

    def test_unknown_format_and_size_limits(self):
        self.export()
        def mutate(files):
            manifest = json.loads(files['manifest.json'])
            manifest['version'] = 99
            files['manifest.json'] = json.dumps(manifest).encode()
        self.rewrite(mutate)
        with self.assertRaises(ValueError): backup.preview_backup(self.archive)
        self.export()
        with patch.object(backup, 'MAX_TOTAL', 1):
            with self.assertRaises(ValueError): backup.preview_backup(self.archive)

    def test_invalid_routes_do_not_replace_previous_backup(self):
        self.export()
        original = self.archive.read_bytes()
        self.route['waypoints'][0]['dwell'] = -1
        with self.assertRaises(ValueError): self.export()
        self.assertEqual(self.archive.read_bytes(), original)

    def test_restore_publish_failure_leaves_no_partial_maps(self):
        self.export()
        digest = backup.preview_backup(self.archive)['digest']
        with patch.object(backup.os, 'rename', side_effect=OSError('disk error')):
            with self.assertRaises(OSError): backup.restore_backup(self.archive, digest, self.root/'new')
        self.assertEqual(list((self.root/'new').iterdir()), [])
