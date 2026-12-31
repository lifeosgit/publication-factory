"""Run the worker checks on fictional service paths. All operations are local."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import unittest

SKILLS = Path(__file__).resolve().parents[1] / "skills"
BUILDER = SKILLS / "dot-workflow-builder"
GITHUB = SKILLS / "dot-github-release"
ROOT = "dot-project-controller"


def example(path, index=1):
    return json.loads(path.read_text("utf-8").split("```json\n")[index].split("\n```")[0])


class DelegatedWorkers(unittest.TestCase):
    def setUp(self):
        guide = BUILDER / "references/Dispatch.md"
        self.packet = example(guide)
        self.grant = example(guide, 2)
        system = self.packet["system"]
        worker = system["registry"][0]
        worker.update(caller="design", return_to="design")
        for service, parent in (("events", ROOT), ("design", "events")):
            system["names"].append(service)
            system["registry"].append(dict(worker, name=service, role="service",
                                           caller=parent, return_to=parent,
                                           intent="prepare-" + service, output=service))
            self.packet["versions"][service] = dict(approved="1.0.0", loaded="1.0.0")
        self.key = self.packet["events"][0]["key"]
        self.key.update(return_to="design", delegation=self.grant)

    def invoke(self, script, packet, *args, code=0):
        proc = subprocess.run([sys.executable, "-I", "-B", script, *args],
                              input=json.dumps(packet).encode(), capture_output=True, timeout=5)
        self.assertEqual((proc.returncode, proc.stderr), (code, b""), proc.stdout)
        return json.loads(proc.stdout)

    def dispatch(self, status, packet=None):
        answer = self.invoke(BUILDER / "scripts/dispatch.py", packet or self.packet)
        self.assertEqual(answer["status"], status, answer)
        return answer

    def test_service_to_service_and_worker_to_parent(self):
        outer = deepcopy(self.packet)
        outer_key = outer["events"][0]["key"]
        outer_key.update(call="card", return_to="events", child="design",
                         intent="prepare-design", output="design")
        outer_key["delegation"].update(parent_work_id="program", work_id="card", caller="events",
                                       recipient="events", executor="design", lineage=[ROOT, "events"])
        self.dispatch("waiting", outer)
        self.dispatch("waiting")
        events = self.packet["events"]
        events.append(dict(op="return", key=deepcopy(self.key), status="done", result="sign",
                           evidence="room", gap=None))
        self.assertEqual(self.dispatch("resume")["key"]["return_to"], "design")
        events[1]["key"]["delegation"]["parent_work_id"] = "other"
        self.dispatch("hold")
        del self.key["delegation"]
        self.dispatch("hold")

    def test_reject_inconsistent_lineage_ownership_and_scope(self):
        for change in (dict(scope="write"), dict(root_work_id="other"), dict(work_id="other"),
                       dict(project_id="elsewhere"), dict(recipient="events"),
                       dict(lineage=[ROOT, "design"]), dict(lineage=[ROOT, "events", "events", "design"]),
                       dict(observed_grant="different"), dict(parent_work_id="first")):
            with self.subTest(change=change):
                packet = deepcopy(self.packet)
                packet["events"][0]["key"]["delegation"].update(change)
                self.dispatch("hold", packet)
        self.packet["versions"]["events"]["loaded"] = "2.0.0"
        self.assertEqual(self.dispatch("hold")["reason"], "stale-version")

    def test_only_explicit_registered_service_may_delegate(self):
        for changes in (dict(role="specialist"), dict(role="coordinator"),
                        dict(aliases=["dotgithubrelease"]), dict(aliases=["grant-radar"]),
                        dict(project="other"), dict(caller="user", return_to="user"),
                        dict(caller="design", return_to="design")):
            packet = deepcopy(self.packet)
            packet["system"]["registry"][1].update(changes)
            self.dispatch("hold", packet)

    def test_packaged_workers_return_to_the_calling_service(self):
        for name, intent, output, version in (
                ("chat-to-project", "analyze-thread", "project-proposal", "2.8.0"),
                ("dot-workflow-builder", "build-workflow", "skill-draft", "2.8.0"),
                ("dot-github-release", "project-release", "pull-request", "1.1.1")):
            packet = deepcopy(self.packet)
            packet["system"]["names"][0] = name
            packet["system"]["registry"][0].update(
                name=name, intent=intent, output=output, scope="global", project=None,
                caller="user", return_to="user", invocation="automatic", implicit=True)
            packet["versions"][name] = dict(approved=version, loaded=version)
            key = packet["events"][0]["key"]
            key.update(child=name, child_version=version, intent=intent, output=output)
            key["delegation"]["executor"] = name
            self.dispatch("waiting", packet)
            packet["events"].append(dict(op="return", key=key, status="done",
                                         result="draft", evidence="checked", gap=None))
            self.assertEqual(self.dispatch("resume", packet)["key"]["return_to"], "design")
            key["delegation"]["caller"] = "chat-to-project"
            self.dispatch("hold", packet)

    def test_generated_worker_checks_current_grant_after_approval(self):
        packet = example(BUILDER / "references/Build.md")
        system = self.packet["system"]
        packet["inventory"]["names"] = system["names"][1:]
        packet["routing"].update(registry=system["registry"][1:], caller="design", return_to="design")
        script = BUILDER / "scripts/build.py"
        draft = self.invoke(script, packet)
        self.assertIn("immediate caller", draft["files"]["workshop-sign/SKILL.md"])
        args = "--approved", draft["revision"], "--check-call"
        ctx = dict(project="studio", intent="prepare-sign", caller="design", return_to="design",
                   invocation="explicit")
        call = dict(data=packet, context=ctx)
        self.assertEqual(self.invoke(script, call, *args)["status"], "hold")
        ctx.update(work_id="first", delegation=dict(self.grant, executor=packet["name"]))
        self.assertEqual(self.invoke(script, call, *args)["return_to"], "design")
        ctx["delegation"]["lineage"] = [ROOT, "design"]
        self.assertEqual(self.invoke(script, call, *args)["status"], "hold")

    def test_release_only_returns_an_anonymous_draft_review(self):
        receipt = example(GITHUB / "references/Checks.md")
        script = GITHUB / "scripts/check.py"
        handoff = {key: self.grant[key] for key in ("caller", "recipient", "work_id", "project_id")}
        handoff["delegation"] = dict(self.grant, executor="dot-github-release")
        receipt.update(handoff=handoff)
        self.assertEqual(self.invoke(script, receipt)["readiness"], "draft_review")
        old = dict(receipt, current_version="1.1.0", loaded_version="1.1.0")
        self.assertEqual(self.invoke(script, old, code=1)["holds"], ["version"])
        for change in (dict(project_id="other"), dict(work_id="other"),
                       dict(recipient=ROOT), dict(delegation=dict(self.grant, scope="write"))):
            denied = dict(receipt, handoff=dict(handoff, **change))
            self.assertEqual(self.invoke(script, denied, code=1)["holds"], ["handoff"])
        receipt["prior_action"] = "verified_repeat"
        self.assertEqual(self.invoke(script, receipt)["readiness"], "repeat")
