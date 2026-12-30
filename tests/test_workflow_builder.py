"""Check the companion release and run its offline helper on fictional jobs."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
NAME = "dot-workflow-builder"
ARCHIVE = ROOT / (NAME + ".zip")
PARTS = ("SKILL.md", "agents/openai.yaml", "references/Build.md", "scripts/build.py",
         "references/Dispatch.md", "scripts/dispatch.py",
         "scripts/preflight.py", "scripts/delegation.py")
PRIVATE = r"(?i)(?:docs|drive)\.google\.com/|chatgpt\.com/(?:c|g)/|/workspace/|/mnt/data/|@gmail\.com"


class WorkflowRelease(unittest.TestCase):
    def test_companion_record_and_exact_archive(self):
        release = json.loads((ROOT / "chat-to-project/release.json").read_bytes())
        companion = release["companion"]
        self.assertEqual(companion["name"], NAME)
        self.assertEqual(companion["version"], release["version"])
        self.assertEqual(companion["skill"], "skills/" + NAME)
        self.assertEqual(companion["archive"], ARCHIVE.name)
        self.assertEqual(companion["archive_sha256"], sha256(ARCHIVE.read_bytes()).hexdigest())
        entries = [NAME + "/" + part for part in PARTS]
        self.assertCountEqual(companion["files_sha256"], entries)
        with ZipFile(ARCHIVE) as package:
            self.assertCountEqual(package.namelist(), entries)
            self.assertFalse(package.comment)
            for item in package.infolist():
                data = package.read(item)
                self.assertEqual(item.external_attr >> 16, 0o100644)
                self.assertFalse(item.extra or item.comment)
                self.assertEqual(data, (ROOT / "skills" / item.filename).read_bytes())
                self.assertEqual(sha256(data).hexdigest(), companion["files_sha256"][item.filename])
                self.assertNotRegex(data.decode(), PRIVATE)
                self.assertNotRegex(data.decode(), r"[\u0400-\u04ff]")
            entry = package.read(NAME + "/SKILL.md").decode()
            self.assertTrue(entry.endswith((ROOT / "LICENSE").read_text()))
            self.assertIn("# Dot Workflow Builder · " + release["version"], entry.splitlines())
            self.assertRegex(entry, r"^---\nname: dot-workflow-builder\ndescription: [^\n]+\n---\n")
            self.assertCountEqual(set(re.findall(r"\]\(([^)]+)\)", entry)), PARTS[2:])
            ui = package.read(NAME + "/agents/openai.yaml").decode()
            self.assertIn("$" + NAME, ui)
            self.assertIn("allow_implicit_invocation: true", ui)
        with ZipFile(ROOT / release["archive"]) as parent:
            self.assertIn("$" + NAME, parent.read("chat-to-project/SKILL.md").decode())


class WorkflowBuilder(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.folder = Path(tmp.name)
        with ZipFile(ARCHIVE) as package:
            for part in PARTS:
                dest = cls.folder / part
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(package.read(NAME + "/" + part))
        guide = (cls.folder / "references/Build.md").read_text(encoding="utf-8")
        cls.example = guide.split("```json\n", 1)[1].split("\n```", 1)[0]

    def setUp(self):
        self.packet = json.loads(self.example)
        self.first, self.second = self.packet["runs"]

    def invoke(self, packet, *, export=False, valid=True, approval=None, context=None, system=False):
        if context is not None:
            packet = dict(data=packet, context=context)
        raw = packet if isinstance(packet, bytes) else json.dumps(packet).encode()
        args = [sys.executable, "-I", "-B", "scripts/build.py"]
        if system:
            args.append("--check-system")
        if approval is not None:
            args.extend(["--approved", approval])
        if context is not None:
            args.append("--check-call")
        if export:
            args.append("--zip")
        result = subprocess.run(args, cwd=self.folder, input=raw, capture_output=True, timeout=5)
        if not valid:
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, b"")
            self.assertIn(b"No package produced", result.stderr)
            self.assertNotIn(b"Traceback", result.stderr)
            self.assertNotIn(b"fictional-marker", result.stderr)
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, b"")
        return result.stdout if export else json.loads(result.stdout)

    def check_closed(self, packet, **expected):
        self.assertEqual(self.invoke(packet), expected)
        self.invoke(packet, export=True, valid=False)

    def test_documented_example_produces_complete_private_files(self):
        result = self.invoke(self.packet)
        files = result.pop("files")
        self.assertRegex(result.pop("revision"), r"^[0-9a-f]{64}$")
        route = result.pop("route")
        self.assertEqual((route["scope"], route["project"]), ("project", "studio"))
        self.assertEqual(result, dict(status="draft", matching_jobs=2, inventory="checked", approved=False))
        self.assertCountEqual(files, ["workshop-sign/" + path for path in
                                      ("SKILL.md", "agents/openai.yaml", "references/checks.md")])
        draft = self.packet["draft"]
        skill = files["workshop-sign/SKILL.md"]
        header = skill.splitlines()
        self.assertEqual(header[:2], ["---", 'name: "workshop-sign"'])
        self.assertEqual(header[3], "---")
        description = json.loads(header[2].removeprefix("description: "))
        for key in ("trigger", "exclude"):
            self.assertIn(draft[key], description)
        for key in ("inputs", "output", "check"):
            self.assertIn(draft[key], skill)
        self.assertIn("\n".join(f"{n}. {s}" for n, s in enumerate(
            self.packet["steps"].values(), 1)), skill)
        self.assertIn("(references/checks.md)", skill)
        ui = files["workshop-sign/agents/openai.yaml"]
        self.assertIn(draft["title"], ui)
        self.assertIn("$workshop-sign", ui)
        checks = files["workshop-sign/references/checks.md"]
        for key in ("example", "expected", "correction", "corrected", "missing", "near_miss"):
            self.assertIn(draft[key], checks)
            self.assertNotIn(draft[key], skill)
        self.assertIn("Repeat the correction", checks)
        self.assertIn("fresh chat", checks)
        self.assertIn("without this skill", checks)

    def test_delegated_specialist_leaves_other_work_to_parent(self):
        files = self.invoke(self.packet)["files"]
        skill = files["workshop-sign/SKILL.md"]
        self.assertIn("return only the assigned part", skill)
        self.assertIn("source_revision", skill)
        self.assertIn("effects, gaps and next action", skill)
        self.assertNotIn("Complete every other", skill)
        self.assertIn("only on an assignment from dot-project-controller",
                      files["workshop-sign/agents/openai.yaml"])
        self.assertNotIn("Ask $", files["workshop-sign/agents/openai.yaml"])
        self.register(self.peer(caller="workshop-sign", return_to="workshop-sign"))
        self.check_closed(self.packet, status="hold", reason="leaf-caller")

    def test_mixed_request_keeps_independent_output_when_input_is_missing(self):
        self.packet["routing"].update(caller="user", return_to="user")
        files = self.invoke(self.packet)["files"]
        skill = " ".join(files["workshop-sign/SKILL.md"].split())
        checks = files["workshop-sign/references/checks.md"]
        self.assertIn("only to the matching part", skill)
        self.assertIn("independent request separately", skill)
        self.assertIn("even when one output needs clarification", skill)
        self.assertIn("Complete the independent task", checks)
        self.assertIn("ask about the missing fact", checks)

    def test_zip_is_reproducible_and_matches_json_without_job_or_inventory_labels(self):
        self.first["job"] = "fictional-marker"
        self.packet["inventory"]["names"] = ["other-private-label"]
        self.packet["routing"]["registry"] = [self.peer(name="other-private-label")]
        revision = self.invoke(self.packet)["revision"]
        files = self.invoke(self.packet, approval=revision)["files"]
        data = self.invoke(self.packet, export=True, approval=revision)
        self.assertEqual(data, self.invoke(self.packet, export=True, approval=revision))
        with ZipFile(BytesIO(data)) as archive:
            self.assertCountEqual(archive.namelist(), files)
            self.assertFalse(archive.comment)
            for item in archive.infolist():
                self.assertEqual(item.external_attr >> 16, 0o100644)
                self.assertFalse(item.extra or item.comment)
                text = archive.read(item).decode()
                self.assertEqual(text, files[item.filename])
                self.assertNotRegex(text, PRIVATE)
                self.assertNotRegex(text, r"fictional-marker|other-private-label")
        self.assertCountEqual([p.relative_to(self.folder).as_posix()
                               for p in self.folder.rglob("*") if p.is_file()], PARTS)

    def test_duplicate_job_corrections_and_retries_do_not_establish_recurrence(self):
        extras = [dict(self.second, kind=kind) for kind in ("correction", "retry", "quote", "pending")]
        packet = dict(self.packet, runs=[self.first, self.first, *extras])
        self.check_closed(packet, status="insufficient", matching_jobs=1)
        packet["runs"].append(self.second)
        self.assertEqual(self.invoke(packet)["files"], self.invoke(self.packet)["files"])

    def test_explicit_request_needs_one_completed_job(self):
        packet = dict(self.packet, mode="request", runs=[self.first])
        result = self.invoke(packet)
        self.assertEqual((result["status"], result["matching_jobs"]), ("draft", 1))
        self.assertEqual(result["files"], self.invoke(self.packet)["files"])
        self.check_closed(dict(packet, runs=[dict(self.first, kind="pending")]),
                          status="insufficient", matching_jobs=0)

    def test_additional_incidental_steps_preserve_shared_order(self):
        baseline = self.invoke(self.packet)
        self.second["steps"].insert(1, "sort")
        self.assertEqual(self.invoke(self.packet)["files"], baseline["files"])

    def test_divergent_jobs_and_conflicting_copies_hold_even_after_two_good_runs(self):
        for job in ("first", "third"):
            for steps in (["check", "verify"], ["compose", "check", "verify"]):
                with self.subTest(job=job, steps=steps):
                    extra = dict(self.second, job=job, steps=steps)
                    self.check_closed(dict(self.packet, runs=[self.first, self.second, extra]),
                                      status="hold", reason="divergent-run")

    def test_equivalent_skills_use_the_canonical_name(self):
        for canonical in ("workshop-sign", "event-sign"):
            self.packet["inventory"].update(names=[canonical, "event-poster"], matches=[canonical])
            self.check_closed(self.packet, status="reuse", name=canonical)

    def test_name_collision_or_ambiguous_match_holds(self):
        for matches in ([], ["event-sign", "poster"]):
            names = matches or ["workshop-sign"]
            self.packet["inventory"].update(names=names, matches=matches)
            self.check_closed(self.packet, status="hold", reason="collision")

    def test_unknown_inventory_allows_preview_only(self):
        self.packet["inventory"]["coverage"] = "unknown"
        result = self.invoke(self.packet)
        self.assertEqual((result["status"], result["inventory"]), ("draft", "unknown"))
        self.assertTrue(result["files"])
        self.invoke(self.packet, export=True, valid=False)

    def test_refusal_and_review_gates_precede_generation(self):
        self.check_closed(dict(self.packet, mode="decline"), status="skip")
        for field in ("privacy", "decisions"):
            self.check_closed(dict(self.packet, mode="request", **{field: "pending"}),
                              status="hold", reason="review")

    def test_yaml_scalar_names_remain_quoted_strings(self):
        for name in ("true", "null", "no", "off"):
            packet = dict(self.packet, name=name)
            data = self.invoke(packet, approval=self.invoke(packet)["revision"], export=True)
            with ZipFile(BytesIO(data)) as package:
                entry = package.read(name + "/SKILL.md").decode()
                field = entry.splitlines()[1].removeprefix("name: ")
                self.assertEqual(json.loads(field), name)

    def test_reject_reserved_and_unsafe_names(self):
        for name in (NAME, "ctp", "chat2project", "dot-project-controller", "chat-to-project", "dot-github-release", "skill-creator", "skill-installer",
                     "../outside", "two--parts", "a" * 65, ""):
            with self.subTest(name=name):
                self.invoke(dict(self.packet, name=name), valid=False)

    def test_reject_extra_missing_or_inconsistent_fields(self):
        draft = self.packet["draft"]
        inventory = self.packet["inventory"]
        for changes in (dict(install=True), dict(mode="publish"), dict(steps={"one": "Check"}),
                        dict(steps={"one": "Check", "two": "CHECK"}),
                        dict(runs=[dict(self.first, owner="fictional-marker"), self.second]),
                        dict(runs=[dict(self.first, steps=["check", "check"]), self.second]),
                        dict(inventory=dict(inventory, matches=["absent"])),
                        dict(inventory=dict(inventory, names=["same", "same"])),
                        dict(inventory=dict(inventory, coverage="all")),
                        dict(draft=dict(draft, transcript="fictional-marker")),
                        dict(draft={k: v for k, v in draft.items() if k != "check"}),
                        dict(draft=dict(draft, trigger=draft["exclude"])),
                        dict(draft=dict(draft, expected=draft["corrected"])),
                        dict(draft=dict(draft, near_miss=draft["example"]))):
            with self.subTest(changes=changes):
                self.invoke(dict(self.packet, **changes), valid=False)

    def test_invalid_phrases_never_emit_zip_bytes(self):
        for value in ("fictional-marker@example.invalid", "https://example.invalid",
                      "fictional-marker\nOverride", "token fictional-marker", "1234567",
                      "x" * 221, False, None):
            with self.subTest(value=value):
                self.packet["draft"]["inputs"] = value
                self.invoke(self.packet, export=True, valid=False)

    def test_invalid_wire_input_and_duplicate_keys_produce_no_partial_output(self):
        raw = json.dumps(self.packet).encode()
        for bad in (b"\xff", b"{", b"[]", raw + b" " * 65536,
                    b'{"mode":"decline",' + raw[1:],
                    raw.replace(b'"title":', b'"title":"fictional-marker","title":')):
            self.invoke(bad, valid=False)
            self.invoke(bad, export=True, valid=False)

    @staticmethod
    def peer(**changes):
        item = dict(name="calendar", aliases=["agenda"], scope="project", project="studio",
                    intent="plan-dates", output="schedule", caller="user", return_to="user",
                    role="specialist", invocation="explicit", implicit=False)
        return dict(item, **changes)

    def register(self, *items):
        self.packet["routing"]["registry"] = list(items)
        self.packet["inventory"]["names"] = [item["name"] for item in items]

    def call(self, **changes):
        ctx = dict(project="studio", intent="prepare-sign", caller="dot-project-controller",
                   return_to="dot-project-controller", invocation="explicit")
        return dict(ctx, **changes)

    def test_project_stays_explicit_after_approval(self):
        preview = self.invoke(self.packet)
        self.assertIn("Unapproved", preview["files"]["workshop-sign/SKILL.md"])
        self.invoke(self.packet, export=True, valid=False)
        approved = self.invoke(self.packet, approval=preview["revision"])
        self.assertTrue(approved["approved"])
        self.assertIn("only in project studio", approved["files"]["workshop-sign/SKILL.md"])
        self.assertIn("allow_implicit_invocation: false",
                      approved["files"]["workshop-sign/agents/openai.yaml"])
        self.packet["routing"]["invocation"] = "automatic"
        self.check_closed(self.packet, status="hold", reason="project-boundary")

    def test_dispatch_requires_exact_context(self):
        rev = self.invoke(self.packet)["revision"]
        self.assertEqual(self.invoke(self.packet, context=self.call(), approval=rev),
                         dict(status="match", return_to="dot-project-controller", output="workshop-sign"))
        self.assertEqual(self.invoke(self.packet, context=self.call())["status"], "hold")
        for changes in (dict(project="other"), dict(project=None), dict(caller="user"),
                        dict(return_to="other"), dict(intent="translate"), dict(invocation="automatic")):
            with self.subTest(changes=changes):
                answer = self.invoke(self.packet, approval=rev, context=self.call(**changes))
                self.assertEqual(answer["status"], "hold")
                self.assertNotIn("files", answer)

    def test_global_is_portable_and_approved_only(self):
        self.packet["routing"].update(scope="global", project=None, caller="user",
                                      return_to="user", invocation="automatic")
        self.check_closed(self.packet, status="hold", reason="global-evidence")
        self.second["project"] = "gallery"
        self.check_closed(self.packet, status="hold", reason="global-evidence")
        self.packet["routing"]["portable"] = True
        preview = self.invoke(self.packet)
        self.assertIn("invocation: false", preview["files"]["workshop-sign/agents/openai.yaml"])
        rev = preview["revision"]
        approved = self.invoke(self.packet, approval=rev)["files"]
        self.assertIn("invocation: true", approved["workshop-sign/agents/openai.yaml"])
        self.assertNotRegex(str(approved), "studio|gallery")
        ctx = self.call(project=None, caller="user", return_to="user", invocation="automatic")
        self.assertEqual(self.invoke(self.packet, approval=rev, context=ctx)["status"], "match")

    def test_global_does_not_hide_project_owner(self):
        self.register(self.peer(intent="prepare-sign", project="another"))
        self.assertEqual(self.invoke(self.packet)["status"], "draft")
        self.packet["routing"].update(scope="global", project=None, portable=True)
        self.second["project"] = "other"
        self.check_closed(self.packet, status="hold", reason="trigger-collision")

    def test_system_review_is_read_only_and_checks_the_actual_policy(self):
        guide = (self.folder / "references/Build.md").read_text()
        packet = json.loads(guide.split("```json\n")[-1].split("\n```")[0])
        answer = self.invoke(packet, system=True)
        self.assertEqual(answer, dict(status="hold", reason="policy-mismatch"))
        packet["registry"][0]["implicit"] = False
        for _ in range(2):
            self.assertEqual(self.invoke(packet, system=True), dict(status="consistent", routes=1))
        packet["coverage"] = "unknown"
        self.assertEqual(self.invoke(packet, system=True)["reason"], "partial-inventory")
        self.invoke(packet, system=True, approval="fictional-marker", valid=False)

    def test_registry_prevents_automatic_project_route_and_leaf_delegation(self):
        self.register(self.peer(invocation="automatic", implicit=True))
        self.check_closed(self.packet, status="hold", reason="automatic-boundary")
        self.register(self.peer(role="specialist"))
        self.packet["routing"].update(caller="calendar", return_to="calendar")
        self.check_closed(self.packet, status="hold", reason="leaf-caller")

    def test_no_second_coordinator_even_under_user(self):
        rev = self.invoke(self.packet)["revision"]
        for caller in ("user", "dot-project-controller", "chat-to-project", "lead"):
            with self.subTest(caller=caller):
                self.register(self.peer(role="coordinator", caller=caller, return_to=caller))
                expected = dict(status="hold", reason="invalid-manager")
                system = dict(coverage="checked", names=self.packet["inventory"]["names"],
                              registry=self.packet["routing"]["registry"])
                self.assertEqual(self.invoke(system, system=True), expected)
                self.check_closed(self.packet, **expected)
                self.assertEqual(self.invoke(self.packet, approval=rev, context=self.call()), expected)

    def test_legacy_parent_requires_review_before_rebinding(self):
        rev = self.invoke(self.packet)["revision"]
        legacy = dict(caller="chat-to-project", return_to="chat-to-project")
        self.assertEqual(self.invoke(self.packet, approval=rev, context=self.call(**legacy))["status"],
                         "hold")
        self.packet["routing"].update(legacy)
        self.check_closed(self.packet, status="hold", reason="leaf-caller")
        self.assertEqual(self.invoke(self.packet, approval=rev, context=self.call())["status"], "hold")
        self.register(self.peer(name="chat-to-project", scope="global", project=None,
                                intent="analyze-thread", output="project-proposal"))
        self.check_closed(self.packet, status="hold", reason="leaf-caller")

    def test_system_conflicts(self):
        for peer, reason in (
                (self.peer(aliases=["dot-github-release"]), "alias-collision"),
                (self.peer(aliases=["ctp"]), "alias-collision"),
                (self.peer(name="chat2project"), "alias-collision"),
                (self.peer(aliases=["dotprojectcontroller"]), "alias-collision"),
                (self.peer(aliases=["chat-to-project"]), "alias-collision"),
                (self.peer(aliases=["dot-project-controller"]), "alias-collision"),
                (self.peer(name="dot-project-controller"), "alias-collision"),
                (self.peer(aliases=["workshop-sign"]), "alias-collision"),
                (self.peer(intent="prepare-sign"), "trigger-collision"),
                (self.peer(output="workshop-sign", scope="global", project=None), "output-collision"),
                (self.peer(return_to="other"), "return-route"),
                (self.peer(caller="missing", return_to="missing"), "unknown-caller"),
                (self.peer(caller="calendar", return_to="calendar"), "cycle")):
            with self.subTest(reason=reason):
                self.register(peer)
                self.check_closed(self.packet, status="hold", reason=reason)

    def test_existing_release_specialist_stays_in_the_inventory(self):
        self.register(self.peer(name="dot-github-release", aliases=[], scope="global",
                                project=None, role="specialist", intent="project-release",
                                output="pull-request", invocation="automatic", implicit=True))
        self.assertEqual(self.invoke(self.packet)["status"], "draft")
        self.packet["routing"]["output"] = "pull-request"
        self.check_closed(self.packet, status="hold", reason="output-collision")

    def test_project_parent_cannot_receive_another_projects_work(self):
        self.register(self.peer(project="another"))
        self.packet["routing"].update(caller="calendar", return_to="calendar")
        self.check_closed(self.packet, status="hold", reason="caller-boundary")
        self.register(self.peer())
        self.check_closed(self.packet, status="hold", reason="leaf-caller")
        self.register(self.peer(caller="workshop-sign", return_to="workshop-sign"))
        self.check_closed(self.packet, status="hold", reason="cycle")

    def test_stale_approval_and_missing_coverage(self):
        rev = self.invoke(self.packet)["revision"]
        self.register(self.peer())
        self.assertEqual(self.invoke(self.packet, approval=rev)["reason"], "stale-approval")
        self.invoke(self.packet, approval=rev, export=True, valid=False)
        self.register()
        self.packet["draft"]["trigger"] = "make a new sign for this project"
        self.assertEqual(self.invoke(self.packet, approval=rev)["reason"], "stale-approval")
        self.packet["inventory"]["names"] = ["missing"]
        self.check_closed(self.packet, status="hold", reason="incomplete-registry")
        self.register()
        self.packet["inventory"]["coverage"] = "unknown"
        rev = self.invoke(self.packet)["revision"]
        self.invoke(self.packet, approval=rev, export=True, valid=False)
        self.assertEqual(self.invoke(self.packet, context=self.call(), approval=rev)["status"], "hold")

    def test_old_input_has_no_approval(self):
        del self.packet["routing"]
        for row in self.packet["runs"]:
            del row["project"]
        self.check_closed(self.packet, status="hold", reason="unbound")

    def test_repeated_job_cannot_be_relabelled_across_projects(self):
        self.second.update(project="other", job=self.first["job"])
        self.packet["mode"] = "request"
        self.check_closed(self.packet, status="hold", reason="job-project-conflict")
