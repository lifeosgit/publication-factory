"""Exercise the offline Chat to Project planner with invented decisions."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

HELPER = Path(__file__).resolve().parents[1] / "skills/chat-to-project/scripts/plan.py"


class ProjectPlan(unittest.TestCase):
    def setUp(self):
        self.oak = dict(id="a", key="venue", value="Oak")
        self.pine = dict(id="b", key="venue", value="Pine")
        self.outputs = [dict(id="sign", needs=["venue"]), dict(id="sort", needs=[])]
        self.first = dict(decisions=[self.oak], outputs=self.outputs)

    def invoke(self, packet, valid=True):
        raw = packet if isinstance(packet, str) else json.dumps(packet)
        result = subprocess.run([sys.executable, str(HELPER)], input=raw,
                                capture_output=True, text=True, timeout=5)
        self.assertEqual(result.returncode, 0 if valid else 2, result.stderr)
        if valid:
            return json.loads(result.stdout)
        self.assertIn("Invalid plan input", result.stderr)
        self.assertFalse(result.stdout)

    def test_original_correction_and_repeat(self):
        self.assertEqual(self.invoke(self.first)["current"], {"venue": "Oak"})
        revised = dict(self.first, decisions=[self.oak, dict(self.pine, replaces=["a"])])
        result = self.invoke(dict(revised, previous=self.first))
        self.assertEqual(result["current"], {"venue": "Pine"})
        self.assertEqual(result["changed"], ["sign"])
        self.assertEqual(result["unchanged"], ["sort"])
        self.assertEqual(self.invoke(dict(revised, previous=revised))["changed"], [])

    def test_conflict_and_missing_input_only_block_dependents(self):
        outputs = self.outputs + [dict(id="map", needs=["venue", "address"])]
        result = self.invoke(dict(decisions=[self.oak, self.pine], outputs=outputs))
        self.assertEqual(result["conflicts"], {"venue": ["a", "b"]})
        self.assertEqual(result["missing"], ["address"])
        self.assertEqual(result["current"], {})
        self.assertEqual(result["held"], {"sign": ["venue"], "map": ["address", "venue"]})
        self.assertEqual(result["ready"], ["sort"])

    def test_only_explicit_replacements_resolve_contenders(self):
        third = dict(id="c", key="venue", value="Birch", replaces=["a"])
        packet = dict(self.first, decisions=[self.oak, self.pine, third])
        self.assertEqual(self.invoke(packet)["conflicts"], {"venue": ["b", "c"]})
        third["replaces"].append("b")
        self.assertEqual(self.invoke(packet)["current"], {"venue": "Birch"})

    def test_equivalent_decisions_leave_outputs_unchanged(self):
        same = dict(self.oak, id="c")
        packet = dict(self.first, decisions=[self.oak, same], previous=self.first)
        self.assertEqual(self.invoke(packet)["changed"], [])

    def test_missing_or_mutated_history_is_rejected(self):
        for edits in (dict(decisions=[]), dict(decisions=[dict(self.pine, id="a")]),
                      dict(outputs=self.outputs[:1])):
            self.invoke(dict(self.first, previous=self.first, **edits), valid=False)

    def test_duplicate_ids_and_invalid_replacements(self):
        for row in (self.oak, dict(self.pine, id="a"), dict(self.pine, replaces=["b"]),
                    dict(self.pine, replaces=["x"]), dict(self.pine, replaces=["a", "a"]),
                    dict(self.pine, key="time", replaces=["a"])):
            self.invoke(dict(self.first, decisions=[self.oak, row]), valid=False)
        self.invoke(dict(self.first, outputs=self.outputs * 2), valid=False)

    def test_reject_invalid_input_without_a_partial_plan(self):
        for raw in ('{"decisions":[],"decisions":[],"outputs":[{"id":"a","needs":[]}]}',
                    "invalid", [], dict(self.first, previous=None),
                    dict(self.first, previous=dict(self.first, previous=self.first)),
                    dict(self.first, outputs=[]), dict(self.first, authorized=True),
                    dict(self.first, decisions=[dict(self.oak, value=False)])):
            self.invoke(raw, valid=False)

    def test_lost_dependency_cannot_clear_a_hold(self):
        before = dict(self.first, decisions=[self.oak, self.pine])
        dropped = dict(before, outputs=[dict(id="sign", needs=[]), self.outputs[1]])
        result = self.invoke(dict(dropped, previous=before))
        self.assertEqual(result["ready"], ["sort"])
        self.assertEqual(result["held"], {"sign": ["venue"]})
        self.assertEqual(result["removed_needs"], {"sign": ["venue"]})
        self.assertEqual(result["unchanged"], ["sort"])
        self.assertFalse(result["accept_baseline"])
        self.assertEqual(self.invoke(dict(dropped, previous=before)), result)
        restored = self.invoke(dict(before, previous=before))
        self.assertEqual(restored["held"], {"sign": ["venue"]})
        self.assertTrue(restored["accept_baseline"])
        fixed = dict(before, decisions=[*before["decisions"],
                     dict(id="c", key="venue", value="Pine", replaces=["a", "b"])])
        self.assertEqual(self.invoke(dict(fixed, previous=before))["changed"], ["sign"])
        self.assertEqual(self.invoke(dict(fixed, previous=fixed))["changed"], [])

    def test_removed_key_requires_review_even_if_replaced_with_another(self):
        for before in [self.first, dict(self.first, decisions=[])]:
            packet = dict(before, previous=before, outputs=[
                dict(id="sign", needs=["time"]), self.outputs[1]])
            plan = self.invoke(packet)
            self.assertEqual(plan["removed_needs"], {"sign": ["venue"]})
            self.assertEqual(plan["held"], {"sign": ["time", "venue"]})
            self.assertFalse(plan["accept_baseline"])
            self.assertEqual(plan["missing"], ["time"])
