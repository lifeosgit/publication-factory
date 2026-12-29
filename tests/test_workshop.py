"""Check the fictional workshop files. No assistant or social account is involved."""
import hashlib
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "examples/demo"
sys.path.insert(0, str(ROOT / "tools"))
from check import check
from preview import render


class Workshop(unittest.TestCase):
    def test_capacity_is_explicit_in_the_supplied_copy(self):
        plan = json.loads((DEMO / "publication.json").read_bytes())
        texts = [(DEMO / "assets/invitation.txt").read_text(encoding="utf-8")]
        texts.extend(row["text"] for row in plan["placements"])
        for text in texts:
            with self.subTest(copy=text):
                self.assertIn("11:00", text)
                self.assertIn("Capacity: 8", text)
                self.assertNotRegex(text.lower(), r"\b(available|left|remaining|free)\b")

    def test_pilot_and_feedback_request_use_the_same_time(self):
        for name in ("PILOT.md", ".github/ISSUE_TEMPLATE/first-use.md"):
            with self.subTest(name=name):
                self.assertIn("12:30", (ROOT / name).read_text(encoding="utf-8"))

    def test_checked_in_proof_matches_the_example(self):
        expected = render(DEMO / "handoff.json", DEMO / "publication.json")
        self.assertEqual((DEMO / "proof.html").read_text(encoding="utf-8").rstrip(), expected)

    def test_corrected_invitation_requires_a_new_packet_and_plan(self):
        with tempfile.TemporaryDirectory() as td:
            folder = Path(td) / "demo"
            shutil.copytree(DEMO, folder)
            invitation = folder / "assets/invitation.txt"
            handoff = folder / "handoff.json"
            plan = folder / "publication.json"
            initial = check(handoff, plan)
            invitation.write_bytes(invitation.read_bytes().replace(b"11:00", b"12:30"))
            with self.assertRaisesRegex(ValueError, "changed asset"):
                check(handoff, plan)

            # Simulate a new review of a corrected fictional source.
            data = json.loads(handoff.read_bytes().replace(b"11:00", b"12:30"))
            data["revision"] += 1
            data["assets"][0]["sha256"] = hashlib.sha256(invitation.read_bytes()).hexdigest()
            handoff.write_bytes(json.dumps(data).encode())
            with self.assertRaisesRegex(ValueError, "stale handoff"):
                check(handoff, plan)

            # Supply both revised drafts explicitly. The checker does not write copy.
            drafts = json.loads(plan.read_bytes().replace(b"11:00", b"12:30"))
            drafts["revision"] = data["revision"]
            drafts["handoff_sha256"] = hashlib.sha256(handoff.read_bytes()).hexdigest()
            plan.write_bytes(json.dumps(drafts).encode())
            current = check(handoff, plan)
            self.assertEqual(current["drafts"], 2)
            self.assertNotEqual(initial["plan_sha256"], current["plan_sha256"])
            self.assertFalse(current["publication_authorized"])
            for row in drafts["placements"]:
                self.assertIn("12:30", row["text"])
                self.assertNotIn("11:00", row["text"])
                self.assertIn("Capacity: 8", row["text"])
