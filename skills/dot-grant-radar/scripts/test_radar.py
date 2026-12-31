"""Fictional acceptance checks. No provider interaction."""
import copy
import json
import subprocess
import sys
import unittest
from unittest.mock import patch
from pathlib import Path
from radar import propose, freeze, GATES, context, strict_json, event, digest, verify, key, alias_map

def fixture():
    p = dict(intake=dict(sponsor="Example Foundation", program="Garden Learning",
                         cycle="2030", applicant="Example Group"),
             goal=["garden education"], deliverable=["guide"], audience=["beginner"],
             method=["practice"], evidence="Fictional call v1")
    opts = [dict(id="guide", work="garden guide", goal=["garden education"], deliverable=["guide"],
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
        self.d["options"][1].update(goal=["garden education"],deliverable=["guide"],audience=["beginner"],method=["practice"])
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
        self.d["profile"]["goal"]=["garden education","accessibility"]
        self.d["profile_digest"]=freeze(self.d["profile"])[0]
        self.assertEqual(propose(self.d)["state"],"SKIP")
    def test_strict_json(self):
        for raw in ('{"a":1,"a":2}', '{"a":NaN}', '{"a":Infinity}'):
            with self.assertRaises(ValueError): strict_json(raw)



    def test_generic_tags(self):
        for tag in ("AI", "OSS", "open-source", "funding", "technology", "product",
                    "grant", "research", "education", "software", "development"):
            with self.subTest(tag=tag):
                case = copy.deepcopy(self.d)
                case["profile"]["goal"].append(tag)
                with self.assertRaises(ValueError):
                    freeze(case["profile"])
                self.assertEqual(propose(case)["state"], "HOLD")
                case = copy.deepcopy(self.d)
                case["options"][0]["method"].append(tag)
                self.assertEqual(propose(case)["state"], "HOLD")

    def test_placeholder_evidence(self):
        for placeholder in ("Unknown", "TBD.", "None", "N/A", "placeholder", "  ", "...",
                            "Yes", "NO.", "not verified", "UNVERIFIED", "pending", "no evidence"):
            with self.subTest(placeholder=placeholder):
                for path in ("profile", "option", "gate", "alias"):
                    c = copy.deepcopy(self.d)
                    c["aliases"] = [dict(sponsor="Example Foundation", alias="Other",
                                         canonical="Garden Learning", evidence="Fictional notice")]
                    targets = dict(profile=c["profile"], option=c["options"][0],
                                   gate=c["gates"]["eligible"], alias=c["aliases"][0])
                    targets[path]["evidence"] = placeholder
                    for gate in c["gates"].values():
                        gate["context"] = context(c, "guide")
                    self.assertEqual(propose(c)["state"], "HOLD")

    def test_all_intake_identities_require_real_values(self):
        for field in ("sponsor", "program", "cycle", "applicant"):
            for placeholder in ("TBD", "UNKNOWN", "Pending", "N/A"):
                with self.subTest(field=field, placeholder=placeholder):
                    c = copy.deepcopy(self.d)
                    c["profile"]["intake"][field] = placeholder
                    with self.assertRaises(ValueError):
                        key(c["profile"]["intake"], {})
                    with self.assertRaises(ValueError):
                        freeze(c["profile"])
                    self.assertIn("intake-identity-required", propose(c)["reasons"])
                    self.d["ledger"] = [self.record()]
                    self.d["ledger"][0][field] = placeholder
                    self.attest()
                    self.assertIn("intake-identity-required", propose(self.d)["reasons"])

    def test_alias_fields_require_real_values(self):
        for field in ("sponsor", "alias", "canonical"):
            row = dict(sponsor="Example Foundation", alias="Other", canonical="Garden Learning",
                       evidence="Fictional notice")
            row[field] = "Unknown"
            self.d["aliases"] = [row]
            self.attest()
            with self.assertRaises(ValueError):
                alias_map([row])
            self.assertIn("alias-identity-or-evidence-required", propose(self.d)["reasons"])

    def test_matching_gates_do_not_rescue_placeholder_work(self):
        for field in ("work", "id"):
            for index in (0, 1):
                c = copy.deepcopy(self.d)
                c["options"][index][field] = "TBD"
                for gate in c["gates"].values():
                    gate["context"] = context(c, c["options"][0]["id"])
                self.assertIn("specific-option-and-work-required", propose(c)["reasons"])

    def test_pending_intake_requires_reconciliation(self):
        for pending in ("HOLD", "SKIP"):
            self.d["ledger"] = [self.record(pending)]
            self.attest()
            self.assertIn("reconcile-prior-effect", propose(self.d)["reasons"])

    def test_no_direct_delegation(self):
        for route in ("coordinator", "chat-to-project", "dot-project-controller"):
            self.d.update(caller=route, recipient=route)
            self.attest()
            self.assertEqual(propose(self.d)["state"], "HOLD")


class ControllerTests(unittest.TestCase):
    def setUp(self):
        skill = Path(__file__).resolve().parents[1]
        self.data = skill if (skill / "TRY.md").exists() else skill.parents[1] / "grant-radar"
        self.packet = strict_json((self.data / "fixture-event.json").read_bytes())
        self.a, self.case, self.current = (self.packet[k] for k in ("assignment", "case", "current"))

    def bind(self):
        """Simulate the fictional host verifying a changed assignment and its input."""
        self.a["input_digest"] = digest(self.case)
        self.current["assignment"] = self.a.copy()

    def history(self, rows):
        self.packet["seen_events"] = rows
        self.current["history_digest"] = digest(rows)

    def check(self, state, reason=None):
        result = event(self.packet)
        self.assertEqual(result["state"], state, result["reasons"])
        self.assertEqual(result["status"], state)
        self.assertEqual(result["effects"], [])
        self.assertIs(result["submit"], False)
        self.assertIs(result["write"], False)
        self.assertEqual(result["recipient"], "dot-project-controller")
        if reason:
            self.assertIn(reason, result["reasons"])
        if state == "HOLD":
            self.assertNotIn("receipt_candidate", result)
            self.assertTrue(result["blockers"])
        else:
            self.assertEqual(result["blockers"], [])
        return result

    def accept(self, fresh=None):
        """Only test data. A real Controller checks, stores and verifies the original."""
        if fresh is None:
            fresh = self.check("DRAFT")
        self.assertEqual(verify(dict(packet=self.packet, returned=fresh))["status"], "MATCH")
        row = dict(fresh["receipt_candidate"], result_ref="fixture-output-r1", verified=True)
        row["receipt_digest"] = digest(row)
        self.history(self.packet["seen_events"] + [row])
        return row

    def cli(self, command, payload):
        runner = Path(__file__).resolve().with_name("radar.py")
        raw = subprocess.check_output([sys.executable, "-B", str(runner), command],
                                      input=json.dumps(payload).encode())
        result = strict_json(raw)
        self.assertIs(result["write"], False)
        self.assertIs(result["submit"], False)
        self.assertEqual(result["effects"], 0 if command == "propose" else [])
        return result

    def test_bound_event(self):
        original = copy.deepcopy(self.packet)
        r = self.check("DRAFT")
        self.assertEqual(self.packet, original)
        self.assertEqual(r["assignment"], self.a)
        self.assertEqual(r["result"]["selected"], "guide")
        self.assertEqual(r["receipt_candidate"]["result_digest"], digest(r["result"]))
        self.assertEqual(r["evidence"], [{"input_ref": self.a["input_ref"],
                                          "input_digest": digest(self.case)}])
        self.assertEqual(r["fingerprint"], digest(dict(
            assignment={k: v for k, v in self.a.items() if k not in ("event_id", "run_id")},
            case=self.case)))
        self.assertEqual(r["receipt_candidate"]["operation"], digest(dict(
            project_id=self.a["project_id"], work_id=self.a["work_id"])))

    def test_cli_receipt_replay_and_conflict(self):
        fresh = self.cli("event", self.packet)
        self.assertEqual(fresh["state"], "DRAFT")
        self.assertEqual(self.cli("verify", dict(packet=self.packet, returned=fresh))["state"], "MATCH")
        self.accept(fresh)
        self.a.update(event_id="EVT-02", run_id="RUN-02")
        self.bind()
        replay = self.cli("event", self.packet)
        self.assertEqual(replay["state"], "SKIP")
        self.assertNotIn("receipt_candidate", replay)
        self.assertEqual(replay["result"], dict(result_ref="fixture-output-r1"))
        self.assertEqual(self.cli("verify", dict(packet=self.packet, returned=replay))["state"], "MATCH")
        self.case["options"][0]["work"] = "different work"
        self.bind()
        conflict = self.cli("event", self.packet)
        self.assertEqual(conflict["state"], "HOLD")
        self.assertIn("event-conflict", conflict["reasons"])

    def test_legacy_and_direct_fallback(self):
        legacy = dict(self.a, schema="grant-radar/event-v1", mode="draft", case=self.case,
                      seen_events=[], prior_effect="NONE")
        self.assertEqual(self.cli("event", legacy)["status"], "HOLD")
        for doc in (legacy, self.packet, self.case, dict(self.case, caller="owner", recipient="owner")):
            self.assertEqual(self.cli("propose", doc)["state"], "HOLD")
        self.packet["schema"] = "grant-radar/event-v1"
        self.check("HOLD", "unsupported-route")

    def test_exact_fields_and_route(self):
        for section in (self.packet, self.a, self.current):
            for field in list(section):
                with self.subTest(field=field):
                    saved = section.pop(field)
                    self.check("HOLD")
                    section[field] = saved
            section["extra"] = "redirect"
            self.check("HOLD")
            del section["extra"]
        for field in ("caller", "recipient", "destination", "executor", "scope", "version",
                      "authority", "acceptance_test", "expected_output", "event_type"):
            saved = self.a[field]
            self.a[field] = "untrusted"
            self.bind()
            result = self.check("HOLD", "unsupported-route")
            self.assertNotIn("untrusted", json.dumps(result))
            self.a[field] = saved

    def test_exact_current_required(self):
        for field in self.a:
            self.current["assignment"][field] += "-stale"
            self.check("HOLD", "unverified-assignment")
            self.bind()
        for field, invalid in (("input_verified", (1, None, False)),
                               ("history_complete", (1, None, False)),
                               ("active_run", (0, None, True))):
            saved = self.current[field]
            for value in invalid:
                self.current[field] = value
                self.check("HOLD")
            self.current[field] = saved

    def test_missing_nonblank_binding(self):
        for field in ("project_id", "owner", "work_id", "root_id", "parent_id", "event_id",
                      "run_id", "input_ref", "intake_id", "source_revision"):
            saved = self.a[field]
            for value in ("  ", "ends ", "unknown", "N/A", None, True, "control\nline"):
                self.a[field] = value
                self.bind()
                self.check("HOLD")
            self.a[field] = saved

    def test_case_binding(self):
        for field in ("owner", "work_id", "project_id", "source_revision", "intake_id"):
            saved = self.a[field]
            self.a[field] += "-foreign"
            self.bind()
            self.check("HOLD", "binding-mismatch")
            self.a[field] = saved
        self.bind()
        self.case["options"][0]["work"] = "new draft"
        self.check("HOLD", "binding-mismatch")
        self.case["destination"] = "untrusted"
        self.bind()
        self.check("HOLD", "binding-mismatch")

    def test_prior_or_unknown_effect(self):
        self.accept()
        for value in ("SENT", "UNKNOWN", "SUBMISSION_UNKNOWN", "RECEIPT_VERIFIED", None, False):
            self.packet["prior_effect"] = value
            self.check("HOLD", "reconcile-prior-effect")

    def test_history_drift_cannot_create_duplicate_or_replay(self):
        original = copy.deepcopy(self.packet)
        row = self.accept()
        self.check("SKIP", "duplicate-event")
        self.packet["seen_events"] = []
        self.check("HOLD", "receipt-history-mismatch")
        original["seen_events"] = [row]
        self.assertEqual(event(original)["status"], "HOLD")
        self.history([row])
        self.current["history_digest"] = None
        self.check("HOLD", "receipt-history-mismatch")

    def test_prior_effect_must_match_host_for_draft_and_replay(self):
        for accepted in (False, True):
            if accepted:
                self.accept()
            for val in ("UNKNOWN", "SENT", False, None):
                self.current["prior_effect"] = val
                self.check("HOLD", "reconcile-prior-effect")
                self.packet["prior_effect"] = val
                self.check("HOLD", "reconcile-prior-effect")
                self.packet["prior_effect"] = "NONE"
                self.current["prior_effect"] = "NONE"

    def test_active_and_missing_history_overrule_receipt(self):
        self.accept()
        self.current["active_run"] = True
        self.check("HOLD", "active-or-unknown-run")
        self.current.update(active_run=False, history_complete=False)
        self.check("HOLD", "receipt-history-required")

    def test_unmapped_private_state(self):
        for state in ("PROVIDER_REVIEW_PENDING", "SUBMISSION_UNKNOWN", None, 12):
            self.case["ledger"] = [dict(self.case["profile"]["intake"], revision="r1",
                                        state=state, unknown_effect=False)]
            self.bind()
            self.check("HOLD", "unmapped-intake-state")

    def test_unrelated_row_requires_new_attestation(self):
        self.case["ledger"] = [dict(self.case["profile"]["intake"], program="Other",
                                    state="UNKNOWN_EFFECT", revision="r1", unknown_effect=True)]
        self.bind()
        self.check("HOLD", "required-gates-not-demonstrated")
        for gate in self.case["gates"].values():
            gate["context"] = context(self.case, "guide")
        self.bind()
        self.check("DRAFT")

    def test_repeat_never_reassesses(self):
        row = self.accept()
        with patch("radar._assess", side_effect=AssertionError("duplicate work")):
            for field in ("run_id", "event_id"):
                self.a[field] += "-again"
                self.bind()
                r = self.check("SKIP", "duplicate-event")
                self.assertEqual(r["fingerprint"], row["fingerprint"])
                self.assertEqual(r["result"], {"result_ref": row["result_ref"]})
                self.assertNotIn("receipt_candidate", r)

    def test_no_fit_receipt(self):
        self.case["options"][0]["goal"] = ["sales"]
        self.bind()
        self.accept(self.check("SKIP", "no-evidenced-fit"))
        self.check("SKIP", "duplicate-event")

    def test_conflict_survives_new_run_and_event(self):
        self.accept()
        self.a.update(run_id="RUN-02", event_id="EVT-02")
        for field, value in (("parent_id", "P2"), ("root_id", "R2"), ("input_ref", "fixture-2"),
                             ("event_type", "terms.changed")):
            old = self.a[field]
            self.a[field] = value
            self.bind()
            self.check("HOLD", "event-conflict")
            self.a[field] = old
        self.a["source_revision"] = self.case["ledger_revision"] = "r2"
        self.bind()
        self.check("HOLD", "event-conflict")

    def test_same_event_other_operation(self):
        self.accept()
        self.a["work_id"] = self.case["work_id"] = "WORK-02"
        self.bind()
        self.check("HOLD", "event-conflict")

    def test_receipt_integrity(self):
        fresh = self.check("DRAFT")
        row = self.accept(fresh)
        for value in (None, {}, "", [None], [{}], [fresh["receipt_candidate"]]):
            self.history(value)
            self.check("HOLD")
        for field in row:
            self.history([dict(row, **{field: "a" * 64})])
            self.check("HOLD")
        for field, value in (("verified", 1), ("verified", False), ("status", "HOLD"),
                             ("result_ref", " "), ("result_ref", "TBD"), ("result_digest", "bad"),
                             ("operation", "a"*64), ("fingerprint", "bad")):
            changed = dict(row, **{field: value})
            del changed["receipt_digest"]
            changed["receipt_digest"] = digest(changed)
            self.history([changed])
            self.check("HOLD")

    def test_conflicting_accepted_receipts(self):
        row = self.accept()
        for name, value in (("result_ref", "another-reference"), ("result_digest", "1" * 64),
                            ("status", "SKIP"), ("event_id", "EVT-02"), ("run_id", "RUN-02")):
            changed = dict(row, **{name: value})
            del changed["receipt_digest"]
            changed["receipt_digest"] = digest(changed)
            for receipts in ([row, changed], [changed, row]):
                self.history(receipts)
                self.check("HOLD", "event-conflict")

    def test_acceptance_check(self):
        fresh = self.check("DRAFT")
        for change in (dict(effects=False), dict(submit=True), dict(selected="sale"),
                       dict(ledger_revision="other"), dict(state="SKIP")):
            with patch("radar._assess", return_value=dict(fresh["result"], **change)):
                self.check("HOLD", "acceptance-failed")

    def test_verify_entire_return(self):
        fresh = self.check("DRAFT")
        for field in fresh:
            altered = dict(fresh)
            del altered[field]
            self.assertEqual(verify(dict(packet=self.packet, returned=altered))["status"], "HOLD")
        for changes in (dict(write=0), dict(submit=True), dict(status="SKIP"),
                        dict(effects=["external"]), dict(recipient="other"), dict(extra=True),
                        dict(receipt_candidate={}), dict(result=dict(fresh["result"], effects=False))):
            altered = dict(fresh, **changes)
            self.assertEqual(verify(dict(packet=self.packet, returned=altered))["status"], "HOLD")
        self.a.update(run_id="RUN-02", event_id="EVT-02")
        self.bind()
        self.assertEqual(verify(dict(packet=self.packet, returned=fresh))["status"], "HOLD")
        self.current["input_verified"] = False
        self.assertEqual(verify(dict(packet=self.packet, returned=self.check("HOLD")))["status"], "HOLD")

    def test_cli_rejects_nonfinite_and_duplicate(self):
        runner = Path(__file__).resolve().with_name("radar.py")
        for raw in (b'{"a":1,"a":2}', b'{"a":NaN}', b'{"a":1e999}'):
            proc = subprocess.run([sys.executable, "-B", str(runner), "event"],
                                  input=raw, capture_output=True)
            self.assertEqual(proc.returncode, 2)
            self.assertEqual(strict_json(proc.stdout)["state"], "INVALID")

    def test_reconcile_fixture(self):
        f = strict_json((self.data / "fixture-reconcile.json").read_bytes())
        r = propose(f["current_case"])
        self.assertEqual({k:r[k] for k in f["expected"]}, f["expected"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
