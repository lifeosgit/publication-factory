"""Regression cases for the fictional competing offers."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from offer_check import review


class OfferCheck(unittest.TestCase):
    def setUp(self):
        self.stock = dict.fromkeys("ABCD", "available")

    def test_competing_bundles_are_alternatives_even_before_a_hold(self):
        result = review(self.stock)
        self.assertEqual(result["bundle_conflicts"], {"A": ["AB", "AC"]})
        self.assertEqual(result["held"], [])
        self.assertFalse(result["sale_authorized"])
        self.assertFalse(result["publication_authorized"])

    def test_reservation_and_repeat(self):
        self.stock["A"] = "reserved"
        first = review(self.stock)
        self.assertEqual(first["held"], ["A", "AB", "AC"])
        self.assertEqual(first["drafts"], ["B", "C", "D"])
        self.assertEqual(review(self.stock, first["held"]), first)

    def test_missing_member_does_not_block_the_other_bundle(self):
        del self.stock["B"]
        self.assertEqual(review(self.stock)["held"], ["B", "AB"])

    def test_holds_need_explicit_review_before_release(self):
        self.stock["A"] = "reserved"
        prior = review(self.stock, held=["D"])
        self.stock["A"] = "available"
        self.assertEqual(review(self.stock, prior["held"])["held"], ["A", "D", "AB", "AC"])
