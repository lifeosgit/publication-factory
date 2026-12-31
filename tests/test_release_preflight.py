"""A local comparison is never proof of host activation."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
RECORD = json.loads((ROOT / "chat-to-project/release.json").read_bytes())
GITHUB = RECORD["github_release"]


class Preflight(unittest.TestCase):
    def run_cli(self, path, packet, code=0):
        data = packet if isinstance(packet, bytes) else json.dumps(packet).encode()
        result = subprocess.run([sys.executable, "-I", "-B", path], input=data,
                                capture_output=True, timeout=5)
        self.assertEqual(result.returncode, code, result.stderr)
        self.assertNotIn(b"fake-private-marker", result.stdout + result.stderr)
        self.assertNotIn(b"Traceback", result.stderr)
        return json.loads(result.stdout) if result.stdout else None

    def test_archives_in_isolation(self):
        for release in (RECORD, RECORD["companion"], GITHUB):
            with TemporaryDirectory() as tmp, ZipFile(ROOT / release["archive"]) as bundle:
                hashes = release["files_sha256"]
                self.assertCountEqual(bundle.namelist(), hashes)
                self.assertEqual(sha256((ROOT / release["archive"]).read_bytes()).hexdigest(),
                                 release["archive_sha256"])
                for entry in hashes:
                    content = bundle.read(entry)
                    self.assertEqual(sha256(content).hexdigest(), hashes[entry])
                    self.assertEqual(content, (ROOT / "skills" / entry).read_bytes())
                    self.assertFalse(Path(entry).is_absolute() or ".." in Path(entry).parts)
                bundle.extractall(tmp)
                folder = Path(tmp) / release["name"]
                cli = folder / "scripts/preflight.py"
                receipt = self.run_cli(cli, RECORD)
                self.assertFalse(receipt["activation_proven"])
                self.assertEqual(receipt["comparison"], "workflow-match")
                self.assertEqual(receipt["checked"], len(hashes) - 1)
                self.assertEqual(receipt["local"], release["version"])
                self.assertEqual(self.run_cli(cli, b"", 2)["comparison"], "unverified")
                file = next((folder / "references").glob("*.md"))
                original = file.read_bytes()
                file.write_bytes(b"fake-private-marker")
                self.assertEqual(self.run_cli(cli, RECORD, 2)["comparison"], "mismatch")
                file.write_bytes(original)
                self.assertEqual(self.run_cli(cli, RECORD), receipt)
                file.unlink()
                self.assertEqual(self.run_cli(cli, RECORD, 2)["comparison"], "mismatch")
                file.symlink_to(folder / "SKILL.md")
                self.assertIsNone(self.run_cli(cli, RECORD, 1))

    def test_inconsistent_untrusted_or_malformed_record(self):
        cli = ROOT / GITHUB["skill"] / "scripts/preflight.py"
        version = deepcopy(RECORD)
        version["github_release"]["version"] = "0.1.0"
        self.assertEqual(self.run_cli(cli, version, 2)["comparison"], "mismatch")
        for bad in (dict(RECORD, repository="fake-private-marker"),
                    dict(RECORD, github_release={}), b'{"name":0,"name":1}',
                    b"!" * 262145, b"\xff", None):
            self.assertIsNone(self.run_cli(cli, bad, 1))

    def test_diff_flags_and_fingerprints(self):
        cli = ROOT / GITHUB["skill"] / "scripts/snapshot.py"
        raw = (b"diff --git a/.env b/.env\n+password=fake-private-marker\n"
               b"diff --git a/old b/new\nnew file mode 120000\nGIT binary patch\n")
        receipt = self.run_cli(cli, raw)
        self.assertTrue(receipt["manual_review_required"])
        self.assertEqual(receipt["diff_sha256"], sha256(raw).hexdigest())
        self.assertEqual(receipt["sections"], 2)
        self.assertEqual(receipt["review"], ["binary-review", "link-or-submodule",
                                             "possible-credential", "restricted-path"])
        self.assertEqual(self.run_cli(cli, raw), receipt)
        self.assertNotEqual(self.run_cli(cli, raw + b"+change\n"), receipt)
        for bad in (raw[:-1], b"", b"fake-private-marker"):
            self.assertIsNone(self.run_cli(cli, bad, 1))

    def test_optional_delivery_stays_separate(self):
        self.assertTrue(GITHUB["optional"])
        self.assertTrue((ROOT / GITHUB["guide"]).is_file())
        entry = (ROOT / GITHUB["skill"] / "SKILL.md").read_text()
        self.assertTrue(entry.endswith((ROOT / "LICENSE").read_text()))
        self.assertIn("Preflight only", entry)
        self.assertIn("dot-github-release.zip", (ROOT / "START.md").read_text())
        self.assertFalse(any(k.endswith("/snapshot.py") for k in RECORD["files_sha256"]))
