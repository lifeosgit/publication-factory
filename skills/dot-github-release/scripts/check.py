"""Check anonymous review receipts offline. Never grant permission or act."""
import json
from pathlib import Path
import re
import runpy
import sys


COMMON = {
    "repo_confirmed": "Confirm the account and exact repository identity.",
    "scope_confirmed": "Check existing authority for this target, action and exact diff.",
    "secrets_clear": "Review all changed content for secrets.",
    "personal_data_clear": "Check for personal data and private material.",
    "head_current": "Refresh the base and topic heads and recheck the diff.",
    "tests_passed": "Run the required tests for this revision.",
    "evidence_checked": "Verify the results against this revision.",
}
PUBLIC = {
    "first_use_checked": "Verify a first result from the public page on a clean start.",
    "upgrade_checked": "Verify the update path and recovery or the first release baseline.",
    "discovery_checked": "Verify the release metadata and public entry points.",
    "feedback_checked": "Verify feedback routes, consent and retest handling.",
    "rights_checked": "Verify publication rights and license.",
    "examples_checked": "Review fictional examples and run the applicable exercises.",
    "package_checked": "Check the release contents and applicable package builds.",
}
FIELDS = set(COMMON) | set(PUBLIC) | {
    "target", "visibility", "current_version", "loaded_version", "prior_action",
    "reviewed_sha256", "staged_sha256", "branch", "pull_request", "handoff",
}


def invalid_constant(_):
    raise ValueError


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError
    return result


def result(readiness, action, holds):
    print(json.dumps(dict(readiness=readiness, next_action=action, holds=holds)))
    return int(readiness == "hold")


def delegated(handoff):
    """Only the host can establish grant provenance and the active work binding."""
    try:
        if not isinstance(handoff, dict) or set(handoff) != {
                "caller", "recipient", "project_id", "work_id", "delegation"}:
            return False
        caller = handoff["caller"]
        context = handoff["delegation"]
        helper = Path(__file__).resolve().with_name("delegation.py")
        return (caller == handoff["recipient"]
                and runpy.run_path(str(helper))["authorized"](
                    context, caller, "dot-github-release", handoff["work_id"])
                and context["project_id"] == handoff["project_id"])
    except (KeyError, ValueError, TypeError, OSError):
        return False


def check(data):
    if not isinstance(data, dict) or data.keys() - FIELDS:
        raise ValueError
    holds = {}
    if "handoff" in data and not delegated(data["handoff"]):
        holds["handoff"] = "Verify the Controller grant, service and draft return route."
    target = data.get("target")
    prior = data.get("prior_action")
    if prior not in ("clear", "verified_repeat"):
        holds["prior_action"] = "Check the existing run and receipt before any retry."
    if target not in ("public", "private") or data.get("visibility") != target:
        holds["visibility"] = "Verify the intended and actual visibility. Never switch it."
    version = data.get("current_version")
    if (not isinstance(version, str) or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version)
            or data.get("loaded_version") != version
            or ("handoff" in data and tuple(map(int, version.split("."))) < (1, 1, 1))):
        holds["version"] = "Check the current version and the version actually loaded."
    digest = data.get("reviewed_sha256")
    if (not isinstance(digest, str) or not re.fullmatch("[0-9a-f]{64}", digest)
            or data.get("staged_sha256") != digest):
        holds["diff"] = "Compare the exact staged diff with the authorized review."
    if data.get("branch") != "topic":
        holds["branch"] = "Check a separate topic branch. Never write directly to main."
    pr = data.get("pull_request")
    if pr not in ("new", "matched"):
        holds["pull_request"] = "Check the PR, its base and head, and possible duplicates."
    required = COMMON | PUBLIC if target == "public" else COMMON
    for field, action in required.items():
        if data.get(field) is not True:
            holds[field] = action
    if holds:
        return result("hold", next(iter(holds.values())), list(holds))
    if prior == "verified_repeat":
        return result("repeat", "Reuse the verified receipt. Do not repeat the action.", [])
    if "handoff" in data:
        return result("draft_review", "Return one private review to the calling service. No writes.", [])
    action = "Review the existing PR." if pr == "matched" else "Review the proposed PR."
    return result(target + "_review", action, [])


def main():
    try:
        raw = sys.stdin.buffer.read(16385)
        if len(sys.argv) != 1 or len(raw) > 16384:
            raise ValueError
        return check(json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                                parse_constant=invalid_constant))
    except (ValueError, RecursionError):
        result("hold", "Check the anonymous receipt format.", ["input"])
        return 2


if __name__ == "__main__":
    sys.exit(main())
