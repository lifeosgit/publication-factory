"""Run the offline release checker on fictional receipts only."""
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest


SKILL = Path(__file__).resolve().parents[1] / "skills" / "dot-github-release"


class ReleaseReceipts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        guide = (SKILL / "references/Checks.md").read_text(encoding="utf-8")
        cls.public, cls.private = map(json.loads, re.findall(r"```json\n(.*?)\n```", guide, re.S))

    def invoke(self, receipt, code=0, *args):
        raw = receipt if isinstance(receipt, bytes) else json.dumps(receipt).encode()
        result = subprocess.run([sys.executable, "-I", "scripts/check.py", *args],
                                cwd=SKILL, input=raw, capture_output=True, timeout=5)
        self.assertEqual(result.stderr, b"")
        self.assertEqual(result.returncode, code, result.stdout)
        self.assertNotIn(b"fictional-marker", result.stdout)
        report = json.loads(result.stdout)
        self.assertEqual(set(report), {"readiness", "next_action", "holds"})
        self.assertTrue(report["next_action"])
        self.assertEqual(bool(report["holds"]), bool(code))
        if code:
            self.assertEqual(report["readiness"], "hold")
        return report

    def test_examples_and_reuse(self):
        for receipt in (self.public, self.private):
            result = self.invoke(receipt)
            self.assertEqual(result["readiness"], receipt["target"] + "_review")
            repeat = self.invoke(dict(receipt, prior_action="verified_repeat"))
            self.assertEqual(repeat["readiness"], "repeat")
            self.assertIn("Do not repeat", repeat["next_action"])

    def test_every_required_fact_matters(self):
        for field in self.public:
            with self.subTest(field=field):
                data = self.public.copy()
                del data[field]
                self.invoke(data, 1)
                if self.public[field] is True:
                    self.assertIn(field, self.invoke(dict(self.public, **{field: 1}), 1)["holds"])

    def test_private_safeguards(self):
        for field in ("repo_confirmed", "secrets_clear", "personal_data_clear",
                      "scope_confirmed", "head_current", "tests_passed", "evidence_checked"):
            with self.subTest(field=field):
                self.assertIn(field, self.invoke(dict(self.private, **{field: False}), 1)["holds"])
        self.invoke(dict(self.private, visibility="public"), 1)

    def test_conflicts_and_uncertain_writes(self):
        for reason, changes in (
            ("visibility", dict(visibility="private")),
            ("visibility", dict(target="unknown", visibility="unknown")),
            ("version", dict(loaded_version="1.2.2")),
            ("version", dict(loaded_version="", current_version="")),
            ("diff", dict(staged_sha256="c" * 64, prior_action="verified_repeat")),
            ("diff", dict(staged_sha256="fictional-marker", reviewed_sha256="fictional-marker")),
            ("branch", dict(branch="main")),
            ("pull_request", dict(pull_request="wrong_head")),
            ("prior_action", dict(prior_action="active")),
            ("prior_action", dict(prior_action="uncertain")),
        ):
            with self.subTest(changes=changes):
                self.assertIn(reason, self.invoke(dict(self.public, **changes), 1)["holds"])

    def test_invalid_input_never_echoed(self):
        for raw in (b"fictional-marker", b"\xff", b"[]", b'{"a":1,"a":2}', b" " * 16385,
                    dict(self.public, path="fictional-marker"), dict(self.public, switch_visibility=True)):
            self.assertEqual(self.invoke(raw, 2)["holds"], ["input"])
        self.invoke(self.public, 2, "fictional-marker")


class PublicPage(unittest.TestCase):
    def test_previous_public_receipt_needs_new_evidence(self):
        new = {"first_use_checked", "discovery_checked", "feedback_checked", "upgrade_checked"}
        guide = (SKILL / "references/Checks.md").read_text()
        receipt = json.loads(guide.split("```json\n")[1].split("\n```")[0])
        for key in new:
            del receipt[key]
        proc = subprocess.run([sys.executable, "-I", SKILL / "scripts/check.py"],
                              input=json.dumps(receipt), capture_output=True, text=True, timeout=5)
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(set(json.loads(proc.stdout)["holds"]), new)
