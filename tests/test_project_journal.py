"""Exercise private diagnostics on invented categories in temporary storage."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / "skills/chat-to-project"
FIRST = dict(seq=1, version="2.8.0", start="live", stage="intake",
             status="ok", evidence="observed", code="setup")


def row(seq, stage, code, status="ok", evidence="observed", **counts):
    return dict(seq=seq, stage=stage, status=status, evidence=evidence, code=code, **counts)


class JournalCase(unittest.TestCase):
    def setUp(self):
        private = tempfile.TemporaryDirectory()
        self.addCleanup(private.cleanup)
        self.folder = Path(private.name).resolve()

    def invoke(self, action, data=None, directory=None, success=True):
        args = [sys.executable, "-I", "-B", SKILL / "scripts/journal.py", action]
        if directory is not None:
            args.append(directory)
        raw = data if isinstance(data, bytes) else json.dumps(data).encode()
        result = subprocess.run(args, input=raw, cwd=self.folder, capture_output=True, timeout=6)
        self.assertNotIn(b"fictional-marker", result.stdout + result.stderr)
        self.assertNotIn(str(self.folder).encode(), result.stdout + result.stderr)
        self.assertNotIn(b"Traceback", result.stderr)
        if success is None:
            return result.returncode
        if success:
            self.assertEqual(result.returncode, 0, result.stderr)
            return result.stdout.decode()
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(result.stdout)
        return result.stderr.decode()


class Reports(JournalCase):
    def test_source_and_repair_events(self):
        rows = [FIRST, row(2, "discovery", "partial-source", "partial"),
                row(3, "repair", "stale-view", "hold"), row(4, "repair", "retest", "ok")]
        report = self.invoke("summary", rows)
        for code in ("partial-source", "stale-view"):
            self.assertIn(code, report)
        self.assertEqual(list(self.folder.iterdir()), [])

    def test_documented_rows_and_no_write_fallback(self):
        guide = (SKILL / "references/Journal.md").read_text(encoding="utf-8")
        rows = [json.loads(s) for s in re.findall(r"\x60{3}json\n(.*?)\n\x60{3}", guide, re.S)]
        self.assertEqual(rows[0], FIRST)
        self.assertIn("ready 1/2", self.invoke("summary", rows))
        self.assertIn("unsent draft", self.invoke("public", rows))
        self.assertEqual(list(self.folder.iterdir()), [])

    def test_checkpoint_check_at_both_exit_points_and_previous_live_capture(self):
        for file, heading in (("SKILL.md", "## Final response check"),
                              ("references/Chat-to-Project.md", "### 5. Verify and hand over")):
            section = (SKILL / file).read_text().split(heading)[1].split("\n##")[0]
            for term in ("Private checkpoints · unsaved", "no saves", "start late",
                         "Skip only on opt-out", "Never invent earlier events"):
                self.assertIn(term, section)
        self.assertIn("2.4.0", self.invoke("summary", [dict(FIRST, version="2.4.0")]))

    def test_old_or_unknown_versions_always_mark_missing_history(self):
        for version in ("unknown", "2.3.0", "2.4.0", "2.4.1", "2.5.0", "2.6.0", "2.7.0", "2.7.1", "2.8.0"):
            late = dict(FIRST, version=version, start="late", stage="verify", code="readback")
            for action in ("summary", "public"):
                self.assertIn("Late start", self.invoke(action, [late]))
            self.invoke("summary", [dict(late, start="live")], success=False)
        self.invoke("summary", [dict(FIRST, version="2.3.0")], success=False)

    def test_progress_is_not_a_defect_and_simulation_cannot_finish_a_job(self):
        rows = [FIRST, row(2, "result", "draft", ready=1, requested=2)]
        self.assertIn("gap — result", self.invoke("public", rows))
        rows.append(row(3, "result", "draft", evidence="simulated", ready=2, requested=2))
        self.assertIn("gap — result", self.invoke("public", rows))
        rows.append(row(4, "verify", "readback", evidence="readback", ready=2, requested=2))
        self.assertIn("gap — none marked", self.invoke("public", rows))

    def test_findings_and_public_projection(self):
        rows = [FIRST, row(2, "scope", "project"), row(3, "scope", "global"),
                row(4, "scope", "collision", "hold"), row(5, "dispatch", "parent"),
                row(6, "dispatch", "route-mismatch", "failed", "simulated"),
                row(7, "dispatch", "fallback", "recovered"),
                row(8, "result", "independent", "partial", ready=13, requested=41),
                row(9, "correction", "applied"), row(10, "repeat", "duplicate", "failed"),
                row(11, "verify", "readback", "attempt")]
        private = self.invoke("summary", rows)
        for fact in ("ready 13/41", "Unfinished attempts — 1", "hold 1", "failed 2",
                     "recovered 1", "correction 1", "duplicate 1", "route-mismatch 1"):
            self.assertIn(fact, private)
        draft = self.invoke("public", rows)
        for fact in ("unsent draft", "simulated", "duplicate", "route-mismatch", "collision"):
            self.assertIn(fact, draft)
        self.assertNotRegex(draft, r"13|41|seq|project scope|global|parent|fallback|independent")
        rows[1], rows[2] = dict(rows[2], seq=2), dict(rows[1], seq=3)
        self.assertEqual(self.invoke("public", rows), draft)
        rows.append(row(12, "verify", "readback", "ok", "readback"))
        self.assertIn("Unfinished attempts — 0", self.invoke("summary", rows))

    def test_reject_untrusted_fields_and_malformed_input_without_echoing(self):
        for change in (dict(note="fictional-marker"), dict(seq=True), dict(seq=0),
                       dict(version="2.4.2"), dict(start="yesterday"), dict(stage="fictional-marker"),
                       dict(code="project"), dict(status="fictional-marker"), dict(evidence="verified"),
                       dict(ready=2, requested=1), dict(ready=1), dict(requested=True, ready=0)):
            self.invoke("public", [dict(FIRST, **change)], success=False)
        for raw in (b'[]', b'[{"seq":1,"seq":1}]', b'\xff', b' ' * 262145,
                    [FIRST, FIRST], [FIRST, dict(FIRST, seq=2)]):
            self.invoke("summary", raw, success=False)


@unittest.skipUnless(os.name == "posix", "Durable mode requires POSIX directory locks")
class Storage(JournalCase):
    def record(self, event, success=True):
        return self.invoke("record", event, self.folder, success)

    def test_portable_checkpoint_and_isolated_work_items(self):
        self.record(FIRST)
        self.record(row(2, "dispatch", "specialist", "attempt", unit=49))
        self.record(row(3, "dispatch", "specialist", "ok", unit=51))
        raw = (self.folder / "checkpoint.json").read_bytes()
        self.assertEqual(self.invoke("summary", raw), self.invoke("summary", directory=self.folder))
        self.assertIn("Check dispatch · unit 49", self.invoke("summary", raw))
        self.assertNotRegex(self.invoke("public", raw), "unit|49|51")
        self.invoke("summary", raw.replace(b"49", b"48"), success=False)
        self.record(row(4, "dispatch", "specialist", unit=49))
        self.assertIn("Unfinished attempts — 0", self.invoke("summary", directory=self.folder))
        self.record(row(5, "result", "save", unit=True), False)

    def test_resume_retry_and_conflicting_update(self):
        self.record(FIRST)
        current = self.folder / "checkpoint.json"
        self.assertEqual(current.stat().st_mode & 0o777, 0o600)
        before = current.read_bytes()
        self.record(FIRST)
        self.record(dict(FIRST, code="audit"), False)
        self.record(row(3, "dispatch", "builder"), False)
        self.record(row(2, "result", "draft", note="fictional-marker"), False)
        self.record(b'{"seq":1,' + json.dumps(FIRST).encode()[1:], False)
        self.assertEqual(before, current.read_bytes())
        self.record(row(2, "result", "save", "attempt"))
        self.record(row(3, "result", "timeout", "partial", "unknown"))
        self.record(row(4, "verify", "readback", "recovered", "readback"))
        report = self.invoke("summary", directory=self.folder)
        self.assertIn("Next sequence — 5", report)
        self.assertIn("recovered 1", report)
        self.assertIn("timeout", self.invoke("public", directory=self.folder))

    def test_interrupted_snapshot_requires_exact_retry(self):
        self.record(FIRST)
        current, pending = self.folder / "checkpoint.json", self.folder / "checkpoint.pending"
        before = current.read_bytes()
        step = row(2, "dispatch", "builder", "attempt")
        self.record(step)
        after = current.read_bytes()
        current.write_bytes(before)
        pending.touch(mode=0o600)
        pending.write_bytes(after[:-10])
        self.assertIn("Interrupted write", self.invoke("summary", directory=self.folder))
        self.invoke("public", directory=self.folder, success=False)
        self.record(dict(step, code="specialist"), False)
        self.assertEqual(current.read_bytes(), before)
        self.record(step)
        self.assertEqual(current.read_bytes(), after)
        self.assertFalse(pending.exists())

    def test_real_save_stays_open_until_matching_outcome(self):
        self.record(FIRST)
        self.record(row(2, "result", "save", "attempt", unit=1))
        self.record(row(3, "result", "draft", "ok", unit=1))
        self.record(row(4, "result", "save", "ok", "simulated", unit=1))
        self.record(row(5, "result", "save", "ok", "reported", unit=1))
        self.record(row(6, "result", "save", "partial", unit=1))
        self.record(row(7, "result", "save", "attempt", unit=1), False)
        self.assertIn("Unfinished attempts — 1", self.invoke("summary", directory=self.folder))
        self.assertIn("unfinished attempt", self.invoke("public", directory=self.folder))
        self.record(row(7, "result", "save", "recovered", "readback", unit=1))
        self.assertIn("Unfinished attempts — 0", self.invoke("summary", directory=self.folder))

    def test_do_not_resume_unidentifiable_writes(self):
        self.record(FIRST)
        pending = self.folder / "checkpoint.pending"
        pending.touch(mode=0o600)
        for broken in (b"", b'{"sha256":"'):
            pending.write_bytes(broken)
            self.record(row(2, "result", "draft"), False)
            self.assertEqual(pending.read_bytes(), broken)

    def test_corruption_stops_all_operations(self):
        self.record(FIRST)
        current = self.folder / "checkpoint.json"
        altered = current.read_bytes().replace(b"setup", b"audit")
        for data in (altered, b'{"fictional-marker":'):
            current.write_bytes(data)
            self.invoke("summary", directory=self.folder, success=False)
            self.invoke("public", directory=self.folder, success=False)
            self.record(row(2, "scope", "draft"), False)
            self.assertEqual(current.read_bytes(), data)

    def test_concurrent_writers_serialize_and_deduplicate(self):
        self.record(FIRST)
        with ThreadPoolExecutor(max_workers=4) as pool:
            for seq, codes, wins in ((2, ["draft", "approved"], 1), (3, ["project"] * 4, 4)):
                events = [row(seq, "scope", code) for code in codes]
                results = list(pool.map(lambda event: self.record(event, None), events))
                self.assertEqual(results.count(0), wins)
        self.assertIn("Next sequence — 4", self.invoke("summary", directory=self.folder))

    def test_reject_version_control_shared_paths_links_and_unrelated_files(self):
        target = self.folder / "private"
        target.mkdir(mode=0o700)
        link = self.folder / "alias"
        link.symlink_to(target, target_is_directory=True)
        self.invoke("record", FIRST, link, False)
        target.chmod(0o755)
        self.invoke("record", FIRST, target, False)
        target.chmod(0o700)
        original = self.folder / "original"
        original.write_bytes(b"fictional-marker")
        (target / "checkpoint.pending").symlink_to(original)
        self.invoke("record", FIRST, target, False)
        self.assertEqual(original.read_bytes(), b"fictional-marker")
        (target / "checkpoint.pending").unlink()
        self.record(FIRST, False)
        (self.folder / ".git").mkdir()
        self.invoke("record", FIRST, target, False)
        self.assertFalse(list(target.iterdir()))


class Rollup(JournalCase):
    def test_replay_counts_once_and_splits_evidence(self):
        rows = [FIRST, row(2, "dispatch", "route-mismatch", "hold"),
                row(3, "dispatch", "route-mismatch", "hold"),
                row(4, "dispatch", "route-mismatch", "hold", "simulated"),
                row(5, "result", "save", "attempt")]
        packet = dict(coverage="partial", runs={"722": rows}, issues={
            "3": dict(owner="skill", status="open", evidence="reported"),
            "7": dict(owner="project", status="fixed", evidence="readback")})
        result = self.invoke("rollup", packet)
        self.assertEqual(self.invoke("rollup", packet), result)
        self.assertNotIn("722", result)
        self.assertEqual(json.loads(result), dict(coverage="partial", runs_seen=1, late=0,
            pending_attempts=1, signals_by_run={"simulated/route-mismatch": 1,
            "observed/route-mismatch": 1}, cases={"skill/open/reported": 1,
            "project/fixed/readback": 1}))
        self.assertFalse(list(self.folder.iterdir()))

    def test_empty_window_and_unverified_fix(self):
        data = dict(coverage="complete", runs={}, issues={})
        self.assertEqual(json.loads(self.invoke("rollup", data))["coverage"], "unknown")
        data["issues"]["1"] = dict(owner="skill", status="fixed", evidence="simulated")
        self.invoke("rollup", data, success=False)
        self.invoke("rollup", dict(data, notes="fictional-marker"), success=False)
        self.invoke("rollup", b'{"coverage":"complete","runs":{},"issues":{"1":{},"1":{}}}', success=False)
