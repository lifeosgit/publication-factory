"""Test the installable distribution and a clean, offline helper handoff."""
import json
from pathlib import Path
import re
from subprocess import run
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


class SkillDistribution(unittest.TestCase):
    def test_package_matches_sources_and_no_extras(self):
        run([sys.executable, ROOT / 'tools/build_skill.py', '--check'], check=True)
        with ZipFile(ROOT / 'treasures.zip') as archive:
            self.assertCountEqual(archive.namelist(), [
                'treasures/SKILL.md', 'treasures/references/Treasures.md',
                'treasures/references/Weekly.md', 'treasures/scripts/feedback.py'])
            self.assertEqual(archive.read('treasures/references/Treasures.md'),
                             (ROOT / 'Treasures.md').read_bytes())
            entry = archive.read('treasures/SKILL.md').decode()
            self.assertRegex(entry, r'^---\nname: treasures\ndescription: [^\n]+\n---\n')
            version = (ROOT / 'Treasures.md').read_text().split(' · ')[1]
            self.assertIn(f'# Treasures {version}\n', entry)
            for name in archive.namelist():
                self.assertNotRegex(archive.read(name).decode(),
                                    r'(?i)(docs|drive)\.google\.com/|/mnt/data/|/workspace/|@gmail\.com')
            self.assertIn('treasures.zip', (ROOT / 'KEEP.md').read_text())

    def test_helper_across_processes_without_repository(self):
        with TemporaryDirectory() as temp:
            home = Path(temp).resolve()
            install = home / 'treasures'
            with ZipFile(ROOT / 'treasures.zip') as archive:
                for name in ('SKILL.md', 'references/Treasures.md', 'references/Weekly.md',
                             'scripts/feedback.py'):
                    path = install / name
                    path.parent.mkdir(exist_ok=True, parents=True)
                    path.write_bytes(archive.read(f'treasures/{name}'))
            for doc in ('SKILL.md', 'references/Weekly.md'):
                for link in re.findall(r'\]\(([^)]+)\)', (install / doc).read_text()):
                    if not link.startswith('https://'):
                        path = ((install / doc).parent / link).resolve()
                        self.assertTrue(path.is_relative_to(install) and path.is_file())
            state = home / '.treasures'

            def call(action, **data):
                result = run([sys.executable, '-I', 'scripts/feedback.py', state, action],
                             cwd=install, text=True, input=json.dumps(data), capture_output=True, check=True)
                return json.loads(result.stdout)

            self.assertFalse(state.exists())
            call('enable', consent=True, zone='America/Vancouver')
            self.assertTrue(call('status')['enabled'])
            case = call('learn', stage='content', scenario='An owl is now 16 cm.',
                        expected='Both captions say 16 cm.', corrected=True, fictional=True,
                        repeated=True, unaffected=True)
            self.assertIn(case['id'], call('checks')['checks'])
            self.assertFalse(call('review')['drafts'])
            call('add', kind='idea', title='Show changes', suggestion='Mark edits.', fictional=True)
            preview = call('review')['drafts']
            self.assertEqual(len(preview), 1)
            self.assertEqual(call('show')['drafts'], preview)
            self.assertFalse(call('review')['drafts'])
            call('stop')
            self.assertFalse(call('status')['enabled'])
