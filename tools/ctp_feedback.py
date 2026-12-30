"""Compare trusted GitHub metadata snapshots for Chat to Project. Offline only."""
from datetime import datetime
import json
import re
import sys

REPOSITORY = "lifeosgit/publication-factory"
KINDS = {"issue", "pr", "comment", "inline", "review", "commit"}
SCOPES = {"ctp", "other", "unknown", "generated"}


def require(ok):
    if not ok:
        raise ValueError("Invalid or conflicting metadata")


def fields(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs))
    return result


def validate(row):
    require(isinstance(row, dict) and set(row) <= {"kind", "id", "revision", "scope", "status"})
    kind, number, rev = row["kind"], row["id"], row["revision"]
    require(kind in KINDS and type(number) is int and 0 < number < 2**64)
    require(row.get("scope", "unknown") in SCOPES and row.get("status", "open") in ("open", "done"))
    require(isinstance(rev, str))
    if not re.fullmatch(r"[0-9a-f]{64}", rev):
        require(re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", rev))
        datetime.fromisoformat(rev)
    return f"{kind}:{number}"


def compare(batch):
    require(isinstance(batch, dict) and set(batch) <= {"repository", "items", "covered", "previous"})
    require(batch["repository"] == REPOSITORY and isinstance(batch["items"], list))
    covered = batch["covered"]
    require(isinstance(covered, list) and set(covered) <= KINDS)
    previous = batch.get("previous", {})
    require(isinstance(previous, dict))
    for key, row in previous.items():
        require(validate(row) == key and "status" in row and "scope" in row)

    checkpoint = previous.copy()
    seen, new, changed = {}, [], []
    for row in batch["items"]:
        key = validate(row)
        require(key not in seen or seen[key] == row)
        seen[key] = row
        prior = previous.get(key, {})
        same = prior.get("revision") == row["revision"]
        if prior and len(prior["revision"]) == len(row["revision"]) == 20:
            require(row["revision"] >= prior["revision"])
        scope = row.get("scope", "unknown")
        # Carry disposition only for the same revision and classification.
        unchanged = same and scope == prior.get("scope")
        status = row.get("status", prior["status"] if unchanged else "open")
        checkpoint[key] = dict(row, scope=scope, status=status)
        if scope == "ctp" and status == "open" and not unchanged:
            (changed if prior else new).append(key)

    def outstanding(scope):
        return sorted(k for k, v in checkpoint.items()
                      if v["scope"] == scope and v["status"] == "open")

    missing = sorted(KINDS - set(covered))
    return dict(coverage="partial" if missing else "complete", missing=missing,
                new=sorted(set(new)), changed=sorted(set(changed)),
                pending=outstanding("ctp"), ambiguous=outstanding("unknown"),
                checkpoint=checkpoint)


if __name__ == "__main__":
    try:
        raw = sys.stdin.buffer.read(8_388_609)
        require(len(raw) <= 8_388_608)
        result = compare(json.loads(raw.decode("utf-8"), object_pairs_hook=fields))
        print(json.dumps(result, sort_keys=True))
    except (KeyError, TypeError, ValueError, RecursionError):
        sys.exit("Invalid or conflicting input. Retain the previous checkpoint and reread the source.")
