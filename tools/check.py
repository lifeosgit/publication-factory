"""Local consistency check for the two bundled v1 contracts. Never sends data."""
import argparse
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAX_BYTES = 4 * 1024 * 1024


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def unique_keys(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate JSON key")
    return obj


def read_json(path):
    require(path.is_file() and not path.is_symlink(), "expected regular JSON file")
    with path.open("rb") as f:
        raw = f.read(MAX_BYTES + 1)
    require(len(raw) <= MAX_BYTES, "JSON exceeds 4 MiB")
    obj = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_keys)
    return obj, hashlib.sha256(raw).hexdigest()


def shape(value, spec, at="$"):
    """Only the fixed subset used by these local schemas. No external refs."""
    kind = spec["type"]
    expected = {"object": dict, "array": list, "string": str, "integer": int}
    require(type(value) is expected[kind], f"{at}: expected {kind}")
    if kind == "object":
        require(value.keys() == spec["properties"].keys(), f"{at}: missing or extra fields")
        for key, field in spec["properties"].items():
            shape(value[key], field, f"{at}.{key}")
    elif kind == "array":
        require(spec["minItems"] <= len(value) <= spec["maxItems"], f"{at}: invalid count")
        seen = set()
        for i, item in enumerate(value):
            shape(item, spec["items"], f"{at}[{i}]")
            fingerprint = json.dumps(item, sort_keys=True)
            require(fingerprint not in seen, f"{at}: duplicate entry")
            seen.add(fingerprint)
    elif kind == "integer":
        require(value >= spec["minimum"], f"{at}: too small")
    else:
        value.encode("utf-8")
        require(value.strip() and "\x00" not in value, f"{at}: empty or invalid text")
        require(len(value) <= spec.get("maxLength", 10000), f"{at}: too long")
        if "pattern" in spec:
            pattern = spec["pattern"]
            match = re.fullmatch if pattern.startswith("^") else re.search
            require(match(pattern, value), f"{at}: wrong format")
        if "enum" in spec:
            require(value in spec["enum"], f"{at}: unsupported value")
        if "const" in spec:
            require(value == spec["const"], f"{at}: expected {spec['const']}")


def read_contract(path, name):
    schema, _ = read_json(ROOT / "contract" / (name + ".schema.json"))
    data, digest = read_json(path)
    shape(data, schema)
    return data, digest


def person(value):
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def index(rows):
    items = {row["id"]: row for row in rows}
    require(len(items) == len(rows), "duplicate identifier")
    return items


def inspect_packet(path, plan=None):
    output = None
    plan_digest = None
    data, digest = read_contract(path, "handoff")
    review = data["review"]
    require(person(review["creator"]) != person(review["reviewer"]), "self-review")
    facts = index(data["facts"])
    assets = index(data["assets"])
    names = set()
    for asset in assets.values():
        require(set(asset["fact_ids"]) <= facts.keys(), "unknown asset fact")
        file = path.parent / asset["path"]
        require(not file.parent.is_symlink() and not file.is_symlink(), "asset symlink")
        require(file.resolve().is_relative_to(path.parent.resolve()), "outside job")
        require(file.is_file() and file.stat().st_size > 0, "missing or empty asset")
        name = file.name.casefold()
        require(name not in names and not name.endswith("."), "ambiguous asset path")
        names.add(name)
        with file.open("rb") as f:
            actual = hashlib.file_digest(f, "sha256").hexdigest()
        require(actual == asset["sha256"], "changed asset")
    if plan is not None:
        output, plan_digest = read_contract(plan, "publication")
        require(output["handoff_sha256"] == digest, "stale handoff")
        for key in ("job_id", "revision"):
            require(output[key] == data[key], f"{key} mismatch")
        rows = output["placements"]
        require(sorted(r["target"] for r in rows) == sorted(data["targets"]),
                "expected exactly one draft per requested channel")
        for row in rows:
            require(set(row["asset_ids"]) <= assets.keys(), "unknown asset")
            attached = {ref for key in row["asset_ids"] for ref in assets[key]["fact_ids"]}
            require(set(row["fact_ids"]) <= attached, "fact unrelated to selected assets")
    receipt = {"job_id": data["job_id"], "revision": data["revision"],
            "handoff_sha256": digest, "plan_sha256": plan_digest,
            "assets": len(assets),
            "drafts": 0 if plan is None else len(rows), "mode": "preview",
            "result": "consistent", "publication_authorized": False}


    return data, output, receipt


def check(path, plan=None):
    return inspect_packet(path, plan)[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("handoff", type=Path)
    parser.add_argument("--plan", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(check(args.handoff, args.plan), indent=2))
    except (ValueError, OSError, RecursionError, RuntimeError) as err:
        print("HOLD:", err, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
