"""Check the published Project Repair helper on fictional inventories."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


class ProjectRepair(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with ZipFile(ROOT / "chat-to-project.zip") as archive:
            cls.helper = archive.read("chat-to-project/scripts/repair.py").decode()
            guide = archive.read("chat-to-project/references/Project-Repair.md").decode()
            cls.example = json.loads(guide.split("```json\n")[1].split("\n```")[0])

    def setUp(self):
        self.good = deepcopy(self.example)
        self.item, self.hours = self.good["objects"]
        self.poster, self.welcome = self.good["views"]
        self.job, = self.good["jobs"]
        del self.item["writers"]["old-tool"]
        self.poster.update(mode="derived", needs={"card": ["store", "rthree"]})

    def run_check(self, packet, valid=True):
        data = packet if isinstance(packet, bytes) else json.dumps(packet).encode()
        result = subprocess.run([sys.executable, "-B", "-I", "-c", self.helper],
                                input=data, capture_output=True, timeout=5)
        if valid:
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse(result.stderr)
            response = json.loads(result.stdout)
            self.assertTrue(response["review_only"])
            self.assertFalse(set(response["ready"]).intersection(response["held"]))
            self.assertEqual(response["accept_baseline"], not response["held"])
            return response
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(result.stdout)
        self.assertNotIn(b"Traceback", result.stderr)
        self.assertNotIn(b"fictional-marker", result.stderr)

    def test_original_correction_repeat_and_independent_work(self):
        original = self.run_check(self.example)
        self.assertEqual(original["ready"], ["hours", "welcome"])
        self.assertIn("unapproved-writer", original["held"]["item"])
        self.assertIn("writable-copy", original["held"]["poster"])
        self.assertIn("stale-view", original["held"]["poster"])
        self.assertIn("held-input", original["held"]["refresh"])
        fixed = self.run_check(dict(self.good, previous=self.example))
        self.assertEqual(fixed["held"], {})
        self.assertEqual(fixed["changed"], ["item", "poster"])
        self.assertEqual(fixed["unchanged"], ["hours", "refresh", "welcome"])
        repeated = self.run_check(dict(self.good, previous=self.good))
        self.assertEqual(repeated["changed"], [])
        self.assertEqual(repeated["held"], {})

    def test_one_authority_per_object(self):
        for change, reason in ((dict(masters={}), "missing-master"),
                               (dict(masters=dict(store="rone", note="rtwo")), "competing-masters"),
                               (dict(writer=None), "missing-authority"),
                               (dict(owner=None), "missing-authority"),
                               (dict(writers={}), "repair-write-target"),
                               (dict(writers={"editor-vtwo": "note"}), "repair-write-target")):
            with self.subTest(change=change):
                packet = dict(self.good, objects=[dict(self.item, **change), self.hours])
                self.assertIn(reason, self.run_check(packet)["held"]["item"])

    def test_alias_and_dependency_identity(self):
        before = deepcopy(self.good)
        self.poster["needs"] = {"item": ["store", "rthree"]}
        self.assertEqual(self.run_check(dict(self.good, previous=before))["changed"], [])
        self.poster["needs"] = {"item": ["file", "rthree"]}
        self.assertIn("wrong-source", self.run_check(self.good)["held"]["poster"])
        self.poster["needs"] = {"absent": ["store", "rthree"]}
        held = self.run_check(dict(self.good, previous=before))["held"]
        self.assertIn("missing-input", held["poster"])
        self.assertIn("lost-input", held["poster"])
        self.hours["aliases"] = ["card"]
        self.run_check(self.good, False)

    def test_missing_history_cannot_pass(self):
        for group in ("objects", "jobs", "views"):
            packet = deepcopy(self.good)
            key = packet[group].pop()["id"]
            result = self.run_check(dict(packet, previous=self.good))
            self.assertIn("missing-record", result["held"][key])
        changed = deepcopy(self.good)
        changed["objects"][0].update(aliases=[], owner="different")
        changed["objects"][1]["aliases"] = ["card"]
        result = self.run_check(dict(changed, previous=self.good))
        self.assertIn("alias-reassigned", result["held"]["hours"])
        self.assertIn("lost-alias", result["held"]["item"])
        self.assertIn("review-authority", result["held"]["item"])

    def test_no_parallel_job_or_unsafe_retry(self):
        for state, reason in (("active", "active-run"), ("unknown", "unknown-effect")):
            self.job["state"] = state
            result = self.run_check(self.good)
            self.assertIn(reason, result["held"]["refresh"])
            self.assertEqual(result["ready"], ["hours", "welcome"])
        self.job["state"] = "idle"
        other = dict(self.job, id="shadow")
        self.good["jobs"].append(other)
        held = self.run_check(self.good)["held"]
        for key in ("shadow", "refresh"):
            self.assertIn("shadow-job", held[key])
        other["state"] = "disabled"
        self.assertEqual(self.run_check(self.good)["held"], {})
        self.job["writer"] = "legacy-script"
        self.assertIn("unapproved-writer", self.run_check(self.good)["held"]["refresh"])

    def test_disable_is_not_proof_of_no_effect(self):
        self.job.update(state="disabled", effect="unknown")
        uncertain = deepcopy(self.good)
        risk = self.run_check(uncertain)
        self.assertIn("unknown-effect", risk["held"]["refresh"])
        self.assertIn("check-job", risk["held"]["item"])
        self.assertEqual(risk["ready"], ["hours", "welcome"])
        self.job["effect"] = "verified"
        fixed = self.run_check(dict(self.good, previous=uncertain))
        self.assertEqual(fixed["changed"], ["refresh"])
        self.assertFalse(fixed["held"])

    def test_personal_and_technical_data(self):
        self.item["class"] = "personal"
        self.assertIn("privacy", self.run_check(self.good)["held"]["poster"])
        self.poster["audience"] = "restricted"
        self.assertEqual(self.run_check(self.good)["held"], {})
        self.hours["class"] = "technical"
        self.assertIn("privacy", self.run_check(self.good)["held"]["welcome"])

    def test_incomplete_or_malformed_input(self):
        result = self.run_check(dict(self.good, coverage="partial"))
        self.assertEqual(result["ready"], [])
        self.assertIn("incomplete-inventory", result["held"]["welcome"])
        for bad in (b'{"project":"fictional-marker","project":"other"}', b'\xff',
                    b' ' * 1048577, [], None, dict(self.good, objects=[]),
                    dict(self.good, previous=None), dict(self.good, previous=dict(self.good, project="other")),
                    dict(self.good, views=[dict(self.poster, id="item")]),
                    dict(self.good, jobs=[dict(self.job, state="fictional-marker")]),
                    dict(self.good, secret="fictional-marker")):
            self.run_check(bad, False)

    def test_disabled_job_must_still_have_traceable_targets(self):
        self.job.update(state="disabled", targets=["missing"])
        result = self.run_check(self.good)
        self.assertFalse(result["accept_baseline"])
        self.assertIn("missing-input", result["held"]["refresh"])
