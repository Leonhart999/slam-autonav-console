"""Publication, not run registration, is the commit point for a map save."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from robot_console.map_library import MapLibrary, SaveError


class MapSavePublicationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.mapping = Mock()
        self.mapping.save_source.return_value = {'run': 'run_1', 'profile': {'save_mode': 'service'}}
        self.library = MapLibrary({'maps_dir': tmp.name}, None, self.mapping, lambda: {})

    def save(self):
        def write_stage(name, stage, source):
            Path(stage, 'meta.json').write_text('{}')
            return {'run': source['run'], 'points': 1}

        with patch.object(self.library, '_save', side_effect=write_stage):
            self.library.start_save('candidate')
            self.assertTrue(self.library.wait_idle(5))
        return self.library.status()

    def test_failed_publish_cleans_stage_without_registering_map(self):
        with patch('robot_console.atomic_rename.rename_noreplace', side_effect=OSError('disk full')):
            job = self.save()
        self.assertEqual(job['state'], 'failed')
        self.assertEqual(job['code'], 'save_error')
        self.assertIn('disk full', job['params']['reason'])
        self.assertEqual(list(self.root.iterdir()), [])
        self.mapping.add_map_to_run.assert_not_called()

    def test_failed_registration_keeps_published_map_and_reports_warning(self):
        self.mapping.add_map_to_run.side_effect = OSError('run record unavailable')
        job = self.save()
        self.mapping.add_map_to_run.assert_called_once_with('candidate', 'run_1')
        self.assertEqual(job['state'], 'done')
        result = job['result']
        self.assertEqual(result['dir'], str(self.root / 'candidate'))
        self.assertEqual(result['run'], 'run_1')
        self.assertEqual(result['points'], 1)
        self.assertIn('run record unavailable', result['run_error'])
        self.assertEqual((self.root / 'candidate' / 'meta.json').read_text(), '{}')
        with self.assertRaises(SaveError) as error:
            self.library.start_save('candidate')
        self.assertEqual(error.exception.code, 'map_exists')
