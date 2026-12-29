from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from build_suite import attachments, MODULES


class TreasuresSetup(unittest.TestCase):
    def test_exact_downloads(self):
        files = attachments()
        self.assertEqual(len(files), 4)
        for name, data in files.items():
            self.assertEqual(data, (ROOT / name).read_bytes())
            self.assertTrue(data.endswith((ROOT / 'LICENSE').read_bytes()))
            self.assertIn('owl-01', data.decode())
            self.assertNotIn('](../', data.decode())

    def test_each_module_works_as_separate_source(self):
        files = attachments()
        for module, sources in MODULES.items():
            target = files[f'setups/{module}-Factory.md'].decode()
            for source in sources:
                self.assertEqual(target.count('## Source · ' + source), 1)
                self.assertEqual(files['Treasures.md'].decode().count('## Source · ' + source), 1)
            for other, keys in MODULES.items():
                if other != module:
                    self.assertNotIn('## Source · ' + keys[0], target)

    def test_all_operating_checks_present(self):
        guide = (ROOT / 'modules/research/OPERATIONS.md').read_text()
        rows = [line.split()[1] for line in guide.splitlines()
                if line.startswith('| ') and line.split()[1].isdigit()]
        self.assertEqual(rows, [f'{i:02d}' for i in range(1, 44)])

    def test_no_private_workspace_instructions(self):
        for data in attachments().values():
            self.assertNotRegex(data.decode(), r'(?i)(docs|drive)\.google\.com/|/mnt/data/|/workspace/|@gmail\.com|file://')

    def test_english_release(self):
        for name in [*attachments(), 'Publication-Factory.md', 'README.md', 'ROADMAP.md',
                     'CONTRIBUTING.md', 'PILOT.md', 'QUICKSTART.md', 'NOTICE.md']:
            body = (ROOT / name).read_text(encoding='utf-8')
            self.assertFalse(any(c.isalpha() and not c.isascii() for c in body), name)
            if name.endswith('-Factory.md') or name == 'Treasures.md':
                self.assertIn('Use English throughout.', body)

    def test_youtube_related_video_stays_verified_and_optional(self):
        source = (ROOT / 'playbooks/channels/youtube.md').read_text(encoding='utf-8')
        self.assertIn('same-channel public or unlisted companion', source)
        self.assertIn('N/A** or **HOLD**', source)
        self.assertIn('native readback', source)
        for name, data in attachments().items():
            if 'Publication' in name or name == 'Treasures.md':
                self.assertIn('same-channel public or unlisted companion', data.decode())
