"""Distribution checks for the single chat file. Assistant behavior needs a separate trial."""
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
START = ROOT / "Dot-Start.md"


class DotStart(unittest.TestCase):
    def test_private_attachment_is_self_contained(self):
        text = START.read_text(encoding="utf-8")
        self.assertTrue(text.endswith((ROOT / "LICENSE").read_text(encoding="utf-8")))
        self.assertNotRegex(text, r"(?i)\]\(|https?://|<script|<iframe|file://|/workspace/|/mnt/data/")
        self.assertFalse(any(c.isalpha() and not c.isascii() for c in text))
        self.assertIn("private draft", text)
        self.assertIn("no authority to install", text)

    def test_catalog_and_first_file_agree(self):
        for page in ("README.md", "PORTFOLIO.md"):
            text = (ROOT / page).read_text(encoding="utf-8")
            self.assertIn("](" + START.name + ")", text.split("\n|", 1)[0])
        rows = [row for row in START.read_text(encoding="utf-8").splitlines()
                if row.startswith("|")][2:]
        products = [row.split("|")[-2].strip() for row in rows]
        self.assertEqual(len(set(products)), len(rows))
        catalog = (ROOT / "PORTFOLIO.md").read_text(encoding="utf-8")
        for product in ("Chat to Project", "Treasures", "Research Factory",
                        "Content Factory", "Publication Factory",
                        "Dot Workflow Builder", "Dot GitHub Release"):
            self.assertIn(product, products)
            match = re.search(r"\[\*\*" + re.escape(product) + r"\*\*\]\(([^)]+)\)", catalog)
            self.assertIsNotNone(match, product)
            path = (ROOT / match[1].split("#", 1)[0]).resolve()
            self.assertTrue(path.is_relative_to(ROOT) and path.is_file(), product)
