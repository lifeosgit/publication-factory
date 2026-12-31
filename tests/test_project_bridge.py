"""Offline contract and replay checks against the unpacked distribution."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


class Bridge(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(tempfile.TemporaryDirectory()))
        with ZipFile(ROOT / "chat-to-project.zip") as archive:
            archive.extractall(self.home)
        self.skill = self.home / "chat-to-project"
        self.p = self.examples("Controller")[0]
        self.job = self.p["assignment"]
        self.p["case"] = self.examples("Pilot")[0]
        self.assertEqual(self.job["version"], json.loads(
            (ROOT / "chat-to-project/release.json").read_text())["version"])

    def examples(self, name):
        page = (self.skill / "references" / (name + ".md")).read_text()
        return [json.loads(block.split("\n\x60\x60\x60")[0])
                for block in page.split("\x60\x60\x60json\n")[1:]]

    def call(self, data=None, mode=None):
        if data is None:
            data = self.p
        raw = data if isinstance(data, bytes) else json.dumps(data, separators=(",", ":")).encode()
        args = [sys.executable, "-I", "-B", self.skill / "scripts/bridge.py"]
        if mode:
            args.append("--" + mode)
        run = subprocess.run(args, input=raw, capture_output=True, check=True,
                             timeout=10, cwd=self.home)
        self.assertNotIn(b"private-marker", run.stdout)
        self.assertEqual(run.stderr, b"")
        self.assertEqual(list(self.home.iterdir()), [self.skill])
        result = json.loads(run.stdout)
        self.assertEqual(result["effects"], [])
        return result

    def receipt(self, state="accepted"):
        answer = self.call()
        self.assertEqual(answer["status"], "DRAFT")
        row = {k: self.job[k] for k in ("project_id", "work_id", "event_id", "run_id")}
        row.update(fingerprint=answer["fingerprint"], state=state, verified=True, reference="proof")
        self.p["receipts"].append(row)
        return row

    def mixed(self):
        plan, audit, case = self.examples("Intake")[:3]
        self.job.update(expected_output="changes", source_revision="first", intake_id=None,
                        acceptance_test="review-deltas", work_id="inspect")
        self.p["current"]["source_revision"] = "first"
        case["audit"], audit["plan"] = audit, plan
        self.p["case"] = case
        return plan

    def test_mixed_from_new_chat_and_reopen(self):
        self.mixed()
        a = self.call()
        self.assertEqual(a["status"], "DRAFT")
        self.assertEqual(a["recipient"], "dot-project-controller")
        self.assertEqual(a["result"]["plan"]["drafts"], {"class": ["outline", "survey"]})
        self.assertEqual(a, self.call(deepcopy(self.p)))
        pair = dict(packet=self.p, returned=a)
        self.assertEqual(self.call(pair, "verify")["status"], "MATCH")
        for k in self.job:
            altered = deepcopy(pair)
            altered["returned"]["assignment"][k] = "private-marker"
            self.assertEqual(self.call(altered, "verify")["status"], "HOLD")
        a["result"]["plan"]["drafts"] = {}
        self.assertEqual(self.call(pair, "verify")["status"], "HOLD")

    def test_event_operation_and_historical_result(self):
        self.receipt()
        self.job["run_id"] = "retry"
        for trigger in ("manual", "hook", "event", "schedule"):
            self.p["trigger"] = trigger
            repeat = self.call()
            self.assertEqual((repeat["status"], repeat["result"]), ("SKIP", "proof"))
            check = self.call(dict(packet=self.p, returned=repeat), "verify")
            self.assertEqual(check["status"], "SKIP")
        self.job["event_id"] = "second"
        self.assertEqual(self.call()["status"], "SKIP")
        self.p["case"]["terms"] = "new"
        self.assertEqual(self.call()["blockers"], ["operation-conflict"])
        self.job["event_id"] = "ask-1"
        self.assertEqual(self.call()["blockers"], ["event-conflict"])

    def test_interruption_requires_evidence(self):
        row = self.receipt("active")
        for state in ("active", "unknown", "failed", "timed-out"):
            row.update(state=state)
            self.assertEqual(self.call()["status"], "HOLD")
        row.update(state="checkpoint", verified=False)
        self.assertEqual(self.call()["status"], "HOLD")
        row.update(verified=True)
        self.job.update(run_id="resume")
        result = self.call()
        self.assertEqual(result["evidence"][0], "proof")
        self.assertEqual(result["next_action"], "propose-prototype-test")
        self.p["receipts"].append(dict(row, state="accepted"))
        self.assertEqual(self.call()["blockers"], ["receipt-conflict"])

    def test_trust_and_permissions(self):
        for field, val in [("caller", "chat-to-project"), ("recipient", "elsewhere"),
                           ("version", "2.7.1"), ("scope", "send"), ("executor", "user"),
                           ("intake_id", "other"), ("project_id", "elsewhere")]:
            self.assertEqual(self.call(dict(self.p, assignment=dict(self.job, **{field: val})))
                             ["status"], "HOLD")
        for field in self.p["current"]:
            current = dict(self.p["current"], **{field: "changed"})
            self.assertEqual(self.call(dict(self.p, current=current))["status"], "HOLD")
        self.p["case"]["transcript"] = "private-marker"
        self.assertEqual(self.call()["status"], "HOLD")
        for raw in (b'{"assignment":0,"assignment":1}', b'\xff', b'[' * 2000, b'x' * 1048577):
            self.assertEqual(self.call(raw)["status"], "HOLD")

    def test_size_limits_cover_nested_case_and_verification(self):
        self.p["case"]["options"] = ["z" * 1000] * 70
        self.assertEqual(self.call()["blockers"], ["pilot-size"])
        plan = self.mixed()
        audit = self.p["case"]["audit"]
        refs = {}
        for n in range(42):
            label = "p" + str(n)
            refs[label] = dict(plan["targets"]["class"], names=[label], purpose=label)
        units = {"u" + str(n): dict(plan["units"]["hours"], needs=[]) for n in range(180)}
        plan.update(units=units, targets=refs, sources={k: list(refs) for k in units})
        audit["ranges"] = [dict(start=n, end=n+1, items={key: list(refs)})
                           for n, key in enumerate(units)]
        audit["original"]["length"] = audit["reviewed"]["length"] = len(units)
        self.assertEqual(self.call()["blockers"], ["split-review"])

    def test_grant_pilot_matches_current_offline_release(self):
        # Use a separate offline fixture. A successful draft does not activate any service.
        folder = ROOT / "grant-radar"
        packet = json.loads((folder / "fixture-event.json").read_bytes())
        release = json.loads((folder / "release.json").read_bytes())
        guide = (self.skill / "references/Pilot.md").read_text().split("## Grant Radar interface")[1]
        self.assertEqual(release["controller_contract"], packet["schema"])
        self.assertEqual(release["version"], packet["assignment"]["version"])

        def evaluate(command, payload):
            script = ROOT / "skills/dot-grant-radar/scripts/radar.py"
            run = subprocess.run([sys.executable, "-I", "-B", script, command],
                                 input=json.dumps(payload).encode(), cwd=self.home,
                                 capture_output=True, check=True, timeout=6)
            reply = json.loads(run.stdout)
            self.assertEqual((reply["effects"], reply["write"], reply["submit"]), ([], False, False))
            return reply

        returned = evaluate("event", packet)
        self.assertEqual(returned["status"], "DRAFT")
        self.assertEqual(evaluate("verify", dict(packet=packet, returned=returned))["status"], "MATCH")
        self.assertEqual(evaluate("event", dict(packet, schema="grant-radar/event-v1"))["status"], "HOLD")
        self.assertEqual(evaluate("event", dict(packet, prior_effect="UNKNOWN_EFFECT"))["status"], "HOLD")
        self.assertEqual(evaluate("event", packet), returned)
        self.assertIn("Grant Radar " + release["version"], guide)
        self.assertIn("`" + packet["schema"] + "`", guide)
        self.assertNotIn("`grant-radar/event-v1`", guide)

    def test_pilot_uses_separate_assignment_and_preserves_radar_key(self):
        raw = (ROOT / "grant-radar/fixture-event.json").read_bytes()
        radar = json.loads(raw)["assignment"]
        self.assertNotEqual(self.job["intake_id"], radar["intake_id"])
        original = self.call()
        self.assertEqual(original["status"], "DRAFT")
        for key in ("intake_id", "source_revision"):
            mismatch = deepcopy(self.p)
            mismatch["case"][key] = "wrong"
            self.assertEqual(self.call(mismatch)["status"], "HOLD")
        copied = deepcopy(self.p)
        copied["assignment"]["intake_id"] = copied["case"]["intake_id"] = radar["intake_id"]
        self.assertEqual(self.call(copied)["status"], "HOLD")
        self.assertEqual(self.call(), original)
        self.assertEqual((ROOT / "grant-radar/fixture-event.json").read_bytes(), raw)
        for path in (ROOT / "controller/README.md", self.skill / "references/Controller.md"):
            self.assertIn("Grant Radar " + radar["version"], path.read_text())
            self.assertIn(json.loads(raw)["schema"], path.read_text())

    def test_specialists_are_observations_only(self):
        for name, ver in [("dot-workflow-builder", "2.8.0"), ("dot-github-release", "1.1.1"),
                          ("dot-grant-radar", "0.1.0"), ("tre-intake", "0.1.3"),
                          ("other-specialist", "1.0.0")]:
            job = dict(self.job, executor=name, version=ver, expected_output="brief")
            obs = dict(assignment=job, status="DRAFT", result="brief", evidence=["readback"],
                       effects=[], blockers=[], next_action="check")
            p = dict(assignment=job, name=name, required_version=ver, loaded_version=ver,
                     observation=obs)
            self.assertEqual(self.call(p, "specialist")["status"], "MATCH")
            for bad in [dict(p, loaded_version=None), dict(p, loaded_version="9.1.1"),
                        dict(p, observation=None), dict(p, observation=dict(obs, effects=["send"])),
                        dict(p, observation=dict(obs, evidence=[])),
                        dict(p, observation=dict(obs, assignment=dict(job, run_id="other")))]:
                self.assertEqual(self.call(bad, "specialist")["status"], "HOLD")
        for name in ("chat-to-project", "dot-project-controller", "user", "CTP", "ctp",
                     "chat2project", "dot_project_controller", "dot-project-controller."):
            job["executor"] = p["name"] = name
            self.assertEqual(self.call(p, "specialist")["status"], "HOLD")
        job["executor"] = p["name"] = "other-specialist"
        for ver in ("01.2.3", "1.2.3-..", "1.2.3-01"):
            job["version"] = p["loaded_version"] = p["required_version"] = ver
            self.assertEqual(self.call(p, "specialist")["status"], "HOLD")

    def test_service_handoff_replay_and_missing_helper(self):
        d = dict(root="dot-project-controller", project_id="garden-lab", root_work_id="root",
                 parent_work_id="plan", work_id="design-v1", caller="development",
                 recipient="development", executor="chat-to-project", grant="g1",
                 observed_grant="g1", scope="draft",
                 lineage=["dot-project-controller", "education", "development"])
        for row in (self.job, self.p["current"]):
            row.update(caller="development", recipient="development", delegation=deepcopy(d))
        result = self.call()
        self.assertEqual(result["status"], "DRAFT")
        self.assertEqual(result["recipient"], "development")
        self.assertEqual(result["result"]["recipient"], "development")
        self.assertEqual(self.call(dict(packet=self.p, returned=result), "verify")["status"], "MATCH")
        self.receipt()
        self.job["run_id"] = "resume"
        self.assertEqual(self.call()["status"], "SKIP")
        for key, value in (("root_work_id", "wrong"), ("grant", "wrong"), ("project_id", "other"),
                           ("lineage", ["dot-project-controller", "chat-to-project", "development"])):
            other = deepcopy(self.p)
            other["assignment"]["delegation"][key] = value
            self.assertEqual(self.call(other)["status"], "HOLD")
        (self.skill/"scripts/delegation.py").unlink()
        self.assertEqual(self.call()["status"], "HOLD")
