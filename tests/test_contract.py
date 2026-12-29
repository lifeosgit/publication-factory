import hashlib
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from check import check
from preview import render


class Contract(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name) / "demo"
        shutil.copytree(ROOT / "examples/demo", self.base)
        self.h = self.base / "handoff.json"
        self.p = self.base / "publication.json"
        self.a = self.base / "assets/invitation.txt"
        self.packet = json.loads(self.h.read_text(encoding="utf-8"))
        self.plan = json.loads(self.p.read_text(encoding="utf-8"))

    def save(self, refresh=True):
        self.h.write_bytes(json.dumps(self.packet).encode())
        if refresh:
            self.plan["handoff_sha256"] = hashlib.sha256(self.h.read_bytes()).hexdigest()
        self.p.write_bytes(json.dumps(self.plan).encode())

    def reject(self, why=None):
        self.save()
        with self.assertRaisesRegex(ValueError, why or "."):
            check(self.h, self.p)

    def test_producer(self):
        self.assertEqual(check(self.h)["assets"], 1)

    def test_chain(self):
        receipt = check(self.h, self.p)
        self.assertEqual(receipt["drafts"], 2)
        self.assertFalse(receipt["publication_authorized"])

    def test_exact_draft_identity(self):
        original = check(self.h, self.p)
        self.plan["placements"][0]["text"] = "Which page would you mend?"
        self.p.write_bytes(json.dumps(self.plan).encode())
        after = check(self.h, self.p)
        self.assertEqual(after["handoff_sha256"], original["handoff_sha256"])
        self.assertNotEqual(after["plan_sha256"], original["plan_sha256"])
        self.assertIn(after["plan_sha256"], render(self.h, self.p))

    def test_changed(self):
        self.a.write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "changed asset"):
            check(self.h)

    def test_missing(self):
        self.a.unlink()
        self.reject("missing or empty asset")

    def test_empty(self):
        self.a.write_bytes(b"")
        self.reject("empty asset")

    def test_traversal(self):
        self.packet["assets"][0]["path"] = "assets/../private.txt"
        self.reject("wrong format")

    def test_symlink(self):
        real = self.a.rename(self.base / "elsewhere")
        try:
            self.a.symlink_to(real)
        except OSError:
            self.skipTest("host does not allow symlinks")
        self.reject("symlink")

    def test_stale(self):
        self.packet["objective"] = "A changed brief"
        self.save(refresh=False)
        with self.assertRaisesRegex(ValueError, "stale handoff"):
            check(self.h, self.p)

    def test_duplicate_key(self):
        self.p.write_bytes(b'{"revision":1,"revision":2}')
        with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
            check(self.h, self.p)

    def test_self_review(self):
        self.packet["review"]["reviewer"] = "  SIMULATED-writer "
        self.reject("self-review")

    def test_unapproved(self):
        self.packet["review"]["decision"] = "pending"
        self.reject("accepted")

    def test_missing_check(self):
        self.packet["review"]["checks"].remove("rights")
        self.reject("count")

    def test_extra_field(self):
        self.plan["publish_now"] = True
        self.reject("extra fields")

    def test_wrong_job(self):
        self.plan["job_id"] = "other"
        self.reject("job_id mismatch")

    def test_wrong_revision(self):
        self.plan["revision"] += 1
        self.reject("revision mismatch")

    def test_boolean_revision(self):
        self.packet["revision"] = True
        self.reject("expected integer")

    def test_dup_id(self):
        self.packet["facts"][1]["id"] = self.packet["facts"][0]["id"]
        self.reject("duplicate identifier")

    def test_unknown_fact(self):
        self.packet["assets"][0]["fact_ids"].append("made-up")
        self.reject("unknown asset fact")

    def test_unknown_asset(self):
        self.plan["placements"][0]["asset_ids"] = ["missing"]
        self.reject("unknown asset")

    def test_unlinked_fact(self):
        self.packet["assets"][0]["fact_ids"].remove("capacity")
        self.reject("unrelated")

    def test_extra_target(self):
        self.plan["placements"][1]["target"] = "Bluesky"
        self.reject("one draft")

    def test_missing_target(self):
        self.plan["placements"].pop()
        self.reject("one draft")

    def test_duplicate_target(self):
        self.plan["placements"][1]["target"] = "Facebook Page"
        self.reject("one draft")

    def test_published(self):
        self.plan["placements"][0]["state"] = "published"
        self.reject("draft")

    def test_empty_rights(self):
        self.packet["assets"][0]["rights"] = " "
        self.reject()

    def test_escape(self):
        self.plan["placements"][0]["text"] = "<script>fake()</script>"
        self.save()
        out = render(self.h, self.p)
        self.assertIn("&lt;script&gt;", out)
        self.assertNotIn("<script>", out)

    def test_13_channels(self):
        schema = json.loads((ROOT / "contract/handoff.schema.json").read_bytes())
        targets = schema["properties"]["targets"]["items"]["enum"]
        self.assertEqual(len(targets), 13)
        self.packet["targets"] = targets
        self.plan["placements"] = [dict(self.plan["placements"][0], target=t) for t in targets]
        self.save()
        self.assertEqual(check(self.h, self.p)["drafts"], 13)


if __name__ == "__main__":
    unittest.main()
