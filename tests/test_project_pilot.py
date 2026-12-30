"""Fictional education pilot. No grant system, records or external calls."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / "skills/chat-to-project"


def example():
    guide = (SKILL / "references/Pilot.md").read_text(encoding="utf-8")
    return json.loads(guide.split("```json\n")[1].split("```")[0])


class Pilot(unittest.TestCase):
    def check(self, case, status, action=None):
        raw = case if isinstance(case, bytes) else json.dumps(case).encode()
        with tempfile.TemporaryDirectory() as folder:
            run = subprocess.run([sys.executable, "-I", "-B", SKILL / "scripts/pilot.py"],
                                 cwd=folder, input=raw, timeout=5, capture_output=True)
            self.assertEqual(list(Path(folder).iterdir()), [])
        self.assertFalse(run.stderr, run.stderr)
        if status == "invalid":
            self.assertEqual((run.returncode, run.stdout), (2, b""))
            return
        self.assertEqual(run.returncode, 0)
        result = json.loads(run.stdout)
        self.assertEqual((result["status"], result["next_action"]), (status, action))
        self.assertEqual(result["effects"], [])
        self.assertEqual(result["recipient"], "dot-project-controller")
        for key in ("intake_id", "source_revision"):
            self.assertEqual(result[key], case[key])
        return result

    def test_design_repeat_and_no_prototype_claim(self):
        case = example()
        result = self.check(case, "DRAFT", "propose-prototype-test")
        self.assertEqual(result["route"], "design")
        self.assertEqual(result, self.check(case, "DRAFT", "propose-prototype-test"))
        self.assertNotIn("login-test", json.dumps(result))
        self.assertNotIn("sample-pages", json.dumps(result))
        self.check(dict(case, design=None), "DRAFT", "propose-feasibility-test")
        case["design"]["feasibility"] = "infeasible"
        self.check(case, "SKIP", "retain-decision")
        case["design"]["feasibility"] = "unknown"
        self.check(case, "HOLD", "resolve-design-gaps")
        case["design"].update(feasibility="possible", covers=["practice"])
        self.check(case, "HOLD", "resolve-design-gaps")

    def test_reuse_before_design_or_hold_on_tie(self):
        case = example()
        first, second = case["options"]
        first["covers"].append("feedback")
        result = self.check(case, "DRAFT", "propose-existing-work-link")
        self.assertEqual((result["route"], result["result"]), ("reuse", "booklet"))
        self.assertIn("sample-pages", result["evidence"])
        self.assertNotIn("login-test", json.dumps(result))
        second["covers"].append("offline")
        self.check(case, "HOLD", "resolve-fit-tie")

    def test_check_portfolio_and_hard_gates(self):
        case = example()
        self.check(dict(case, eligibility="unknown"), "HOLD", "confirm-current-terms")
        self.check(dict(case, eligibility="excluded"), "SKIP", "retain-decision")
        self.check(dict(case, coverage="partial"), "HOLD", "reconcile-portfolio")
        for copies in range(3):
            self.check(dict(case, options=case["options"][:1] * copies), "HOLD", "reconcile-portfolio")
        case["skip"]["preferred"] = True
        self.check(case, "SKIP", "retain-decision")

    def test_independent_review_and_recheck_on_correction(self):
        case = example()
        case["trial"] = dict(artifact="card-r1", test="review-trial")
        snapshot = self.check(case, "DRAFT", "propose-independent-review")["snapshot"]
        review = dict(snapshot=snapshot, reviewer="reader", evidence="test-receipt", passed=True)
        case["review"] = review
        result = self.check(case, "DRAFT", "verify-prototype-and-fit")
        self.assertIn("test-receipt", result["evidence"])
        self.check(dict(case, design=None), "HOLD", "reconcile-missing-design")
        self.check(dict(case, trial=None), "HOLD", "verify-missing-trial")
        self.check(dict(case, trial=dict(case["trial"], artifact="card-r2")),
                   "HOLD", "verify-independent-review")
        self.check(dict(case, review=dict(review, passed=False)), "HOLD", "revise-prototype")
        for change in (dict(reviewer="maker"), dict(evidence="review-trial")):
            self.check(dict(case, review=dict(review, **change)), "HOLD", "verify-independent-review")
        self.check(dict(case, source_revision="r2"), "HOLD", "verify-independent-review")
        case["design"]["prototype"] = "new-card"
        self.check(case, "HOLD", "verify-independent-review")

    def test_reject_unknown_fields_disclosures_and_ambiguous_input(self):
        case = example()
        for bad in (dict(case, submit=True), dict(case, terms="fictional-marker / private"),
                    dict(case, review={}), dict(case, eligibility=True), dict(case, comparison=None),
                    dict(case, requirements=["x", "x"]), b'{"x":1,"x":2}', b'x' * 65537):
            self.check(bad, "invalid")

    def test_distinct_evidence_before_returning_any_labels(self):
        case = example()
        trial = case["trial"] = dict(artifact="pots-card-r1", test="try-both")
        snapshot = self.check(case, "DRAFT", "propose-independent-review")["snapshot"]
        sources = [case["terms"], case["comparison"], case["skip"]["evidence"],
                   case["design"]["evidence"], *(row["evidence"] for row in case["options"])]
        for key, other in (("artifact", "test"), ("test", "artifact")):
            for ref in sources + [trial[other]]:
                with self.subTest(key=key, ref=ref):
                    packet = dict(case, trial={**trial, key: ref})
                    held = self.check(packet, "HOLD", "verify-trial-evidence")
                    self.assertEqual(held["evidence"], [])
                    self.assertIsNone(held["result"])
        for ref in sources + list(trial.values()):
            with self.subTest(key="review", ref=ref):
                review = dict(snapshot=snapshot, reviewer="reader", evidence=ref, passed=True)
                held = self.check(dict(case, review=review), "HOLD", "verify-independent-review")
                self.assertEqual(held["evidence"], [])
                self.assertIsNone(held["result"])
