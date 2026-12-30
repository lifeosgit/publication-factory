"""Fingerprint one complete private Git diff. Print categories only, never content."""
from hashlib import sha256
import json
import re
import sys

LIMIT = 16 * 1024 * 1024


def inspect(raw):
    if not raw.startswith(b"diff --git ") or len(raw) > LIMIT or not raw.endswith(b"\n"):
        raise ValueError
    alerts = set()
    count = 0
    for line in raw.splitlines():
        if line.startswith(b"diff --git "):
            count += 1
            if re.search(rb"(?:^|/)(?:\.env(?:\.| |$)|\.ssh/|private/|credentials\.|[^/ ]+\.(?:pem|key)(?: |$))", line, re.I):
                alerts.add("restricted-path")
        if line.startswith((b"Binary files ", b"GIT binary patch")):
            alerts.add("binary-review")
        if line.startswith((b"new file mode ", b"new mode ", b"index ")) and line.endswith((b"120000", b"160000")):
            alerts.add("link-or-submodule")
        if line.startswith(b"+") and re.search(
                rb"(?:-----BEGIN [A-Z ]*PRIVATE KEY-----|(?:password|api[_-]?key|access[_-]?token)"
                rb"\s*[:=]\s*['\"]?[A-Za-z0-9_./+=-]{8,}|https?://[^/\s:]+:[^/\s]+@)", line, re.I):
            alerts.add("possible-credential")
    return {"diff_sha256": sha256(raw).hexdigest(), "sections": count,
            "review": sorted(alerts), "manual_review_required": True}


if __name__ == "__main__":
    try:
        print(json.dumps(inspect(sys.stdin.buffer.read(LIMIT + 1)), sort_keys=True))
    except ValueError:
        sys.exit("Use one complete Git diff up to 16 MiB. Otherwise review manually.")
