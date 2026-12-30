"""Fictional acceptance checks. No provider interaction."""
import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path
from radar import propose, freeze, GATES, context, strict_json, event

def fixture():
    p = dict(intake=dict(sponsor="Example Foundation", program="Garden Learning",
                         cycle="2030", applicant="Example Group"),
             goal=["education"], deliverable=["guide"], audience=["beginner"],
             method=["practice"], evidence="Fictional call v1")
    opts = [dict(id="guide", work="garden guide", goal=["education"], deliverable=["guide"],
                 audience=["beginner"], method=["practice"], evidence="Fictional guide"),
            dict(id="sale", work="plant sale", goal=["sales"], deliverable=["poster"],
                 audience=["buyer"], method=["offers"], evidence="Fictional sale")]
    return dict(mode="draft", project="FIXTURE-2030-01", owner="Example Group",
                scope="project-only", caller="owner", recipient="owner", profile=p,
                profile_digest=freeze(p)[0], options=opts, aliases=[], ledger=[],
                coverage="checked", ledger_revision="r1", conflicting_records=False,
                active_run=False, gates={g:{"pass":True, "evidence":"fictional check"}
                                          for g in GATES})

class Tests(unittest.TestCase):
    def setUp(self):
        self.d = fixture()
        self.attest()
    def attest(self):
        for gate in self.d["gates"].values():
            gate["context"] = context(self.d,"guide")
    def record(self,state="DISCOVERED", **kw):
        return dict(self.d["profile"]["intake"],state=state,revision="r1",unknown_effect=False,**kw)
    def test_draft_only(self):
        r=propose(self.d); self.assertEqual(r["state"],"DRAFT")
        self.assertEqual(r["selected"],"guide"); self.assertEqual(r["effects"],0)
        self.assertFalse(r["write"]); self.assertFalse(r["submit"])
    def test_repeat(self):
        before=copy.deepcopy(self.d); self.assertEqual(propose(self.d),propose(self.d))
        self.assertEqual(self.d,before)
    def test_existing(self):
        self.d["ledger"]=[self.record()]
        self.attest()
        self.assertEqual(propose(self.d)["proposed_action"],"review-existing-intake")
    def test_duplicate(self):
        self.d["ledger"]=[self.record(),self.record()]
        self.assertIn("competing-intake-records",propose(self.d)["reasons"])
    def test_alias(self):
        self.d["aliases"]=[dict(sponsor="Example Foundation",alias="Garden Class",
                                canonical="Garden Learning",evidence="fictional notice")]
        r=self.record("RECEIPT"); r["program"]="Garden Class"; self.d["ledger"]=[r]
        self.assertIn("reconcile-prior-effect",propose(self.d)["reasons"])
    def test_unknown_effect(self):
        self.d["ledger"]=[self.record("UNKNOWN_EFFECT")]
        self.assertEqual(propose(self.d)["state"],"HOLD")
    def test_missing_effect_flag(self):
        r=self.record(); del r["unknown_effect"]; self.d["ledger"]=[r]
        self.assertEqual(propose(self.d)["state"],"HOLD")
    def test_sent_is_not_receipt(self):
        self.d["ledger"]=[self.record("SENT")]
        self.assertEqual(propose(self.d)["prior"],"SENT")
        self.assertEqual(propose(self.d)["state"],"HOLD")
    def test_stale_profile(self):
        self.d["profile"]["goal"]=["sales"]
        self.assertIn("profile-not-frozen-or-changed",propose(self.d)["reasons"])
    def test_correction_then_repeat(self):
        self.d["profile"]["audience"]=["buyer"]; self.d["profile_digest"]=freeze(self.d["profile"])[0]
        self.d["options"][0]["audience"]=["buyer"]
        self.attest()
        self.assertEqual(propose(self.d)["state"],"DRAFT")
        self.assertEqual(propose(self.d),propose(self.d))
    def test_partial(self):
        self.d["coverage"]="partial"; self.assertEqual(propose(self.d)["state"],"HOLD")
    def test_active(self):
        self.d["active_run"]=True; self.assertEqual(propose(self.d)["state"],"HOLD")
    def test_authority(self):
        self.d["conflicting_records"]=True; self.assertEqual(propose(self.d)["state"],"HOLD")
    def test_gate(self):
        self.d["gates"]["no_new_cost"]["pass"]=False
        self.assertIn("no_new_cost",propose(self.d)["missing_gates"])
    def test_empty_evidence(self):
        self.d["gates"]["eligible"]["evidence"]=""
        self.assertIn("eligible",propose(self.d)["missing_gates"])
    def test_skip(self):
        self.d["options"][0]["goal"]=["sales"]; self.assertEqual(propose(self.d)["state"],"SKIP")
    def test_tie(self):
        self.d["options"][1].update(goal=["education"],deliverable=["guide"],audience=["beginner"],method=["practice"])
        self.assertIn("unresolved-tie",propose(self.d)["reasons"])
    def test_unrelated(self):
        r=self.record("AWARDED"); r["program"]="other program"; self.d["ledger"]=[r]
        self.attest()
        self.assertEqual(propose(self.d)["state"],"DRAFT")
    def test_duplicate_work(self):
        self.d["options"][1]["work"]=self.d["options"][0]["work"]
        self.assertIn("duplicate-work-alternatives",propose(self.d)["reasons"])
    def test_no_evidence(self):
        self.d["options"][0]["evidence"]=""
        self.assertIn("two-evidenced-alternatives-required",propose(self.d)["reasons"])
    def test_ambiguous_alias(self):
        self.d["aliases"]=[dict(sponsor="Example Foundation",alias="G",canonical=x,evidence="fictional")
                           for x in ("Garden Learning","Different Program")]
        with self.assertRaises(ValueError): propose(self.d)
    def test_mode(self):
        self.d["mode"]="submit"
        with self.assertRaises(ValueError): propose(self.d)
    def test_missing_gate(self):
        del self.d["gates"]["eligible"]
        self.assertEqual(propose(self.d)["state"],"HOLD")
    def test_cycle_separate(self):
        r=self.record("AWARDED"); r["cycle"]="2029"; self.d["ledger"]=[r]
        self.attest()
        self.assertEqual(propose(self.d)["state"],"DRAFT")
    def test_normalized(self):
        r=self.record("RECEIPT"); r["program"]="GARDEN-learning"; self.d["ledger"]=[r]
        self.assertEqual(propose(self.d)["state"],"HOLD")

    def test_stale_attestation(self):
        self.d["options"][0]["work"]="different fictional project"
        self.assertEqual(propose(self.d)["state"],"HOLD")
        self.assertEqual(set(propose(self.d)["missing_gates"]),set(GATES))
    def test_snapshot_change(self):
        self.d["ledger_revision"]="r2"
        self.assertEqual(propose(self.d)["state"],"HOLD")
    def test_exact_id(self):
        self.assertEqual(propose(self.d)["project"],"FIXTURE-2030-01")
    def test_invalid_ledger(self):
        for value in ({}, "", False):
            self.d["ledger"]=value
            with self.assertRaises(ValueError): propose(self.d)
    def test_invalid_revision(self):
        for value in (True, " ", ""):
            self.d["ledger_revision"]=value
            with self.assertRaises(ValueError): propose(self.d)
    def test_unbound(self):
        self.d["recipient"]="other"
        with self.assertRaises(ValueError): propose(self.d)
    def test_required_all_tags(self):
        self.d["profile"]["goal"]=["education","accessibility"]
        self.d["profile_digest"]=freeze(self.d["profile"])[0]
        self.assertEqual(propose(self.d)["state"],"SKIP")
    def test_strict_json(self):
        for raw in ('{"a":1,"a":2}', '{"a":NaN}', '{"a":Infinity}'):
            with self.assertRaises(ValueError): strict_json(raw)


class ControllerTests(unittest.TestCase):
    def setUp(self):
        skill = Path(__file__).resolve().parents[1]
        self.data = skill if (skill / "TRY.md").exists() else skill.parents[1] / "grant-radar"
        self.packet = strict_json((self.data / "fixture-event.json").read_bytes())

    def check(self, state, reason=None):
        result = event(self.packet)
        self.assertEqual(result["state"], state)
        self.assertEqual(result["effects"], 0)
        self.assertIs(result["submit"], False)
        self.assertIs(result["write"], False)
        if reason:
            self.assertIn(reason, result["reasons"])
        if state == "HOLD":
            self.assertNotIn("receipt_candidate", result)
        return result

    def accept(self):
        self.packet["seen_events"].append(self.check("DRAFT")["receipt_candidate"])

    def cli(self, command, payload):
        runner = Path(__file__).resolve().with_name("radar.py")
        raw = subprocess.check_output([sys.executable, "-B", str(runner), command],
                                      input=json.dumps(payload).encode())
        result = strict_json(raw)
        self.assertIs(result["write"], False)
        self.assertIs(result["submit"], False)
        self.assertEqual(result["effects"], 0)
        return result

    def test_controller_direct_propose_blocked(self):
        case = self.packet["case"]
        self.packet["prior_effect"] = "UNKNOWN"
        self.check("HOLD", "reconcile-prior-effect")
        self.assertEqual(propose(case)["state"], "HOLD")
        result = self.cli("propose", case)
        self.assertEqual(result["state"], "HOLD")
        self.assertIn("controller-event-required", result["reasons"])
        self.assertNotIn("receipt_candidate", result)

    def test_cli_receipt_replay_and_conflict(self):
        fresh = self.cli("event", self.packet)
        self.assertEqual(fresh["state"], "DRAFT")
        self.packet["seen_events"] = [fresh["receipt_candidate"]]
        self.packet["run_id"] = "RUN-02"
        self.packet["event_id"] = "EVT-02"
        replay = self.cli("event", self.packet)
        self.assertEqual(replay["state"], "SKIP")
        self.assertNotIn("receipt_candidate", replay)
        self.packet["case"]["options"][0]["work"] = "different work"
        conflict = self.cli("event", self.packet)
        self.assertEqual(conflict["state"], "HOLD")
        self.assertIn("event-conflict", conflict["reasons"])

    def test_receipt_cannot_clear_unknown_effect(self):
        self.accept()
        self.packet["prior_effect"] = "UNKNOWN"
        self.check("HOLD", "reconcile-prior-effect")

    def test_bound_event(self):
        original = copy.deepcopy(self.packet)
        r = self.check("DRAFT")
        self.assertEqual(self.packet, original)
        self.assertEqual(r["project_id"], self.packet["project_id"])
        self.assertEqual(r["proposal"]["selected"], "guide")
        self.assertEqual(r["recipient"], "dot-project-controller")

    def test_repeat_new_run_and_delivery(self):
        self.accept()
        for field in ("run_id", "event_id"):
            self.packet[field] += "-again"
            self.check("SKIP", "duplicate-event")

    def test_payload_change_and_retry(self):
        self.accept()
        self.packet["case"]["options"][0]["work"] = "corrected work"
        self.check("HOLD", "event-conflict")
        self.packet["event_id"] += "-retry"
        self.check("HOLD", "event-conflict")

    def test_id_collision_after_match(self):
        self.accept()
        self.packet["seen_events"].append(dict(self.packet["seen_events"][0], operation="f"*64))
        self.check("HOLD", "event-conflict")

    def test_unknown_or_existing_effect(self):
        for val in ("SENT", "UNKNOWN", "SUBMISSION_UNKNOWN", "RECEIPT_VERIFIED", None, False):
            self.packet["prior_effect"] = val
            self.check("HOLD", "reconcile-prior-effect")
        del self.packet["prior_effect"]
        self.check("HOLD")

    def test_unmapped_private_state(self):
        case = self.packet["case"]
        for state in ("PROVIDER_REVIEW_PENDING", "SUBMISSION_UNKNOWN", None, 12):
            case["ledger"] = [dict(case["profile"]["intake"], revision="r1",
                                   state=state, unknown_effect=False)]
            self.check("HOLD", "unmapped-intake-state")

    def test_owner_and_identity(self):
        for field in ("owner", "work_id", "project_id", "source_revision", "intake_id"):
            old = self.packet[field]
            self.packet[field] = old + "-foreign"
            self.check("HOLD")
            self.packet[field] = old

    def test_binding(self):
        for field in ("schema", "event_type", "mode", "recipient", "caller"):
            old = self.packet[field]
            self.packet[field] = "submit"
            self.check("HOLD", "unsupported-route")
            self.packet[field] = old

    def test_receipt_integrity(self):
        for val in (None, {}, "", [None], [{}]):
            self.packet["seen_events"] = val
            self.check("HOLD")

    def test_authority(self):
        self.packet["case"]["active_run"] = True
        self.check("HOLD", "active-or-unknown-run")
        del self.packet["case"]["active_run"]
        self.check("HOLD")

    def test_unrelated_row_requires_new_attestation(self):
        case = self.packet["case"]
        case["ledger"] = [dict(case["profile"]["intake"], program="Other",
                               state="UNKNOWN_EFFECT", revision="r1", unknown_effect=True)]
        self.check("HOLD", "required-gates-not-demonstrated")
        for gate in case["gates"].values():
            gate["context"] = context(case, "guide")
        self.check("DRAFT")

    def test_reconcile_fixture(self):
        f = strict_json((self.data / "fixture-reconcile.json").read_bytes())
        r = propose(f["current_case"])
        self.assertEqual({k:r[k] for k in f["expected"]}, f["expected"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
