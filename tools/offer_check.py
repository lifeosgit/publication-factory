"""Offline exercise. Six fictional seller drafts compete for four physical copies."""
import json

OFFERS = {"A": ("A",), "B": ("B",), "C": ("C",), "D": ("D",),
          "AB": ("A", "B"), "AC": ("A", "C")}


def review(stock, held=()):
    """Flag alternative bundles and extend existing holds without changing stock."""
    bundles = {}
    blocked = set(held)
    for offer, members in OFFERS.items():
        if len(members) > 1:
            for item in members:
                bundles.setdefault(item, []).append(offer)
        if any(stock.get(item) != "available" for item in members):
            blocked.add(offer)
    return {
        "bundle_conflicts": {k: v for k, v in bundles.items() if len(v) > 1},
        "held": [name for name in OFFERS if name in blocked],
        "drafts": [name for name in OFFERS if name not in blocked],
        "sale_authorized": False,
        "publication_authorized": False,
    }


if __name__ == "__main__":
    stock = dict.fromkeys("ABCD", "available")
    before = review(stock)
    stock["A"] = "reserved"
    after = review(stock, before["held"])
    repeat = review(stock, after["held"])
    print(json.dumps({"before": before, "reserved_A": after, "repeat_unchanged": repeat == after},
                     indent=2))
