"""Compare two local Blood Watch files or two ID-based exports. No network."""
import argparse
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

MAX_FILE = 64 << 20
NAME = re.compile(r"[a-zA-Z0-9_-]+/[a-zA-Z0-9_.-]+")


def unique(items):
    data = {}
    for k, v in items:
        if k in data:
            raise ValueError("duplicate JSON key")
        data[k] = v
    return data


def timestamp(ts):
    if not isinstance(ts, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", ts):
        raise ValueError("use UTC timestamps with whole seconds")
    dt = datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ")
    return int((dt - datetime(1970, 1, 1)).total_seconds())


def parse(doc):
    if type(doc) is not dict or type(doc.get("schemaVersion")) is not int or doc["schemaVersion"] != 1:
        raise ValueError("expected schemaVersion 1")
    epoch = timestamp(doc["capturedAt"])
    rows = doc["repos"]
    size = doc["totals"]["repos"]
    if type(size) is not int or type(rows) is not list or not 0 < size == len(rows) <= 100000 or epoch < 0:
        raise ValueError("bad size or timestamp")
    use_ids = "id" in rows[0]
    use_dates = "createdAt" in rows[0] and not use_ids
    by_key, names = {}, set()
    for row in rows:
        name, stars = row["name"], row["stars"]
        if not isinstance(name, str) or not NAME.fullmatch(name) or len(name) > 180:
            raise ValueError("expected owner/repository")
        if name.split("/")[1] in (".", "..") or name.lower() in names:
            raise ValueError("invalid or repeated name")
        if type(stars) is not int or not 0 <= stars < 10**12:
            raise ValueError("invalid stars")
        if ("id" in row) != use_ids or (use_ids and
                (type(row["id"]) is not int or not 0 < row["id"] < 2**64)):
            raise ValueError("missing or invalid repository ID")
        key = str(row["id"]) if use_ids else name.lower()
        if not use_ids and ("createdAt" in row) != use_dates:
            raise ValueError("partial creation dates")
        created = None
        if "createdAt" in row:
            created = timestamp(row["createdAt"])
            if not 0 <= created <= epoch:
                raise ValueError("invalid creation date")
            if use_dates:
                if len(name) > 167:
                    raise ValueError("invalid dated key")
                key += "/" + str(created)
        if key in by_key:
            raise ValueError("duplicate repository ID")
        names.add(name.lower())
        by_key[key] = (name, stars, created)
    return epoch, ("id" if use_ids else "name+created" if use_dates else "name"), by_key


def read(path):
    with Path(path).open("rb") as file:
        raw = file.read(MAX_FILE + 1)
    if len(raw) > MAX_FILE:
        raise ValueError("snapshot exceeds 64 MiB")
    return parse(json.loads(raw.decode("utf-8"), object_pairs_hook=unique))


def matched_keys(a, b):
    keys = a.keys() & b.keys()
    for k in keys:
        first, second = a[k][2], b[k][2]
        if first is not None and second is not None and first != second:
            raise ValueError("conflicting creation dates for one repository")
    return keys


def packet(left, right):
    ta, ka, a = left
    tb, kb, b = right
    if ta >= tb or ka != kb:
        raise ValueError("check time order and identity mode")
    matched_keys(a, b)
    lines = [f"{ta}\t{tb}\t{len(a)}\t{len(b)}\n"]
    for label, group in (("A", a), ("B", b)):
        lines.extend(f"{label}\t{k}\t{stars}\n" for k, (_, stars, _) in group.items())
    raw = "".join(lines).encode("ascii")
    if len(raw) > 16 << 20:
        raise ValueError("normalized stream exceeds 16 MiB")
    return raw


def reference(a, b):
    pairs = [(b[k][1] - a[k][1], k) for k in matched_keys(a, b)]
    lines = [f"{k}\t{a[k][1]}\t{b[k][1]}\t{d}\n"
             for d, k in sorted(pairs, key=lambda item: (-item[0], item[1]))]
    for k in sorted(a.keys() ^ b.keys()):
        lines.append(f"{k}\t-\t{b[k][1]}\tnew\n" if k in b
                     else f"{k}\t{a[k][1]}\t-\tmissing\n")
    return "".join(lines).encode("ascii")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("older")
    cli.add_argument("newer")
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--engine", help="path to your trusted star-delta executable")
    mode.add_argument("--emit", action="store_true", help="write normalized input for Blood")
    args = cli.parse_args()
    left, right = read(args.older), read(args.newer)
    raw = packet(left, right)
    if args.emit:
        sys.stdout.buffer.write(raw)
        return
    a, b = left[2], right[2]
    result = reference(a, b)
    if args.engine:
        check = subprocess.run([str(Path(args.engine).resolve(strict=True))],
                               input=raw, capture_output=True, timeout=20, check=True)
        if check.stdout != result:
            raise ValueError("native output differs from reference")
        result = check.stdout
    print("Identity mode =", left[1], file=sys.stderr)
    if left[1] != "id":
        print("Check renames and reuse of names against GitHub IDs.", file=sys.stderr)
    print("key\tolder_name\tnewer_name\tbefore\tafter\tdelta")
    for line in result.decode("ascii").splitlines():
        k, older, newer, delta = line.split("\t")
        print(k, a.get(k, ("-",))[0], b.get(k, ("-",))[0], older, newer, delta, sep="\t")


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, TypeError, ValueError, RecursionError, subprocess.SubprocessError) as exc:
        sys.exit(f"Comparison stopped ({type(exc).__name__}). Check input and engine.")
