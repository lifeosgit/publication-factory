"""Synthetic checks of the host boundary. Never request a model or create a timer."""
from pathlib import Path
import runpy
import unittest
from unittest.mock import Mock

HERE = Path(__file__).resolve().parents[1]
demo = runpy.run_path(str(HERE/"controller/example.py"))
fixture, Example, batch = (demo[k] for k in ("fixture", "Example", "batch"))
pulse, wake, delegation = (demo["core"][k] for k in ("pulse", "wake", "delegation"))
authorized = runpy.run_path(str(HERE/"skills/chat-to-project/scripts/delegation.py"))["authorized"]


class Beacon(unittest.TestCase):
    def test_empty_queue_reads_one_cursor(self):
        host = Mock()
        host.peek.return_value = None
        self.assertEqual(wake(host), dict(status="IDLE", ready=[]))
        self.assertEqual(len(host.mock_calls), 1)
        host.read.assert_not_called()
        host.execute.assert_not_called()

    def test_treasures_restart_then_replay(self):
        h = Example()
        for i in range(8):
            if i == 3:
                old, h = h, Example()
                h.s, h.text = old.read(None), old.text.copy()
                h.s["request"].update(trigger="hook", event_id="next", run_id="resume")
            self.assertEqual(wake(h)["status"], "CHECKPOINT")
        all_calls = old.calls + h.calls
        self.assertEqual([p["work_id"] for p in all_calls],
                         "copy brief art card promo facebook placement batch".split())
        self.assertTrue(all(p["recipient"] == p["caller"] for p in all_calls))
        self.assertEqual(all_calls[2]["inputs"][0]["producer"], "art-director")
        self.assertEqual([p["from_work"] for p in all_calls[5]["inputs"]], ["card", "promo"])
        self.assertNotIn("Blue bowl", str(all_calls))
        self.assertEqual(h.text["batch-ref"], "Facebook preview only. A single find. Blue bowl. Size unknown.")
        result = wake(h)
        self.assertEqual(result["status"], "REVIEW")
        self.assertEqual([r["from_work"] for r in result["results"]], ["batch"])
        h.s["receipts"] = {}
        h.s["prior"].update(status="accepted", reference="receipt")
        for trigger in ("schedule", "event", "hook", "manual"):
            h.s["request"].update(trigger=trigger, run_id="again")
            self.assertEqual(wake(h), dict(status="SKIP", result="receipt", ready=[]))
        h.s["request"]["jobs"]["art"]["source"] = "photo-2"
        h.s["policy"]["grants"]["art"]["source"] = "photo-2"
        self.assertEqual(wake(h)["status"], "HOLD")

    def test_claim_conflict_and_timeout(self):
        h = Example()
        h.claim = lambda *_: None
        self.assertEqual(wake(h)["status"], "HOLD")
        self.assertFalse(h.calls)
        h = Example()
        h.execute = Mock(side_effect=TimeoutError("private-marker"))
        self.assertEqual(wake(h), dict(status="HOLD", reason="reconcile", ready=[]))
        self.assertEqual(wake(h)["status"], "HOLD")
        h.execute.assert_called_once()

    def test_service_lineage_bound_to_job_and_source(self):
        h = Example()
        p = pulse(h.s)["ready"][0]
        request = h.s["request"]
        d = delegation(p, request, "grant-copy")
        self.assertTrue(authorized(d, "card-service", "copywriter", "copy"))
        self.assertEqual(d["lineage"], ["dot-project-controller", "treasures", "card-service"])
        for k in ("project_id", "work_id", "parent_work_id", "root_work_id", "executor",
                  "expected_output", "acceptance_test", "source", "source_revision", "event_id", "recipient"):
            with self.assertRaises((ValueError, KeyError)):
                delegation(dict(p, **{k: "wrong"}), request, "grant-copy")

    def test_independent_branch_survives_unknown_or_unloaded_parent(self):
        r = batch()
        r["jobs"]["other"] = dict(parent="order", executor="reviewer", output="other",
                                  test="review", source="separate", needs=[])
        s = fixture(r)
        s["policy"]["roles"]["treasures"]["loaded"] = None
        first = pulse(s)
        self.assertEqual([p["work_id"] for p in first["ready"]], ["other"])
        s["policy"]["roles"]["treasures"]["loaded"] = "1.0.0"
        s.update(prior=dict(status="checkpoint", verified=True, operation=first["operation"],
                            reference="p"), receipts={"batch": {"status": "unknown"}})
        self.assertEqual([p["work_id"] for p in pulse(s)["ready"]], ["other"])

    def test_unknown_receipts_stale_grants_and_untrusted_fields(self):
        for patch in ({"status": "unknown"}, {"verified": False}, {"effects": ["post"]},
                      {"result": "private marker"}, {"extra": "go"}):
            h = Example()
            wake(h)
            h.s["receipts"]["copy"].update(patch)
            self.assertEqual(wake(h)["status"], "HOLD")
        for f in (lambda p: p.update(coverage="partial"), lambda p: p.update(source_revision="old"),
                  lambda p: p["grants"]["copy"].update(scope="publish"),
                  lambda p: p["roles"]["treasures"].update(kind="worker"),
                  lambda p: p.update(shares=[]), lambda p: p["shares"].append(["missing", "art"]),
                  lambda p: p["shares"].append(p["shares"][0])):
            s = fixture(batch())
            f(s["policy"])
            self.assertEqual(pulse(s)["status"], "HOLD")

    def test_loops_aliases_and_duplicate_writers(self):
        for change in ({"parent": "copy"}, {"executor": "chatto-project"}, {"executor": "ctp"},
                       {"executor": "treasures"}, {"needs": ["art"]}, {"output": "card-draft"}):
            r = batch()
            r["jobs"]["copy"].update(change)
            self.assertEqual(pulse(fixture(r))["status"], "HOLD")

    def test_old_leaf_version_is_not_a_service_adapter(self):
        r = batch()
        r["jobs"]["copy"]["executor"] = "chat-to-project"
        self.assertEqual(pulse(fixture(r))["status"], "HOLD")

    def test_long_path_and_wide_fan_in(self):
        r = batch()
        r["jobs"] = {}
        parent = "order"
        for i in range(1200):
            key = "work"+str(i)
            r["jobs"][key] = dict(parent=parent, executor="unit"+str(i), output=key,
                                  test="check", source="ref", needs=[])
            parent = key
        first = pulse(fixture(r))["ready"][0]
        self.assertEqual(first["work_id"], "work1199")
        self.assertLess(len(str(first)), 700)
        for job in r["jobs"].values():
            job["parent"] = "order"
        self.assertEqual(pulse(fixture(r))["status"], "HOLD")
