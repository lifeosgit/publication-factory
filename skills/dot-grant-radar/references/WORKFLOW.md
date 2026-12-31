# Assess one grant call

## Reconcile first

Verify permission, project, owner and the current private ledger revision. Find the same sponsor, program, cycle and applicant across the report, ledger, receipts and corroborated aliases. Keep the canonical intake. Record disagreements privately. A current unresolved effect overrides any older draft. Hold on conflicting copies, unknown states, incomplete coverage, active work or an uncertain outcome. Never retry an application to discover what happened.

## Compare documented work

Use `freeze` on the profile before selecting a project. Ground each tag in the call. Require explicit work, evidence and different identifiers for at least two alternatives. Evaluate skipping as well. Generic labels such as education alone are insufficient. Resolve semantic duplicates and verify aliases by hand before using the normalized keys.

The goal is worth 35 points, deliverable 30, audience 20 and method 15. A dimension counts only if the option covers every required normalized tag in it. Require an evidenced option with both goal and deliverable and a score of at least 80. Hold on a winning tie. Skip if none qualify. When an unmet requirement might justify a new pilot, return the gap to the controller. It can request a separate feasibility draft from Chat to Project using private references to the same intake. Preserve a reversible mapping if that service needs shorter IDs. Never forward the raw event or create a second intake.

For a winner, independent review must establish all eleven checks against the returned `gate_context`. Verify the official source, open intake, known deadline, eligibility, terms, no new cost, no binding terms, privacy, supported claims, permitted authorship and no overlap. Each check needs a true pass, current context and evidence reference. Input changes require a new assessment. Replacing a digest alone cannot renew approval.

## Controller events and returns

Use the complete fictional `fixture-event.json` in the bundle or repository's `grant-radar` directory as the schema example. A manual request, scheduled review or hook goes through the same controller. No timer or listener ships here.

1. The controller checks actual authority and one active writer. Reserve a stable work ID per operation across triggers. Verify input and source revision, owner, root, parent, project, intake, event and run. Limit scope and authority to draft. Accepted event types are `intake.review`, `terms.changed`, `reply.received` and `review.due`.
2. Send one `grant-radar/event-v2` packet. Build `current` from independent host state, including the exact assignment, verified input, complete history, history digest, prior effect and active run flag. Require no prior effect and no active run. Resolve each result reference and verify its stored digest before marking a receipt verified. Never trust a caller's self-attestation.
3. `event` returns once to Dot Project Controller. The operation binds project and work IDs. The fingerprint covers the assignment except event and run IDs, plus the case. An identical accepted operation returns SKIP with its reference. Changed content on the same operation or an event conflict requires HOLD. Reconcile revisions before authorizing any new operation.
4. Call `verify` with an object containing the original `packet` and the complete `returned` value. MATCH means exact recomputation of a non-held decision. Reject a mismatch or stale revision. Check identity, status, blockers, expected result, references and zero effects. Re-read the ledger and operation reservation before accepting. On replay reuse the earlier result. Never generate another receipt for it.
5. Only the authorized host can accept and persist the result. For a fresh decision compare the result digest, bind the receipt candidate to one immutable `result_ref`, set `verified` only after checking it, and compute `receipt_digest` over those fields excluding itself. Store once atomically and verify by reading it back. Refresh `current.history_digest` from the complete verified history. Unknown storage outcome requires reconciliation.

Digests use SHA-256 of compact UTF-8 JSON as serialized by `digest` in radar.py. They detect snapshot differences. The host is responsible for authenticating every source, maintaining a consistent snapshot and preventing concurrent assignments. Evidence strings cannot prove the underlying facts. Keep private data out of public issues and logs.

## Stop conditions

The CLI accepts a single JSON input up to 1 MiB. Malformed input may return INVALID with exit code 2. A valid HOLD may exit successfully. Always inspect the decision. Neither case authorizes any further action. Submission, spend, commitments and outreach remain outside the package.
