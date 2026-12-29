"""Offline exercises only. All reports, approvals and receipts are fictional."""
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from skills.treasures.scripts import feedback


BUG = dict(kind="bug", title="Stale height", context="dot 0.4.0", fictional=True,
           result="After a change to 16 cm, the owl caption still said 18 cm.")
IDEA = dict(kind="idea", title="Help spot changes", fictional=True,
            suggestion="Show changed drafts first.")
CASE = dict(stage="content", scenario="Height changed.", expected="Both captions agree.",
            fictional=True, corrected=True, repeated=True, unaffected=True)
OPT = dict(consent=True, zone="America/Vancouver")
URL = feedback.ISSUES + "123"


class Weekly(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "owner"
        self.clock = patch.object(feedback, "today", return_value=date(2026, 3, 4))
        self.day = self.clock.start()
        self.addCleanup(self.clock.stop)

    def call(self, action, **data):
        return feedback.run(self.path, action, data)

    def start(self):
        self.call("enable", **OPT)
        self.call("add", **BUG)
        return next(iter(self.call("review")["drafts"]))

    def test_disabled_by_default(self):
        for action, data in [("add", BUG), ("enable", {}), ("enable", dict(OPT, consent="true"))]:
            with self.assertRaises(ValueError):
                self.call(action, **data)
        self.assertFalse(self.path.exists())

    def test_status_no_creation_no_bodies(self):
        for action, data in [("status", {}), ("enable", dict(OPT, zone="../other"))]:
            with self.assertRaises(ValueError):
                self.call(action, **data)
        self.assertFalse(self.path.exists())
        key = self.start()
        self.assertEqual(self.call("status"), dict(enabled=True, zone=OPT["zone"],
                         last="2026-03-04", queued=1, held=0, links=[]))
        self.call("claim", id=key, consent=True)
        self.assertEqual(self.call("status")["held"], 1)
        self.call("receipt", id=key, url=URL, verified=True)
        self.call("stop")
        self.assertEqual(self.call("status"), dict(enabled=False, zone=None,
                         last="2026-03-04", queued=0, held=0, links=[URL]))

    def test_learn_is_private_reversible_and_separate(self):
        self.call("enable", **OPT)
        key = self.call("learn", **CASE)["id"]
        self.assertFalse(self.call("learn", **dict(CASE, scenario="HEIGHT   changed."))["added"])
        self.assertEqual(self.call("checks")["checks"], {key: {k: CASE[k] for k in
                         ("stage", "scenario", "expected")}})
        self.assertFalse(self.call("review")["drafts"])
        self.call("forget", id=key)
        self.assertEqual(self.call("checks")["checks"], {})
        self.call("learn", **CASE)
        self.call("stop")
        with self.assertRaises(ValueError):
            self.call("learn", **CASE)
        self.call("enable", **OPT)
        self.assertEqual(self.call("checks")["checks"], {})

    def test_learn_requires_evidence_and_safe_fields(self):
        self.call("enable", **OPT)
        bad = [{k: 1} for k in ("fictional", "corrected", "repeated", "unaffected")]
        for extra in bad + [dict(stage="other"), dict(scenario="a@example.invalid"),
                            dict(expected="two\nlines"), dict(expected="x" * 241), dict(extra="x")]:
            with self.assertRaises(ValueError):
                self.call("learn", **{**CASE, **extra})
        self.assertEqual(self.call("checks")["checks"], {})

    def test_no_overwrite_when_full(self):
        self.call("enable", **OPT)
        for i in range(20):
            self.call("learn", **dict(CASE, scenario=f"Changed box {i}"))
        original = self.call("checks")
        with self.assertRaises(ValueError):
            self.call("learn", **CASE)
        self.assertEqual(self.call("checks"), original)

    def test_minimal_data(self):
        self.call("enable", **OPT)
        for extra in [dict(fictional=False), dict(email="hidden"), dict(result="a@example.invalid"),
                      dict(context="https://example.invalid"), dict(title="A\nB"), dict(title="")]:
            with self.assertRaises(ValueError):
                self.call("add", **{**BUG, **extra})
        self.assertEqual(self.call("review")["drafts"], {})

    def test_fields_match_native_forms_and_deduplicate(self):
        self.call("enable", **OPT)
        self.assertFalse(self.call("review")["drafts"])
        self.call("add", **BUG)
        self.call("add", **IDEA)
        self.assertFalse(self.call("add", **dict(BUG, title="stale   HEIGHT"))["added"])
        drafts = self.call("review")["drafts"]
        self.assertEqual(len(drafts), 2)
        for form in drafts.values():
            self.assertEqual(form["product"], "Treasures")
            route = "try.yml" if "result" in form else "idea.yml"
            self.assertEqual(form["form"], feedback.ISSUES + "new?template=" + route)
            source = (Path(__file__).resolve().parents[1] / ".github/ISSUE_TEMPLATE" / route).read_text()
            for field in form.keys() - {"form", "title"}:
                self.assertIn("id: " + field, source)
            self.assertIn("title: \"" + form["title"].split(" ")[0] + " \"", source)
        self.assertEqual(self.call("show")["drafts"], drafts)
        self.assertFalse(self.call("review")["drafts"])

    def test_local_week_and_stale_id(self):
        key = self.start()
        self.call("enable", **OPT)
        self.call("add", **IDEA)
        self.day.return_value = date(2026, 3, 10)
        self.assertFalse(self.call("review")["drafts"])
        self.day.return_value = date(2026, 3, 11)
        with self.assertRaises(ValueError):
            self.call("claim", id=key, consent=True)
        fresh = self.call("review")["drafts"]
        self.assertNotIn(key, fresh)
        self.assertEqual(len(fresh), 2)

    def test_decline_no_replay(self):
        key = self.start()
        for data in [{}, {"consent": False}, {"consent": "yes"}, {"consent": True, "title": "edit"}]:
            with self.assertRaises(ValueError):
                self.call("claim", id=key, **data)
        self.call("skip", id=key)
        with self.assertRaises(ValueError):
            self.call("claim", id=key, consent=True)
        self.assertFalse(self.call("show")["drafts"])

    def test_revoke_clears_queue(self):
        key = self.start()
        self.call("stop")
        for action, data in [("add", BUG), ("claim", dict(id=key, consent=True))]:
            with self.assertRaises(ValueError):
                self.call(action, **data)
        self.call("enable", **OPT)
        self.assertFalse(self.call("show")["drafts"])

    def test_reconcile_after_stop_without_reenabling(self):
        key = self.start()
        self.call("claim", id=key, consent=True)
        self.call("stop")
        self.assertEqual(self.call("pending"), {"ids": [key]})
        self.call("receipt", id=key, url=URL, verified=True)
        self.assertFalse(self.call("pending")["ids"])
        self.assertFalse(self.call("status")["enabled"])

    def test_single_claim_and_verified_receipt(self):
        key = self.start()
        preview = self.call("show")["drafts"][key]

        def claim(_):
            try:
                return self.call("claim", id=key, consent=True)["draft"]
            except ValueError:
                return None

        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertCountEqual(pool.map(claim, range(2)), [preview, None])
        self.day.return_value = date(2026, 3, 25)
        self.assertFalse(self.call("review")["drafts"])
        self.assertEqual(self.call("show")["held"][key], preview)
        for url, verified in [(URL, False), (URL + "?example", True)]:
            with self.assertRaises(ValueError):
                self.call("receipt", id=key, url=url, verified=verified)
        self.call("receipt", id=key, url=URL, verified=True)
        self.assertFalse(self.call("show")["held"])
        self.assertFalse(self.call("add", **BUG)["added"])
