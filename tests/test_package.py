from pathlib import Path
import csv
import json
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from package import build, TARGET


class DotAttachment(unittest.TestCase):
    def test_current(self):
        self.assertEqual(build(), TARGET.read_bytes())

    def test_license_included_in_standalone_setup(self):
        license_text = (ROOT / "LICENSE").read_bytes()
        self.assertTrue(license_text.startswith(b"MIT License\n"))
        self.assertTrue(build().endswith(license_text))

    def test_demo(self):
        attachment = build().decode()
        self.assertIn("Fold & Field", attachment)
        self.assertIn("Saturday at 11:00", attachment)
        self.assertIn("unverified text draft", attachment)
        for start in ("Run the Fold & Field demo", "Покажи пример", "Покажи приклад"):
            self.assertIn(start, attachment)

    def test_target_coverage(self):
        text = build().decode()
        targets = json.loads((ROOT / 'contract/handoff.schema.json').read_bytes())['properties']['targets']['items']['enum']
        self.assertEqual(len(targets), 13)
        for channel in targets:
            self.assertIn(channel, text)
        self.assertIn('## Section · playbooks/channels/marketplace.md', text)
        self.assertEqual(text.count('## Section · playbooks/channels/'), 15)
        checks = list(csv.DictReader((ROOT / "templates/profile.csv").read_text().splitlines()))
        self.assertEqual(len(checks), 14)

    def test_exclude_unrelated_files_and_refuse_unreviewed_change(self):
        with tempfile.TemporaryDirectory() as td:
            testroot = Path(td).resolve()
            files = (ROOT / "PACKAGE.txt").read_text().splitlines()
            for rel in files + ["PACKAGE.txt", "PACKAGE.sha256.json"]:
                (testroot / rel).parent.mkdir(exist_ok=True, parents=True)
                shutil.copyfile(ROOT / rel, testroot / rel)
            (testroot / 'notes.md').write_text("unrelated")
            self.assertEqual(build(testroot), build())
            (testroot / 'SKILL.md').write_text("unauthorized edit")
            with self.assertRaisesRegex(ValueError, 'changed input'):
                build(testroot)

    def test_no_local_dependencies(self):
        text = build().decode()
        self.assertNotIn('studio.html', text)
        self.assertNotIn('](' + '../', text)
        self.assertNotIn('file://', text)

    def test_no_source_secrets(self):
        import re
        for key in (ROOT / 'PACKAGE.txt').read_text().splitlines():
            source = (ROOT / key).read_text(encoding='utf-8-sig')
            self.assertIsNone(re.search(r'(?i)(?:docs|drive)\.google\.com/|/mnt/data/|/workspace/|@gmail\.com', source), key)
