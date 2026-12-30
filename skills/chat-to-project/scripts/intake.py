"""Plan a mixed thread from reviewed local labels. Read stdin and print a private checklist."""
from collections import defaultdict
import json
import re
import sys


STAGES = {"idea": "backlog", "backlog": "backlog", "analysis": "analysis-note",
          "development": "development-delta", "released": "change-request", "archived": "hold"}
KINDS = "idea fact decision proposal question task file output issue rule".split()


def require(condition):
    if not condition:
        raise ValueError("Invalid intake")


def fields(row, names):
    require(type(row) is dict and set(row) == set(names.split()))


def label(key):
    require(type(key) is str and re.fullmatch("[a-z][a-z0-9-]{0,47}", key))
    return key


def mapping(rows):
    require(type(rows) is dict and len(rows) <= 512)
    for key in rows:
        label(key)
    return rows


def labels(items):
    require(type(items) is list and len(items) <= 64)
    result = {label(item) for item in items}
    require(len(result) == len(items))
    return result


def revision(value):
    require(type(value) is int and 0 < value <= 2147483647)


def validate(data):
    fields(data, "coverage projects targets sources units")
    require(data["coverage"] in ("checked", "partial"))
    for key in ("projects", "targets", "sources", "units"):
        mapping(data[key])
    require(data["sources"])
    for group in ("projects", "targets"):
        for row in data[group].values():
            fields(row, "owner purpose names stage verified " +
                   ("project" if group == "targets" else "applied"))
            for key in ("owner", "purpose"):
                if row[key] is not None:
                    label(row[key])
            require(type(row["verified"]) is bool and row["stage"] in STAGES)
            labels(row["names"])
            if group == "targets":
                if row["project"] is not None:
                    label(row["project"])
            else:
                for value in mapping(row["applied"]).values():
                    if value is not None:
                        revision(value)
    for refs in data["sources"].values():
        labels(refs)
    for row in data["units"].values():
        fields(row, "kind revision replaces needs verified")
        require(row["kind"] in KINDS and type(row["verified"]) is bool)
        labels(row["needs"])
        revision(row["revision"])
        if row["replaces"] is not None:
            revision(row["replaces"])
            require(row["replaces"] < row["revision"])


def scope(row):
    return row["owner"], row["purpose"]


def resolve(data):
    """Reconcile all references before choosing even one private draft."""
    projects, targets = data["projects"], data["targets"]
    complete = data["coverage"] == "checked"
    names, scopes = defaultdict(set), defaultdict(set)
    for key, project in projects.items():
        complete &= project["verified"] and None not in scope(project)
        for name in [key, *project["names"]]:
            names[name].add(key)
        scopes[scope(project)].add(key)

    # Connected names include aliases introduced by other references in this packet.
    groups, tokens, links = {}, {}, defaultdict(set)
    for ref, row in targets.items():
        terms = set(row["names"])
        if row["project"] is not None:
            terms.add(row["project"])
        # Two different index aliases can still name the same destination.
        tokens[ref] = terms | {key for term in terms if len(names[term]) == 1 for key in names[term]}
        for name in tokens[ref]:
            links[name].add(ref)
    for ref in sorted(targets):
        if ref in groups:
            continue
        todo = [ref]
        while todo:
            item = todo.pop()
            if item in groups:
                continue
            groups[item] = ref
            for name in tokens[item]:
                todo.extend(links.pop(name, ()))

    members, peers = defaultdict(list), defaultdict(set)
    for ref, group in groups.items():
        members[group].append(ref)
        peers[scope(targets[ref])].add(group)

    result = {}
    for group, refs in members.items():
        rows = [targets[ref] for ref in refs]
        target = targets[group]
        context = scope(target)
        stage = target["stage"]
        terms = {name for ref in refs for name in tokens[ref]}
        ids = {row["project"] for row in rows if row["project"] is not None}
        matches = ids | {key for term in terms | ids for key in names[term]}
        key = next(iter(matches)) if len(matches) == 1 else None
        project = projects.get(key)
        reason = None
        if None in context or not all(row["verified"] for row in rows):
            reason = "verify-identity"
        elif any(scope(row) != context or row["stage"] != stage for row in rows):
            reason = "conflicting-evidence"
        elif len(matches) > 1:
            reason = "ambiguous-project"
        elif project:
            if not project["verified"] or scope(project) != context or project["stage"] != stage:
                reason = "check-project"
        elif ids or not terms or scopes[context] or len(peers[context]) > 1:
            reason = "check-existing"
        elif any(group not in others and
                 all(a == b or b is None for a, b in zip(context, other))
                 for other, others in peers.items()):
            reason = "check-existing"
        elif not complete:
            reason = "incomplete-index"
        elif stage in ("released", "archived"):
            reason = "missing-project"
        for ref in refs:
            result[ref] = (key, None if key else group, reason)
    return result


def route(unit, row, refs, destination, data):
    project, draft, reason = destination
    target = data["targets"].get(refs[0], {})
    stage = target.get("stage")
    action = "hold"
    if not reason:
        applied = data["projects"][project]["applied"] if project else {}
        prior = applied.get(unit)
        if unit in applied and prior is None:
            reason = "verify-readback"
        elif prior == row["revision"]:
            action = "unchanged"
        elif prior is not None and prior > row["revision"]:
            reason = "stale-revision"
        elif prior != row["replaces"] or (prior is None and row["revision"] != 1):
            reason = "check-baseline"
        elif stage == "archived":
            reason = "archived"
        elif stage == "released":
            action = "change-request"
        elif row["kind"] == "idea":
            action = "backlog"
        else:
            action = STAGES[stage]
    return dict(targets=refs, project=project, draft=draft if not reason else None,
                owner=target.get("owner"), stage=stage, action=action, reason=reason)


def intake(data):
    validate(data)
    resolved = resolve(data)
    units, sources = data["units"], data["sources"]
    checklist, drafts = {}, defaultdict(list)
    order, held, unchanged = [], [], []
    remaining = set(sources) | set(units)
    while remaining:
        ready = sorted(k for k in remaining
                       if remaining.isdisjoint(units.get(k, {}).get("needs", [])))
        # A cycle or its dependents must never be scheduled.
        for unit in ready or sorted(remaining):
            row = units.get(unit, {})
            needs = sorted(row.get("needs", []))
            refs = sorted(sources.get(unit, []))
            errors = []
            if not ready:
                errors.append("dependency-cycle")
            if unit not in sources or not row or not refs:
                errors.append("incomplete-source")
            if row and not row["verified"]:
                errors.append("check-source")
            if any(k in held or k not in units for k in needs):
                errors.append("blocked-input")
            destinations = defaultdict(list)
            for ref in refs:
                destinations[resolved.get(ref, (None, ref, "missing-target"))].append(ref)
            represented = {key for key, _, _ in destinations}
            missing = sorted(k for k, project in data["projects"].items()
                             if unit in project["applied"] and k not in represented)
            if missing:
                errors.append("missing-destination")
            routes = []
            for (key, draft, reason), aliases in destinations.items():
                dest = (key, draft, reason or (errors[0] if errors else None))
                routes.append(route(unit, row, aliases, dest, data))
            if errors or any(r["action"] == "hold" for r in routes):
                held.append(unit)
            if any(r["action"] not in ("hold", "unchanged") for r in routes):
                order.append(unit)
            elif unit not in held:
                unchanged.append(unit)
            for r in routes:
                if r["draft"]:
                    drafts[r["draft"]].append(unit)
            checklist[unit] = dict(kind=row.get("kind"), revision=row.get("revision"), needs=needs,
                                   routes=routes, issues=errors, missing_destinations=missing)
            remaining.remove(unit)
    return dict(review_only=True, coverage=data["coverage"], checklist=checklist, drafts=dict(drafts),
                order=order, held=held, unchanged=unchanged)


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs))
    return result


if __name__ == "__main__":
    try:
        raw = sys.stdin.buffer.read(1048577)
        require(len(raw) <= 1048576)
        packet = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
        print(json.dumps(intake(packet), sort_keys=True))
    except (ValueError, TypeError, KeyError, RecursionError):
        print("Invalid private intake. Check fields, labels and revisions.", file=sys.stderr)
        sys.exit(2)
