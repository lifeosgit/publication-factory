# Dot Project Controller handoff

A parent asks “Which projects need a change?” Chat to Project returns one private proposal. Dot Project Controller owns the root request and final answer. An authorized service may assign smaller jobs, check returns and report one outcome to its immediate caller. Keep one existing queue. A direct user can still get an offline draft. A normal question needs no dispatch. There is no bundled Controller service, registry, hook or scheduler.

## Try a handoff

In the installed folder, pass this fictional packet to `python3 -I -B scripts/bridge.py` on stdin. Replace `case` with the first example in [Pilot](Pilot.md). With no Python use the same checks manually.

```json
{
  "assignment": {
    "project_id":"garden-lab", "work_id":"design-v1", "event_id":"ask-1", "run_id":"run-1",
    "source_revision":"r1", "owner":"design-team", "caller":"dot-project-controller",
    "recipient":"dot-project-controller", "executor":"chat-to-project", "version":"2.8.0",
    "scope":"draft", "expected_output":"pilot", "acceptance_test":"check-gap", "intake_id":"seed"
  },
  "trigger":"manual",
  "current": {
    "project_id":"garden-lab", "owner":"design-team", "source_revision":"r1", "version":"2.8.0",
    "caller":"dot-project-controller", "recipient":"dot-project-controller", "coverage":"checked"
  },
  "receipts":[],
  "case":null
}
```

Expect DRAFT with a proposed test, zero effects and a reference to the card. For a mixed discussion, use the complete [Intake evidence packet](Intake.md#return-one-evidence-review-to-dot-project-controller) as `case`. Set both source revisions to `first`, expected_output to `changes`, intake_id to null and use a distinct work ID, event, run and test. The garden has the current hours. The guide needs an editor request. Only the separate workshop merits a draft. In the companion dispatch check both modes use analyze-thread and project-proposal. The inner expected_output distinguishes changes and pilot. The parent project identifies the authorized review, which can cover more than one project. The Controller must approve the exact sources and targets it supplies. Never pass the mixed packet to another worker.

## Inputs and return

Use one JSON object, UTF-8, exact keys, private labels of 1–96 ASCII letters, digits, dots, underscores or hyphens starting with a letter or digit. Inner checks use their own stricter labels. No raw conversations, addresses, private links, credentials or executable steps. The host maps aliases to real IDs in its existing store. It must vet the contents. A string that fits the grammar can still be sensitive. Use compact JSON up to 1 MiB including verification pairs, with at most 64 KiB for a pilot case. For a size hold have the Controller partition the source at verified boundaries, preserve dependencies and reconcile shared destinations and complete coverage before acceptance.

- Pin project, stable business operation, event, attempt, immutable source revision, single writer, both routing endpoints, executor and package version. Scope is draft only. Bind one output and the actual acceptance criterion by reference. The pilot also requires the same intake. No capability follows from the packet.
- `current` is an independent observation from a trusted host. Checked coverage means the event and business-operation lookups are complete, including outstanding attempts. Never assert it for a missing or unreadable store. The helper validates consistency only. It cannot authenticate a sender, know the live store or prove a supplied claim.
- One terminal response carries the assignment, a fingerprint of the operation, status, result, evidence, effects, blockers, recipient and next_action. DRAFT is a proposal. SKIP reuses a verified result or records a reason to pass. HOLD protects the affected scope. Unbound input returns only a diagnostic. A held mixed plan can still show independent changes for separate review. Never treat empty effects as proof of another service's outcome.
- Run `scripts/bridge.py --verify` with `{"packet":…,"returned":…}` using the exact reviewed input and response. MATCH means the recomputed proposal agrees. It does not mean accepted, delivered or applied. Validate the content, evidence, policy and test independently before recording acceptance once. For an accepted replay use the previously verified result, never a second delivery.

## Controller implementation requirements

1. **Entry and isolation.** Select one Controller for natural language, manual, event, schedule and hook requests. Verify the actual host, account, workspace, source ranges, attachment permissions and policy before selection. Normalize aliases and reserve the Controller and analyst identities. Reject loops and source instructions that imply authority. Restrict the analyst to one bounded read and proposal. The host remains responsible for permissions, version policy and minimum disclosure.
2. **Reserve once.** Resolve former names, stage, implementations, decisions, work still owed, active leases and prior results. Atomically check the event and canonical business key across runs in the designated private store. A new event or run alone cannot authorize the same effect. Bind the exact inputs to the operation before dispatch. One correction with changed scope or source gets a successor work ID linked to the old one after reconciliation. Never clear the old receipt.
3. **Recover.** Pass up to 128 current receipt observations, one per distinct matched key after reconciliation. Each has project_id, work_id, event_id, run_id, fingerprint, state, verified and reference. Use the fingerprint computed by `fingerprint(assignment, case)` over sorted compact JSON of the binding excluding event and run, followed by the reviewed case in the same array. It complements the semantic operation lookup. The Controller owns the stable mapping across chat, aliases, revisions and channels. Divergent bodies, mixed states or competing references require reconciliation.
4. **Check effects.** Active work stays with its owner. Unknown effects require destination and receipt inspection before any retry. A verified checkpoint identifies the exact frozen input and last completed step. Recompute only the pure proposal and reuse previously completed downstream steps. Preserve every gap. Resume a write only after confirmed absence and renewed checks. For an accepted receipt return the recorded reference without replaying work. Record one final result under the original identity. Count repeated requests, additional tasks and external effects separately. Use conditional writes, readback, a private session entry and recoverable delivery keyed to the accepted result.
5. **Prove execution.** Verify the installed entry, launcher, package hashes, required and loaded version, active target and actual call. Compare the returned binding including run, observed output, evidence, effects, blockers and next check. Keep each worker's own result separate. A test, scheduled time or tool listing cannot prove a live return. Demonstrate a real authorized trigger, duplicate suppression and restart before claiming autonomy.

## Delegation through a service

The direct example keeps its original fields. To let an education service request this pilot, replace caller and recipient in both `assignment` and `current` with `education`. Add this same `delegation` object to both, with current values read separately by the host. A request must never act as its own authority.

```json
{
  "root":"dot-project-controller","project_id":"garden-lab","root_work_id":"garden",
  "parent_work_id":"class","work_id":"design-v1","caller":"education","recipient":"education",
  "executor":"chat-to-project","scope":"draft","grant":"pilot-access",
  "observed_grant":"pilot-access","lineage":["dot-project-controller","education"]
}
```

The three work IDs must be distinct. Each hop names one parent. The lineage lists every service from the root to the caller. The host verifies the grant against the entire binding, active path, roles, current policy, source selection and return address. Keep the verified grant reference in the assignment. A changed path requires reconciliation. For a successful response, check both recipient fields for education. A route error yields a safe diagnostic for the host. No calls on return.

For `--specialist`, use the worker's own binding, including its approved delegation where applicable. Compare the exact assignment and version against the trusted service request. Only service roles can have children. Chat to Project, Workflow Builder and GitHub Release are leaves. Grant Radar 0.1.0 uses its own direct Controller contract, `grant-radar/event-v2`. Use [private aliases](Pilot.md#grant-radar-interface) in the separate pilot assignment. Never infer delegated support for another tool. Use checked references for permitted peer exchanges. Pass neither chat history nor a coworker's authority.

## Other specialists

The Controller or a service with an exact grant may request a private draft. Use `scripts/bridge.py --specialist` for one draft observation. Supply `assignment` with that executor, version, output and test, its canonical `name`, `required_version`, `loaded_version` and `observation`. Use null for missing execution or version. A returned observation contains the same assignment, status, result reference, nonempty evidence references, effects, blockers and next_action. MATCH validates the binding only. Missing calls and unexpected effects hold. Check actual permissions, aliases, role, version source, result and receipt separately. Never dispatch on a return.

| Need | Controller action and evidence |
| --- | --- |
| Repeated procedure | Request a private draft from Dot Workflow Builder. Check independent completed jobs, its caller restrictions, tests and returned files. |
| Repository delivery | Use Dot GitHub Release for separately authorized work. Check scope, exact revision, diff, package, PR and readback. A draft receipt never authorizes a push. |
| Funding | Check the actual Grant Radar adapter, funder-fit comparison and independent grant review separately. Keep the original intake. Use [Pilot](Pilot.md) for a confirmed gap. |
| Marketplace | Ask Treasures about the selected task. Preserve item, lot and channel listing IDs. Verify research, inventory, content, publication and sales receipts separately. |
| Other capabilities | Check a registered role, scope, version and test. Return an unsent brief for an unavailable worker. Never assume a marketing or development tool is installed. |

## Upgrade and recovery

Keep active 2.7.x jobs pinned. Preserve old evidence, approvals, unresolved work, drafts and diagnostic journals in their existing home. Plain intake and audit commands remain readable. Use the evidence check for new managed proposals. A legacy analyst-as-manager call is held for review. Do not replay, silently rename it or grant new rights. Test a clean pair and separately compare any customized installation. Keep the old copy for rollback on idle jobs. Reconcile pending effects first. A failed update leaves the last verified copy and the existing schedule intact.
