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
PARTS = ("SKILL.md", "agents/openai.yaml", "references/Build.md", "scripts/build.py")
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
            self.assertCountEqual(re.findall(r"\]\(([^)]+)\)", entry), PARTS[2:])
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

    def invoke(self, packet, *, export=False, valid=True):
        raw = packet if isinstance(packet, bytes) else json.dumps(packet).encode()
        args = [sys.executable, "-I", "-B", "scripts/build.py"]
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
        self.assertEqual(result, dict(status="draft", matching_jobs=2, inventory="checked"))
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

    def test_mixed_request_keeps_independent_output_when_input_is_missing(self):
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
        files = self.invoke(self.packet)["files"]
        data = self.invoke(self.packet, export=True)
        self.assertEqual(data, self.invoke(self.packet, export=True))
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
        self.assertEqual(self.invoke(packet), self.invoke(self.packet))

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
        self.assertEqual(self.invoke(self.packet), baseline)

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
            data = self.invoke(dict(self.packet, name=name), export=True)
            with ZipFile(BytesIO(data)) as package:
                entry = package.read(name + "/SKILL.md").decode()
                field = entry.splitlines()[1].removeprefix("name: ")
                self.assertEqual(json.loads(field), name)

    def test_reject_reserved_and_unsafe_names(self):
        for name in (NAME, "chat-to-project", "skill-creator", "skill-installer",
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
