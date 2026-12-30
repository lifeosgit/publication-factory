# Grant Radar — private decision workflow

**0.1.0-beta.2 · experimental · MIT**

Turn a funding call and a small project portfolio into a private, evidence-based decision. Compare work against what the sponsor actually seeks; keep one authoritative intake instead of repeating applications across projects. Candidate manual workflow for ChatGPT, dot or Codex; host compatibility is not yet certified. No extra server or paid API is required for the offline beta.

Grant Radar is an independent Dot Ecosystem beta, not affiliated with a funding provider. It does **not** promise eligibility or funding.

## Try it before installation

Experimental preview: independent review found defects in beta.1 and beta.2 addresses them. See BETA.md for outstanding host trials.

1. Open the [fictional beta exercise](TRY.md) and use the supplied facts only.
2. Read the [skill](../skills/dot-grant-radar/SKILL.md) and [workflow](../skills/dot-grant-radar/references/WORKFLOW.md).
3. Ask: "Use Grant Radar on the fictional exercise. Compare the options, handle the correction, and return a private decision. No actions or saves."
4. If your environment permits Python, follow the commands in TRY. Otherwise use the manual checks and report the limitation.

For an existing project, use [Chat to Project](../chat-to-project/README.md) (2.6.0 baseline) to resolve project identity, current records, aliases and coverage. Use its Project Repair process for stale derived views and duplicate registers. Do not duplicate the private workspace or replace its active workflow.

## Project binding

Before enabling in a real project, review this exact route with the owner:

| Field | Proposed beta value |
|---|---|
| Scope | One private project; never global auto-selection |
| Binding | User-confirmed project ID, owner and canonical ledger |
| Caller | Owner or approved coordinator; Chat to Project during assembly |
| Trigger | Explicit request for grant fit, intake review or private proposal inside the binding |
| Exclusions | Unrelated projects, submissions, outreach, scheduling, financial commitments |
| Inputs | Sponsor profile, approved evidence, ≥2 distinct work options, current ledger and permission |
| Output | Private DRAFT/HOLD/SKIP, comparison, coverage, blockers, one next action |
| Recipient | Immediate caller; one final response by coordinator |
| Acceptance | No writes/effects; no duplicate intake; correction and repeat checks |

If the host cannot enforce project-only selection, attach SKILL.md and WORKFLOW.md to the private project as instructions instead of installing globally. Grant Radar must not override an existing funding-fit or review specialist. Review installed names, meanings, triggers, permissions and recipients before activation. A public download is not permission to install or use any connector.

## Workflow

Sponsor discovery → freeze sponsor profile → compare distinct evidenced work and skip → eligibility and terms → check existing intake and prior effects → private draft or hold → coordinator review.

The beta has no submitter, scheduler, credential store, browser automation or persistence. It proposes a decision and never sends, registers, activates credit, pays, or accepts terms. Actual source checks are performed by the authorized host, not by the offline helper. Code checks are not provider evidence.

## Feedback

Use [the repository feedback process](../FEEDBACK.md) with a fictional case only: expected and observed results, exact version, correction and unchanged repeat. Do not upload real applications, private logs, source snapshots, personal data or tokens. Posting is voluntary and needs separate approval. See [BETA.md](BETA.md) for the acceptance matrix.
