"""Distribution checks. Evaluate assistant behavior separately with TRY.md."""
from pathlib import Path
import re
import unittest
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "chat-to-project"
FILE = KIT / "Chat-to-Project.md"
FORMS = ROOT / ".github" / "ISSUE_TEMPLATE"


def links(path):
    return re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8"))


class ChatToProject(unittest.TestCase):
    def test_attachment_is_portable_and_includes_license(self):
        text = FILE.read_text(encoding="utf-8")
        self.assertTrue(text.endswith((ROOT / "LICENSE").read_text(encoding="utf-8")))
        self.assertNotRegex(text, r"!\[|<script|<iframe|data:|file://")
        for link in links(FILE):
            self.assertEqual(urlsplit(link).scheme, "https")
            self.assertEqual(urlsplit(link).hostname, "github.com")

    def test_public_entry_points_and_download(self):
        self.assertIn("PORTFOLIO.md", links(ROOT / "README.md"))
        self.assertIn("chat-to-project/README.md", links(ROOT / "PORTFOLIO.md"))
        self.assertIn("README.md", links(ROOT / "PORTFOLIO.md"))
        self.assertIn(FILE.name, links(KIT / "README.md"))
        prefix = "https://raw.githubusercontent.com/lifeosgit/publication-factory/main/"
        self.assertIn(prefix + FILE.relative_to(ROOT).as_posix(), links(KIT / "README.md"))

    def test_feedback_routes_reach_all_three_forms(self):
        for path in [FILE, KIT / "README.md", ROOT / "FEEDBACK.md", ROOT / "PORTFOLIO.md"]:
            targets = set()
            for url in map(urlsplit, links(path)):
                if "template" in parse_qs(url.query):
                    self.assertEqual(url.netloc, "github.com")
                    self.assertEqual(url.path, "/lifeosgit/publication-factory/issues/new")
                    targets.update(parse_qs(url.query)["template"])
            self.assertEqual(targets, {"try.yml", "idea.yml", "example.yml"}, path)
            for name in targets:
                self.assertTrue((FORMS / name).is_file(), name)

    def test_local_links_resolve_inside_repository(self):
        for path in [*KIT.glob("*.md"), ROOT / "PORTFOLIO.md", ROOT / "FEEDBACK.md"]:
            for link in links(path):
                parsed = urlsplit(link)
                if not parsed.scheme and parsed.path:
                    target = (path.parent / parsed.path).resolve()
                    self.assertTrue(target.is_relative_to(ROOT))
                    self.assertTrue(target.is_file(), (path, link))
