"""Exercise three packaged CLIs with fictional data. No host or live Controller."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
RELEASE = json.loads((ROOT / "chat-to-project/release.json").read_bytes())
BUILDER, REVIEWER = RELEASE["companion"], RELEASE["github_release"]
ANALYZE, BUILD, REVIEW = RELEASE["name"], BUILDER["name"], REVIEWER["name"]
MANAGER = "dot-project-controller"


class ProjectIntegration(unittest.TestCase):
    def cli(self, name, script, packet, code=0, args=()):
        # Only fixed script names from this test. Never execute a route or a return label.
        run = subprocess.run([sys.executable, "-I", "-B", "scripts/" + script, *args],
                             cwd=self.root / name, input=json.dumps(packet).encode(),
                             capture_output=True, timeout=5)
        self.assertEqual((run.returncode, run.stderr), (code, b""), run.stdout)
        return json.loads(run.stdout)

    def package(self, record):
        name = record["name"]
        self.assertEqual(record["archive"], name + ".zip")
        self.assertEqual(record["skill"], "skills/" + name)
        raw = (ROOT / record["archive"]).read_bytes()
        self.assertEqual(sha256(raw).hexdigest(), record["archive_sha256"])
        with ZipFile(BytesIO(raw)) as archive:
            hashes = record["files_sha256"]
            self.assertCountEqual(archive.namelist(), hashes)
            for path in hashes:
                self.assertRegex(path, rf"^{name}/(?:(?:scripts|references|agents)/)?[\w-]+\.\w+\Z")
                data = archive.read(path)
                self.assertEqual(sha256(data).hexdigest(), hashes[path])
                target = self.root / path
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open("xb") as file:
                    file.write(data)
        launcher = (self.root / name / "agents/openai.yaml").read_text("utf-8")
        flags = [line for line in launcher.splitlines() if "allow_implicit_invocation:" in line]
        self.assertEqual(len(flags), 1)
        self.assertIn(flags[0], ("  allow_implicit_invocation: true", "  allow_implicit_invocation: false"))
        self.implicit[name] = flags[0].endswith("true")
        if name != ANALYZE:
            self.assertTrue(self.implicit[name])
        receipt = self.cli(name, "preflight.py", RELEASE)
        self.assertEqual(receipt, dict(package=name, comparison="workflow-match",
                                       local=record["version"], reference=record["version"],
                                       checked=len(hashes) - 1, activation_proven=False))
        return dict(approved=record["version"], loaded=receipt["local"])

    def prepare(self, include_review=True):
        self.assertEqual((ANALYZE, BUILD, REVIEW),
                         ("chat-to-project", "dot-workflow-builder", "dot-github-release"))
        self.assertEqual(REVIEWER["version"], "1.1.1")
        self.assertEqual(BUILDER["version"], RELEASE["version"])
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.implicit = {}
        packages = [RELEASE, BUILDER] + ([REVIEWER] if include_review else [])
        versions = {row["name"]: self.package(row) for row in packages}
        versions[MANAGER] = dict(approved="0.0.1", loaded="0.0.1")  # Fictional test harness only.
        job = dict(job="workshop", project="studio", manager=MANAGER)
        binding = dict(job, manager_version=versions[MANAGER]["loaded"], return_to=MANAGER)
        self.analyze = dict(binding, call="first", child=ANALYZE, child_version=RELEASE["version"],
                            intent="analyze-thread", output="project-proposal", resume="inspect-proposal")
        self.build = dict(binding, call="second", child=BUILD, child_version=BUILDER["version"],
                          intent="build-workflow", output="skill-draft", resume="inspect-draft")
        self.review = dict(binding, call="third", child=REVIEW, child_version=REVIEWER["version"],
                           intent="project-release", output="pull-request", resume="inspect-review")
        routes = [dict(name=k["child"], intent=k["intent"], output=k["output"], aliases=[],
                       role="specialist", scope="global", project=None, caller="user",
                       return_to="user", implicit=self.implicit[k["child"]],
                       invocation="automatic" if self.implicit[k["child"]] else "explicit")
                  for k in (self.analyze, self.build, self.review) if k["child"] in versions]
        system = dict(coverage="checked", names=[r["name"] for r in routes], registry=routes)
        self.packet = dict(job, system=system, versions=versions, direct=None, events=[])

    def example(self, name, guide, index=0):
        doc = (self.root / name / "references" / guide).read_text("utf-8")
        return json.loads(doc.split("```json\n")[index + 1].split("\n```")[0])

    def dispatch(self, event, expected):
        self.packet["events"].append(event)
        self.assertEqual(self.cli(BUILD, "dispatch.py", self.packet), expected)

    def reserve(self, key):
        self.dispatch(dict(op="call", key=key), dict(status="waiting", key=key))

    def resume(self, key, outcome, result, evidence, gap=None):
        fields = dict(key=key, result=result, evidence=evidence, gap=gap)
        self.dispatch(dict(fields, op="return", status=outcome),
                      dict(fields, status="resume", outcome=outcome))

    def check_observation(self, key, artifact):
        worker = key["child"]
        versions = self.packet["versions"][worker]
        job = dict(project_id=key["project"], work_id=key["job"] + "-" + key["call"],
                   event_id=key["call"], run_id="sample", source_revision="first",
                   owner="club", caller=MANAGER, recipient=MANAGER, executor=worker,
                   version=key["child_version"], scope="draft", expected_output=key["output"],
                   acceptance_test=key["resume"], intake_id=None)
        proof = sha256(json.dumps(artifact, sort_keys=True).encode()).hexdigest()
        row = dict(assignment=job, status="DRAFT", result=key["output"], evidence=[proof],
                   effects=[], blockers=[], next_action=key["resume"])
        packet = dict(assignment=job, name=worker, required_version=versions["approved"],
                      loaded_version=versions["loaded"], observation=row)
        receipt = self.cli(ANALYZE, "bridge.py", packet, args=("--specialist",))
        self.assertEqual((receipt["status"], receipt["effects"]), ("MATCH", []))

    def test_three_local_returns_to_one_fictional_controller(self):
        self.prepare()
        self.reserve(self.analyze)
        packet = self.example(ANALYZE, "Controller.md")
        packet["current"].update(project_id="studio", owner="club", source_revision="first")
        packet["assignment"].update(project_id="studio", owner="club", work_id="workshop-first",
                                    source_revision="first", expected_output="changes",
                                    intake_id=None, run_id="sample", event_id="first",
                                    acceptance_test="inspect-proposal")
        case = self.example(ANALYZE, "Intake.md", 2)
        case["audit"] = self.example(ANALYZE, "Intake.md", 1)
        case["audit"]["plan"] = self.example(ANALYZE, "Intake.md")
        packet["case"] = case
        returned = self.cli(ANALYZE, "bridge.py", packet)
        self.assertEqual((returned["status"], returned["effects"]), ("DRAFT", []))
        self.assertEqual(returned["result"]["plan"]["drafts"], {"class": ["outline", "survey"]})
        pair = dict(packet=packet, returned=returned)
        self.assertEqual(self.cli(ANALYZE, "bridge.py", pair, args=("--verify",))["status"], "MATCH")
        for index, action in enumerate((self.build["output"], "local-python")):
            advice = self.cli(ANALYZE, "route.py", self.example(ANALYZE, "Scope.md", index))
            self.assertEqual(advice, dict(action=action, blockers=[], advisory_only=True))
        self.resume(self.analyze, "done", "scope-advice", "advice-checked")

        self.reserve(self.build)
        case = self.example(BUILD, "Build.md")
        # Use the same verified inventory for both the reservation and the preview.
        case["inventory"]["names"] = self.packet["system"]["names"]
        case["routing"]["registry"] = self.packet["system"]["registry"]
        draft = self.cli(BUILD, "build.py", case)
        self.assertEqual((draft["status"], draft["matching_jobs"]), ("draft", 2))
        self.assertIs(draft["approved"], False)
        self.assertEqual(draft["route"], dict(scope="project", project=self.build["project"],
                                              intent="prepare-sign", output="workshop-sign",
                                              caller=MANAGER, return_to=MANAGER,
                                              invocation="explicit", portable=False))
        files = draft["files"]
        self.assertEqual(len(files), 3)
        self.assertIn("Unapproved preview", files["workshop-sign/SKILL.md"])
        self.assertIn("allow_implicit_invocation: false", files["workshop-sign/agents/openai.yaml"])
        self.assertIn("Weaving at noon in Oak Hall.", files["workshop-sign/references/checks.md"])
        self.check_observation(self.build, draft)
        self.resume(self.build, "done", draft["route"]["output"], "preview-checked")

        self.reserve(self.review)
        review = self.cli(REVIEW, "check.py", self.example(REVIEW, "Checks.md"))
        self.assertEqual(review, dict(readiness="public_review", holds=[],
                                      next_action="Review the proposed PR."))
        self.check_observation(self.review, review)
        self.resume(self.review, "done", review["readiness"].replace("_", "-"), "receipt-checked")

    def test_proposal_cannot_become_a_manager(self):
        self.prepare()
        self.reserve(self.analyze)
        self.resume(self.analyze, "done", "scope-advice", "advice-checked")
        foreign = dict(self.build, manager=ANALYZE, return_to=ANALYZE,
                       manager_version=RELEASE["version"])
        self.dispatch(dict(op="call", key=foreign), dict(status="hold", reason="foreign-job"))

    def test_missing_specialist_cannot_be_reserved(self):
        self.prepare(include_review=False)
        self.dispatch(dict(op="call", key=self.review), dict(status="hold", reason="route-mismatch"))

    def test_unknown_effect_blocks_unverified_return(self):
        self.prepare()
        self.reserve(self.build)
        self.dispatch(dict(op="timeout", key=self.build), dict(status="reconcile", key=self.build))
        self.dispatch(dict(op="return", key=self.build, status="done", result="workshop-sign",
                           evidence="unverified", gap=None),
                      dict(status="hold", reason="reconcile-first"))

    def test_unknown_return_key_does_not_resume(self):
        self.prepare()
        self.reserve(self.review)
        self.dispatch(dict(op="return", key=dict(self.review, call="unknown"), status="done",
                           result="public-review", evidence="unverified", gap=None),
                      dict(status="hold", reason="unmatched-call"))

    def test_failed_check_resumes_with_gap_only(self):
        self.prepare()
        self.reserve(self.review)
        case = dict(self.example(REVIEW, "Checks.md"), tests_passed=False)
        review = self.cli(REVIEW, "check.py", case, code=1)
        self.assertEqual((review["readiness"], review["holds"]), ("hold", ["tests_passed"]))
        self.resume(self.review, "blocked", None, "review-held", gap="tests-failed")

    def test_beacon_service_call_into_unpacked_analyst(self):
        import runpy
        self.prepare()
        demo = runpy.run_path(str(ROOT/"controller/example.py"))
        request = demo["batch"]()
        request["jobs"] = {
            "shop": dict(parent="order", executor="treasures", output="summary",
                         source="batch", test="facts", needs=[]),
            "plan": dict(parent="shop", executor=ANALYZE, output="pilot",
                         source="seed-case", test="gap", needs=[])}
        s = demo["fixture"](request)
        s["policy"]["roles"][ANALYZE].update(version=RELEASE["version"], loaded=RELEASE["version"])
        packet = demo["pulse"](s)["ready"][0]
        route = demo["core"]["delegation"](packet, request, s["policy"]["grants"]["plan"]["id"])
        fields = "project_id work_id event_id run_id source_revision owner caller recipient executor version scope expected_output acceptance_test"
        job = {k: packet[k] for k in fields.split()}
        job.update(delegation=route, intake_id="seed")
        current = {k: job[k] for k in "project_id owner source_revision version caller recipient delegation".split()}
        current.update(coverage="checked")
        guide = self.root/ANALYZE/"references/Pilot.md"
        case = json.loads(guide.read_text().split("```json\n")[1].split("\n```")[0])
        payload = dict(assignment=job, current=current, trigger="manual", receipts=[], case=case)
        result = self.cli(ANALYZE, "bridge.py", payload)
        self.assertEqual(result["status"], "DRAFT")
        self.assertEqual(result["recipient"], "treasures")
        pair = dict(packet=payload, returned=result)
        self.assertEqual(self.cli(ANALYZE, "bridge.py", pair, args=("--verify",))["status"], "MATCH")
        result["recipient"] = "other-service"
        self.assertEqual(self.cli(ANALYZE, "bridge.py", pair, args=("--verify",))["status"], "HOLD")
