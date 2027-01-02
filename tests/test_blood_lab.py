"""Exercise the exact source package in the repository's Python test job."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


class StarDelta(unittest.TestCase):
    def test_standalone(self):
        with tempfile.TemporaryDirectory() as tmp:
            def run(script, *args):
                return subprocess.run([sys.executable, "-IB", script, *args], cwd=tmp,
                                      check=True, capture_output=True, timeout=30).stdout

            builder = ROOT / "tools/build_star_delta.py"
            self.assertEqual(run(builder), run(builder))
            source = Path(tmp) / "dot-star-delta-0.1.0"
            with ZipFile(source.parent / (source.name + ".zip")) as archive:
                self.assertEqual(len(archive.namelist()), 10)
                archive.extractall(tmp)
            for line in (source / "SHA256SUMS").read_text().splitlines():
                digest, name = line.split("  ")
                self.assertEqual(sha256((source / name).read_bytes()).hexdigest(), digest)
                self.assertEqual((source / name).read_bytes(), (ROOT / name).read_bytes())
            lab = source / "blood"
            run(lab / "test_delta.py")
            result = run(lab / "compare.py", lab / "before.json", lab / "after.json")
            self.assertEqual(len(result.splitlines()), 5)
            self.assertIn(b"demo/old-name\tdemo/new-name\t4\t7\t3\n", result)
