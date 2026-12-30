"""Check a reviewed grant gap offline. No dispatch, submission or state changes."""
from hashlib import sha256
import json
import re
import sys


def require(ok):
    if not ok:
        raise ValueError("Invalid pilot case")


def fields(row, keys):
    require(type(row) is dict and set(row) == set(keys.split()))


def label(value):
    require(type(value) is str and re.fullmatch("[a-z][a-z0-9-]{0,47}", value))
    return value


def labels(values):
    require(type(values) is list and len(values) <= 64)
    keys = {label(value) for value in values}
    require(len(keys) == len(values))
    return keys


def validate(case):
    fields(case, "intake_id source_revision terms eligibility requirements coverage "
                 "comparison options skip design trial review")
    for key in ("intake_id", "source_revision", "terms", "comparison"):
        label(case[key])
    require(case["eligibility"] in ("confirmed", "unknown", "excluded"))
    require(case["coverage"] in ("checked", "partial"))
    requirements = labels(case["requirements"])
    require(requirements)
    fields(case["skip"], "preferred evidence")
    require(type(case["skip"]["preferred"]) is bool)
    label(case["skip"]["evidence"])
    options = case["options"]
    require(type(options) is list and len(options) <= 64)
    for row in options:
        fields(row, "work_id covers evidence")
        label(row["work_id"])
        label(row["evidence"])
        require(labels(row["covers"]) <= requirements)
    design = case["design"]
    if design is not None:
        keys = "author architecture resources prototype acceptance evidence"
        fields(design, keys + " covers feasibility")
        for key in keys.split():
            label(design[key])
        require(labels(design["covers"]) <= requirements)
        require(design["feasibility"] in ("possible", "unknown", "infeasible"))
    trial = case["trial"]
    if trial is not None:
        fields(trial, "artifact test")
        label(trial["artifact"])
        label(trial["test"])
    review = case["review"]
    if review is not None:
        fields(review, "snapshot reviewer evidence passed")
        for key in ("reviewer", "evidence"):
            label(review[key])
        require(type(review["snapshot"]) is str and re.fullmatch("[0-9a-f]{64}", review["snapshot"]))
        require(type(review["passed"]) is bool)


def pilot(case):
    """Use confirmed mandatory requirements, leaving ranking to the funder-fit review."""
    validate(case)
    payload = {key: value for key, value in case.items() if key != "review"}
    snapshot = sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    evidence = []

    def answer(status, route, action, result=None):
        return dict(status=status, route=route, intake_id=case["intake_id"],
                    source_revision=case["source_revision"], snapshot=snapshot,
                    result=result, evidence=evidence, next_action=action, effects=[],
                    recipient="dot-project-controller")

    # Check every role before returning any evidence, including unselected work.
    options = case["options"]
    design, trial, review = case["design"], case["trial"], case["review"]
    sources = [case["terms"], case["comparison"], case["skip"]["evidence"]]
    reserved = set(sources) | {row["evidence"] for row in options}
    if design is not None:
        reserved.add(design["evidence"])
    if trial is not None:
        refs = {trial["artifact"], trial["test"]}
        if len(refs) != 2 or refs & reserved:
            return answer("HOLD", "hold", "verify-trial-evidence")
        reserved.update(refs)
    if review is not None and review["evidence"] in reserved:
        return answer("HOLD", "hold", "verify-independent-review")
    evidence.extend(sources)
    if case["eligibility"] == "unknown":
        return answer("HOLD", "hold", "confirm-current-terms")
    if case["eligibility"] == "excluded" or case["skip"]["preferred"]:
        return answer("SKIP", "skip", "retain-decision")

    ids = {row["work_id"] for row in options}
    if case["coverage"] != "checked" or len(ids) < 2 or len(ids) != len(options):
        return answer("HOLD", "hold", "reconcile-portfolio")
    required = set(case["requirements"])
    matches = [row for row in options if set(row["covers"]) == required]
    if len(matches) > 1:
        return answer("HOLD", "hold", "resolve-fit-tie")
    if matches:
        winner = matches[0]
        evidence.append(winner["evidence"])
        return answer("DRAFT", "reuse", "propose-existing-work-link", winner["work_id"])

    if design is None:
        if trial is not None or review is not None:
            return answer("HOLD", "hold", "reconcile-missing-design")
        return answer("DRAFT", "design", "propose-feasibility-test")
    evidence.append(design["evidence"])
    if design["feasibility"] == "infeasible":
        return answer("SKIP", "skip", "retain-decision")
    if design["feasibility"] != "possible" or set(design["covers"]) != required:
        return answer("HOLD", "hold", "resolve-design-gaps")
    if trial is None:
        if review is not None:
            return answer("HOLD", "hold", "verify-missing-trial")
        return answer("DRAFT", "design", "propose-prototype-test", design["prototype"])
    evidence.extend([trial["artifact"], trial["test"]])
    if review is None:
        return answer("DRAFT", "review", "propose-independent-review", trial["artifact"])
    if review["snapshot"] != snapshot or review["reviewer"] == design["author"]:
        return answer("HOLD", "hold", "verify-independent-review")
    evidence.append(review["evidence"])
    if not review["passed"]:
        return answer("HOLD", "hold", "revise-prototype")
    return answer("DRAFT", "review", "verify-prototype-and-fit", trial["artifact"])


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs))
    return result


if __name__ == "__main__":
    try:
        raw = sys.stdin.buffer.read(65537)
        require(len(raw) <= 65536 and len(sys.argv) == 1)
        print(json.dumps(pilot(json.loads(raw.decode("utf-8"), object_pairs_hook=unique)), sort_keys=True))
    except (ValueError, TypeError, RecursionError):
        sys.exit(2)
