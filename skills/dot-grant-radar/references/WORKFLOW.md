# Private grant discovery and application preparation

Version 0.1.0-beta.3. No live actions in beta.

## Project binding and ownership

Dot Project Controller owns routing, schedules and retries. It can request Chat to Project for source discovery, identity, decision reconciliation, Project Repair and the reusable workflow inventory. Reuse the existing private project; no new editable grant register. A user must explicitly confirm the project, owner, direct/coordinator caller, explicit trigger, exclusion of other projects, private recipient and draft-only scope before activation. Existing private grant specialists keep ownership; this beta may be used as a review-only test, not as a replacement for their live workflow.

One editable intake record per normalized sponsor, program family, intake cycle and applicant. Keep multiple project scope tags on one intake. If a new cycle or separate benefit is alleged, confirm that it is genuinely independent before assigning a new key. Aliases come from evidence, not similarity alone. A catalog is a list of routes; an HTML dashboard and a daily report are read-only views. Preserve revisions, evidence and operation history. Resources and live balances remain in the existing resource register.

## Cycle

1. Recover previous report, actual ledger, latest receipts, current run identifiers, known effects, current source revision, current project constraints and approved roles. If an active run or unknown effect is found, stop the affected intake; unrelated read-only research may continue.
2. Read current official program pages, exact application and terms. Record sponsor objective, deliverable, audience and method; evidence, deadline/time zone, eligibility, costs, rights, required disclosure and AI-authorship rules. Missing evidence is unknown, not no restriction.
3. Freeze the profile, before reading favored pitches. Compare at least two distinct real project alternatives plus skip against the same profile. Do not invent evidence, users, affiliations, eligibility, costs or proof of independent adoption. Rank only candidates supported by the evidence and keep reasons for rejection. A match score is not a probability of award.
4. Prepare a private draft only if all gates pass, considering exact fields and independent human/agent review as a future step. In this beta even a high fit does not authorize submitting. Do not accept obligations, click a provider form, send correspondence, activate anything, build a paid service or register an account.
5. Compare the proposed checkpoint to the actual authoritative record. An existing intake is a change to the same key, not a second row; prior confirmed or uncertain effects block replay. Preserve all unresolved decisions. Recheck an unchanged repeat and a corrected case. Keep proposals unsaved unless a separate live workflow is authorized; beta has no writer.
6. Return evidence coverage, conflicts and one next action. Use the existing Chat to Project handoff and private journal. No public feedback without explicit separate approval and a fictional reproduction.

## Beta test

Inputs are structured user-approved facts, private ledger snapshot and verified source metadata. The offline helper validates structure, freezes profile with SHA-256, returns comparisons and a draft/hold/skip proposal. It does not verify external facts, detect all semantic duplicates, prove independent review, or grant consent. Its output is not an application. In the real world recheck the original sources and current revision. Never claim a tool invocation that did not happen.

Acceptance: a correction is reflected once, an exact repeat creates no new intake, an unknown prior effect holds, competing authoritative copies hold, weak match skips, unrelated intake leaves scoring unchanged after fresh attestation, and all outputs remain private with no external effects.

All profile tags within an axis are required for that axis to score. Preserve exact project/owner IDs. Gate attestations must bind to the selected option and complete input snapshot (excluding gates); any revision, option, aliases or profile change requires fresh evidence, not merely a recalculated hash. Hashes establish consistency, not authenticity. The host must check actual authority independently. Never route back to Chat to Project from a delegated call.

## Controller event contract

`radar.py event` accepts one JSON packet on standard input, limited to 1 MiB. Only the host can verify source freshness, identity, permission and receipt completeness. Before calling, reopen the authoritative records and compare the latest revision. Stop if freshness is unknown. This offline adapter checks only consistency between supplied fields. Matching stale copies can pass that comparison. Controller calls must use `event`. Direct `propose` on a controller case returns HOLD even when every gate is present.

The host supplies the following fields.

| Field | Value |
| --- | --- |
| schema, mode | `grant-radar/event-v1`, `draft` |
| caller, recipient | Both `dot-project-controller` in packet and case |
| event_type | `intake.review`, `terms.changed`, `reply.received` or `review.due` |
| event_id, run_id | Exact delivery and execution identifiers |
| owner, project_id, work_id, source_revision | Exact matches to case.owner, case.project, case.work_id and case.ledger_revision |
| intake_id | Canonical key computed from sponsor, evidenced program alias, cycle and applicant |
| prior_effect | Only `NONE` allows assessment. Hold every other value, including missing data. |
| case | Complete project-only snapshot, current ledger and evidence. Include every matching private state. Unknown states hold. |
| seen_events | Array of accepted event receipts. Use an empty array only when confirmed empty. |

The response returns one DRAFT, HOLD or SKIP with reasons, a next action and zero effects. A successful new evaluation includes a receipt_candidate with event_id, operation and payload. Only the approved host can accept and store this in its existing project history. A receipt tracks a completed assessment, never a sponsor interaction. No event listener, schedule, submission or durable write is included.

Retries with a new run ID or event ID and the same logical operation and payload return SKIP. Reusing an event ID for another operation, or changing the payload under the same operation, returns HOLD. A real correction requires a new revision, fresh attestations and a new event ID. The host must reconcile conflicting receipts and serialize competing writers. Digest comparison cannot detect an omitted record or authenticate a caller.

When no existing work fits, the controller can request a separate design study. Resolve existing project aliases before allocating any new identity. Distinguish planned work from demonstrated results. Keep grant decisions, prototype acceptance, funding allocations and publication approvals separate.
