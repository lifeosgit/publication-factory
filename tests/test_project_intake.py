"""Fictional mixed-thread inventories. No project reads or writes by the helper."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / "skills/chat-to-project"


def example():
    guide = (SKILL / "references/Intake.md").read_text(encoding="utf-8")
    return json.loads(guide.split("```json\n")[1].split("```")[0])


def actions(result, unit):
    return {ref: (route["action"], route["reason"])
            for route in result["checklist"][unit]["routes"] for ref in route["targets"]}


class ProjectIntake(unittest.TestCase):
    def check(self, data, valid=True):
        raw = data if isinstance(data, bytes) else json.dumps(data).encode()
        with tempfile.TemporaryDirectory() as root:
            result = subprocess.run([sys.executable, "-I", "-B", SKILL / "scripts/intake.py"],
                                    input=raw, cwd=root, timeout=6, capture_output=True)
            self.assertEqual(list(Path(root).iterdir()), [])
        self.assertEqual(result.returncode, 0 if valid else 2, result.stderr)
        self.assertNotIn(b"fictional-marker", result.stderr + result.stdout)
        self.assertNotIn(b"Traceback", result.stderr)
        if valid:
            self.assertFalse(result.stderr)
            return json.loads(result.stdout)
        self.assertFalse(result.stdout)

    def test_guide_and_reverse_input_have_one_draft_and_separate_receipts(self):
        data = example()
        plan = self.check(data)
        self.assertTrue(plan["review_only"])
        self.assertEqual(plan["drafts"], {"class": ["outline", "survey"]})
        self.assertEqual(plan["order"], ["hours", "outline", "survey"])
        self.assertEqual(actions(plan, "hours"), {"beds": ("unchanged", None),
                                                  "book": ("change-request", None)})
        self.assertFalse(plan["held"])
        self.assertEqual(plan, self.check(data))
        for key in ("units", "sources", "targets", "projects"):
            data[key] = dict(reversed(data[key].items()))
        data["sources"]["hours"].reverse()
        self.assertEqual(plan, self.check(data))

    def test_repeat_after_verified_setup_and_partial_correction(self):
        data = example()
        data["projects"]["guide"]["applied"]["hours"] = 1
        record = dict(data["targets"]["lesson"], applied={"outline": 1, "survey": 1})
        del record["project"]
        data["projects"]["training"] = record
        plan = self.check(data)
        self.assertEqual(plan["unchanged"], ["hours", "outline", "survey"])
        self.assertFalse(plan["order"] or plan["drafts"] or plan["held"])
        data["units"]["hours"].update(revision=2, replaces=1)
        data["projects"]["guide"]["applied"]["hours"] = 2
        plan = self.check(data)
        self.assertEqual(plan["order"], ["hours"])
        self.assertEqual(actions(plan, "hours"), {"beds": ("development-delta", None),
                                                  "book": ("unchanged", None)})
        data["projects"]["garden"]["applied"]["hours"] = 2
        self.assertFalse(self.check(data)["order"])

    def test_stale_uncertain_wrong_or_missing_baseline_do_not_block_other_recipient(self):
        for prior, reason in ((4, "stale-revision"), (None, "verify-readback"),
                              (1, "check-baseline"), (0, "check-baseline")):
            data = example()
            data["units"]["hours"].update(revision=3, replaces=2)
            data["projects"]["guide"]["applied"]["hours"] = 2
            data["projects"]["garden"]["applied"] = {"hours": prior} if prior != 0 else {}
            plan = self.check(data)
            self.assertEqual(actions(plan, "hours"), {"beds": ("hold", reason),
                                                      "book": ("change-request", None)})
            self.assertEqual(plan["order"], ["hours"])
            self.assertCountEqual(plan["held"], data["sources"])

    def test_stages_route_separately_and_ideas_stay_small(self):
        data = example()
        for stage, action in (("idea", "backlog"), ("backlog", "backlog"),
                              ("analysis", "analysis-note"), ("development", "development-delta"),
                              ("released", "change-request"), ("archived", "hold")):
            data["targets"]["book"]["stage"] = data["projects"]["guide"]["stage"] = stage
            self.assertEqual(actions(self.check(data), "hours")["book"][0], action)
        data["targets"]["book"]["stage"] = data["projects"]["guide"]["stage"] = "development"
        data["units"]["hours"]["kind"] = "idea"
        self.assertEqual(actions(self.check(data), "hours")["book"][0], "backlog")

    def test_partial_index_unknown_project_or_conflicting_candidates_never_spawn(self):
        for changes in ({"owner": "other"}, {"owner": None}, {"purpose": "other"},
                        {"stage": "development"}, {"verified": False}, {"project": "missing"},
                        {"names": ["other"]}, {"names": ["workshop", "cedar"]}):
            data = example()
            data["targets"]["lesson"].update(changes)
            plan = self.check(data)
            self.assertFalse(plan["drafts"], changes)
            self.assertIn("outline", plan["held"])
        for change in ("partial", "unverified"):
            data = example()
            if change == "partial":
                data["coverage"] = change
            else:
                data["projects"]["garden"]["verified"] = False
            plan = self.check(data)
            self.assertFalse(plan["drafts"])
            self.assertIn("hours", plan["order"])

    def test_alias_collision_id_mismatch_or_unknown_scope_cannot_reuse(self):
        for changes in ({"owner": "other"}, {"purpose": None}, {"project": "guide"},
                        {"verified": False}, {"stage": "released"}, {"names": ["unknown"]}):
            data = example()
            data["targets"]["beds"].update(changes)
            self.assertEqual(actions(self.check(data), "hours")["beds"][0], "hold")
        data = example()
        data["projects"]["guide"]["names"].append("cedar")
        self.assertEqual(actions(self.check(data), "hours")["beds"], ("hold", "ambiguous-project"))

    def test_transitive_and_repeated_aliases_collapse_once_per_destination(self):
        data = example()
        data["targets"]["z"] = dict(data["targets"]["lesson"], names=["lesson"])
        data["sources"]["outline"].extend(["lesson", "z"])
        data["targets"]["also"] = dict(data["targets"]["beds"], project="garden", names=[])
        data["sources"]["hours"].append("also")
        plan = self.check(data)
        self.assertEqual(plan["drafts"], {"class": ["outline", "survey"]})
        self.assertEqual(len(plan["checklist"]["hours"]["routes"]), 2)
        self.assertEqual(len(plan["checklist"]["outline"]["routes"]), 1)

    def test_conflicting_evidence_cannot_use_another_verified_alias_to_escape_review(self):
        data = example()
        data["projects"]["garden"]["names"].append("old-garden")
        data["targets"]["second"] = dict(data["targets"]["beds"], names=["old-garden"], owner="other")
        data["sources"]["hours"].append("second")
        plan = self.check(data)
        self.assertEqual(actions(plan, "hours")["beds"], ("hold", "conflicting-evidence"))
        self.assertEqual(actions(plan, "hours")["book"], ("change-request", None))

    def test_separate_new_projects_have_distinct_drafts(self):
        data = example()
        data["targets"]["lesson"].update(names=["food"], purpose="cooking")
        self.assertEqual(self.check(data)["drafts"], {"class": ["outline"], "lesson": ["survey"]})

    def test_missing_destination_source_or_target_stays_visible(self):
        data = example()
        data["sources"]["hours"] = ["book"]
        plan = self.check(data)
        self.assertEqual(plan["checklist"]["hours"]["missing_destinations"], ["garden"])
        self.assertFalse(plan["order"])
        for key in ("units", "sources"):
            data = example()
            del data[key]["outline"]
            plan = self.check(data)
            self.assertEqual(plan["order"], ["hours"])
            self.assertIn("incomplete-source", plan["checklist"]["outline"]["issues"])
        data = example()
        data["sources"]["survey"] = []
        del data["targets"]["class"]
        plan = self.check(data)
        self.assertEqual(actions(plan, "outline")["class"], ("hold", "missing-target"))
        self.assertIn("survey", plan["held"])

    def test_missing_disputed_and_cyclic_dependencies_preserve_independent_routes(self):
        for change in ({"needs": ["missing"]}, {"needs": ["survey"]}, {"verified": False}):
            data = example()
            data["units"]["outline"].update(change)
            plan = self.check(data)
            self.assertCountEqual(plan["held"], ["outline", "survey"])
            self.assertEqual(plan["order"], ["hours"])
            self.assertFalse(plan["drafts"])

    def test_strict_schema_and_generic_failure_without_echo(self):
        raw = json.dumps(example()).encode()
        for bad in (b"\xff", b"[" * 2000, raw.ljust(1048577), [], {},
                    raw.replace(b'"hours": 1', b'"hours": "fictional-marker", "hours": 1')):
            self.check(bad, False)
        for section, field, value in (("projects", "applied", {"x": True}),
                                      ("targets", "verified", "yes"), ("units", "revision", False),
                                      ("units", "replaces", 1), ("targets", "project", "../fictional-marker"),
                                      ("units", "needs", ["a", "a"]), ("projects", "stage", [])):
            data = example()
            next(iter(data[section].values()))[field] = value
            self.check(data, False)
        for section in ("projects", "targets", "units"):
            data = example()
            next(iter(data[section].values()))["text"] = "fictional-marker"
            self.check(data, False)

    def test_missing_owner_of_an_alternative_cannot_create_a_draft(self):
        data = example()
        data["targets"]["lesson"].update(names=["other"], owner=None, verified=False)
        result = self.check(data)
        self.assertFalse(result["drafts"])
        self.assertEqual(actions(result, "outline")["class"], ("hold", "check-existing"))

    def test_canonical_name_collision_via_old_name(self):
        data = example()
        data["projects"]["guide"]["names"] = ["garden"]
        for key in (None, "garden"):
            data["targets"]["beds"]["project"] = key
            self.assertEqual(actions(self.check(data), "hours")["beds"], ("hold", "ambiguous-project"))

    def test_idle_project_keeps_prior_state_and_other_routes_work(self):
        for state in ("paused", "completed", "archived"):
            data = example()
            data["targets"]["book"]["stage"] = data["projects"]["guide"]["stage"] = state
            data["projects"]["garden"]["applied"].clear()
            plan = self.check(data)
            self.assertEqual(actions(plan, "hours")["book"], ("hold", state))
            self.assertEqual(actions(plan, "hours")["beds"], ("development-delta", None))
            self.assertIn("hours", plan["order"])

    def test_idea_for_released_work_remains_a_proposal(self):
        data = example()
        data["units"]["hours"]["kind"] = "idea"
        self.assertEqual(actions(self.check(data), "hours")["book"], ("backlog", None))


class SourceAudit(unittest.TestCase):
    def setUp(self):
        guide = (SKILL / "references/Intake.md").read_text()
        self.packet = json.loads(guide.split("```json\n")[2].split("```")[0])
        self.packet["plan"] = example()

    def audit(self, reason=None, invalid=False):
        with tempfile.TemporaryDirectory() as work:
            r = subprocess.run([sys.executable, "-I", SKILL / "scripts/intake.py", "--audit"],
                               input=json.dumps(self.packet), text=True, capture_output=True,
                               cwd=work, timeout=5)
            self.assertEqual(list(Path(work).iterdir()), [])
        self.assertNotIn("fictional-marker", r.stdout + r.stderr)
        if invalid:
            self.assertEqual((r.returncode, r.stdout), (2, ""))
            return
        self.assertEqual(r.returncode, 0, r.stderr)
        result = json.loads(r.stdout)
        self.assertFalse(result["execution_verified"])
        if reason:
            self.assertEqual(result["mapping"], "hold")
            self.assertIn(reason, result["issues"])
            self.assertNotIn("plan", result)
        else:
            self.assertEqual(result["mapping"], "consistent")
        return result

    def test_independent_review_repeats_without_new_routes(self):
        original = self.audit()
        self.assertEqual((original["units"], original["links"]), (3, 4))
        self.assertEqual(original, self.audit())
        self.packet["ranges"][1]["items"]["hours"] = ["book"]
        self.assertEqual(original["plan"], self.audit()["plan"])

    def test_omitted_in_both_tables_and_lost_recipient(self):
        plan = self.packet["plan"]
        plan["sources"]["hours"].remove("book")
        self.audit("target-mismatch")
        plan["sources"]["hours"].append("book")
        del plan["sources"]["survey"], plan["units"]["survey"]
        self.audit("unit-mismatch")

    def test_shifted_overlap_unread_end_and_revision(self):
        self.packet["reviewed"]["revision"] = "second"
        self.audit("source-changed")
        self.packet["reviewed"]["revision"] = "first"
        segments = self.packet["ranges"]
        segments[1]["start"] = 19
        self.audit("gap")
        segments[1]["start"] = 17
        self.audit("overlap-or-order")
        segments[1]["start"] = 18
        segments.pop()
        self.audit("extent-mismatch")

    def test_valid_map_does_not_close_disputed_work(self):
        self.packet["plan"]["units"]["hours"]["verified"] = False
        self.assertIn("hours", self.audit()["plan"]["held"])

    def test_reject_text_and_boolean_offset(self):
        self.packet["ranges"][0]["start"] = False
        self.audit(invalid=True)
        self.packet["ranges"][0].update(start=0, text="fictional-marker")
        self.audit(invalid=True)
