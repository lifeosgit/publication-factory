"""Exercise the offline scope, capability and finish checks using fictional state."""
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

PACKAGE = Path(__file__).resolve().parents[1] / "skills/chat-to-project"
SCOPE = dict(mode="scope", outcome="one", inventory="clear", ongoing=False,
             distinct_context=False, jobs=1, isolated_check=False, agent_ready=False)
TOOLS = dict(mode="capability", native=False, python=False, connector="absent",
             gap=True, directory=True)
DONE = dict(mode="finish", ended=True, accepted=True, history=True, files=True,
            dependencies=True, recovery=True, saves=True, privacy=True, active=False,
            uncertain=False, pending=False)


class ProjectRoute(unittest.TestCase):
    def check(self, packet, action, *blockers):
        raw = packet if isinstance(packet, bytes) else json.dumps(packet).encode()
        with tempfile.TemporaryDirectory() as directory:
            run = subprocess.run([sys.executable, "-I", "-B", PACKAGE / "scripts/route.py"],
                                 input=raw, capture_output=True, cwd=directory, timeout=5)
            self.assertEqual(list(Path(directory).iterdir()), [])
        self.assertNotIn(b"fictional-marker", run.stdout + run.stderr)
        if action is None:
            self.assertEqual((run.returncode, run.stdout), (2, b""))
            self.assertTrue(run.stderr.startswith(b"Invalid route."))
            self.assertNotIn(b"Traceback", run.stderr)
        else:
            self.assertEqual((run.returncode, run.stderr), (0, b""))
            self.assertEqual(json.loads(run.stdout), dict(action=action, blockers=list(blockers),
                                                         advisory_only=True))

    def test_documented_packets(self):
        guide = (PACKAGE / "references/Scope.md").read_text(encoding="utf-8")
        cases = re.findall(r"```json\n(.*?)\n```", guide, flags=re.S)
        self.assertEqual(len(cases), 3)
        for raw, expected in zip(cases, ("skill-draft", "local-python", "offer-archive-or-keep")):
            self.check(raw.encode(), expected)

    def test_resolve_outcome_and_inventory_before_drafting(self):
        jobs = dict(SCOPE, ongoing=True, distinct_context=True, jobs=3)
        self.check(dict(jobs, outcome="mixed", inventory="match"), "split-outcomes", "outcome")
        self.check(dict(jobs, outcome="unknown", inventory="conflict"),
                   "clarify-outcome", "outcome", "inventory-conflict")
        for state in ("unknown", "conflict"):
            self.check(dict(jobs, inventory=state), "review-inventory", "inventory-" + state)
        self.check(dict(jobs, inventory="match"), "reuse")
        self.check(jobs, "project-draft")

    def test_one_off_and_repeated_method(self):
        for jobs in (0, 1, 1):
            self.check(dict(SCOPE, jobs=jobs), "task")
        self.check(dict(SCOPE, ongoing=True), "task")
        self.check(dict(SCOPE, distinct_context=True), "task")
        self.check(dict(SCOPE, jobs=2), "skill-draft")
        self.check(dict(SCOPE, ongoing=True, distinct_context=None, jobs=2),
                   "check-scope", "distinct_context")
        self.check(dict(SCOPE, jobs=None), "check-scope", "jobs")

    def test_temporary_agent_requires_both_checks(self):
        check = dict(SCOPE, isolated_check=True, agent_ready=True)
        self.check(check, "temporary-agent")
        for field in ("isolated_check", "agent_ready"):
            for value in (False, None):
                self.check(dict(check, **{field: value}), "task")
        self.check(dict(check, inventory="match"), "reuse")

    def test_included_tools_first(self):
        connected = dict(TOOLS, connector="approved")
        self.check(dict(connected, python=True, native=True), "native")
        self.check(dict(connected, python=True), "local-python")
        self.check(connected, "approved-connector")
        self.check(dict(connected, python=None), "manual", "python")
        self.check(dict(TOOLS, connector="unknown"), "manual", "connector")

    def test_search_is_bounded_and_never_selects_an_ineligible_connector(self):
        for state in ("absent", "insufficient", "install", "paid", "metered", "new-access"):
            packet = dict(TOOLS, connector=state)
            self.check(packet, "search-directory", "connector-" + state)
            self.check(dict(packet, directory=False), "manual", "connector-" + state, "directory")
        for field in ("gap", "directory"):
            self.check(dict(TOOLS, **{field: None}), "manual", "connector-absent", field)
        self.check(dict(TOOLS, gap=False), "manual", "connector-absent", "gap")

    def test_every_missing_or_failed_finish_check_stops_the_offer(self):
        self.check(DONE, "offer-archive-or-keep")
        for field, value in DONE.items():
            if field != "mode":
                with self.subTest(field=field):
                    self.check(dict(DONE, **{field: None}), "keep", field)
                    keep = field in ("ended", "active", "uncertain", "privacy")
                    self.check(dict(DONE, **{field: not value}),
                               "keep" if keep else "handoff-first", field)

    def test_unverified_side_effect_beats_handoff_and_recheck_is_stable(self):
        held = dict(DONE, saves=False, uncertain=True, pending=True)
        self.check(held, "keep", "saves", "uncertain", "pending")
        self.check(dict(held, uncertain=False), "handoff-first", "saves", "pending")
        self.check(DONE, "offer-archive-or-keep")
        self.check(dict(reversed(list(DONE.items()))), "offer-archive-or-keep")

    def test_closed_fields_and_strict_types_even_on_unused_paths(self):
        for case in (DONE, TOOLS, SCOPE):
            missing = case.copy()
            missing.popitem()
            self.check(missing, None)
            self.check(dict(case, extra="fictional-marker"), None)
        for case in (dict(DONE, active=0), dict(DONE, accepted="true"), dict(SCOPE, jobs=True),
                     dict(SCOPE, jobs=-1), dict(SCOPE, outcome=[]), dict(TOOLS, gap=1),
                     dict(TOOLS, connector="safe", native=True), dict(DONE, mode="fictional-marker")):
            self.check(case, None)

    def test_fail_closed_without_echoing_input(self):
        raw = json.dumps(DONE).encode()
        for bad in (raw.replace(b'"active":', b'"active":true,"active":'), raw.ljust(4097),
                    raw + raw, b'{"fictional-marker":', b"\xff", b"[" * 1500 + b"]" * 1500,
                    b'[]', b'{"mode":{}}', b'null'):
            self.check(bad, None)
