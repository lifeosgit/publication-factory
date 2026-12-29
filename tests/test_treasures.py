"""Exercise the fictional owl workflow without touching the originals."""
import hashlib
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from treasures import check


class Treasures(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / "exercise"
        shutil.copytree(ROOT / "examples/treasures", self.folder)
        self.item, self.pack, self.plan = [
            json.loads((self.folder / name).read_bytes())
            for name in ("item.json", "creative.json", "plan.json")
        ]

    def save(self, name, doc):
        raw = (json.dumps(doc, indent=2) + "\n").encode()
        (self.folder / name).write_bytes(raw)
        return hashlib.sha256(raw).hexdigest()

    def pin(self):
        # Simulate a new reviewed handoff. No production files are rewritten.
        self.pack["item_sha256"] = self.save("item.json", self.item)
        self.plan["creative_sha256"] = self.save("creative.json", self.pack)
        self.save("plan.json", self.plan)

    def test_height_correction_reaches_both_drafts(self):
        before = check(self.folder)
        self.item["revision"] += 1
        self.item["facts"][2]["statement"] = "16 cm tall"
        self.item["availability"] = "reserved"
        self.save("item.json", self.item)
        with self.assertRaisesRegex(ValueError, "stale Item Card"):
            check(self.folder)

        for doc in (self.pack, self.plan):
            doc["revision"] += 1
            doc["pack_revision"] += 1
        self.pin()
        with self.assertRaisesRegex(ValueError, "missing fact phrase F3"):
            check(self.folder)
        for row in self.pack["variants"]:
            row["copy"] = row["copy"].replace("18 cm", "16 cm")
        self.save("creative.json", self.pack)
        with self.assertRaisesRegex(ValueError, "stale Creative Pack"):
            check(self.folder)
        self.pin()
        with self.assertRaisesRegex(ValueError, "changed or repeated placement"):
            check(self.folder)

        for row in self.plan["placements"]:
            row["copy"] = row["copy"].replace("18 cm", "16 cm")
            self.assertIn("16 cm tall", row["copy"])
            self.assertNotIn("18 cm", row["copy"])
            self.assertIn("one felt pad is missing", row["copy"])
        self.pin()
        result = check(self.folder)
        self.assertNotEqual(before["plan_sha256"], result["plan_sha256"])
        self.assertEqual(result["drafts"], 2)
        self.assertFalse(result["publication_authorized"])
        self.assertEqual(check(self.folder), result)

    def test_stale_height_beside_current_height_is_rejected(self):
        for unexpected in ("16 cm tall", "16CM", "16.5 cm", "16.18 cm", "16-cm", "16\u2011cm"):
            with self.subTest(height=unexpected):
                for rows in (self.pack["variants"], self.plan["placements"]):
                    rows[0]["copy"] += " Height: " + unexpected
                self.pin()
                with self.assertRaisesRegex(ValueError, "conflicting height"):
                    check(self.folder)
                for rows in (self.pack["variants"], self.plan["placements"]):
                    rows[0]["copy"] = rows[0]["copy"].split(" Height:")[0]

    def test_height_in_image_description_must_be_current(self):
        self.pack["asset"]["alt"] += " Owner reports 16 cm."
        self.pin()
        with self.assertRaisesRegex(ValueError, "conflicting height"):
            check(self.folder)
        self.pack["asset"]["alt"] = self.pack["asset"]["alt"].replace("16 cm", "18 cm")
        self.pin()
        self.assertEqual(check(self.folder)["drafts"], 2)

    def test_stock_change_leaves_editorial_only(self):
        for state in ("unknown", "reserved", "held", "sold", "withdrawn", "available"):
            with self.subTest(stock=state):
                self.item["availability"] = state
                self.plan["seller_handoff"]["state"] = "held"
                self.pin()
                self.assertEqual(check(self.folder)["drafts"], 2)
                self.plan["seller_handoff"]["state"] = "offer"
                self.pin()
                reason = "seller route held" if state == "available" else f"blocked by {state}"
                with self.assertRaisesRegex(ValueError, reason):
                    check(self.folder)

    def test_repinning_cannot_hide_item_or_revision_conflicts(self):
        for obj, key, val in ((self.pack, "item_id", "owl-02"), (self.plan, "revision", 2),
                              (self.plan, "pack_revision", 2), (self.pack, "revision", True)):
            with self.subTest(field=key):
                old = obj[key]
                obj[key] = val
                self.pin()
                with self.assertRaisesRegex(ValueError, "mixed"):
                    check(self.folder)
                obj[key] = old

    def test_rejected_changes(self):
        variant = self.pack["variants"][0]
        for obj, key, val in (
            (variant, "copy", variant["copy"].replace("one felt pad is missing", "it looks new")),
            (variant, "asset_ids", ["other"]),
            (variant, "fact_ids", ["F1", "F2", "F3", "F5"]),
            (variant, "target", "Telegram"),
            (variant, "purpose", "sales"),
            (self.item["facts"][0], "status", "unverified"),
            (self.plan, "mode", "live"),
            (self.plan["placements"][1], "state", "scheduled"),
            (self.plan["placements"][1], "disclosure", ""),
            (self.plan, "placements", [self.plan["placements"][0]] * 2),
            (self.item, "price_decision", "approved"),
        ):
            with self.subTest(field=key):
                old = obj[key]
                obj[key] = val
                self.pin()
                with self.assertRaises(ValueError):
                    check(self.folder)
                obj[key] = old

    def test_modified_training_image(self):
        (self.folder / "owl.jpg").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "changed asset"):
            check(self.folder)

    def test_byte_pinning_includes_whitespace(self):
        path = self.folder / "item.json"
        path.write_bytes(path.read_bytes() + b" ")
        with self.assertRaisesRegex(ValueError, "stale Item Card"):
            check(self.folder)


if __name__ == "__main__":
    unittest.main()
