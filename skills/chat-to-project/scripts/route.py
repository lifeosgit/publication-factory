"""Recommend one route from reviewed facts. Read stdin and write stdout only."""
import json
import sys

LIMIT = 4096
POSITIVE = "ended accepted history files dependencies recovery saves privacy".split()
NEGATIVE = "active uncertain pending".split()


def require(ok):
    if not ok:
        raise ValueError


def unique(pairs):
    row = dict(pairs)
    require(len(row) == len(pairs))
    return row


def fields(row, flags, *other):
    require(set(row) == {"mode", *flags, *other})
    require(all(row[k] is None or type(row[k]) is bool for k in flags))


def advice(action, *blockers):
    return {"action": action, "blockers": list(blockers), "advisory_only": True}


def scope(row):
    fields(row, ["ongoing", "distinct_context", "isolated_check", "agent_ready"],
           "outcome", "inventory", "jobs")
    outcome, inventory, jobs = row["outcome"], row["inventory"], row["jobs"]
    require(outcome in ("one", "mixed", "unknown"))
    require(inventory in ("match", "clear", "unknown", "conflict"))
    require(jobs is None or (type(jobs) is int and jobs >= 0))

    holds = ["inventory-" + inventory] if inventory in ("conflict", "unknown") else []
    if outcome != "one":
        return advice("split-outcomes" if outcome == "mixed" else "clarify-outcome",
                      "outcome", *holds)
    if holds:
        return advice("review-inventory", *holds)
    if inventory == "match":
        return advice("reuse")
    context = ("ongoing", "distinct_context")
    if all(row[k] for k in context):
        return advice("project-draft")
    if not any(row[k] is False for k in context):
        return advice("check-scope", *(k for k in context if row[k] is None))
    if jobs is None:
        return advice("check-scope", "jobs")
    if jobs >= 2:
        return advice("skill-draft")
    if row["isolated_check"] and row["agent_ready"]:
        return advice("temporary-agent")
    return advice("task")


def capability(row):
    fields(row, ["native", "python", "gap", "directory"], "connector")
    connector = row["connector"]
    require(connector in ("approved", "absent", "insufficient", "unknown",
                          "metered", "paid", "install", "new-access"))
    if row["native"]:
        return advice("native")
    if row["python"]:
        return advice("local-python")
    gaps = [k for k in ("native", "python") if row[k] is None]
    if connector == "unknown":
        gaps.append("connector")
    if gaps:
        return advice("manual", *gaps)
    if connector == "approved":
        return advice("approved-connector")
    if row["gap"] and row["directory"]:
        return advice("search-directory", "connector-" + connector)
    return advice("manual", "connector-" + connector,
                  *(k for k in ("gap", "directory") if not row[k]))


def finish(row):
    fields(row, POSITIVE + NEGATIVE)
    gaps = [k for k in POSITIVE if row[k] is not True]
    gaps.extend(k for k in NEGATIVE if row[k] is not False)
    if not gaps:
        return advice("offer-archive-or-keep")
    if any(row[k] is None for k in gaps) or {"ended", "privacy", "active", "uncertain"} & set(gaps):
        return advice("keep", *gaps)
    return advice("handoff-first", *gaps)


if __name__ == "__main__":
    try:
        raw = sys.stdin.buffer.read(LIMIT + 1)
        require(len(raw) <= LIMIT and len(sys.argv) == 1)
        packet = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
        require(isinstance(packet, dict))
        handler = {"scope": scope, "capability": capability, "finish": finish}[packet["mode"]]
        print(json.dumps(handler(packet), sort_keys=True))
    except (ValueError, KeyError, TypeError, RecursionError):
        print("Invalid route. Check mode, fields and evidence types.", file=sys.stderr)
        sys.exit(2)
