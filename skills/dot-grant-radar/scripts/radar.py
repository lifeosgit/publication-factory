"""Grant Radar 0.1.0. Pure proposal engine: no network, writes or submits."""
import hashlib
import json
import math
import re
import sys
import unicodedata

VERSION = "0.1.0"
AXES = {"goal": 35, "deliverable": 30, "audience": 20, "method": 15}
GATES = ("official_source", "intake_open", "deadline_known", "eligible",
         "terms_reviewed", "no_new_cost", "no_binding_terms", "privacy_cleared",
         "facts_evidenced", "authorship_allowed", "no_overlap")
BLOCKING = {"SENT", "INQUIRY_SENT", "SUBMITTING", "UNKNOWN_EFFECT", "RECEIPT",
            "REJECTED", "AWARDED", "DECISION_PENDING", "OVERLAP_HOLD", "RECONCILE_REQUIRED",
            "HOLD", "SKIP"}
STATES = BLOCKING | {"DISCOVERED", "DRAFT"}

def norm(value):
    if not isinstance(value, str):
        raise ValueError("expected string")
    v = " ".join(re.findall(r"[^\W_]+", unicodedata.normalize("NFKC", value).casefold()))
    if not v:
        raise ValueError("empty identity or tag")
    return v

def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":"), allow_nan=False).encode()).hexdigest()

GENERIC_TAGS = {"ai", "oss", "open source", "funding", "technology", "product",
                "grant", "research", "education", "software", "development"}
PLACEHOLDERS = {"unknown", "tbd", "t b d", "tbc", "t b c", "none", "n a", "placeholder",
                "yes", "no", "pending", "unverified", "not verified", "not confirmed",
                "not applicable", "not available", "not provided", "no evidence",
                "awaiting verification", "to be determined", "to be confirmed"}


class _WeakSignal(ValueError):
    """The supplied evidence or tags are too vague to support a decision."""


def evidenced(value):
    try:
        return norm(value) not in PLACEHOLDERS
    except ValueError:
        return False


def identity(value):
    normalized = norm(value)
    if normalized in PLACEHOLDERS:
        raise _WeakSignal("specific identity or work required")
    return normalized


def key(record, aliases):
    sponsor, family, cycle, applicant = (identity(record[k]) for k in
                                          ("sponsor", "program", "cycle", "applicant"))
    family = aliases.get((sponsor, family), family)
    return "::".join((sponsor, family, cycle, applicant))

def alias_map(rows):
    aliases = {}
    for row in rows:
        a = identity(row["sponsor"]), identity(row["alias"])
        target = identity(row["canonical"])
        if not evidenced(row.get("evidence")):
            raise _WeakSignal("alias evidence required")
        if a in aliases and aliases[a] != target:
            raise ValueError("conflicting alias")
        aliases[a] = target
    for (sp, a), target in aliases.items():
        if (sp, target) in aliases and aliases[(sp, target)] != target:
            raise ValueError("alias chain or cycle must be reconciled")
    return aliases

def tags(value):
    if not isinstance(value, list) or not value:
        raise ValueError("nonempty tag array required")
    values = {norm(x) for x in value}
    if values & (GENERIC_TAGS | PLACEHOLDERS):
        raise _WeakSignal("specific tags required")
    return sorted(values)

def freeze(profile):
    if not evidenced(profile.get("evidence")):
        raise _WeakSignal("sponsor profile evidence required")
    fixed = {k: tags(profile[k]) for k in AXES}
    fixed["evidence"] = profile["evidence"].strip()
    fixed["intake"] = {k: identity(profile["intake"][k]) for k in
                        ("sponsor", "program", "cycle", "applicant")}
    return digest(fixed), fixed

def opaque(value):
    if not evidenced(value) or value != value.strip() or not value.isprintable():
        raise ValueError("non-placeholder exact identifier required")
    return value

def context(doc, selected):
    """Fingerprint of the entire supplied decision context except gate attestations.
    This binds evidence to a snapshot; it does not authenticate a real ledger."""
    return digest({"input": {k: v for k, v in doc.items() if k != "gates"},
                   "selected": selected})

def propose(doc):
    """Standalone review. Controller input always requires the event envelope."""
    if (doc.get("caller") != "owner" or doc.get("recipient") == CONTROLLER
            or set(doc) - CASE_FIELDS):
        return dict(version=VERSION, state="HOLD", write=False, submit=False, effects=0,
                    next_action="use-controller-event", reasons=["controller-event-required"])
    return _assess(doc)


def _assess(doc):
    ident = {k: opaque(doc[k]) for k in ("project", "owner")}
    if doc.get("scope") != "project-only" or doc.get("caller") not in (
            "owner", CONTROLLER) or doc.get("recipient") != doc.get("caller"):
        raise ValueError("explicit private caller binding required")
    revision = opaque(doc["ledger_revision"])
    if not isinstance(doc["ledger"], list) or not isinstance(doc.get("aliases", []), list):
        raise ValueError("ledger and aliases must be arrays")
    if doc.get("mode") != "draft":
        raise ValueError("draft mode required")
    result = dict(version=VERSION, **ident, state="HOLD", effects=0,
                  write=False, submit=False, comparisons=[], prior=None, reasons=[],
                  ledger_revision=revision, coverage=doc.get("coverage"),
                  input_digest=digest(doc), next_action="resolve-hold")
    try:
        aliases = alias_map(doc.get("aliases", []))
    except _WeakSignal:
        result["reasons"].append("alias-identity-or-evidence-required")
        return result
    try:
        candidate_key = key(doc["profile"]["intake"], aliases)
        result["intake"] = candidate_key
        rows = [r for r in doc["ledger"] if key(r, aliases) == candidate_key]
    except _WeakSignal:
        result["reasons"].append("intake-identity-required")
        return result
    for row in doc["ledger"]:
        opaque(row["revision"])
    # Never silently drop a matching private state new to this version.
    if any(not isinstance(r.get("state"), str) or r["state"] not in STATES for r in rows):
        result["reasons"].append("unmapped-intake-state")
        result["next_action"] = "reconcile-private-record"
        return result
    if len(rows) > 1:
        result["reasons"].append("competing-intake-records")
        return result
    result["prior"] = rows[0]["state"] if rows else None
    if doc.get("coverage") != "checked":
        result["reasons"].append("incomplete-source-or-revision")
        return result
    if doc.get("conflicting_records") is not False:
        result["reasons"].append("authority-unresolved")
        return result
    if doc.get("active_run") is not False:
        result["reasons"].append("active-or-unknown-run")
        return result
    if rows and (rows[0]["state"] in BLOCKING or rows[0].get("unknown_effect") is not False):
        result["reasons"].append("reconcile-prior-effect")
        return result
    try:
        frozen, fixed = freeze(doc["profile"])
    except _WeakSignal:
        result["reasons"].append("specific-evidenced-profile-required")
        return result
    result["profile_digest"] = frozen
    if doc.get("profile_digest") != frozen:
        result["reasons"].append("profile-not-frozen-or-changed")
        return result
    options = doc["options"]
    if not isinstance(options, list):
        raise ValueError("options must be an array")
    try:
        names = [identity(o["id"]) for o in options]
        work = [identity(o["work"]) for o in options]
    except _WeakSignal:
        result["reasons"].append("specific-option-and-work-required")
        return result
    if len(options) < 2 or len(set(names)) != len(names) or "skip" in names:
        result["reasons"].append("distinct-alternatives-required")
        return result
    if sum(evidenced(o.get("evidence")) for o in options) < 2:
        result["reasons"].append("two-evidenced-alternatives-required")
        return result
    # Distinct names alone do not prove distinct work.
    if len(set(work)) != len(work):
        result["reasons"].append("duplicate-work-alternatives")
        return result
    for option in options:
        eligible = evidenced(option.get("evidence"))
        try:
            matched = {k: set(fixed[k]).issubset(tags(option[k])) for k in AXES}
        except _WeakSignal:
            result["reasons"].append("specific-option-tags-required")
            return result
        score = sum(AXES[k] for k in AXES if matched[k])
        good = eligible and matched["goal"] and matched["deliverable"] and score >= 80
        result["comparisons"].append({"id": opaque(option["id"]), "score": score,
                                       "candidate": good, "matches": matched})
    result["comparisons"].append({"id": "skip", "score": 0, "candidate": False})
    shortlist = sorted((x for x in result["comparisons"] if x["candidate"]),
                       key=lambda x: (-x["score"], x["id"]))
    if not shortlist:
        result["state"] = "SKIP"
        result["next_action"] = "leave-intake-unchanged"
        result["reasons"].append("no-evidenced-fit")
        return result
    if len(shortlist) > 1 and shortlist[0]["score"] == shortlist[1]["score"]:
        result["reasons"].append("unresolved-tie")
        return result
    result["selected"] = shortlist[0]["id"]
    gates = doc.get("gates", {})
    expected_context = context(doc, result["selected"])
    result["gate_context"] = expected_context
    missing = [g for g in GATES if not isinstance(gates.get(g), dict)
               or gates[g].get("pass") is not True or gates[g].get("context") != expected_context or
               not evidenced(gates[g].get("evidence"))]
    if missing:
        result["reasons"].append("required-gates-not-demonstrated")
        result["missing_gates"] = missing
        return result
    result["state"] = "DRAFT"
    result["proposed_action"] = "review-existing-intake" if rows else "review-new-intake"
    result["next_action"] = result["proposed_action"]
    result["reasons"].append("draft-only")
    return result

CONTROLLER = "dot-project-controller"
CASE_FIELDS = {"project", "owner", "mode", "scope", "caller", "recipient", "ledger_revision",
               "coverage", "active_run", "conflicting_records", "aliases", "ledger",
               "profile", "profile_digest", "options", "gates"}
EVENT_TYPES = {"intake.review", "terms.changed", "reply.received", "review.due"}
ROUTE = dict(caller=CONTROLLER, recipient=CONTROLLER, destination=CONTROLLER,
             executor="dot-grant-radar", version=VERSION, scope="draft", authority="draft",
             expected_output="grant-assessment", acceptance_test="private-decision-v1")
ASSIGNMENT_FIELDS = set(ROUTE) | {"root_id", "parent_id", "project_id", "work_id", "event_id",
                                  "run_id", "source_revision", "owner", "intake_id",
                                  "event_type", "input_ref", "input_digest"}
PACKET_FIELDS = {"schema", "assignment", "case", "current", "seen_events", "prior_effect"}
RECEIPT_FIELDS = {"event_id", "run_id", "project_id", "work_id", "operation", "fingerprint",
                  "status", "result_digest", "result_ref", "verified", "receipt_digest"}


def _operation(row):
    return digest({k: row[k] for k in ("project_id", "work_id")})


def _is_receipt(row):
    # The host verifies the original, immutable result and receipt externally.
    # This checksum catches changed bytes, but cannot establish host authority.
    if (not isinstance(row, dict) or set(row) != RECEIPT_FIELDS or row["verified"] is not True
            or row["status"] not in ("DRAFT", "SKIP")):
        return False
    for field in ("event_id", "run_id", "project_id", "work_id", "result_ref"):
        opaque(row[field])
    return (row["operation"] == _operation(row)
            and all(re.fullmatch("[0-9a-f]{64}", row[k]) for k in ("fingerprint", "result_digest"))
            and row["receipt_digest"] == digest({k: v for k, v in row.items() if k != "receipt_digest"}))


def _accepted(proposal, assignment):
    """Check the private-decision-v1 postconditions before returning a candidate."""
    if (proposal["version"] != VERSION or proposal["project"] != assignment["project_id"]
            or proposal["owner"] != assignment["owner"] or proposal["intake"] != assignment["intake_id"]
            or proposal["input_digest"] != assignment["input_digest"]
            or proposal["ledger_revision"] != assignment["source_revision"]
            or proposal["coverage"] != "checked" or proposal["write"] is not False
            or proposal["submit"] is not False or type(proposal["effects"]) is not int
            or proposal["effects"] != 0):
        return False
    fits = [item for item in proposal["comparisons"] if item["candidate"]]
    if proposal["state"] == "SKIP":
        return not fits and proposal["reasons"] == ["no-evidenced-fit"]
    if proposal["state"] != "DRAFT" or not fits:
        return False
    best = max(item["score"] for item in fits)
    winners = [item["id"] for item in fits if item["score"] == best]
    return (winners == [proposal["selected"]] and proposal["reasons"] == ["draft-only"]
            and not proposal.get("missing_gates"))


def event(packet):
    """Evaluate one offline Controller snapshot. Host checks freshness and stores acceptance."""
    out = dict(version=VERSION, status="HOLD", state="HOLD", write=False, submit=False,
               effects=[], evidence=[], result=None, blockers=[], recipient=CONTROLLER,
               next_action="reconcile-with-controller")

    def hold(reason):
        return dict(out, reasons=[reason], blockers=[reason])

    if (not isinstance(packet, dict) or set(packet) != PACKET_FIELDS
            or packet.get("schema") != "grant-radar/event-v2"):
        return hold("unsupported-route")
    try:
        a, case, current = packet["assignment"], packet["case"], packet["current"]
        if (not isinstance(a, dict) or set(a) != ASSIGNMENT_FIELDS
                or any(a[k] != v for k, v in ROUTE.items())
                or a["event_type"] not in EVENT_TYPES):
            return hold("unsupported-route")
        for value in a.values():
            opaque(value)
        if (not isinstance(current, dict)
                or set(current) != {"assignment", "input_verified", "history_complete", "active_run",
                                    "history_digest", "prior_effect"}
                or current["assignment"] != a or current["input_verified"] is not True):
            return hold("unverified-assignment")
        if (not isinstance(case, dict) or set(case) - (CASE_FIELDS | {"work_id"})
                or case.get("project") != a["project_id"] or case.get("owner") != a["owner"]
                or case.get("work_id") != a["work_id"] or case.get("ledger_revision") != a["source_revision"]
                or case.get("caller") != CONTROLLER or case.get("recipient") != CONTROLLER
                or case.get("mode") != "draft" or case.get("scope") != "project-only"
                or key(case["profile"]["intake"], alias_map(case.get("aliases", []))) != a["intake_id"]
                or a["input_digest"] != digest(case)):
            return hold("binding-mismatch")

        operation = _operation(a)
        fingerprint = digest({"assignment": {k: v for k, v in a.items() if k not in ("event_id", "run_id")},
                              "case": case})
        out.update(assignment=dict(a), fingerprint=fingerprint)
        if packet["prior_effect"] != "NONE" or current["prior_effect"] != packet["prior_effect"]:
            return hold("reconcile-prior-effect")
        if current["active_run"] is not False or case.get("active_run") is not False:
            return hold("active-or-unknown-run")
        if case.get("coverage") != "checked" or case.get("conflicting_records") is not False:
            return hold("authority-unresolved")
        if current["history_complete"] is not True or not isinstance(packet["seen_events"], list):
            return hold("receipt-history-required")
        if current["history_digest"] != digest(packet["seen_events"]):
            return hold("receipt-history-mismatch")

        # Check the entire history before a replay. The same operation must have
        # one accepted result even if a different delivery or run opened it.
        matches = {}
        for row in packet["seen_events"]:
            if not _is_receipt(row):
                return hold("invalid-receipt")
            for k in ("event_id", "operation", "result_ref"):
                if matches.setdefault((k, row[k]), row) != row:
                    return hold("event-conflict")
        previous = matches.get(("event_id", a["event_id"])) or matches.get(("operation", operation))
        if previous:
            if previous["operation"] != operation or previous["fingerprint"] != fingerprint:
                return hold("event-conflict")
            return dict(out, state="SKIP", status="SKIP", reasons=["duplicate-event"],
                        next_action="reuse-prior-checkpoint", result={"result_ref": previous["result_ref"]})

        proposal = _assess(case)
        out.update(evidence=[{"input_ref": a["input_ref"], "input_digest": a["input_digest"]}])
        if proposal["state"] == "HOLD":
            return dict(out, result=proposal, reasons=proposal["reasons"], blockers=proposal["reasons"],
                        next_action=proposal["next_action"])
        if not _accepted(proposal, a):
            return hold("acceptance-failed")
        candidate = {k: a[k] for k in ("event_id", "run_id", "project_id", "work_id")}
        candidate.update(operation=operation, fingerprint=fingerprint, status=proposal["state"],
                         result_digest=digest(proposal))
        return dict(out, state=proposal["state"], status=proposal["state"], reasons=proposal["reasons"],
                    next_action=proposal["next_action"], result=proposal, receipt_candidate=candidate)
    except (KeyError, ValueError, AttributeError, TypeError, RecursionError):
        return hold("invalid-or-incomplete-snapshot")


def verify(doc):
    """MATCH reports exact recomputation only. It grants no authority or acceptance."""
    out = dict(version=VERSION, state="HOLD", status="HOLD", effects=[], write=False, submit=False)
    if not isinstance(doc, dict) or set(doc) != {"packet", "returned"}:
        return out
    expected = event(doc["packet"])
    try:
        # Python equality treats True and 1 as equal. Compare canonical JSON instead.
        if expected["status"] != "HOLD" and digest(doc["returned"]) == digest(expected):
            return dict(out, state="MATCH", status="MATCH")
    except (TypeError, ValueError, RecursionError):
        pass
    return out


def strict_json(raw):
    def pairs(items):
        out = {}
        for k, v in items:
            if k in out:
                raise ValueError("duplicate JSON key")
            out[k] = v
        return out
    def reject(value):
        raise ValueError("nonfinite JSON value")
    def finite(value):
        number = float(value)
        if not math.isfinite(number):
            reject(value)
        return number
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=reject, parse_float=finite)

def main():
    try:
        raw = sys.stdin.buffer.read(1_048_577)
        if len(raw) > 1_048_576:
            raise ValueError("input too large")
        doc = strict_json(raw)
        if len(sys.argv) == 2 and sys.argv[1] == "freeze":
            h, profile = freeze(doc)
            response = {"profile_digest": h, "profile": profile}
        elif len(sys.argv) == 2 and sys.argv[1] == "propose":
            response = propose(doc)
        elif len(sys.argv) == 2 and sys.argv[1] == "event":
            response = event(doc)
        elif len(sys.argv) == 2 and sys.argv[1] == "verify":
            response = verify(doc)
        else:
            raise ValueError("usage: radar.py freeze|propose|event|verify < input.json")
        print(json.dumps(response, ensure_ascii=False, sort_keys=True, indent=2))
    except (ValueError, KeyError, TypeError, AttributeError, RecursionError) as exc:
        # Do not echo potentially private input in an error message.
        print(json.dumps({"state": "INVALID", "reason": type(exc).__name__,
                          "write": False, "submit": False, "effects": 0}))
        raise SystemExit(2)

if __name__ == "__main__":
    main()
