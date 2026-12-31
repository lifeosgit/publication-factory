"""Rehearse the documented manager route using fictional labels only."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

PACKAGE = Path(__file__).resolve().parents[1] / "skills/dot-workflow-builder"


class Dispatch(unittest.TestCase):
    def setUp(self):
        guide = (PACKAGE / "references/Dispatch.md").read_text("utf-8")
        self.packet = json.loads(guide.split("```json\n")[1].split("\n```")[0])
        self.route = self.packet["system"]["registry"][0]
        self.events = self.packet["events"]
        self.key = self.events[0]["key"]
        self.reply = dict(op="return", key=self.key, status="done", result="sign-draft",
                          evidence="room-checked", gap=None)

    def check(self, status, reason=None, raw=None):
        run = subprocess.run([sys.executable, "-I", "-B", PACKAGE / "scripts/dispatch.py"],
                             input=raw or json.dumps(self.packet).encode(),
                             capture_output=True, timeout=5)
        self.assertNotIn(b"fictional-marker", run.stdout + run.stderr)
        if status is None:
            self.assertEqual((run.returncode, run.stdout), (2, b""))
            self.assertTrue(run.stderr.startswith(b"Invalid dispatch."))
            return
        self.assertEqual((run.returncode, run.stderr), (0, b""))
        got = json.loads(run.stdout)
        self.assertEqual((got["status"], got.get("reason")), (status, reason), got)
        if reason:
            self.assertEqual(set(got), {"status", "reason"})
        return got

    def test_exact_return_and_replay(self):
        self.assertEqual(self.check("waiting")["key"], self.key)
        self.events.append(self.reply)
        receipt = self.check("resume")
        self.assertEqual(receipt["key"]["resume"], "check-sign")
        self.assertEqual(receipt["result"], self.reply["result"])
        self.assertEqual(receipt, self.check("resume"))
        self.events.append(self.reply)
        self.check("hold", "duplicate-return")
        self.events[-1] = dict(self.reply, result="other")
        self.check("hold", "conflicting-return")

    def test_timeout_blocks_retry_and_unverified_return(self):
        self.events.append(dict(op="timeout", key=self.key))
        self.assertEqual(self.check("reconcile")["key"], self.key)
        self.events.append(self.events[0])
        self.check("hold", "reconcile-first")
        self.events[-1] = self.reply
        self.check("hold", "reconcile-first")
        self.events[-1] = dict(self.reply, op="reconcile")
        self.check("resume")
        self.events[-1] = dict(self.reply, op="reconcile", status="absent", result=None, gap="unsent")
        self.assertEqual(self.check("resume")["outcome"], "absent")
        self.events.append(self.events[0])
        self.check("hold", "duplicate-call")

    def test_reject_foreign_stale_and_orphan_returns(self):
        self.events.append(self.reply)
        for field in self.key:
            with self.subTest(field=field):
                self.events[-1] = dict(self.reply, key=dict(self.key, **{field: "other"}))
                foreign = field in ("job", "project", "manager", "manager_version")
                self.check("hold", "foreign-job" if foreign else "unmatched-call")
        self.events[:] = [self.reply]
        self.check("hold", "unmatched-call")

    def test_recheck_versions_inventory_and_manager(self):
        self.packet["system"]["coverage"] = "unknown"
        self.check("hold", "partial-inventory")
        self.packet["system"]["coverage"] = "checked"
        for pair in self.packet["versions"].values():
            pair["loaded"] = "8.0.0"
            self.check("hold", "stale-version")
            pair["loaded"] = pair["approved"]
        self.key["child_version"] = "0.1.0"
        self.check("hold", "stale-version")
        self.key["child_version"] = "1.0.0"
        self.packet["manager"] = "sign-maker"
        self.check("hold", "invalid-manager")
        self.packet["manager"] = "user"
        self.check("hold", "direct-denied")

    def test_legacy_manager_cannot_start_or_resume(self):
        legacy = "chat-to-project"
        self.packet["manager"] = legacy
        self.packet["versions"] = {
            legacy: dict(approved="2.7.1", loaded="2.7.1"),
            "sign-maker": self.packet["versions"]["sign-maker"]}
        self.key.update(manager=legacy, manager_version="2.7.1", return_to=legacy)
        self.route.update(caller=legacy, return_to=legacy)
        self.check("hold", "legacy-manager")
        self.events.append(self.reply)
        self.check("hold", "legacy-manager")
        self.packet["manager"] = "dot-project-controller"
        self.check("hold", "leaf-caller")

    def test_refuse_alternative_manager_and_recursive_call(self):
        parent = dict(self.route, name="studio-lead", intent="plan-show", output="program",
                      caller="user", return_to="user", role="coordinator")
        self.packet["system"]["registry"].append(parent)
        self.packet["system"]["names"].append("studio-lead")
        self.packet["versions"]["studio-lead"] = dict(approved="1.1.0", loaded="1.1.0")
        self.check("hold", "invalid-manager")
        self.packet["manager"] = "studio-lead"
        self.key.update(manager="studio-lead", manager_version="1.1.0", return_to="studio-lead")
        self.route.update(caller="studio-lead", return_to="studio-lead")
        self.check("hold", "invalid-manager")

    def test_wrong_recipient_and_controller_as_worker(self):
        self.key.update(return_to="chat-to-project")
        self.check("hold", "route-mismatch")
        self.key.update(return_to=self.packet["manager"], child=self.packet["manager"])
        self.check("hold", "route-mismatch")

    def test_only_authorized_named_direct_route(self):
        direct = dict(named="sign-maker", authorized=True)
        self.packet.update(direct=direct)
        self.check("hold", "direct-denied")
        self.packet["manager"] = "user"
        self.key.update(manager="user", manager_version=None, return_to="user")
        self.check("hold", "route-mismatch")
        self.route.update(caller="user", return_to="user")
        direct["authorized"] = False
        self.check("hold", "direct-denied")
        direct.update(authorized=True, named="other")
        self.check("hold", "direct-denied")
        direct["named"] = "sign-maker"
        self.events.append(self.reply)
        self.check("returned")
        self.events.append(dict(op="call", key=dict(self.key, call="next")))
        self.check("hold", "call-limit")

    def test_serial_bounded_manager(self):
        self.events.append(self.events[0])
        self.check("hold", "active-call")
        self.events[-1] = dict(self.reply, status="partial", gap="room")
        self.check("resume")
        for index in range(2, 9):
            key = dict(self.key, call="case-" + str(index))
            self.events.extend([dict(op="call", key=key), dict(self.reply, key=key)])
        self.check("resume")
        self.events.append(dict(op="call", key=dict(self.key, call="ninth")))
        self.check("hold", "call-limit")

    def test_independent_success_preserves_prior_gaps(self):
        self.packet["system"]["names"].append("writer")
        self.packet["system"]["registry"].append(
            dict(self.route, name="writer", intent="write-notice", output="notice"))
        self.packet["versions"]["writer"] = self.packet["versions"]["sign-maker"]
        second = dict(self.key, call="second", child="writer", intent="write-notice",
                      output="notice", resume="check-notice")
        self.events.append(dict(self.reply, status="partial", gap="room"))
        current = self.check("resume")
        self.assertEqual(current["gap"], "room")
        self.assertEqual(current.get("prior_gaps", []), [])
        self.events.append(dict(op="call", key=second))
        earlier = [dict(call="first", child="sign-maker", outcome="partial", gap="room")]
        self.assertEqual(self.check("waiting").get("prior_gaps"), earlier)
        self.events.append(dict(op="timeout", key=second))
        self.assertEqual(self.check("reconcile").get("prior_gaps"), earlier)
        self.events.append(dict(self.reply, op="reconcile", key=second,
                                result="notice-draft", evidence="notice-checked"))
        receipt = self.check("resume")
        self.assertEqual((receipt["outcome"], receipt["gap"]), ("done", None))
        self.assertEqual(receipt.get("prior_gaps"), earlier)
        self.assertEqual(self.check("resume"), receipt)
        self.events.append(self.events[-1])
        self.check("hold", "duplicate-return")

    def test_prior_gaps_keep_distinct_calls_in_order(self):
        self.events.append(dict(self.reply, status="blocked", result=None, gap="missing"))
        second = dict(self.key, call="second")
        self.events.extend([dict(op="call", key=second), dict(op="timeout", key=second),
                            dict(self.reply, op="reconcile", key=second, status="absent",
                                 result=None, gap="unsent")])
        third = dict(self.key, call="third")
        self.events.extend([dict(op="call", key=third), dict(self.reply, key=third)])
        self.assertEqual(self.check("resume").get("prior_gaps"), [
            dict(call="first", child="sign-maker", outcome="blocked", gap="missing"),
            dict(call="second", child="sign-maker", outcome="absent", gap="unsent")])

    def test_invalid_input(self):
        for raw in (b'{"job":null,"job":"fictional-marker"}', b"x" * 65537, b"\xff",
                    b"[" * 2000, b"null"):
            self.check(None, raw=raw)
        self.events.append(dict(self.reply, evidence=None))
        self.check(None)
        self.events[-1] = dict(self.reply, extra="fictional-marker")
        self.check(None)

    def test_verified_companions_keep_one_manager(self):
        for child, intent, output, version in (
                ("chat-to-project", "analyze-thread", "project-proposal", "2.8.0"),
                ("dot-workflow-builder", "build-workflow", "skill-draft", "2.8.0"),
                ("dot-github-release", "project-release", "pull-request", "1.1.1")):
            self.packet["system"]["names"] = [child]
            self.packet["versions"][child] = dict(approved=version, loaded=version)
            self.route.update(name=child, intent=intent, output=output, scope="global",
                              project=None, caller="user", return_to="user",
                              invocation="automatic", implicit=True, role="specialist")
            self.key.update(child=child, intent=intent, output=output, child_version=version)
            self.check("waiting")
            self.events.append(self.reply)
            self.check("resume")
            self.events.pop()
            if child == "chat-to-project":
                self.route.update(implicit=False, invocation="explicit")
                self.check("waiting")
            old = "1.1.0" if child == "dot-github-release" else "2.7.1"
            self.packet["versions"][child] = dict(approved=old, loaded=old)
            self.key["child_version"] = old
            self.check("hold", "legacy-specialist")
            self.route.update(role="coordinator")
            self.check("hold", "companion-boundary")
            self.route.update(role="specialist", intent="other")
            self.check("hold", "companion-boundary")
