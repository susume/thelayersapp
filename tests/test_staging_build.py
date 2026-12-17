import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.build_staging import build, ROOT, PROJECT, DATABASE


class StagingBuildTests(unittest.TestCase):
    def test_emulator_output_is_separate(self):
        with TemporaryDirectory() as work:
            destination = Path(work) / 'preview'
            build(destination)
            output = (destination / 'dashboard.html').read_text(encoding='utf8')
            self.assertIn("connectDatabaseEmulator(db,'127.0.0.1',9104)", output)
            self.assertIn("connectAuthEmulator(auth,'http://127.0.0.1:9099')", output)
            self.assertNotIn('layers-classroom-', output)
            self.assertIn('const guardPaused = true;', (ROOT / 'dashboard.html').read_text(encoding='utf8'))
            with self.assertRaises(ValueError):
                build(destination)
            with self.assertRaises(ValueError):
                build(ROOT / 'preview')

    def test_mixed_targets_fail_closed(self):
        with TemporaryDirectory() as work:
            destination = Path(work) / 'preview'
            cfg = Path(work) / 'config.json'
            for project, url in [('other', DATABASE), (PROJECT, 'https://other.firebaseio.com')]:
                cfg.write_text(json.dumps({'project_info': {'project_id': project, 'firebase_url': url}}))
                with self.assertRaises(ValueError):
                    build(destination, cfg)
                self.assertFalse(destination.exists())
