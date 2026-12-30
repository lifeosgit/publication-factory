"""Private maintenance proposals from fictional host evidence only."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

SKILL = Path(__file__).resolve().parents[1] / "skills/chat-to-project"


def example():
    guide = (SKILL / "references/Maintenance.md").read_text(encoding="utf-8")
    return json.loads(guide.split("```json\n")[1].split("```")[0])


class Maintenance(unittest.TestCase):
    def check(self, packet, valid=True):
        raw = packet if isinstance(packet, bytes) else json.dumps(packet).encode()
        with TemporaryDirectory() as root:
            result = subprocess.run([sys.executable, "-I", "-B", SKILL / "scripts/maintenance.py"],
                                    input=raw, cwd=root, capture_output=True, timeout=5)
            self.assertEqual(list(Path(root).iterdir()), [])
        self.assertEqual(result.returncode, 0 if valid else 2, result.stderr)
        self.assertNotIn(b"fictional-marker", result.stdout + result.stderr)
        self.assertNotIn(b"Traceback", result.stderr)
        if valid:
            self.assertFalse(result.stderr)
            plan = json.loads(result.stdout)
            self.assertTrue(plan["plan_only"])
            return plan
        self.assertFalse(result.stdout)

    def test_manual_default_and_private_report_do_not_authorize_an_update(self):
        data = example()
        report = self.check(data)
        self.assertEqual((report["task"], report["policy"], report["update"]),
                         ("reuse", "ask", "ask"))
        del data["schedule"]
        manual = self.check(data)
        self.assertEqual((manual["schedule"], manual["task"]), ("off", "leave"))
        self.assertEqual(self.check({"package": "chat-to-project"})["update"], "hold")

    def test_schedule_create_repeat_change_and_pause_one_matching_task(self):
        data = dict(example(), tasks=[{"binding": "other", "schedule": "weekly"}])
        self.assertEqual(self.check(dict(data, schedule_consent=False))["task"], "need-consent")
        self.assertEqual(self.check(dict(data, schedule="off"))["task"], "already-off")
        self.assertEqual(self.check(data)["task"], "create")
        data["tasks"].append({"binding": "garden", "schedule": "weekly"})
        self.assertEqual(self.check(data)["task"], "reuse")
        data["schedule"] = "daily"
        self.assertEqual(self.check(data)["task"], "change")
        data["tasks"][1]["schedule"] = "daily"
        self.assertEqual(self.check(data)["task"], "reuse")
        data["schedule"] = "off"
        self.assertEqual(self.check(data)["task"], "pause")
        data["tasks"][1]["schedule"] = "off"
        self.assertEqual(self.check(data)["task"], "reuse")

    def test_unknown_and_duplicate_tasks_require_reconciliation(self):
        data = dict(example(), policy="auto", auto_consent=True)
        for tasks in (None, data["tasks"] * 2, [{"binding": "garden", "schedule": None}],
                      [{"binding": None, "schedule": "daily"}]):
            with self.subTest(tasks=tasks):
                plan = self.check(dict(data, tasks=tasks))
                self.assertEqual((plan["task"], plan["update"]), ("reconcile", "hold"))
        self.assertEqual(self.check(dict(data, binding=None))["task"], "reconcile")

    def test_patch_needs_separate_consent_and_all_checks(self):
        data = dict(example(), policy="auto", auto_consent=True)
        self.assertEqual(self.check(data)["update"], "auto-eligible")
        for flag in ("trusted", "verified", "customized", "active", "compatible",
                     "access_changed", "auto_consent"):
            missing = data.copy()
            del missing[flag]
            for packet in (missing, dict(data, **{flag: not data[flag]})):
                with self.subTest(flag=flag, value=packet.get(flag)):
                    self.assertEqual(self.check(packet)["update"],
                                     "ask" if flag == "auto_consent" else "hold")
        self.assertEqual(self.check(dict(data, policy="ask"))["update"], "ask")
        self.assertEqual(self.check(dict(data, repository="fictional-marker"))["update"], "hold")
        del data["schedule"]
        self.assertEqual(self.check(dict(data, binding=None))["update"], "ask")

    def test_numeric_versions_and_stable_only_per_package(self):
        data = dict(example(), installed="2.7.9", policy="auto", auto_consent=True)
        for version, expected in (("2.7.10", "auto-eligible"), ("2.10.0", "ask"),
                                  ("3.0.0", "ask"), ("2.7.10-beta", "hold"),
                                  ("2.7.010", "hold"), (None, "hold")):
            with self.subTest(version=version):
                self.assertEqual(self.check(dict(data, candidate=version))["update"], expected)
        for package in ("chat-to-project", "dot-workflow-builder", "dot-github-release"):
            packet = dict(data, package=package, installed="2.7.10")
            self.assertEqual(self.check(packet)["reason"], "no-downgrade")
            self.assertEqual(self.check(dict(packet, candidate="2.7.10"))["reason"], "current")
            self.assertEqual(self.check(dict(packet, installed="2.7.0-rc1"))["update"], "hold")

    def test_reject_ambiguous_or_extra_input_without_echo(self):
        data = example()
        for packet in (dict(data, auto_consent=1), dict(data, active="false"),
                       dict(data, schedule="hourly"), dict(data, policy="always"),
                       dict(data, tasks=[{"name": "fictional-marker"}]),
                       dict(data, package="fictional-marker"), dict(data, notes="fictional-marker"),
                       b'{"package":"chat-to-project","repository":NaN}',
                       b'{"package":"chat-to-project","policy":"ask","policy":"auto"}',
                       b'{"package":"chat-to-project"}' + b" " * 16384, b"\xff"):
            self.check(packet, valid=False)
