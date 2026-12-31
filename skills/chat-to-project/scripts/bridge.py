"""Validate a private assignment and return a proposal. No dispatch or storage."""
from hashlib import sha256
import json
from pathlib import Path
import re
import runpy
import sys

PARENT = "dot-project-controller"
MODULE = "chat-to-project"
VERSION = "2.8.0"
BINDING = ("project_id work_id event_id run_id source_revision owner caller recipient "
           "executor version scope expected_output acceptance_test intake_id")
TOKEN = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,95}")
NUMBER = r"(?:0|[1-9][0-9]*)"
PART = rf"(?:{NUMBER}|[0-9a-z-]*[a-z-][0-9a-z-]*)"
SEMVER = re.compile(rf"{NUMBER}\.{NUMBER}\.{NUMBER}(?:-{PART}(?:\.{PART})*)?")
WORKER = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*")
RESERVED = {"chattoproject", "ctp", "chat2project", "dotprojectcontroller", "controller", "user"}
DIGEST = re.compile(r"[0-9a-f]{64}")


class Hold(Exception):
    """Fixed reasons only. Never echo untrusted input."""


def check(ok, reason="invalid-binding"):
    if not ok:
        raise Hold(reason)


def fields(obj, names):
    check(type(obj) is dict and set(obj) == set(names.split()), "invalid-fields")


def token(value):
    check(type(value) is str and TOKEN.fullmatch(value))
    return value


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                             allow_nan=False).encode()).hexdigest()


def binding(job, worker=MODULE):
    delegated = type(job) is dict and "delegation" in job
    fields(job, BINDING + (" delegation" if delegated else ""))
    for name, value in job.items():
        if name != "delegation" and (name != "intake_id" or value is not None):
            token(value)
    check(job["caller"] == job["recipient"] and job["executor"] == worker, "wrong-route")
    if delegated:
        authorized = runpy.run_path(str(Path(__file__).with_name("delegation.py")))["authorized"]
        d = job["delegation"]
        check(authorized(d, job["caller"], worker, job["work_id"]) and
              d["project_id"] == job["project_id"], "wrong-route")
    else:
        check(job["caller"] == PARENT, "wrong-route")
    check(job["scope"] == "draft", "scope")
    if worker == MODULE:
        check(job["expected_output"] in ("changes", "pilot"), "output")
        check((job["intake_id"] is not None) == (job["expected_output"] == "pilot"), "intake")
        check(job["version"] == VERSION, "version")


def fingerprint(job, case):
    # One operation across trigger, event and run boundaries.
    return digest([{k: v for k, v in job.items() if k not in ("run_id", "event_id")}, case])


def prior(job, body, receipts):
    """Use current observations for this event and operation only."""
    check(type(receipts) is list and len(receipts) <= 128, "receipt-coverage")
    matches = set()
    for row in receipts:
        fields(row, "project_id work_id event_id run_id fingerprint state reference verified")
        for key in ("project_id", "work_id", "event_id", "run_id"):
            token(row[key])
        same = all(row[k] == job[k] for k in ("project_id", "work_id"))
        event = row["event_id"] == job["event_id"]
        check(event or same, "foreign-receipt")
        check(same and DIGEST.fullmatch(token(row["fingerprint"])) and
              row["fingerprint"] == body, "event-conflict" if event else "operation-conflict")
        state = row["state"]
        check(state != "active", "active-work")
        check(state in ("accepted", "checkpoint"), "unknown-effect")
        check(row["verified"] is True, "unverified-receipt")
        matches.add((state, token(row["reference"])))
    check(len(matches) <= 1, "receipt-conflict")
    return next(iter(matches), (None, None))


def review(packet):
    """Only the Controller authenticates the private snapshot and controls delivery."""
    fields(packet, "assignment trigger current receipts case")
    job, case, current = packet["assignment"], packet["case"], packet["current"]
    binding(job)
    check(packet["trigger"] in ("manual", "event", "hook", "schedule"), "trigger")
    fields(current, "project_id owner source_revision version coverage caller recipient" +
           (" delegation" if "delegation" in job else ""))
    check(all(current[k] == job[k] for k in current if k not in ("coverage", "source_revision")),
          "host-mismatch")
    check(current["coverage"] == "checked", "receipt-coverage")
    check(type(case) is dict, "invalid-case")
    body = fingerprint(job, case)
    state, ref = prior(job, body, packet["receipts"])
    result = dict(assignment=job, fingerprint=body, effects=[], recipient=job["recipient"],
                  status="SKIP", result=None, evidence=[], blockers=[], next_action="reuse-receipt")
    if state == "accepted":
        # The immutable historical reference confers no right to reapply the old result.
        result.update(result=ref, evidence=[ref])
        return result
    check(current["source_revision"] == job["source_revision"] ==
          case.get("source_revision"), "revision-conflict")
    if state == "checkpoint":
        result["evidence"].append(ref)
    grant = job["expected_output"] == "pilot"
    if grant:
        check(len(json.dumps(case, separators=(",", ":")).encode()) <= 65536, "pilot-size")
        check(job["intake_id"] == case.get("intake_id"), "wrong-intake")
    # Never load a script named in a packet. Recompute only the pure proposal.
    path = Path(__file__).resolve().with_name("pilot.py" if grant else "intake.py")
    worker = runpy.run_path(str(path))["pilot" if grant else "evidence"]
    proposal = worker(case)
    check(proposal["effects"] == [] and proposal["status"] in ("DRAFT", "SKIP", "HOLD")
          and proposal["source_revision"] == job["source_revision"], "invalid-result")
    if grant:
        check(proposal["recipient"] == PARENT and proposal["intake_id"] == job["intake_id"],
              "wrong-intake")
        proposal["recipient"] = job["recipient"]
    result.update(status=proposal["status"], result=proposal, next_action=proposal["next_action"])
    result["evidence"].append(digest(proposal))
    if result["status"] == "HOLD":
        result["blockers"] = [proposal["next_action"]]
    check(len(json.dumps(dict(packet=packet, returned=result), separators=(",", ":"))
              .encode()) <= 1048576, "split-review")
    return result


def verify(packet, returned):
    """Compare against the exact current snapshot before recording acceptance."""
    expected = review(packet)
    check(digest(expected) == digest(returned), "return-mismatch")
    check(expected["status"] != "HOLD", "unresolved")
    if expected["next_action"] == "reuse-receipt":
        return dict(status="SKIP", effects=[], reference=expected["result"])
    return dict(status="MATCH", effects=[], evidence=digest(returned))


def specialist(packet):
    """Check a single observation against a Controller-selected role. Never call it."""
    fields(packet, "assignment name required_version loaded_version observation")
    job = packet["assignment"]
    name = token(packet["name"])
    check(WORKER.fullmatch(name) and name.replace("-", "") not in RESERVED, "recursive-route")
    binding(job, name)
    check(SEMVER.fullmatch(token(packet["required_version"])), "version")
    check(packet["loaded_version"] is not None, "unavailable")
    check(packet["required_version"] == packet["loaded_version"] == job["version"], "version")
    row = packet["observation"]
    check(row is not None, "not-executed")
    fields(row, "assignment status result evidence effects blockers next_action")
    check(row["assignment"] == job, "return-mismatch")
    check(row["effects"] == [], "reconcile-effects")
    check(row["status"] in ("DRAFT", "HOLD", "SKIP"), "unknown-effect")
    check(row["status"] != "HOLD" and row["blockers"] == [], "unresolved")
    check(type(row["evidence"]) is list and 0 < len(row["evidence"]) <= 32, "missing-evidence")
    for value in [*row["evidence"], row["result"], row["next_action"]]:
        token(value)
    return dict(status="MATCH", effects=[], evidence=digest(row))


def unique(pairs):
    result = dict(pairs)
    check(len(pairs) == len(result), "duplicate-field")
    return result


def run(args, raw):
    data = None
    try:
        check(len(raw) <= 1048576, "size")
        data = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
        if args == ["--verify"]:
            fields(data, "packet returned")
            return verify(data["packet"], data["returned"])
        if args == ["--specialist"]:
            return specialist(data)
        check(not args, "usage")
        return review(data)
    except Hold as error:
        reason = str(error)
    except (TypeError, KeyError, ValueError, RecursionError, OSError, AttributeError):
        reason = "invalid-private-input"
    answer = dict(status="HOLD", effects=[], blockers=[reason], recipient=PARENT,
                  next_action="reconcile", result=None, evidence=[])
    if not args and type(data) is dict:
        if type(data.get("assignment")) is dict and "delegation" in data["assignment"]:
            # Do not re-open a missing helper or echo an untrusted route.
            return answer
        try:
            binding(data.get("assignment"))
        except Hold:
            return answer
        answer["assignment"] = data["assignment"]
    return answer


if __name__ == "__main__":
    print(json.dumps(run(sys.argv[1:], sys.stdin.buffer.read(1048577)), sort_keys=True))
