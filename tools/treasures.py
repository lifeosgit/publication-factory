"""Read-only consistency check for the three-stage Treasures training example."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

if __package__:
    from .check import read_json, require
else:
    from check import read_json, require


def fields(row, names):
    require(type(row) is dict and row.keys() == set(names.split()),
            f"expected precisely these fields: {names}")


def label(value):
    require(type(value) is str and value.strip(), "expected nonempty text")
    value.encode("utf-8")
    return value


def distinct(values):
    require(type(values) is list and values, "expected nonempty list")
    unique = {label(v) for v in values}
    require(len(unique) == len(values), "duplicate reference")
    return unique


def check(folder):
    """Check the training format only. A human must still review meaning and rights."""
    folder = Path(folder)
    item, item_hash = read_json(folder / "item.json")
    pack, pack_hash = read_json(folder / "creative.json")
    plan, plan_hash = read_json(folder / "plan.json")
    base = "item_id revision mode "
    fields(item, base + "facts defects unknowns comparables price_decision rights availability")
    fields(pack, base + "pack_revision item_sha256 asset variants")
    fields(plan, base + "pack_revision creative_sha256 placements seller_handoff feedback")
    require(pack["item_sha256"] == item_hash, "stale Item Card reference")
    require(plan["creative_sha256"] == pack_hash, "stale Creative Pack reference")
    for doc in (item, pack, plan):
        require(doc["mode"] == "preview", "preview only")
        require(label(doc["item_id"]) == item["item_id"], "mixed items")
        require(type(doc["revision"]) is int and doc["revision"] == item["revision"] > 0,
                "mixed or invalid item revisions")
    for doc in (pack, plan):
        require(type(doc["pack_revision"]) is int and doc["pack_revision"] == pack["pack_revision"] > 0,
                "mixed or invalid creative revisions")

    facts = {}
    require(type(item["facts"]) is list, "expected facts")
    for fact in item["facts"]:
        fields(fact, "id statement source status")
        key = label(fact["id"])
        require(key not in facts, "duplicate fact ID")
        label(fact["source"])
        require(fact["status"] == "verified", "use only verified facts in this exercise")
        facts[key] = label(fact["statement"]).casefold()
    require(distinct(item["defects"]) <= facts.keys(), "missing defect evidence")
    distinct(item["unknowns"])
    require(item["comparables"] == [] and item["price_decision"] == "hold",
            "the exercise has no market evidence or approved price")

    asset = pack["asset"]
    fields(asset, "id file sha256 rights alt")
    label(asset["id"])
    label(asset["alt"])
    require(asset["rights"] == item["rights"] == "training only", "training illustration only")
    path = folder / "owl.jpg"
    require(asset["file"] == path.name and not path.is_symlink() and path.is_file(),
            "expected a regular owl.jpg")
    with path.open("rb") as image:
        digest = hashlib.file_digest(image, "sha256").hexdigest()
    require(digest == asset["sha256"], "changed asset")

    # Training stories use exact fact snippets so corrections are observable offline.
    # This fixture describes one measured height and no other dimensions.
    height = re.fullmatch(r"(\d+(?:[.,]\d+)?) cm tall", facts.get("F3", ""))
    require(height is not None, "expected owl height in F3")
    cm = re.compile(r"\b(\d+(?:[.,]\d+)?)\s*[-\u2010-\u2014]?\s*cm\b", re.I)
    require(all(value == height[1] for value in cm.findall(asset["alt"])),
            "conflicting height in owl image description")
    variants = {}
    require(type(pack["variants"]) is list, "expected variants")
    for row in pack["variants"]:
        fields(row, "variant_id target purpose copy fact_ids asset_ids")
        key = label(row["variant_id"])
        require(key not in variants, "duplicate variant")
        require(row["purpose"] == "editorial", "editorial only")
        require(row["asset_ids"] == [asset["id"]], "unknown asset")
        require(distinct(row["fact_ids"]) == facts.keys(), "missing or unknown fact reference")
        copy = label(row["copy"]).casefold()
        for code, statement in facts.items():
            require(re.search(r"(?<!\w)" + re.escape(statement) + r"(?!\w)", copy),
                    f"missing fact phrase {code}")
        measures = cm.findall(copy)
        require(measures == [height[1]], "conflicting height in owl draft")
        variants[key] = row
    channels = distinct([row["target"] for row in variants.values()])
    require(channels == {"Facebook Page", "Telegram"}, "expected both social channels")

    placements = plan["placements"]
    require(type(placements) is list and len(placements) == len(variants), "incomplete plan")
    for row in placements:
        require(type(row) is dict and row.get("state") == "draft", "draft only")
        require(row.get("disclosure") == "Fictional example with an AI illustration.",
                "missing illustration disclosure")
        creative = {k: v for k, v in row.items() if k not in {"state", "disclosure"}}
        require(variants.pop(label(row.get("variant_id")), None) == creative,
                "changed or repeated placement")
    label(plan["feedback"])
    stock = item["availability"]
    require(stock in ("unknown", "available", "reserved", "held", "sold", "withdrawn"),
            "invalid stock status")
    seller = plan["seller_handoff"]
    fields(seller, "state reason")
    label(seller["reason"])
    if stock != "available":
        require(seller["state"] == "held", f"offer blocked by {stock} stock")
    require(seller["state"] == "held", "seller route held for training")
    return {"item_id": item["item_id"], "revision": item["revision"], "drafts": len(placements),
            "plan_sha256": plan_hash, "seller": "held", "publication_authorized": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    try:
        print(json.dumps(check(parser.parse_args().folder), indent=2))
    except (ValueError, OSError, RecursionError) as exc:
        sys.exit(f"Check failed: {exc}")
