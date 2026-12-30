"""Compare reviewed release facts and plan a private check. No host actions."""
import json
import re
import sys

REPOSITORY = "https://github.com/lifeosgit/publication-factory"
PACKAGES = ("chat-to-project", "dot-workflow-builder", "dot-github-release")
CADENCES = ("off", "daily", "weekly")
FLAGS = ("trusted", "verified", "customized", "active", "compatible", "access_changed",
         "auto_consent", "schedule_consent")
FIELDS = {"package", "repository", "installed", "candidate", "policy", "schedule",
          "binding", "tasks", *FLAGS}


def require(condition):
    if not condition:
        raise ValueError()


def unique(pairs):
    require(len(pairs) == len(dict(pairs)))
    return dict(pairs)


def version(value):
    if value is None:
        return None
    require(type(value) is str)
    parts = value.split(".")
    if len(parts) == 3 and all(re.fullmatch("0|[1-9][0-9]{0,4}", p) for p in parts):
        return tuple(map(int, parts))
    return None


def update_plan(data, policy):
    local, release = version(data.get("installed")), version(data.get("candidate"))
    if local is None or release is None:
        return "hold", "need-stable-versions"
    if data.get("repository") != REPOSITORY or data.get("trusted") is not True:
        return "hold", "untrusted-source"
    if data.get("verified") is not True:
        return "hold", "unverified-files"
    if local > release:
        return "keep", "no-downgrade"
    if data.get("customized") is not False:
        return "hold", "protect-local-copy"
    if local == release:
        return "keep", "current"
    if data.get("active") is not False:
        return "hold", "check-active-work"
    if data.get("access_changed") is not False:
        return "hold", "check-access"
    if data.get("compatible") is not True:
        return "hold", "check-compatibility"
    if local[:2] != release[:2]:
        return "ask", "minor-or-major"
    if policy == "auto" and data.get("auto_consent") is True and data.get("binding"):
        return "auto-eligible", "compatible-patch"
    return "ask", "patch"


def valid_binding(value):
    return value is None or (type(value) is str and re.fullmatch("[a-z][a-z0-9-]{0,47}", value))


def task_plan(data):
    binding, tasks = data.get("binding"), data.get("tasks")
    require(valid_binding(binding))
    if tasks is not None:
        require(type(tasks) is list and len(tasks) <= 128)
        for row in tasks:
            require(type(row) is dict and row.keys() == {"binding", "schedule"})
            require(valid_binding(row["binding"]) and row["schedule"] in (*CADENCES, None))
    if "schedule" not in data:
        return "leave"
    requested = data["schedule"]
    require(requested in CADENCES)
    if data.get("schedule_consent") is not True:
        return "need-consent"
    if not binding or tasks is None or any(row["binding"] is None for row in tasks):
        return "reconcile"
    matches = [row["schedule"] for row in tasks if row["binding"] == binding]
    if len(matches) > 1 or None in matches:
        return "reconcile"
    if not matches:
        return "already-off" if requested == "off" else "create"
    if matches[0] == requested:
        return "reuse"
    return "pause" if requested == "off" else "change"


def plan(data):
    require(type(data) is dict and data.keys() <= FIELDS and data["package"] in PACKAGES)
    require(data.get("repository") is None or type(data["repository"]) is str)
    policy = data.get("policy", "ask")
    require(policy in ("ask", "auto"))
    require(all(data.get(key) is None or type(data[key]) is bool for key in FLAGS))
    task = task_plan(data)
    update, reason = update_plan(data, policy)
    if update == "auto-eligible" and task in ("need-consent", "reconcile"):
        update, reason = "hold", "check-task"
    return dict(plan_only=True, package=data["package"], policy=policy, update=update,
                reason=reason, schedule=data.get("schedule", "off"), task=task)


if __name__ == "__main__":
    try:
        raw = sys.stdin.buffer.read(16385)
        require(len(raw) <= 16384)
        result = plan(json.loads(raw.decode("utf-8"), object_pairs_hook=unique))
    except (ValueError, KeyError, TypeError, RecursionError, OSError):
        print("Invalid maintenance input. Check the reviewed fields.", file=sys.stderr)
        sys.exit(2)
    print(json.dumps(result, sort_keys=True))
