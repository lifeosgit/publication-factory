"""Grant Radar 0.1.0-beta.3. Pure proposal engine: no network, writes or submits."""
import hashlib
import json
import re
import sys
import unicodedata

VERSION = "0.1.0-beta.3"
AXES = {"goal": 35, "deliverable": 30, "audience": 20, "method": 15}
GATES = ("official_source", "intake_open", "deadline_known", "eligible",
         "terms_reviewed", "no_new_cost", "no_binding_terms", "privacy_cleared",
         "facts_evidenced", "authorship_allowed", "no_overlap")
BLOCKING = {"SENT", "INQUIRY_SENT", "SUBMITTING", "UNKNOWN_EFFECT", "RECEIPT",
            "REJECTED", "AWARDED", "DECISION_PENDING", "OVERLAP_HOLD", "RECONCILE_REQUIRED"}
STATES = BLOCKING | {"DISCOVERED", "HOLD", "DRAFT", "SKIP"}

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

def key(record, aliases):
    sponsor, family, cycle, applicant = (norm(record[k]) for k in
                                          ("sponsor", "program", "cycle", "applicant"))
    family = aliases.get((sponsor, family), family)
    return "::".join((sponsor, family, cycle, applicant))

def alias_map(rows):
    aliases = {}
    for row in rows:
        a = norm(row["sponsor"]), norm(row["alias"])
        target = norm(row["canonical"])
        if not isinstance(row.get("evidence"), str) or not row["evidence"].strip():
            raise ValueError("alias evidence required")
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
    return sorted({norm(x) for x in value})

def freeze(profile):
    if not isinstance(profile.get("evidence"), str) or not profile["evidence"].strip():
        raise ValueError("sponsor profile evidence required")
    fixed = {k: tags(profile[k]) for k in AXES}
    fixed["evidence"] = profile["evidence"].strip()
    fixed["intake"] = {k: norm(profile["intake"][k]) for k in
                        ("sponsor", "program", "cycle", "applicant")}
    return digest(fixed), fixed

def opaque(value):
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError("nonblank exact identifier required")
    return value

def context(doc, selected):
    """Fingerprint of the entire supplied decision context except gate attestations.
    This binds evidence to a snapshot; it does not authenticate a real ledger."""
    return digest({"input": {k: v for k, v in doc.items() if k != "gates"},
                   "selected": selected})

def propose(doc):
    """Standalone review. Controller input always requires the event envelope."""
    if doc.get("caller") == CONTROLLER or doc.get("recipient") == CONTROLLER:
        return dict(version=VERSION, state="HOLD", write=False, submit=False, effects=0,
                    next_action="use-controller-event", reasons=["controller-event-required"])
    return _assess(doc)


def _assess(doc):
    ident = {k: opaque(doc[k]) for k in ("project", "owner")}
    if doc.get("scope") != "project-only" or doc.get("caller") not in (
            "owner", "coordinator", "chat-to-project", "dot-project-controller") or doc.get("recipient") != doc.get("caller"):
        raise ValueError("explicit private caller binding required")
    revision = opaque(doc["ledger_revision"])
    if not isinstance(doc["ledger"], list) or not isinstance(doc.get("aliases", []), list):
        raise ValueError("ledger and aliases must be arrays")
    if doc.get("mode") != "draft":
        raise ValueError("beta supports draft mode only")
    result = dict(version=VERSION, **ident, state="HOLD", effects=0,
                  write=False, submit=False, comparisons=[], prior=None, reasons=[],
                  ledger_revision=revision, coverage=doc.get("coverage"),
                  input_digest=digest(doc), next_action="resolve-hold")
    aliases = alias_map(doc.get("aliases", []))
    candidate_key = key(doc["profile"]["intake"], aliases)
    result["intake"] = candidate_key
    rows = [r for r in doc["ledger"] if key(r, aliases) == candidate_key]
    if any(not isinstance(r.get("revision"), str) or not r["revision"].strip()
           for r in doc["ledger"]):
        raise ValueError("invalid intake revision")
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
    frozen, fixed = freeze(doc["profile"])
    result["profile_digest"] = frozen
    if doc.get("profile_digest") != frozen:
        result["reasons"].append("profile-not-frozen-or-changed")
        return result
    options = doc["options"]
    if not isinstance(options, list):
        raise ValueError("options must be an array")
    names = [norm(o["id"]) for o in options]
    if len(options) < 2 or len(set(names)) != len(names) or "skip" in names:
        result["reasons"].append("distinct-alternatives-required")
        return result
    if sum(isinstance(o.get("evidence"), str) and bool(o["evidence"].strip())
           for o in options) < 2:
        result["reasons"].append("two-evidenced-alternatives-required")
        return result
    # Distinct names alone do not prove distinct work.
    work = [norm(o["work"]) for o in options]
    if len(set(work)) != len(work):
        result["reasons"].append("duplicate-work-alternatives")
        return result
    for option in options:
        eligible = isinstance(option.get("evidence"), str) and bool(option["evidence"].strip())
        matched = {k: set(fixed[k]).issubset(set(tags(option[k]))) for k in AXES}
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
               not isinstance(gates[g].get("evidence"), str) or not gates[g]["evidence"].strip()]
    if missing:
        result["reasons"].append("required-gates-not-demonstrated")
        result["missing_gates"] = missing
        return result
    result["state"] = "DRAFT"
    result["proposed_action"] = "review-existing-intake" if rows else "review-new-intake"
    result["next_action"] = result["proposed_action"]
    result["reasons"].append("beta-draft-only")
    return result

CONTROLLER = "dot-project-controller"
EVENT_TYPES = {"intake.review", "terms.changed", "reply.received", "review.due"}
EVENT_FIELDS = ("event_id", "run_id", "project_id", "work_id", "intake_id",
                "source_revision", "owner", "event_type")


def event(packet):
    """Evaluate a supplied event once against host-provided receipts, offline."""
    result = dict(version=VERSION, state="HOLD", write=False, submit=False, effects=0,
                  next_action="reconcile-with-controller", recipient=CONTROLLER)

    def hold(reason):
        return dict(result, reasons=[reason])

    if not isinstance(packet, dict):
        return hold("invalid-event")
    if (packet.get("schema") != "grant-radar/event-v1"
            or packet.get("caller") != CONTROLLER or packet.get("recipient") != CONTROLLER
            or packet.get("mode") != "draft" or not isinstance(packet.get("event_type"), str)
            or packet["event_type"] not in EVENT_TYPES):
        return hold("unsupported-route")
    try:
        ids = {k: opaque(packet[k]) for k in EVENT_FIELDS}
        case = packet["case"]
        if (case.get("project") != ids["project_id"] or case.get("owner") != ids["owner"]
                or case.get("ledger_revision") != ids["source_revision"]
                or case.get("caller") != CONTROLLER or case.get("recipient") != CONTROLLER
                or case.get("mode") != "draft" or case.get("scope") != "project-only"
                or key(case["profile"]["intake"], alias_map(case.get("aliases", [])))
                != ids["intake_id"]):
            return hold("binding-mismatch")
        if case.get("work_id") != ids["work_id"]:
            return hold("work-mismatch")
        result.update(ids)
        if packet.get("prior_effect") != "NONE":
            return hold("reconcile-prior-effect")
        seen = packet.get("seen_events")
        if not isinstance(seen, list):
            return hold("receipt-history-required")
        # Preserve logical identity across fresh run and event IDs.
        operation = digest({k: ids[k] for k in EVENT_FIELDS if k not in ("event_id", "run_id")})
        payload = digest({"operation": operation, "body": {k: v for k, v in packet.items()
                          if k not in ("event_id", "run_id", "seen_events")}, "version": VERSION})
        receipt = dict(event_id=ids["event_id"], operation=operation, payload=payload)
        duplicate = False
        for row in seen:
            opaque(row["event_id"])
            if any(not re.fullmatch("[0-9a-f]{64}", row[k]) for k in ("operation", "payload")):
                return hold("invalid-receipt")
            if row["event_id"] == receipt["event_id"] or row["operation"] == operation:
                if row["operation"] != operation or row["payload"] != payload:
                    return hold("event-conflict")
                duplicate = True
        proposal = _assess(case)
        if proposal["state"] == "HOLD":
            return dict(result, reasons=proposal["reasons"], proposal=proposal,
                        next_action=proposal["next_action"])
        if duplicate:
            return dict(result, state="SKIP", next_action="reuse-prior-checkpoint",
                        reasons=["duplicate-event"])
        # A suggestion for the caller to record only after its own acceptance.
        return dict(result, state=proposal["state"], reasons=proposal["reasons"],
                    next_action=proposal["next_action"], proposal=proposal,
                    receipt_candidate=receipt)
    except (KeyError, ValueError, AttributeError, TypeError):
        return hold("invalid-or-incomplete-snapshot")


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
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=reject)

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
        else:
            raise ValueError("usage: radar.py freeze|propose|event < input.json")
        print(json.dumps(response, ensure_ascii=False, sort_keys=True, indent=2))
    except (ValueError, KeyError, TypeError, AttributeError, RecursionError) as exc:
        # Do not echo potentially private input in an error message.
        print(json.dumps({"state": "INVALID", "reason": type(exc).__name__,
                          "write": False, "submit": False, "effects": 0}))
        raise SystemExit(2)

if __name__ == "__main__":
    main()
