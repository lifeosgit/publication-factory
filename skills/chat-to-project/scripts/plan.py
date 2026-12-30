"""Plan private drafts from reviewed JSON on stdin. No storage or network.

Report current values, conflicting decision IDs, missing keys, ready output IDs
and held outputs with blocking keys. Compare output dependencies with the
optional previous input to list changed and unchanged IDs. Readiness applies
only to the declared dependencies. It grants no permission to act.
"""
import json
import re
import sys


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_.-]+", value):
        raise ValueError("Use short identifiers with letters, digits, dots, _ or -.")
    return value


def names(values):
    if not isinstance(values, list):
        raise ValueError("Expected a list of identifiers.")
    result = sorted(identifier(value) for value in values)
    if len(set(result)) != len(result):
        raise ValueError("Repeated dependency or replacement.")
    return result


def snapshot(data):
    if (not isinstance(data, dict) or set(data) != {"decisions", "outputs"}
            or not isinstance(data["decisions"], list)
            or not isinstance(data["outputs"], list) or not data["outputs"]):
        raise ValueError("Supply a decision list and at least one output.")

    history, active, outputs = {}, {}, {}
    for row in data["decisions"]:
        if (not isinstance(row, dict)
                or set(row) - {"replaces"} != {"id", "key", "value"}):
            raise ValueError("Expected id, key, value and optional replaces.")
        ref, key, value = identifier(row["id"]), identifier(row["key"]), row["value"]
        if ref in history or not isinstance(value, str) or not value.strip():
            raise ValueError("Decision IDs must be unique and values nonblank strings.")
        prior = names(row.get("replaces", []))
        contenders = active.setdefault(key, {})
        for target in prior:
            if target not in history or history[target][0] != key:
                raise ValueError("Replace only earlier decisions for the same key.")
            contenders.pop(target, None)
        contenders[ref] = value
        history[ref] = (key, value, prior)

    for row in data["outputs"]:
        if not isinstance(row, dict) or set(row) != {"id", "needs"}:
            raise ValueError("Each output needs id and needs.")
        ref = identifier(row["id"])
        if ref in outputs:
            raise ValueError("Duplicate output ID.")
        outputs[ref] = names(row["needs"])

    current, conflicts = {}, {}
    for key, contenders in active.items():
        values = set(contenders.values())
        if len(values) == 1:
            current[key] = values.pop()
        else:
            conflicts[key] = sorted(contenders)

    # Include dependency keys so two missing keys cannot compare equal.
    signatures = {ref: {key: (current.get(key), conflicts.get(key)) for key in keys}
                  for ref, keys in outputs.items()}
    return history, current, conflicts, signatures


def plan(data):
    """Return a draft plan without modifying the input. Reject lost history."""
    if not isinstance(data, dict):
        raise ValueError("Expected one JSON object.")
    packet = data.copy()
    old_signatures = {}
    previous = packet.pop("previous", None)
    history, current, conflicts, signatures = snapshot(packet)
    if "previous" in data:
        old_history, _, _, old_signatures = snapshot(previous)
        if any(history.get(ref) != row for ref, row in old_history.items()):
            raise ValueError("Preserve previous decisions and append corrections.")
        if old_signatures.keys() - signatures.keys():
            raise ValueError("An earlier output is missing. Reconcile the scope first.")

    held, ready, missing, changed, unchanged = {}, [], set(), [], []
    removed = {}
    for ref, inputs in sorted(signatures.items()):
        lost = old_signatures.get(ref, {}).keys() - inputs.keys()
        if lost:
            removed[ref] = sorted(lost)
        unresolved = inputs.keys() - current.keys()
        blocked = sorted(unresolved | lost)
        if blocked:
            held[ref] = blocked
            missing.update(unresolved - conflicts.keys())
        else:
            ready.append(ref)
        if old_signatures.get(ref) == inputs:
            unchanged.append(ref)
        else:
            changed.append(ref)
    return dict(current=current, conflicts=conflicts, missing=sorted(missing),
                ready=ready, held=held, changed=changed, unchanged=unchanged,
                removed_needs=removed, accept_baseline=not removed)


def unique_fields(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate JSON field.")
    return result


if __name__ == "__main__":
    try:
        raw = sys.stdin.buffer.read(1_048_577)
        if len(raw) > 1_048_576:
            raise ValueError("Input exceeds 1 MiB.")
        request = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_fields)
        print(json.dumps(plan(request), sort_keys=True))
    except (ValueError, RecursionError) as error:
        print(f"Invalid plan input: {error}", file=sys.stderr)
        sys.exit(2)
