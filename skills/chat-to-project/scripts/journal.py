"""Local checkpoints for one private run. Accept closed categories only."""
from contextlib import contextmanager
from hashlib import sha256
import json
import os
from pathlib import Path
import stat
import sys

CODES = {
    "intake": "audit compare setup resume closure mixed",
    "discovery": "search lead identified ambiguous read partial-source exhausted",
    "repair": "audit owner competing-copy stale-view active-run fix rollback retest",
    "decisions": "settled conflict missing superseded",
    "scope": "draft approved denied project global collision partial-inventory checked-inventory",
    "dispatch": "parent builder specialist fallback reuse route-mismatch",
    "result": "draft save move independent blocked",
    "verify": "readback mismatch unavailable",
    "handoff": "draft complete partial",
    "correction": "applied stale conflict",
    "repeat": "unchanged duplicate changed",
}
GAPS = {"gap", "timeout", "interrupted", "unavailable", "unknown"}
PROBLEMS = GAPS | {"route-mismatch", "duplicate", "mismatch", "stale", "conflict",
                   "collision", "partial-inventory", "blocked", "missing", "ambiguous", "partial-source",
                   "competing-copy", "stale-view", "active-run"}
STATUSES = {"attempt", "ok", "hold", "failed", "partial", "recovered", "skip"}
EVIDENCE = {"observed", "readback", "simulated", "reported", "unknown"}
DIGEST_PREFIX = b'{"sha256":"'
LIMIT = 256 * 1024
CURRENT, PENDING = "checkpoint.json", "checkpoint.pending"


class Stop(Exception):
    """Only fixed, safe diagnostics may reach the caller."""


def require(condition, message="Invalid checkpoint. Review the allowed fields."):
    if not condition:
        raise Stop(message)


def unique(pairs):
    require(len(dict(pairs)) == len(pairs))
    return dict(pairs)


def decode(raw):
    require(len(raw) <= LIMIT)
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique)


def validate(row):
    require(type(row) is dict)
    seq = row.get("seq")
    require(type(seq) is int and 1 <= seq <= 512)
    fields = {"seq", "stage", "status", "evidence", "code"}
    if seq == 1:
        fields.update(("version", "start"))
        require(row.get("version") in ("2.3.0", "2.4.0", "2.4.1", "2.5.0", "2.6.0", "2.7.0", "2.7.1", "2.8.0", "unknown"))
        require(row.get("start") in ("live", "late"))
        if row["start"] == "live":
            require(row["version"] in ("2.4.0", "2.4.1", "2.5.0", "2.6.0", "2.7.0", "2.7.1", "2.8.0") and row.get("stage") == "intake")
    if "unit" in row:
        fields.add("unit")
        require(type(row["unit"]) is int and 1 <= row["unit"] <= 99)
    if "requested" in row or "ready" in row:
        fields.update(("requested", "ready"))
        require(type(row.get("requested")) is int and type(row.get("ready")) is int)
        require(0 <= row["ready"] <= row["requested"] <= 100)
    require(set(row) == fields and row["stage"] in CODES)
    require(row["status"] in STATUSES and row["evidence"] in EVIDENCE)
    require(row["code"] in CODES[row["stage"]].split() or row["code"] in GAPS)


def check(rows):
    require(type(rows) is list and 1 <= len(rows) <= 512)
    for seq, row in enumerate(rows, 1):
        validate(row)
        require(row["seq"] == seq, "Sequence conflict. Read the private summary.")


def snapshot(rows):
    body = json.dumps(rows, sort_keys=True, separators=(",", ":")).encode()
    return DIGEST_PREFIX + sha256(body).hexdigest().encode() + b'","events":' + body + b"}\n"


@contextmanager
def private_folder(path, writing):
    require(os.name == "posix", "Use the in-memory report on this host.")
    import fcntl

    # Walk components without following links. Serialize readers and writers on
    # the directory itself, which remains stable across atomic file replacement.
    parts = (Path.cwd() / path).parts
    require(parts[0] == "/" and ".." not in parts and len(parts) > 1)
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    fd = os.open("/", flags)
    try:
        for part in parts[1:]:
            child = os.open(part, flags, dir_fd=fd)
            os.close(fd)
            fd = child
            for marker in (".git", ".hg", ".svn"):
                try:
                    os.stat(marker, dir_fd=fd, follow_symlinks=False)
                except FileNotFoundError:
                    continue
                raise Stop("Use a private directory outside version control.")
        info = os.fstat(fd)
        require(info.st_uid == os.getuid() and stat.S_IMODE(info.st_mode) == 0o700,
                "Use a dedicated private directory with mode 0700.")
        fcntl.flock(fd, fcntl.LOCK_EX if writing else fcntl.LOCK_SH)
        require(set(os.listdir(fd)) <= {CURRENT, PENDING}, "Use a dedicated directory for this run.")
        yield fd
    finally:
        os.close(fd)


def read_file(fd, name):
    try:
        handle = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
    except FileNotFoundError:
        return None
    with os.fdopen(handle, "rb") as stream:
        info = os.fstat(handle)
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1
                and info.st_uid == os.getuid() and stat.S_IMODE(info.st_mode) == 0o600)
        return stream.read(LIMIT + 1)


def load(fd):
    raw = read_file(fd, CURRENT)
    if raw is None:
        return []
    try:
        rows = decode(raw)["events"]
        check(rows)
        require(snapshot(rows) == raw)
    except (ValueError, TypeError, KeyError, Stop, RecursionError):
        raise Stop("Damaged checkpoint. Preserve it and use a fresh late start.") from None
    return rows


def record(fd, rows, pending, event):
    validate(event)
    seq = event["seq"]
    if seq <= len(rows):
        require(event == rows[seq - 1], "Sequence conflict. Read the private summary.")
        require(pending is None, "Interrupted write. Reconcile the next checkpoint.")
        return "Already recorded. No change."
    require(seq == len(rows) + 1, "Sequence gap. Read the private summary.")
    candidate = rows + [event]
    open_attempts(candidate)
    data = snapshot(candidate)
    # An interrupted write can be continued only with matching bytes.
    require(pending is None or (len(pending) >= len(DIGEST_PREFIX) + 64 and data.startswith(pending)),
            "Interrupted write conflicts. Preserve it and check the original event.")
    flags = os.O_WRONLY | os.O_NOFOLLOW
    flags |= os.O_CREAT | os.O_EXCL if pending is None else os.O_APPEND
    with os.fdopen(os.open(PENDING, flags, 0o600, dir_fd=fd), "ab") as out:
        out.write(data[len(pending or b""):])
        out.flush()
        os.fsync(out.fileno())
    require(read_file(fd, PENDING) == data, "Write unverified. Check the private summary.")
    os.replace(PENDING, CURRENT, src_dir_fd=fd, dst_dir_fd=fd)
    os.fsync(fd)
    require(load(fd) == candidate, "Readback failed. Reconcile before retrying.")
    return f"Recorded and reopened checkpoint {seq}."


def open_attempts(rows):
    # Keep real effects, rehearsals and unverified claims separate.
    active = {}
    for row in rows:
        evidence = row["evidence"]
        group = "live" if evidence in ("observed", "readback") else evidence
        key = (row["stage"], row.get("unit"), group)
        if row["status"] == "attempt":
            require(key not in active, "Unfinished attempt. Check the original destination.")
            active[key] = row["code"]
        elif row["status"] in ("ok", "failed", "recovered") and active.get(key) == row["code"]:
            del active[key]
    return active


def summary(rows, interrupted=False):
    if not rows:
        return "No committed checkpoint. Replay the first event." if interrupted else "No checkpoints yet."
    first = rows[0]
    lines = [f"Private Chat to Project journal · {first['version']}"]
    if first["start"] == "late":
        lines.append("Late start. Earlier work was not recorded.")
    latest = {}
    coverage = ""
    for row in rows:
        latest[row["stage"]] = row
        counts = f" · ready {row['ready']}/{row['requested']}" if "ready" in row else ""
        if counts and row["evidence"] in ("observed", "readback"):
            coverage = counts
        slot = f" · unit {row['unit']}" if "unit" in row else ""
        lines.append("{seq}. {stage} · {code} · {status} · {evidence}".format(**row) + slot + counts)
    active = open_attempts(rows)
    lines.append(f"Unfinished attempts — {len(active)}")
    for (stage, unit, group), code in active.items():
        location = f" · unit {unit}" if unit else ""
        lines.append(f"Check {stage}{location} before retrying ({code}, {group}).")
    if coverage:
        lines.append("Latest observed output coverage" + coverage)
    lines.append("Recorded signals — " + ", ".join(
        f"{value} {sum(row[key] == value for row in rows)}"
        for key, value in (("status", "hold"), ("status", "failed"), ("status", "recovered"),
                           ("stage", "correction"), ("code", "duplicate"), ("code", "route-mismatch"))))
    missing = [key for key in CODES if key not in latest and key not in ("repeat", "correction", "repair")]
    if missing:
        lines.append("Unrecorded stages (may be inapplicable) — " + ", ".join(missing))
    if interrupted:
        lines.append("Interrupted write. Replay only the same checkpoint after reconciliation.")
    lines.append(f"Next sequence — {len(rows) + 1}" if len(rows) < 512 else "Journal full.")
    lines.append("Check unfinished attempts and the actual destination before retrying any action.")
    return "\n".join(lines)


def public(rows):
    # Never serialize an event or interpolate user-supplied prose.
    issues = {r["stage"] for r in rows if r["status"] in ("hold", "failed", "partial")
              or r["code"] in PROBLEMS}
    # Counts are cumulative. The first of two drafts is ordinary progress.
    coverage_by_evidence = {}
    for row in rows:
        if "ready" in row:
            kind = row["evidence"]
            group = "live" if kind in ("observed", "readback") else kind
            coverage_by_evidence[group] = row
    if any(row["ready"] < row["requested"] for row in coverage_by_evidence.values()):
        issues.add("result")
    issues.update(stage for stage, unit, group in open_attempts(rows))
    indicators = {r["code"] for r in rows} & PROBLEMS
    if open_attempts(rows):
        indicators.add("unfinished attempt")
    signals = ", ".join(sorted(issues)) or "none marked"
    evidence = ", ".join(sorted({r["evidence"] for r in rows}))
    coverage = "Late start, earlier work unobserved." if rows[0]["start"] == "late" else "Started at intake."
    return "\n".join((
        f"Chat to Project {rows[0]['version']} — diagnostic report (unsent draft)",
        coverage,
        f"Stages with a problem or gap — {signals}.",
        "Problem categories — " + (", ".join(sorted(indicators)) or "none marked") + ".",
        f"Evidence types supplied — {evidence}.",
        "This summary cannot establish a product defect or a successful live run.",
        "Suggested check — repeat the affected work with fictional inputs and compare the outputs.",
    ))


def rollup(packet):
    """Summarize one authorized snapshot. No storage, run labels or text in output."""
    require(type(packet) is dict and set(packet) == {"coverage", "runs", "issues"})
    require(packet["coverage"] in ("complete", "partial"))
    runs, issues = packet["runs"], packet["issues"]
    for group in (runs, issues):
        require(type(group) is dict and len(group) <= 512)
        require(all(k.isascii() and k.isdecimal() and k[0] != "0" and len(k) <= 8 for k in group))
    result = {"coverage": packet["coverage"], "runs_seen": len(runs),
              "late": 0, "pending_attempts": 0, "signals_by_run": {}, "cases": {}}

    def count(key, label):
        group = result[key]
        group[label] = group.get(label, 0) + 1

    for rows in runs.values():
        check(rows)
        result["late"] += int(rows[0]["start"] == "late")
        result["pending_attempts"] += len(open_attempts(rows))
        # One signal per evidence class and category per run. Signals are not bugs.
        signals = {(r["evidence"], r["code"]) for r in rows
                   if r["status"] in ("failed", "partial", "hold") or r["code"] in PROBLEMS}
        for kind, code in signals:
            count("signals_by_run", kind + "/" + code)
    for case in issues.values():
        require(type(case) is dict and set(case) == {"owner", "status", "evidence"})
        require(case["owner"] in ("project", "skill"))
        require(case["status"] in ("open", "fixed") and case["evidence"] in EVIDENCE)
        require(case["status"] != "fixed" or case["evidence"] == "readback")
        count("cases", "/".join((case["owner"], case["status"], case["evidence"])))
    if not runs:
        result["coverage"] = "unknown"
    return json.dumps(result, sort_keys=True)


def main(args):
    if args == ["rollup"]:
        return rollup(decode(sys.stdin.buffer.read(LIMIT + 1)))
    require(len(args) in (1, 2) and args[0] in ("record", "summary", "public"),
            "Usage: journal.py record DIR | summary [DIR] | public [DIR]")
    action = args[0]
    writing = action == "record"
    require(not writing or len(args) == 2, "Choose a private run directory.")
    if len(args) == 1:
        raw = sys.stdin.buffer.read(LIMIT + 1)
        rows = decode(raw)
        if isinstance(rows, dict):
            require(set(rows) == {"sha256", "events"})
            rows = rows["events"]
            check(rows)
            require(snapshot(rows).strip() == raw.strip(), "Checkpoint changed. Check the original file.")
        else:
            check(rows)
        pending = None
    else:
        event = decode(sys.stdin.buffer.read(LIMIT + 1)) if writing else None
        with private_folder(args[1], writing) as fd:
            rows, pending = load(fd), read_file(fd, PENDING)
            if writing:
                return record(fd, rows, pending, event)
    if action == "public":
        require(rows and pending is None, "Reconcile the private journal before drafting.")
        return public(rows)
    return summary(rows, pending is not None)


if __name__ == "__main__":
    try:
        print(main(sys.argv[1:]))
    except Stop as error:
        sys.exit(str(error))
    except (ValueError, TypeError, RecursionError, OSError, ImportError):
        sys.exit("Unable to verify input or storage. Check the private summary before retrying.")
