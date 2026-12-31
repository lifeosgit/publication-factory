"""Check a private thread snapshot and project revisions without any saved state."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / "skills/chat-to-project"


class ProjectEvidence(unittest.TestCase):
    def setUp(self):
        guide = (SKILL / "references/Intake.md").read_text(encoding="utf-8")
        self.plan, self.audit, self.packet = [
            json.loads(example.split("```")[0]) for example in guide.split("```json\n")[1:4]]
        self.packet["audit"] = self.audit
        self.audit["plan"] = self.plan
        self.records = self.packet["records"]

    def check(self, status="HOLD"):
        with tempfile.TemporaryDirectory() as root:
            run = subprocess.run([sys.executable, "-I", SKILL / "scripts/intake.py", "--evidence"],
                                 input=json.dumps(self.packet), text=True, capture_output=True,
                                 cwd=root, timeout=5)
            self.assertEqual(list(Path(root).iterdir()), [])
        self.assertNotIn("private-marker", run.stdout + run.stderr)
        if status == "invalid":
            self.assertEqual((run.returncode, run.stdout), (2, ""))
            return
        self.assertEqual((run.returncode, run.stderr), (0, ""))
        result = json.loads(run.stdout)
        self.assertEqual((result["status"], result["effects"]), (status, []))
        self.assertFalse(result["execution_verified"])
        return result

    def test_current_projects_get_deltas_and_keep_own_commitments(self):
        self.plan["projects"]["other"] = dict(self.plan["projects"]["guide"],
                                              names=[], owner="studio", purpose="audio")
        self.records["other"] = dict(self.records["guide"], obligations=["private-marker"])
        result = self.check("DRAFT")
        self.assertEqual(result, self.check("DRAFT"))
        self.assertEqual(result["evidence"], {k: self.records[k] for k in ("garden", "guide")})
        self.assertEqual(result["plan"]["drafts"], {"class": ["outline", "survey"]})
        rows = result["plan"]["checklist"]["hours"]["routes"]
        self.assertEqual([(r["project"], r["action"], r["draft"]) for r in rows],
                         [("garden", "unchanged", None), ("guide", "change-request", None)])

    def test_explicit_id_survives_unrelated_record_gap(self):
        for field in self.records["garden"]:
            with self.subTest(field=field):
                original = self.records["garden"][field]
                self.records["garden"][field] = None
                result = self.check()["plan"]
                self.assertEqual(result["order"], ["hours"])
                self.assertFalse(result["drafts"])
                self.assertEqual(result["checklist"]["hours"]["routes"][0]["reason"],
                                 "incomplete-review")
                self.records["garden"][field] = original
        del self.records["garden"]
        rows = self.check()["plan"]["checklist"]["hours"]["routes"]
        self.assertEqual(rows[0]["reason"], "missing-record")
        self.assertEqual(rows[1]["action"], "change-request")

    def test_source_and_project_revisions_are_independent(self):
        self.records["garden"]["revision"] = "r4"
        plan = self.check()["plan"]
        self.assertEqual(plan["checklist"]["hours"]["routes"][0]["reason"], "revision-conflict")
        self.packet["source_revision"] = "later"
        result = self.check()
        self.assertNotIn("plan", result)
        self.assertEqual(result["issues"], ["source-changed"])
        self.packet["source_revision"] = "first"
        self.audit["ranges"][0]["items"]["hours"].remove("book")
        self.assertEqual(self.check()["issues"], ["target-mismatch"])

    def test_active_work_blocks_its_scope_and_dependencies(self):
        self.records["garden"]["active"] = ["print"]
        self.plan["units"]["outline"]["needs"] = []
        result = self.check()["plan"]
        self.assertEqual(result["held"], ["hours"])
        self.assertEqual(result["checklist"]["hours"]["routes"][0]["reason"], "active-work")
        self.assertEqual(result["drafts"], {"class": ["outline", "survey"]})

    def test_partial_inventory_cannot_bind_by_alias_or_propose_new_project(self):
        self.plan["coverage"] = "partial"
        self.plan["projects"]["garden"]["applied"].clear()
        result = self.check()["plan"]
        self.assertEqual(result["checklist"]["hours"]["routes"][0]["reason"], "verify-alias")
        self.assertFalse(result["drafts"])
        self.assertEqual(result["order"], ["hours"])

    def test_wrong_owner_or_purpose_never_receives_matched_evidence(self):
        self.records["garden"]["obligations"] = ["private-marker"]
        original = self.plan["targets"]["beds"]
        for change in (dict(owner="other"), dict(purpose="other"), dict(verified=False)):
            self.plan["targets"]["beds"] = dict(original, **change)
            result = self.check()
            self.assertEqual(set(result["evidence"]), {"guide"})
            self.assertEqual(result["plan"]["order"], ["hours"])

    def test_release_needs_an_implementation_reference(self):
        self.records["guide"]["implementations"] = []
        result = self.check()
        self.assertEqual(result["plan"]["checklist"]["hours"]["routes"][1]["reason"],
                         "missing-release")
        self.assertFalse(result["plan"]["order"] or result["evidence"])

    def test_idea_and_colliding_draft_label(self):
        self.plan["units"]["outline"]["kind"] = "idea"
        result = self.check("DRAFT")["plan"]
        self.assertEqual(result["drafts"], {"class": ["survey"]})
        self.assertEqual(result["checklist"]["outline"]["routes"][0]["action"], "backlog")
        for key in ("garden", "cedar"):
            self.plan["targets"][key] = self.plan["targets"].pop(self.plan["sources"]["outline"][0])
            self.plan["sources"]["outline"] = [key]
            self.audit["ranges"][1]["items"]["outline"] = [key]
            result = self.check()["plan"]
            self.assertEqual(result["checklist"]["outline"]["routes"][0]["reason"],
                             "draft-key-collision")
            self.assertFalse(result["drafts"])

    def test_corrected_alias_twice_and_fresh_readback(self):
        self.plan["projects"]["garden"]["names"].append("east-beds")
        self.plan["targets"]["east"] = dict(self.plan["targets"]["beds"], names=["east-beds"])
        self.plan["sources"]["hours"].append("east")
        self.audit["ranges"][0]["items"]["hours"].append("east")
        self.plan["units"]["hours"].update(revision=2, replaces=1)
        self.plan["projects"]["guide"]["applied"] = {"hours": 2}
        self.plan["projects"]["training"] = dict(owner="club", purpose="training",
                                                 names=["workshop"], stage="analysis",
                                                 verified=True, applied={"outline": 1, "survey": 1})
        self.records["training"] = dict(self.records["guide"], implementations=[], obligations=[])
        result = self.check("DRAFT")["plan"]
        self.assertEqual(result["order"], ["hours"])
        rows = result["checklist"]["hours"]["routes"]
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["targets"], ["beds", "east"])
        self.assertEqual(rows[0]["action"], "development-delta")
        self.plan["projects"]["garden"]["applied"]["hours"] = 2
        self.assertEqual(self.check("SKIP"), self.check("SKIP"))
        self.plan["projects"]["garden"]["applied"]["hours"] = None
        self.assertEqual(self.check()["plan"]["checklist"]["hours"]["routes"][0]["reason"],
                         "verify-readback")

    def test_unknown_keys_raw_text_and_improper_types_rejected_without_echo(self):
        valid = deepcopy(self.packet)
        for extra in ({"implementations": True}, {"decisions": ["private-marker", "private-marker"]},
                      {"obligations": ["../private-marker"]}, {"text": "private-marker"}):
            self.packet = deepcopy(valid)
            self.packet["records"]["garden"].update(extra)
            self.check("invalid")
        self.packet = valid
        self.packet["records"]["unknown"] = self.packet["records"]["garden"]
        self.check("invalid")
