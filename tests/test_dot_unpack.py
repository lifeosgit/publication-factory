"""Stage a selected subset in private scratch space without loading any skill."""
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
NAMES = ("chat-to-project", "dot-workflow-builder", "dot-github-release", "treasures")


@unittest.skipUnless(os.name == "posix", "private local POSIX staging")
class DotUnpack(unittest.TestCase):
    def setUp(self):
        self.parent = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.target = self.parent / "selected"
        self.source = ROOT

    def run_tool(self, status, *names):
        run = subprocess.run([sys.executable, "-I", "-B", self.source / "tools/dot_start.py",
                              self.target, *names], capture_output=True, timeout=10)
        self.assertEqual(run.stderr, b"")
        self.assertEqual(run.returncode, 2 if status == "HOLD" else 0)
        packet = json.loads(run.stdout)
        self.assertEqual(packet["status"], status)
        self.assertFalse(packet["activated"])
        self.assertNotIn(str(self.parent), run.stdout.decode())
        return packet

    def copy_sources(self):
        # Alter only fixtures on disk. The helper never imports staged modules.
        self.source = self.parent / "source"
        for path in ("tools/dot_start.py", "chat-to-project/release.json", "Treasures.md",
                     "dot-workflow-builder.zip", "treasures.zip"):
            (self.source / path).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / path, self.source / path)
        for name in ("dot-workflow-builder", "treasures"):
            shutil.copytree(ROOT / "skills" / name, self.source / "skills" / name)

    def test_all_and_idempotent_repeat(self):
        receipt = self.run_tool("STAGED", *NAMES)
        self.assertEqual({p.name for p in self.target.iterdir()}, set(NAMES))
        for row in receipt["packages"]:
            name = row["name"]
            archive = ROOT / (name + ".zip")
            self.assertEqual(sha256(archive.read_bytes()).hexdigest(), row["archive_sha256"])
            with ZipFile(archive) as package:
                self.assertEqual(row["files"], len(package.namelist()))
                for key in package.namelist():
                    self.assertEqual((self.target / key).read_bytes(), package.read(key))
                    self.assertEqual((self.target / key).stat().st_mode & 0o777, 0o600)
        path = self.target / "treasures/SKILL.md"
        before = path.stat().st_mtime_ns
        again = self.run_tool("REUSED", *reversed(NAMES))
        self.assertEqual(receipt["packages"], again["packages"])
        self.assertEqual(before, path.stat().st_mtime_ns)
        self.run_tool("HOLD", "treasures")

    def test_one_module_and_changed_destination(self):
        self.run_tool("STAGED", "treasures")
        self.assertEqual([p.name for p in self.target.iterdir()], ["treasures"])
        file = self.target / "treasures/SKILL.md"
        file.write_text("keep my changes")
        self.run_tool("HOLD", "treasures")
        self.assertEqual(file.read_text(), "keep my changes")

    def test_invalid_inputs_create_nothing(self):
        for names in [(), ("treasures", "treasures"), ("../treasures",), ("treasures", "other")]:
            self.run_tool("HOLD", *names)
        self.parent.chmod(0o755)
        self.run_tool("HOLD", "treasures")
        self.assertFalse(self.target.exists())
        self.parent.chmod(0o700)
        self.target.symlink_to(self.parent / "elsewhere")
        self.run_tool("HOLD", "treasures")
        self.assertFalse(self.target.exists())

    def test_stale_source_or_in_place_target(self):
        self.copy_sources()
        destination = self.target
        self.source.chmod(0o700)
        self.target = self.source / "new-skill"
        self.run_tool("HOLD", "treasures")
        self.assertFalse(self.target.exists())
        self.target = destination
        (self.source / "Treasures.md").write_text("different")
        self.run_tool("HOLD", "treasures")
        self.assertFalse(self.target.exists())

    def test_interrupted_or_unexpected_files(self):
        self.target.mkdir(0o700)
        self.run_tool("HOLD", "treasures")
        self.assertFalse(list(self.target.iterdir()))
        self.target = self.parent / "another"
        self.run_tool("STAGED", "treasures")
        path = self.target / "extra"
        path.mkdir(0o700)
        self.run_tool("HOLD", "treasures")
        path.rmdir()
        file = self.target / "treasures/SKILL.md"
        copy = file.rename(self.parent / "preserved")
        file.symlink_to(copy)
        self.run_tool("HOLD", "treasures")
        self.assertTrue(file.is_symlink())

    def test_damaged_second_package_does_not_stage_first(self):
        self.copy_sources()
        with ZipFile(self.source / "treasures.zip", "a") as archive:
            archive.writestr("../unexpected", b"extra")
        self.run_tool("HOLD", "dot-workflow-builder", "treasures")
        self.assertFalse(self.target.exists())
        self.assertFalse((self.parent / "unexpected").exists())
        self.run_tool("STAGED", "dot-workflow-builder")

    def test_release_entry_and_archive_hashes(self):
        self.copy_sources()
        manifest = self.source / "chat-to-project/release.json"
        for field in ("archive_sha256", "files_sha256"):
            record = json.loads((ROOT / "chat-to-project/release.json").read_text())
            if field == "archive_sha256":
                record["companion"][field] = "0" * 64
            else:
                record["companion"][field]["dot-workflow-builder/SKILL.md"] = "0" * 64
            manifest.write_text(json.dumps(record))
            self.run_tool("HOLD", "dot-workflow-builder")
            self.assertFalse(self.target.exists())
        self.run_tool("STAGED", "treasures")
