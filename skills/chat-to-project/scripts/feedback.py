"""Compare a public feedback draft with a reviewed snapshot, offline.

The caller must check consent, privacy, permissions and actual delivery history.
This stateless helper cannot grant authority, verify GitHub or prevent replay
of stale input. Even check_live requires a fresh check before one submission.
"""
import json
import re
import sys

OPTIONS = {
    "privacy": {"clear", "sensitive", "unknown"},
    "duplicate": {"clear", "found", "unknown"},
    "access": {"ready", "missing", "changed"},
    "consent": {"none", "declined", "ambiguous", "post_once"},
    "attempt": {"new", "unknown", "failed", "verified"},
}


def require(condition):
    if not condition:
        raise ValueError


def unique_fields(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs))
    return obj


def validate(draft, allow_missing=False):
    require(isinstance(draft, dict) and
            set(draft) == {"repo", "account", "issue", "title", "body"})
    require(draft["repo"] == "lifeosgit/publication-factory")
    account = draft["account"]
    require(isinstance(account, str))
    if not allow_missing or account:
        require(len(account) <= 39 and re.fullmatch(r"[A-Za-z0-9]+(-[A-Za-z0-9]+)*", account))
    issue, title, body = draft["issue"], draft["title"], draft["body"]
    require(type(issue) is int and 0 <= issue < 2**63)
    require(isinstance(title, str) and isinstance(body, str) and body.strip())
    # Only new issues have a title. Reject hidden control characters.
    require(title == "" if issue else title.strip())
    require(all(c.isprintable() for c in title))
    require(all(c.isprintable() or c == "\n" for c in body))


FINISH = {
    "stage": {"finish"},
    "result": {"completed", "requested_draft", "incomplete", "failed"},
    "invitation": {"new", "asked", "declined"},
    "context": {"ordinary", "test", "repeat", "sensitive", "strict", "no_extras"},
}
QUESTION = "Did this work for you, or would you change something? I can draft a GitHub review for your approval."


def finish(data):
    """Suggest one local question without taking feedback or granting approval."""
    require(isinstance(data, dict) and set(data) == set(FINISH))
    for key, allowed in FINISH.items():
        require(data[key] in allowed)
    if (data["result"] in {"completed", "requested_draft"}
            and data["invitation"] == "new" and data["context"] == "ordinary"):
        return {"result": "ask_once", "question": QUESTION}
    return {"result": "skip"}


def compare(data):
    require(isinstance(data, dict) and set(data) <= OPTIONS.keys() | {"draft", "approved"})
    for key, allowed in OPTIONS.items():
        require(data[key] in allowed)
    validate(data["draft"], allow_missing=data["access"] == "missing")
    if "approved" in data:
        validate(data["approved"])
    exact = data["draft"] == data.get("approved")
    if data["privacy"] != "clear":
        return "private"
    if data["consent"] == "declined":
        return "stop"
    if data["attempt"] == "verified":
        return "done" if exact else "reconcile"
    if data["attempt"] == "unknown" or data["duplicate"] != "clear":
        return "reconcile"
    if data["access"] == "missing":
        return "manual"
    if (data["access"] != "ready" or data["attempt"] != "new"
            or data["consent"] != "post_once" or not exact):
        return "preview"
    return "check_live"


if __name__ == "__main__":
    try:
        raw = sys.stdin.buffer.read(65_537)
        require(len(raw) <= 65_536)
        packet = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_fields)
        if isinstance(packet, dict) and packet.get("stage") == "finish":
            print(json.dumps(finish(packet)))
        else:
            print(json.dumps({"result": compare(packet)}))
    except (ValueError, KeyError, TypeError, RecursionError):
        print("Invalid feedback input. Keep the draft private.", file=sys.stderr)
        sys.exit(2)
