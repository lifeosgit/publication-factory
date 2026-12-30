"""Check one Controller history or one direct private request. No execution or storage."""
import json
from pathlib import Path
import re
import runpy
import sys

# Reuse the sibling checker under isolated Python without changing the import path.
build = runpy.run_path(str(Path(__file__).resolve().with_name("build.py")))
keys, label, require = (build[k] for k in ("keys", "label", "require"))
BINDING = "job project manager manager_version call child child_version intent output return_to resume"


class Hold(Exception):
    """Fixed reason only. Never echo rejected input."""


def check(ok, reason):
    if not ok:
        raise Hold(reason)


def version(versions, name):
    if name == "user":
        return None
    row = versions.get(name)
    check(row is not None, "unverified-version")
    keys(row, "approved loaded")
    check(row["loaded"] == row["approved"] and isinstance(row["loaded"], str)
          and re.fullmatch(r"[0-9]{1,5}(?:\.[0-9]{1,5}){2}", row["loaded"]), "stale-version")
    return row["loaded"]


def replay(packet):
    keys(packet, "system job project manager versions direct events")
    owner, project = label(packet["manager"]), label(packet["project"])
    # Preserve old keys as historical evidence. Never rebind a job in flight.
    check(owner != "chat-to-project", "legacy-manager")
    check(owner in build["ROOTS"], "invalid-manager")
    system = packet["system"]
    keys(system, "coverage names registry")
    inventory = dict(coverage=system["coverage"], names=system["names"], matches=[])
    _, reason = build["check_system"](inventory, system["registry"])
    check(not reason, reason)
    routes = {row["name"]: row for row in system["registry"]}
    direct, versions, events = packet["direct"], packet["versions"], packet["events"]
    require(isinstance(versions, dict) and isinstance(events, list) and 1 <= len(events) <= 25)
    if owner == "user":
        check(direct is not None, "direct-denied")
        keys(direct, "named authorized")
        check(direct["authorized"] is True, "direct-denied")
        label(direct["named"])
    else:
        check(direct is None, "direct-denied")
    root = dict(job=label(packet["job"]), project=project, manager=owner,
                manager_version=version(versions, owner))
    closed, waiting, uncertain = {}, None, False
    for event in events:
        op, key = event["op"], event["key"]
        require(op in ("call", "timeout", "return", "reconcile"))
        delegated = "delegation" in key
        keys(key, BINDING + (" delegation" if delegated else ""))
        call = label(key["call"])
        check(all(key[k] == v for k, v in root.items()), "foreign-job")
        if op == "call":
            keys(event, "op key")
            check(not uncertain, "reconcile-first")
            check(not waiting, "active-call")
            check(call not in closed, "duplicate-call")
            check(len(closed) < (1 if direct else 8), "call-limit")
            child = label(key["child"])
            label(key["resume"])
            check(not direct or direct["named"] == child, "direct-denied")
            route = routes.get(child)
            caller = label(key["return_to"]) if delegated else owner
            context = dict(project=project, intent=key["intent"], caller=caller,
                           return_to=key["return_to"], invocation="explicit")
            if delegated:
                check(not direct, "direct-denied")
                context.update(work_id=call, delegation=key["delegation"])
            # Only reviewed user-facing packages also accept explicit assignments.
            if route and child in build["COMPANIONS"]:
                route = dict(route, caller=caller, return_to=caller, invocation="explicit")
            check(route and key["output"] == route["output"]
                  and build["can_dispatch"](route, context, child, routes), "route-mismatch")
            if delegated:
                check(key["delegation"]["root_work_id"] == root["job"], "foreign-job")
                for parent in key["delegation"]["lineage"][1:]:
                    version(versions, parent)
            check(key["child_version"] == version(versions, child), "stale-version")
            if not direct and child in build["COMPANIONS"]:
                # Earlier packages treated Chat to Project as the manager.
                parts = tuple(map(int, key["child_version"].split(".")))
                minimum = (1, 1, 1) if child == "dot-github-release" else (2, 8, 0)
                check(parts >= minimum, "legacy-specialist")
            waiting = key
            continue
        if call in closed:
            check(event == closed[call], "conflicting-return")
            raise Hold("duplicate-return")
        check(waiting is not None and waiting == key, "unmatched-call")
        check(uncertain == (op == "reconcile"), "reconcile-first" if uncertain else "no-timeout")
        if op == "timeout":
            keys(event, "op key")
            uncertain = True
            continue
        keys(event, "op key status result evidence gap")
        status = event["status"]
        require(status in ("done", "partial", "blocked") or (uncertain and status == "absent"))
        label(event["evidence"])
        if status in ("done", "partial"):
            label(event["result"])
        else:
            require(event["result"] is None)
        if status == "done":
            require(event["gap"] is None)
        else:
            label(event["gap"])
        closed[call] = event
        waiting, uncertain = None, False

    # The latest outcome belongs to one call. Only the manager can resolve prior gaps.
    prior_gaps = [dict(call=ref, child=row["key"]["child"], outcome=row["status"], gap=row["gap"])
                  for ref, row in closed.items() if ref != call and row["gap"] is not None]
    if waiting:
        receipt = dict(status="reconcile" if uncertain else "waiting", key=waiting)
    else:
        receipt = dict(status="returned" if direct else "resume", key=key, outcome=status,
                       result=event["result"], evidence=event["evidence"], gap=event["gap"])
    if prior_gaps:
        receipt["prior_gaps"] = prior_gaps
    return receipt


if __name__ == "__main__":
    try:
        raw = sys.stdin.buffer.read(65537)
        require(len(raw) <= 65536 and len(sys.argv) == 1)
        receipt = replay(json.loads(raw.decode("utf-8"), object_pairs_hook=build["unique"]))
    except Hold as error:
        receipt = dict(status="hold", reason=str(error))
    except (KeyError, TypeError, ValueError, RecursionError):
        print("Invalid dispatch. Check the reviewed fields.", file=sys.stderr)
        sys.exit(2)
    print(json.dumps(receipt, sort_keys=True))
