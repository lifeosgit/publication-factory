"""Fictional snapshots only. No account, live GitHub access or public writes."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

HELPER = Path(__file__).resolve().parents[1] / "skills/chat-to-project/scripts/feedback.py"


class FeedbackConsent(unittest.TestCase):
    def setUp(self):
        self.draft = dict(repo="lifeosgit/publication-factory", account="demo-user",
                          issue=0, title="[Test] Chat to Project",
                          body="The corrected sign kept the new time.")
        self.packet = dict(draft=self.draft, privacy="clear", duplicate="clear",
                           access="ready", consent="none", attempt="new")
        self.once = dict(self.packet, consent="post_once", approved=self.draft)

    def check(self, data, expected=None):
        raw = data if isinstance(data, bytes) else json.dumps(data).encode()
        proc = subprocess.run([sys.executable, "-I", HELPER], input=raw, timeout=5,
                              capture_output=True)
        self.assertEqual(proc.returncode, 0 if expected else 2)
        if expected:
            self.assertFalse(proc.stderr)
            self.assertEqual(json.loads(proc.stdout), {"result": expected})
        else:
            self.assertFalse(proc.stdout)
            self.assertEqual(proc.stderr, b"Invalid feedback input. Keep the draft private.\n")

    def test_positive_rating_is_not_publication_consent(self):
        self.check(self.packet, "preview")
        self.check(dict(self.packet, consent="post_once"), "preview")
        self.check(dict(self.once, consent="ambiguous"), "preview")
        self.check(dict(self.once, consent="declined"), "stop")
        self.check(dict(self.once, consent="liked"))
        self.check(self.once, "check_live")

    def test_reviewed_change_and_repeat(self):
        for change in (dict(body="A different outcome."), dict(title="[Test] Correction"),
                       dict(account="another-user"), dict(issue=17, title="")):
            revised = dict(self.draft, **change)
            self.check(dict(self.once, draft=revised), "preview")
        revised = dict(self.draft, issue=17, title="")
        comment = dict(self.once, draft=revised, approved=revised)
        self.check(comment, "check_live")
        self.check(dict(comment, draft=dict(revised, issue=18)), "preview")
        self.check(dict(comment, attempt="verified"), "done")
        self.check(dict(comment, attempt="verified", draft=self.draft), "reconcile")

    def test_unknown_outcome_and_duplicate_prevent_resubmission(self):
        self.check(dict(self.once, attempt="unknown"), "reconcile")
        self.check(dict(self.once, attempt="failed"), "preview")
        for state in ("found", "unknown"):
            self.check(dict(self.once, duplicate=state), "reconcile")
        self.check(dict(self.once, access="missing", attempt="unknown"), "reconcile")

    def test_privacy_access_and_manual_fallback(self):
        self.check(dict(self.once, privacy="unknown"), "private")
        self.check(dict(self.once, privacy="sensitive"), "private")
        self.check(dict(self.once, access="changed"), "preview")
        missing = dict(self.packet, access="missing", draft=dict(self.draft, account=""))
        self.check(missing, "manual")
        self.check(dict(missing, consent="declined"), "stop")
        self.check(dict(missing, privacy="unknown"), "private")

    def test_destination_validation_is_strict_for_both_snapshots(self):
        for edit in (dict(repo="another/repository"), dict(account=""), dict(issue=True),
                     dict(issue=-1), dict(issue=17), dict(title="\n"), dict(body=" "),
                     dict(body="unexpected\x00text"), dict(secret="do-not-echo")):
            for field in ("draft", "approved"):
                self.check(dict(self.once, **{field: dict(self.draft, **edit)}))

    def test_malformed_packets_never_echo_input(self):
        for packet in ([], {}, dict(self.once, consent=True), dict(self.once, access=[]),
                       dict(self.once, authorized=True), b"\xff", b"x" * 65_537,
                       json.dumps(self.once).replace('"issue": 0', '"issue": 2, "issue": 0').encode()):
            self.check(packet)

    def test_completed_draft_gets_one_private_question(self):
        packet = dict(stage="finish", result="requested_draft", invitation="new",
                      context="ordinary")
        proc = subprocess.run([sys.executable, "-I", HELPER], input=json.dumps(packet),
                              text=True, capture_output=True, timeout=5, check=True)
        reply = json.loads(proc.stdout)
        self.assertEqual(reply["result"], "ask_once")
        self.assertIn("GitHub", reply["question"])
        self.assertEqual(reply["question"].count("?"), 1)
        for key, values in (("result", ["incomplete", "failed"]),
                            ("invitation", ["asked", "declined"]),
                            ("context", ["test", "repeat", "sensitive", "strict", "no_extras"])):
            for value in values:
                self.check(dict(packet, **{key: value}), "skip")
        self.check(dict(packet, result="unknown"))
        self.check(dict(packet, draft=self.draft, consent="post_once"))

    def test_other_completed_work_uses_the_same_invitation(self):
        record = dict(stage="finish", result="completed", invitation="new",
                      context="ordinary")
        response = subprocess.run([sys.executable, "-I", HELPER], input=json.dumps(record),
                                  text=True, capture_output=True, timeout=5, check=True)
        question = json.loads(response.stdout)["question"]
        entry = HELPER.parents[1] / "SKILL.md"
        core = entry.parent / "references/Chat-to-Project.md"
        self.assertIn(question, entry.read_text())
        self.assertIn(question, core.read_text())
