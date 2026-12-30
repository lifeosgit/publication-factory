"""Exercise offline discovery with fictional, reviewed source inventories."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HELPER = Path(__file__).resolve().parents[1] / "skills/chat-to-project/scripts/discover.py"
CHANNELS = "thread chats projects attachments runs drive library workspace connected".split()
TARGET = dict(project="plot-a", owner="garden-club", purpose="rota", names=["cedar"])


def row(ref, kind="project", channel="projects", **changes):
    return dict(TARGET, ref=ref, kind=kind, channel=channel, state="read", links=[]) | changes


def inventory(*records, project="plot-a", **channels):
    return dict(target=dict(TARGET, project=project), records=list(records),
                channels=dict.fromkeys(CHANNELS, "searched") | channels)


class ProjectDiscovery(unittest.TestCase):
    def invoke(self, packet, valid=True):
        raw = packet if isinstance(packet, bytes) else json.dumps(packet).encode()
        with tempfile.TemporaryDirectory() as folder:
            result = subprocess.run([sys.executable, "-I", "-B", HELPER], input=raw,
                                    cwd=folder, capture_output=True, timeout=6)
            self.assertEqual(list(Path(folder).iterdir()), [])
        self.assertNotIn(b"fictional-marker", result.stdout + result.stderr)
        self.assertNotIn(b"Traceback", result.stderr)
        self.assertEqual(result.returncode, 0 if valid else 2, result.stderr)
        if valid:
            self.assertFalse(result.stderr)
            return json.loads(result.stdout)
        self.assertFalse(result.stdout)
        self.assertIn(b"Invalid private inventory", result.stderr)

    def test_transitive_aliases_links_and_cycles_are_stable_on_repeat(self):
        rows = [
            row("guide", "rule", "workspace", project=None, names=[], links=["index"]),
            row("shift", "correction", "runs", project=None, names=["north-beds"], links=["guide"]),
            row("map", "file", "drive", project=None, names=["east-beds", "north-beds"]),
            row("index", names=["east-beds"]),
        ]
        result = self.invoke(inventory(*rows))
        self.assertEqual(result["action"], "reuse")
        self.assertEqual(result["coverage"], "declared-scope")
        self.assertEqual(result["terms"], ["cedar", "east-beds", "north-beds"])
        self.assertEqual(result["evidence"], dict(project=["index"], file=["map"],
                                                 correction=["shift"], rule=["guide"]))
        self.assertEqual(result["check_links"], [])
        self.assertEqual(result["unbound"], [])
        self.assertEqual(self.invoke(inventory(*rows)), result)
        self.assertEqual(self.invoke(inventory(*reversed(rows), rows[1])), result)

    def test_reused_title_cannot_import_another_teams_sources(self):
        other = row("other", project="plot-b", names=["cedar", "fictional-marker"],
                    links=["fictional-marker"])
        result = self.invoke(inventory(row("current"), other, dict(other, ref="third", owner="arts")))
        self.assertEqual(result["action"], "reuse")
        self.assertEqual(result["evidence"], {"project": ["current"]})
        self.assertEqual(result["terms"], ["cedar"])
        self.assertEqual(result["check_links"], [])

    def test_conflicting_id_owner_purpose_or_link_requires_review(self):
        current = row("current", links=["other"])
        rows = [row("other", project="plot-b"), row("team", owner="arts"),
                row("event", purpose="festival")]
        result = self.invoke(inventory(current, *rows))
        self.assertEqual(result["action"], "verify-identity")
        self.assertEqual(result["coverage"], "incomplete")
        self.assertEqual(result["conflicts"], ["event", "other", "team"])
        self.assertEqual(result["evidence"], {"project": ["current"]})

    def test_unknown_target_scope_cannot_hide_conflicting_records_with_one_id(self):
        for field, alternative in (("owner", "arts"), ("purpose", "festival")):
            with self.subTest(field=field):
                seed = row("start", "seed", "thread")
                other = row("other", **{field: alternative})
                packet = inventory(seed, other)
                packet["target"][field] = None
                result = self.invoke(packet)
                self.assertEqual(result["action"], "verify-identity")
                self.assertEqual(result["coverage"], "incomplete")
                self.assertNotEqual(result["evidence"], {"seed": ["start"], "project": ["other"]})

    def test_late_link_to_a_candidate_does_not_leave_a_stale_unbound_ref(self):
        seed = row("start", "seed", "thread", project=None, links=["index"])
        candidate = row("index", names=["east-beds"])
        result = self.invoke(inventory(candidate, seed, project=None))
        self.assertEqual(result, self.invoke(inventory(seed, candidate, project=None)))
        self.assertEqual(result["action"], "verify-identity")
        self.assertEqual(result["candidates"], ["plot-a"])
        self.assertEqual(result["unbound"], [])
        self.assertEqual(result["evidence"], {"seed": ["start"]})

    def test_title_alone_cannot_bind_a_source_or_choose_between_projects(self):
        loose = row("note", "decision", "chats", owner=None, project=None)
        result = self.invoke(inventory(loose, row("one"), row("two", project="plot-b"), project=None))
        self.assertEqual(result["action"], "verify-identity")
        self.assertEqual(result["unbound"], ["note"])
        self.assertEqual(result["candidates"], ["plot-a", "plot-b"])
        self.assertEqual(result["evidence"], {})

    def test_missing_source_private_draft_and_unverified_project_are_distinct(self):
        missing = self.invoke(inventory(project=None))
        self.assertEqual(missing["action"], "missing-source")
        self.assertEqual(missing["coverage"], "incomplete")
        seed = row("start", "seed", "thread", project=None)
        self.assertEqual(self.invoke(inventory(seed))["action"], "verify-identity")
        limited = {key: "excluded" for key in CHANNELS if key != "thread"}
        draft = self.invoke(inventory(seed, project=None, **limited))
        self.assertEqual(draft["action"], "private-draft")
        self.assertEqual(draft["searched"], ["thread"])
        self.assertEqual(draft["excluded"], sorted(limited))
        self.assertEqual(draft["coverage"], "declared-scope")

    def test_pending_channels_records_and_missing_links_each_require_search(self):
        current = row("current", links=["shift"])
        pending = row("shift", "run", "runs", state="pending", names=["fictional-marker"],
                      links=["fictional-marker"])
        for packet, channels, links in (
            (inventory(row("current"), archive="pending"), ["archive"], []),
            (inventory(current), [], ["shift"]),
            (inventory(current, pending), ["runs"], ["shift"]),
        ):
            with self.subTest(channels=channels, links=links):
                result = self.invoke(packet)
                self.assertEqual(result["action"], "continue-search")
                self.assertEqual(result["coverage"], "incomplete")
                self.assertEqual(result["pending"], channels)
                self.assertEqual(result["check_links"], links)
                self.assertEqual(result["evidence"], {"project": ["current"]})

    def test_blocked_and_partial_sources_cannot_expand_evidence(self):
        current = row("current", links=["log", "scan"])
        log = row("log", "run", "runs", state="blocked", names=["fictional-marker"])
        scan = row("scan", "file", "drive", state="partial", links=["fictional-marker"])
        result = self.invoke(inventory(current, log, scan, runs="unavailable", drive="partial"))
        self.assertEqual(result["coverage"], "incomplete")
        self.assertEqual(result["gaps"], ["drive", "runs"])
        self.assertEqual(result["blocked"], ["log", "scan"])
        self.assertEqual(result["evidence"], {"project": ["current"]})
        self.assertEqual(result["searched"], sorted(set(CHANNELS) - {"drive", "runs"}))

    def test_inconsistent_channels_cannot_claim_coverage(self):
        packet = inventory()
        del packet["channels"]["library"]
        for bad in (packet, inventory(drive="unknown"), inventory(row("a", channel="archive")),
                    inventory(row("a"), projects="excluded"), inventory(row("a"), projects="unavailable")):
            self.invoke(bad, valid=False)

    def test_duplicate_keys_conflicting_refs_and_repeated_labels(self):
        record = row("index")
        raw = json.dumps(inventory(record)).encode()
        for key in (b'"target":', b'"thread":', b'"ref":'):
            self.invoke(raw.replace(key, key + b'"fictional-marker",' + key, 1), valid=False)
        for bad in (inventory(record, dict(record, state="partial")),
                    inventory(row("a", "seed"), row("b", "seed")),
                    inventory(row("a", names=["cedar", "cedar"])),
                    inventory(row("a", links=["log", "log"]))):
            self.invoke(bad, valid=False)

    def test_unknown_fields_are_rejected_without_echoing_private_values(self):
        for level in ("packet", "target", "record"):
            packet = inventory(row("a"))
            section = {"packet": packet, "target": packet["target"], "record": packet["records"][0]}
            section[level]["notes"] = "fictional-marker"
            self.invoke(packet, valid=False)

    def test_malformed_or_oversized_input_never_returns_partial_evidence(self):
        raw = json.dumps(inventory(row("a"))).encode()
        for bad in (b'{"fictional-marker":', b"\xff", b"[" * 2000 + b"]" * 2000,
                    raw.ljust(1024 * 1024 + 1), [], inventory(None), inventory(*[row("a")] * 1001),
                    inventory(row("a", owner=True)), inventory(row("a", kind=[])),
                    inventory(row("a", state="unknown")), inventory(row("a", links="file")),
                    inventory(row("a", names=["../fictional-marker"])), inventory(row("x" * 49))):
            self.invoke(bad, valid=False)

    def test_shared_name_and_purpose_cannot_bind_an_unlabeled_correction(self):
        rows = [row("current"), row("other", project="plot-b"),
                row("note", "correction", "chats", project=None, links=["ignored"])]
        result = self.invoke(inventory(*rows))
        self.assertEqual(result, self.invoke(inventory(*reversed(rows))))
        self.assertEqual(result["action"], "verify-identity")
        self.assertEqual(result["evidence"], {"project": ["current"]})
        self.assertEqual(result["unbound"], ["note"])
        self.assertEqual(result["check_links"], [])

    def test_unidentified_attachment_remains_a_lead_until_review(self):
        for state in ("pending", "partial", "blocked", "read"):
            attachment = row("scan", "file", "attachments", project=None,
                             owner=None, purpose=None, names=[], state=state)
            result = self.invoke(inventory(row("current"), attachment))
            self.assertEqual(result["coverage"], "incomplete")
            if state == "pending":
                self.assertEqual(result["action"], "continue-search")
            elif state == "read":
                self.assertEqual(result["unbound"], ["scan"])
            else:
                self.assertEqual(result["blocked"], ["scan"])
