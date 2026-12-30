"""Compare reviewed project metadata on stdin. Read-only. No imports from the project."""
from collections import defaultdict
import json
import re
import sys


def require(condition):
    if not condition:
        raise ValueError("Invalid inventory")


def fields(row, names):
    require(type(row) is dict and set(row) == set(names.split()))


def label(value):
    require(type(value) is str and re.fullmatch(r"[a-z][a-z0-9-]{0,63}", value))
    return value


def labels(items):
    require(type(items) is list and len(items) <= 512)
    values = {label(item) for item in items}
    require(len(values) == len(items))
    return values


def inventory(data):
    fields(data, "project coverage objects views jobs")
    label(data["project"])
    require(data["coverage"] in ("checked", "partial"))
    names, rows, groups = {}, {}, {}
    for group in ("objects", "views", "jobs"):
        items = data[group]
        require(type(items) is list and len(items) <= 512)
        for row in items:
            key = label(row["id"])
            require(key not in rows)
            rows[key], groups[key] = row.copy(), group
    require(data["objects"])

    for item in data["objects"]:
        fields(item, "id aliases class owner writer masters writers")
        key = item["id"]
        require(item["class"] in ("operational", "technical", "personal", "shareable"))
        for role in ("owner", "writer"):
            if item[role] is not None:
                label(item[role])
        for collection in ("masters", "writers"):
            require(type(item[collection]) is dict)
            for location, value in item[collection].items():
                label(location)
                label(value)
        aliases = labels(item["aliases"])
        require(not aliases.intersection(rows) and not aliases.intersection(names))
        for alias in aliases | {key}:
            names[alias] = key
        rows[key]["aliases"] = sorted(aliases)

    def resolve(value):
        return names.get(label(value), value)

    for view in data["views"]:
        fields(view, "id audience mode needs")
        require(view["audience"] in ("restricted", "internal", "public"))
        require(view["mode"] in ("derived", "editable"))
        require(type(view["needs"]) is dict and view["needs"])
        needs = {}
        for alias, pair in view["needs"].items():
            target = resolve(alias)
            require(target not in needs and type(pair) is list and len(pair) == 2)
            needs[target] = [label(p) for p in pair]
        rows[view["id"]]["needs"] = needs

    for job in data["jobs"]:
        fields(job, "id purpose writer targets state effect")
        label(job["purpose"])
        label(job["writer"])
        require(job["state"] in ("idle", "active", "unknown", "disabled"))
        require(job["effect"] in ("verified", "none", "unknown"))
        targets = labels(job["targets"])
        canonical = {resolve(k) for k in targets}
        require(targets and len(targets) == len(canonical))
        rows[job["id"]]["targets"] = sorted(canonical)
    return groups, rows


def audit(packet):
    require(type(packet) is dict)
    data = packet.copy()
    previous = data.pop("previous", None)
    groups, rows = inventory(data)
    issues = defaultdict(set)
    if data["coverage"] == "partial":
        for key in rows:
            issues[key].add("incomplete-inventory")

    old = {}
    if "previous" in packet:
        prior_groups, old = inventory(previous)
        require(data["project"] == previous["project"])
        prior_names = {alias: k for k, v in old.items() for alias in [k, *v.get("aliases", [])]}
        for key, row in rows.items():
            for alias in [key, *row.get("aliases", [])]:
                if alias in prior_names and prior_names[alias] != key:
                    issues[key].add("alias-reassigned")
        for key, before in old.items():
            if key not in rows:
                issues[key].add("missing-record")
                if prior_groups[key] == "jobs" or before.get("mode") == "editable":
                    targets = before.get("targets", before.get("needs"))
                    for target in targets:
                        if groups.get(target) == "objects":
                            issues[target].add("lost-writer")
                continue
            require(groups[key] == prior_groups[key])
            now = rows[key]
            if groups[key] == "objects":
                if set(before["aliases"]) - set(now["aliases"]):
                    issues[key].add("lost-alias")
                if any(before[field] != now[field] for field in ("owner", "writer", "class")):
                    issues[key].add("review-authority")
                if before["masters"] and before["masters"].keys().isdisjoint(now["masters"]):
                    issues[key].add("review-relocation")
            elif groups[key] == "views":
                if before["needs"].keys() - now["needs"].keys():
                    issues[key].add("lost-input")
                if before["audience"] != now["audience"]:
                    issues[key].add("review-audience")
            elif any(before[k] != now[k] for k in ("purpose", "writer", "targets")):
                issues[key].add("review-job")
                for target in before["targets"]:
                    if groups.get(target) == "objects":
                        issues[target].add("check-job")

    masters, jobs = {}, defaultdict(list)
    for key, row in rows.items():
        if groups[key] != "objects":
            continue
        if row["owner"] is None or row["writer"] is None:
            issues[key].add("missing-authority")
        if len(row["masters"]) != 1:
            issues[key].add("competing-masters" if row["masters"] else "missing-master")
        else:
            location, revision = next(iter(row["masters"].items()))
            masters[key] = [location, revision]
            if row["writers"].get(row["writer"]) != location:
                issues[key].add("repair-write-target")
        if row["writers"].keys() - {row["writer"]}:
            issues[key].add("unapproved-writer")

    for key, row in rows.items():
        if groups[key] != "jobs":
            continue
        if row["effect"] == "unknown":
            issues[key].add("unknown-effect")
        if any(groups.get(k) != "objects" for k in row["targets"]):
            issues[key].add("missing-input")
        if row["state"] == "disabled":
            continue
        jobs[row["purpose"]].append(key)
        if row["state"] in ("active", "unknown"):
            issues[key].add("active-run" if row["state"] == "active" else "unknown-effect")
        for target in row["targets"]:
            if groups.get(target) == "objects" and row["writer"] != rows[target]["writer"]:
                issues[key].add("unapproved-writer")
    for peers in jobs.values():
        if len(peers) > 1:
            for key in peers:
                issues[key].add("shadow-job")

    for key, row in rows.items():
        if groups[key] == "jobs":
            if key in issues:
                for target in row["targets"]:
                    if groups.get(target) == "objects":
                        issues[target].add("check-job")
            continue
        if groups[key] != "views":
            continue
        for target, source in row["needs"].items():
            if groups.get(target) != "objects":
                issues[key].add("missing-input")
                continue
            if row["mode"] == "editable":
                issues[key].add("writable-copy")
                issues[target].add("check-copy")
            if target in masters and masters[target] != source:
                issues[key].add("wrong-source" if masters[target][0] != source[0] else "stale-view")
            kind = rows[target]["class"]
            if ((kind == "personal" and row["audience"] != "restricted")
                    or (kind != "shareable" and row["audience"] == "public")):
                issues[key].add("privacy")

    for key, row in rows.items():
        if groups[key] == "views" or (groups[key] == "jobs" and row["state"] != "disabled"):
            if any(k in issues for k in row.get("needs", row.get("targets"))):
                issues[key].add("held-input")

    changed = {key for key in rows if rows[key] != old.get(key)}
    ready = rows.keys() - issues.keys()
    return dict(held={k: sorted(v) for k, v in issues.items()},
                ready=sorted(ready),
                changed=sorted(changed), unchanged=sorted(rows.keys() - changed),
                accept_baseline=not issues, review_only=True)


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs))
    return result


if __name__ == "__main__":
    try:
        raw = sys.stdin.buffer.read(1_048_577)
        require(len(raw) <= 1_048_576)
        print(json.dumps(audit(json.loads(raw.decode("utf-8"), object_pairs_hook=unique)), sort_keys=True))
    except (ValueError, TypeError, KeyError, RecursionError):
        sys.exit("Invalid project inventory. Reconcile the fields, identity and aliases.")
