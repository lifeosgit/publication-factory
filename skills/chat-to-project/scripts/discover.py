"""Reconcile reviewed search results. No I/O beyond stdin and stdout."""
import json
import re
import sys

CHANNELS = set("thread chats projects attachments runs drive library workspace connected".split())
KINDS = set("seed project decision correction task file output rule run".split())
LIMIT = 1024 * 1024


def require(ok):
    if not ok:
        raise ValueError("Check the inventory.")


def unique(pairs):
    require(len(pairs) == len(dict(pairs)))
    return dict(pairs)


def fields(row, keys):
    require(isinstance(row, dict) and set(row) == set(keys.split()))


def label(value):
    require(isinstance(value, str) and re.fullmatch("[a-z][a-z0-9-]{0,47}", value))
    return value


def labels(values):
    require(isinstance(values, list) and len(values) <= 128)
    result = {label(x) for x in values}
    require(len(result) == len(values))
    return result


def identity(row):
    for key in ("project", "owner", "purpose"):
        if row[key] is not None:
            label(row[key])
    return labels(row["names"])


def discover(packet):
    fields(packet, "target channels records")
    target, channels = packet["target"], packet["channels"]
    fields(target, "project owner purpose names")
    terms = identity(target)
    require(isinstance(channels, dict) and CHANNELS <= set(channels) and len(channels) <= 64)
    pending, gaps, limited = set(), set(), set()
    for key, status in channels.items():
        label(key)
        require(status in ("searched", "pending", "partial", "unavailable", "excluded"))
        if status == "pending":
            pending.add(key)
        if status in ("partial", "unavailable"):
            gaps.add(key)
        if status == "excluded":
            limited.add(key)

    records = {}
    require(isinstance(packet["records"], list) and len(packet["records"]) <= 1000)
    for row in packet["records"]:
        fields(row, "ref channel kind state project owner purpose names links")
        ref = label(row["ref"])
        require(row["kind"] in KINDS and row["state"] in ("read", "pending", "blocked", "partial"))
        require(row["channel"] in channels and row["channel"] not in limited)
        require(channels[row["channel"]] != "unavailable" or row["state"] == "blocked")
        identity(row)
        labels(row["links"])
        require(ref not in records or row == records[ref])
        records[ref] = row

    key = target["project"]
    # Examine collisions before expanding any aliases, regardless of input order.
    disputed = {name for row in records.values()
                if row["project"] and row["project"] != key
                and not any(target[k] and row[k] and target[k] != row[k]
                            for k in ("owner", "purpose"))
                for name in row["names"]}
    seeds = {ref for ref, row in records.items() if row["kind"] == "seed"}
    require(len(seeds) <= 1)
    linked = set(seeds)
    accepted, conflicts, candidates, blocked = set(), set(), set(), set()
    unbound = set()
    # Only opened matching records can expand the search. Revisit earlier
    # candidates when a renamed source or a new dependency is discovered.
    while True:
        before = len(accepted)
        for ref, row in records.items():
            if ref in accepted:
                continue
            same_id = key is not None and key == row["project"]
            same_context = all(target[k] and target[k] == row[k] for k in ("owner", "purpose"))
            overlap = bool(terms.intersection(row["names"]))
            different_scope = any(target[k] and row[k] and target[k] != row[k]
                                  for k in ("owner", "purpose"))
            if different_scope or (key and row["project"] and not same_id):
                if ref in linked or same_id:
                    conflicts.add(ref)
                continue
            if row["state"] == "pending":
                pending.add(row["channel"])
                continue
            if row["state"] != "read":
                blocked.add(ref)
                continue
            if key and (same_id or ref in seeds) and not same_context:
                unbound.add(ref)
                continue
            if key is None and row["project"]:
                if ref in linked or (same_context and overlap):
                    candidates.add(row["project"])
                    unbound.discard(ref)
                else:
                    unbound.add(ref)
                continue
            if row["project"] is None and disputed.intersection(row["names"]):
                unbound.add(ref)
                continue
            if not (same_id or ref in seeds or (same_context and (ref in linked or overlap))):
                unbound.add(ref)
                continue
            accepted.add(ref)
            terms.update(row["names"])
            linked.update(row["links"])
        if before == len(accepted):
            break

    unbound -= accepted | conflicts
    unresolved = linked - accepted - conflicts - blocked
    opening = {r for r in unresolved if r not in records or records[r]["state"] == "pending"}
    if pending or opening:
        action = "continue-search"
    elif conflicts or candidates or unresolved or unbound:
        action = "verify-identity"
    elif not accepted:
        action = "missing-source"
    elif key:
        action = "reuse" if any(records[r]["project"] == key for r in accepted) else "verify-identity"
    else:
        action = "private-draft"
    evidence = {}
    for ref in sorted(accepted):
        evidence.setdefault(records[ref]["kind"], []).append(ref)
    return {
        "action": action, "evidence": evidence, "candidates": sorted(candidates),
        "unbound": sorted(unbound), "conflicts": sorted(conflicts), "terms": sorted(terms),
        "check_links": sorted(unresolved), "pending": sorted(pending),
        "gaps": sorted(gaps), "blocked": sorted(blocked), "excluded": sorted(limited),
        "searched": sorted(k for k, v in channels.items() if v == "searched"),
        "coverage": "declared-scope" if not gaps and not blocked and action in
                    ("reuse", "private-draft") else "incomplete",
    }


if __name__ == "__main__":
    try:
        raw = sys.stdin.buffer.read(LIMIT + 1)
        require(len(raw) <= LIMIT)
        data = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
        print(json.dumps(discover(data), sort_keys=True, indent=2))
    except (ValueError, TypeError, RecursionError, KeyError):
        print("Invalid private inventory. Check field types, source coverage and unique labels.",
              file=sys.stderr)
        sys.exit(2)
