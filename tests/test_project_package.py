"""Check the isolated Chat to Project distribution, including its worked case."""
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "chat-to-project.zip"
ENTRIES = ("SKILL.md", "agents/openai.yaml", "references/Chat-to-Project.md",
           "references/Decisions.md", "references/Retest.md", "references/Routes.md",
           "references/Journal.md", "scripts/journal.py",
           "scripts/plan.py", "scripts/feedback.py")


class ProjectPackage(unittest.TestCase):
    def test_distribution(self):
        subprocess.run([sys.executable, ROOT / "tools/build_chat_to_project.py", "--check"],
                       check=True)
        with ZipFile(ARCHIVE) as package:
            self.assertCountEqual(package.namelist(), ["chat-to-project/" + p for p in ENTRIES])
            core = (ROOT / "chat-to-project/Chat-to-Project.md").read_bytes()
            self.assertEqual(package.read("chat-to-project/references/Chat-to-Project.md"), core)
            entry = package.read("chat-to-project/SKILL.md").decode()
            self.assertRegex(entry, r"^---\nname: chat-to-project\ndescription: [^\n]+\n---\n")
            self.assertIn(core.decode().splitlines()[0], entry)
            self.assertIn("$chat-to-project", package.read("chat-to-project/agents/openai.yaml").decode())
            for name in package.namelist():
                text = package.read(name).decode()
                self.assertNotRegex(text, r"(?i)(drive|docs)\.google\.com/|/workspace/|/mnt/data/|@gmail\.com")
            for link in re.findall(r"\]\(([^)]+)\)", entry):
                self.assertIn(link, ENTRIES)
            for path in ("PORTFOLIO.md", "chat-to-project/README.md"):
                self.assertIn("chat-to-project.zip", (ROOT / path).read_text())

    def test_fictional_conflict_from_clean_package(self):
        with tempfile.TemporaryDirectory() as tmp, ZipFile(ARCHIVE) as package:
            root = Path(tmp)
            for name in ENTRIES:
                dest = root / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(package.read("chat-to-project/" + name))
            guide = (root / "references/Decisions.md").read_text()
            case = json.loads(guide.split("```json\n")[1].split("```")[0])

            def check(packet):
                r = subprocess.run([sys.executable, "-I", "scripts/plan.py"], cwd=root,
                                   input=json.dumps(packet), capture_output=True,
                                   text=True, check=True, timeout=5)
                return json.loads(r.stdout)

            held = check(case)
            self.assertEqual(held["ready"], ["layout"])
            self.assertEqual(held["held"], {"price": ["swap.entry"]})
            self.assertEqual(held["conflicts"], {"swap.entry": ["a", "b"]})
            correction = dict(id="c", key="swap.entry", value="free", replaces=["a", "b"])
            fixed = dict(case, decisions=case["decisions"] + [correction])
            result = check(dict(fixed, previous=case))
            self.assertEqual(result["changed"], ["price"])
            self.assertEqual(result["held"], {})
            self.assertEqual(check(dict(fixed, previous=fixed))["changed"], [])
            self.assertCountEqual([p.relative_to(root).as_posix()
                                   for p in root.rglob("*") if p.is_file()], ENTRIES)
