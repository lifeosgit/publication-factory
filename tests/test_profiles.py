import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from profile_audit import create


class Profiles(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.out = Path(temp.name) / "audit.csv"

    def test_all(self):
        self.assertEqual(create("trial", None, self.out), 182)
        with self.out.open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual({r["status"] for r in rows}, {"HOLD"})
        self.assertEqual(len({(r["check_id"], r["target"]) for r in rows}), 182)

    def test_two(self):
        self.assertEqual(create("trial", ["Facebook Page", "Telegram"], self.out), 28)

    def test_overwrite(self):
        self.out.touch()
        with self.assertRaises(FileExistsError):
            create("trial", None, self.out)

    def test_bad_input(self):
        for alias, targets in [("=1", None), ("A", ["Marketplace"]), ("A", ["X", "X"])]:
            with self.assertRaises(ValueError):
                create(alias, targets, self.out)
