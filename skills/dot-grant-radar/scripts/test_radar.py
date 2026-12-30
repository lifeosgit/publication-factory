"""Fictional acceptance checks. No provider interaction."""
import copy
import unittest
from radar import propose, freeze, GATES, context, strict_json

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

if __name__ == "__main__":
    unittest.main(verbosity=2)
