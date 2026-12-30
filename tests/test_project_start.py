"""Check the public entry point and release bytes. No host installation or posting."""
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / 'chat-to-project'
REPO = 'https://github.com/lifeosgit/publication-factory'
START = ROOT / 'START.md'


class ProjectStart(unittest.TestCase):
    def test_same_install_request_from_each_entry(self):
        line = START.read_text().split('```text\n')[1].split('\n```')[0]
        self.assertTrue(line.endswith(REPO + '/blob/main/START.md'))
        self.assertEqual(line.count('https://'), 1)
        self.assertNotIn('\n', line)
        for path in (ROOT / 'README.md', KIT / 'README.md'):
            self.assertIn(line, path.read_text())
        self.assertIn('START.md', (ROOT / 'PORTFOLIO.md').read_text())

    def test_install_routes_resolve(self):
        page = START.read_text()
        for path in ('dot-workflow-builder.zip', 'skills/dot-workflow-builder',
                     'chat-to-project.zip', 'skills/chat-to-project',
                     'chat-to-project/Chat-to-Project.md', 'chat-to-project/release.json'):
            self.assertIn('/' + path + ')', page)
        for link in re.findall(r'\]\(([^)]+)\)', page):
            target = link.split("#", 1)[0]
            if '://' in link:
                self.assertTrue(link.startswith((REPO + '/',
                    'https://raw.githubusercontent.com/lifeosgit/publication-factory/')))
                target = target.split('/main/', 1)[1]
            path = (ROOT / target).resolve()
            self.assertTrue(path.is_relative_to(ROOT) and path.exists(), link)

    def test_release_record_matches_download(self):
        record = json.loads((KIT / 'release.json').read_text())
        self.assertEqual(record['repository'], REPO)
        self.assertEqual(record['name'], 'chat-to-project')
        self.assertEqual(record['skill'], 'skills/chat-to-project')
        for key in ('install', 'single_file', 'checks', 'evidence', 'feedback', 'archive'):
            self.assertTrue((ROOT / record[key]).is_file())
        archive = ROOT / record['archive']
        self.assertEqual(record['archive_sha256'], sha256(archive.read_bytes()).hexdigest())
        with ZipFile(archive) as package:
            self.assertCountEqual(package.namelist(), record['files_sha256'])
            for name, digest in record['files_sha256'].items():
                self.assertEqual(sha256(package.read(name)).hexdigest(), digest)
                self.assertEqual(package.read(name), (ROOT / 'skills' / name).read_bytes())
        self.assertIn(record['version'], (ROOT / record['single_file']).read_text().splitlines()[0])

    def test_feedback_example_from_archive_without_a_repository(self):
        with ZipFile(ROOT / 'chat-to-project.zip') as package, tempfile.TemporaryDirectory() as d:
            text = package.read('chat-to-project/references/Retest.md').decode()
            example = text.split('```json\n')[1].split('\n```')[0]
            helper = Path(d) / 'feedback.py'
            helper.write_bytes(package.read('chat-to-project/scripts/feedback.py'))
            proc = subprocess.run([sys.executable, '-I', helper], cwd=d, input=example,
                                  text=True, capture_output=True, check=True, timeout=5)
            self.assertEqual(json.loads(proc.stdout), {'result': 'preview'})
            self.assertEqual(list(Path(d).iterdir()), [helper])

    def test_english_distribution(self):
        files = [START, *KIT.glob('*.md'), ROOT / 'README.md', ROOT / 'CHANGELOG.md',
                 ROOT / 'FEEDBACK.md', *[p for p in (ROOT / 'skills/chat-to-project').rglob('*')
                                         if p.is_file() and p.suffix in {'.py', '.md', '.yaml'}]]
        for path in files:
            self.assertNotRegex(path.read_text(), r'[\u0400-\u04ff]', path)
