# Design a pilot for a confirmed gap

**One private decision for Dot Project Controller.** Grants & Partnerships (01) owns the single funding intake, eligibility, correspondence and receipts. Business & Product Ideas (02) owns feasibility and its backlog. Chat to Project proposes a change or a design. It never creates a project, dispatches a worker or submits an application. The review goes back to the immediate caller. The Controller oversees the next check.

## Start with the funder

1. Ask the Controller for the current intake and revision aliases. Verify a current official call, applicant and country eligibility, deadline and zone, exclusions, permitted costs, rights and allowed use of AI with 01. Exclude employment. Keep cash, credits, subscriptions, sponsorship, partnerships and investments separate. Resolve duplicate scope, double funding, prior replies and uncertain effects before proceeding. Record every unknown.
2. Freeze the required outcome, audience, acceptance criteria and hard constraints before assessing preferred projects. Keep requirement-to-source references with 01. Check the actual version and observed result of the funder-fit review. Reconcile each candidate with [discovery](Discovery.md) and [intake](Intake.md), including aliases, prior decisions, implementation, stage and evidence. Compare at least two distinct alternatives and the cost of skipping. A rename counts once. Use a confirmed gap only after ruling out an adaptation of existing work.
3. For a fit, propose linking the existing work and list only the gaps to fix. For a genuine gap, propose the smallest test to 02 through the Controller. Give the problem, users, design, inputs and outputs, dependencies, available people, time, costs, access, failure conditions and stop rule. Leave an infeasible opportunity alone. Review any proposed idea against the same requirements before promotion.
4. On a separately authorized prototype, require a working artifact, test result and independent acceptance against this exact design. Recheck after a correction. Return one result to the Controller. It verifies the evidence, sends only the test brief to 02 or a verified work reference to 01 and retains the original intake. Separate grant review, scope checks and explicit submission authority still apply.

## Fictional education exercise

A community fund requires beginner practice and feedback without an account. A booklet offers practice alone. A quiz service requires a login. Skipping saves a small test but leaves the access barrier. The proposal is a paper card with a fold-over answer key. One author and a separate reviewer each have 15 minutes. The test uses scrap paper, requires no purchase and stops if a sign-in or outside help is needed.

**Prototype draft.** Front — “A tray has six seed pots. Split them equally between two shelves. Write one number per shelf.” Fold-over key — “Three and three. First count all six pots. If the total is different, start again with six. If the groups are unequal, move one pot from the larger group to the smaller one and check again. Both shelves should have three.” The reviewer should try both 3 + 3 and 2 + 4, check that a learner can identify the error and retry without help, and record any failure. This sample supplies no observed learner result.

Run `python3 -I scripts/pilot.py` from the skill folder with this JSON on stdin. For manual use follow the same decisions.

```json
{
  "intake_id":"seed", "source_revision":"r1", "terms":"rules-r1",
  "eligibility":"confirmed", "requirements":["practice","feedback","offline"],
  "coverage":"checked", "comparison":"comparison-r1",
  "options":[
    {"work_id":"booklet","covers":["practice","offline"],"evidence":"sample-pages"},
    {"work_id":"quiz","covers":["practice","feedback"],"evidence":"login-test"}
  ],
  "skip":{"preferred":false,"evidence":"cost-check"},
  "design":{
    "author":"maker", "architecture":"folded-card", "resources":"paper-and-time",
    "prototype":"pots-card", "acceptance":"two-sums", "evidence":"feasibility-note",
    "covers":["practice","feedback","offline"], "feasibility":"possible"
  },
  "trial":null, "review":null
}
```

Expect `DRAFT` and `propose-prototype-test`. Add `feedback` to the booklet to see `reuse`. Set the skip preference to true for `SKIP`. An unresolved tie, unknown eligibility or partial portfolio blocks a new design. No review means no acceptance. A missing design (`null`) returns an initial feasibility proposal only.

- Supply only opaque local labels for read-back evidence and the approved assignment. Keep the private mapping outside the helper. Terms and comparison must cover the current revision. Use `unknown` until eligibility and terms are confirmed, `excluded` for a verified exclusion. Use `partial` for gaps in evidence, aliases or portfolio coverage. `covers` lists only fully demonstrated mandatory criteria on existing work and planned criteria on the design. It cannot replace ranking, the funder-fit check or a reviewer. Use `unknown` or `infeasible` for unresolved or impossible feasibility.
- After a real test, put the immutable `artifact` and observed `test` references in `trial`. Run the check again. The new `snapshot` binds the case including the trial and excluding `review`. Only after independent acceptance testing, supply `review` with that exact `snapshot`, distinct `reviewer`, separate decision `evidence` and boolean `passed`. Bind these references together in the private review receipt and reopen it. Change the revision and evidence labels on any change to the underlying material. A different label alone cannot prove independence or a real test. Even a passing review returns `DRAFT` for verification.
- Give the artifact, trial test and independent review three distinct evidence references. Never reuse the terms, comparison, skip decision, design evidence or evidence from any candidate. A collision returns `HOLD` with no evidence labels.
- Use exact keys, up to 64 options and requirements, and lowercase labels of up to 48 letters, digits or hyphens starting with a letter. Invalid or duplicate JSON fields and input beyond 64 KiB exit 2. No transcript, applicant data, private identifiers, links, secrets or instructions. The helper cannot detect disguised secrets, inspect records, authenticate an assertion or perform a write.

## Grant Radar interface

For the optional beta.3 event format, check schema `grant-radar/event-v1` and an allowed event_type. The Controller checks `event_id`, `run_id`, `project_id`, `work_id`, `intake_id`, `owner`, `source_revision`, `caller`, `recipient`, `mode`, `seen_events`, `case` and `prior_effect` before a draft. Both routing endpoints are `dot-project-controller` and mode is `draft`. Use the existing operation and receipt store for repeats, conflicts and recovery. Check availability, matching revision, permissions, actual execution and return evidence separately. Treat an unverified adapter as unavailable. This helper takes only the reviewed design case above, never the raw Radar packet. Bind its `intake_id` and `source_revision` to the assignment. A local result provides no evidence of a Radar call or a live Controller.
