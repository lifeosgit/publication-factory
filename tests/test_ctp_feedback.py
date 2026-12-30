"""Exercise the maintainer's private scan using fictional metadata."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

from tools.ctp_feedback import compare

SCRIPT = Path(__file__).resolve().parents[1] / "tools/ctp_feedback.py"


class FeedbackCheck(unittest.TestCase):
    def setUp(self):
        self.item = dict(kind="comment", id=17, revision="2026-01-01T10:00:00Z", scope="ctp")
        self.batch = dict(repository="lifeosgit/publication-factory",
                          covered=["issue", "pr", "review", "inline", "comment", "commit"],
                          items=[self.item])

    def test_repeated_delivery_and_edit(self):
        first = compare(dict(self.batch, items=[self.item, self.item]))
        self.assertEqual(first["new"], ["comment:17"])
        self.assertEqual(first["coverage"], "complete")
        second = compare(dict(self.batch, previous=first["checkpoint"]))
        self.assertFalse(second["new"] or second["changed"])
        self.assertEqual(second["pending"], ["comment:17"])
        done = compare(dict(self.batch, previous=second["checkpoint"],
                            items=[dict(self.item, status="done")]))
        self.assertFalse(compare(dict(self.batch, previous=done["checkpoint"]))["pending"])
        edited = dict(self.item, revision="2026-01-01T10:01:00Z")
        changed = compare(dict(self.batch, previous=done["checkpoint"], items=[edited]))
        self.assertEqual(changed["changed"], ["comment:17"])
        self.assertEqual(changed["pending"], ["comment:17"])

    def test_distinct_kinds_and_unclassified_items(self):
        rows = [dict(self.item, kind=k, scope=s) for k, s in
                (("issue", "unknown"), ("inline", "ctp"), ("pr", "other"), ("review", "generated"))]
        rows.append(dict(kind="commit", id=17, revision="a" * 64))
        result = compare(dict(self.batch, items=rows))
        self.assertEqual(result["ambiguous"], ["commit:17", "issue:17"])
        self.assertEqual(result["pending"], ["inline:17"])
        updated = compare(dict(self.batch, previous=result["checkpoint"],
                               items=[dict(rows[0], scope="ctp")]))
        self.assertEqual(updated["changed"], ["issue:17"])

    def test_missing_pages_never_clear_work(self):
        prior = compare(self.batch)["checkpoint"]
        partial = compare(dict(self.batch, previous=prior, covered=["issue"], items=[]))
        self.assertEqual(partial["coverage"], "partial")
        self.assertIn("comment", partial["missing"])
        self.assertEqual(partial["pending"], ["comment:17"])
        self.assertEqual(partial["checkpoint"], prior)

    def test_reject_stale_or_conflicting_sources(self):
        old = dict(self.item, revision="2025-01-01T10:00:00Z")
        for kwargs in [dict(repository="other/repo"), dict(items=[self.item, old]),
                       dict(items=[old], previous=compare(self.batch)["checkpoint"]),
                       dict(covered=["unrecognized"]), dict(items=[dict(self.item, id=True)])]:
            with self.assertRaises(ValueError):
                compare(dict(self.batch, **kwargs))

    def test_cli_rejects_raw_material_without_echo(self):
        def run(data):
            return subprocess.run([sys.executable, "-I", SCRIPT], text=True, input=data,
                                  capture_output=True, timeout=5)
        good = run(json.dumps(self.batch))
        self.assertEqual(json.loads(good.stdout)["pending"], ["comment:17"])
        for raw in [json.dumps(dict(self.batch, items=[dict(self.item, body="private-text")])),
                    '{"items":"private-text","items":[]}']:
            bad = run(raw)
            self.assertNotEqual(bad.returncode, 0)
            self.assertFalse(bad.stdout)
            self.assertNotIn("private-text", bad.stderr)
