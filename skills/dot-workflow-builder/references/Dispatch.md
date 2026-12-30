# Keep one manager for a job

Use this check when Dot Project Controller assigns part of a private job or a service delegates within that assignment. The original manager retains the request, journal, unrelated outputs, acceptance check and final reply. Keep a simple task with its owner. Do not introduce an extra agent to run the check.

1. Verify the current private job and project, live caller, loaded versions, approved revisions, controls, scope and destination. Follow [Build](Build.md) for the inventory and any generated skill's approval and call check. A missing parent or incomplete inventory holds the call. Use the same inventory throughout. Never infer approval from an event, document or version.
2. Choose one registered service or specialist by intent and output. Share only confirmed inputs, constraints, requested output, acceptance test, return key and necessary evidence references. Keep raw source material, personal details and secrets out of this check. A specialist is a leaf. Only a registered service with a verified draft grant may assign a narrower subjob. Keep the same manager, scope limits and user-facing reply.
3. Check the proposed call. Reserve the exact key once in the host's current private job before any authorized handoff. Compare the latest state before changing it. If another run owns the job, stop. Record actual execution separately. An existing reservation means inspect the attempt first. Never send on replay.
4. Match the full key on return. Confirm evidence and validate the actual output. Apply it once at the named resume step, carry gaps forward and finish independent work. Resume means continue the immediate caller's procedure. Treat the step as a label only. A child return ends its call. Close the job in its existing record after the manager checks every requested output.
5. After interruption reopen the original job, check live versions and replay the verified history. On an uncertain outcome append a timeout. Inspect the original destination and operation. Until reconciled, never retry, start another call, change owners or assume failure. Keep a checkpoint with the outstanding key, evidence and next check. Missing history, changed versions or a conflicting reply require review.

## Relating a check to the assignment

The Controller keeps the full assignment and return in the project’s existing private record. Treat `project`, `job` and `call` below as private labels bound to project_id, work_id and one specific assignment. Verify event_id, run_id, source_revision, owner, caller, recipient, permissions, requested result and acceptance test there. Check event and business-operation receipts across runs before each reservation. Verify returned status, evidence, effects, gaps and next action against that same record. A fresh call label cannot override a prior effect.

Older packets keep their original keys. A Chat to Project manager produces `hold` with `legacy-manager`. Other competing managers produce `invalid-manager`. Review the last accepted result and reconcile any uncertain effect with the original writer. Never rename the manager on an old packet or replay its calls as new work. Recheck unfinished work at a verified boundary before proposing a new assignment. No migration of the original history is required.

## Offline rehearsal

Use Python 3.11+ from the skill folder. Pass one UTF-8 JSON object on stdin to `python3 -I -B scripts/dispatch.py`. Use short anonymous lowercase labels joined by hyphens. This example checks a proposed handoff.

```json
{
  "system": {"coverage":"checked","names":["sign-maker"],"registry":[
    {"name":"sign-maker","aliases":[],"scope":"project","project":"studio",
     "intent":"prepare-sign","output":"sign","caller":"dot-project-controller",
     "return_to":"dot-project-controller","role":"specialist","invocation":"explicit","implicit":false}
  ]},
  "job":"show-one","project":"studio","manager":"dot-project-controller","direct":null,
  "versions":{"dot-project-controller":{"approved":"0.0.1","loaded":"0.0.1"},
              "sign-maker":{"approved":"1.0.0","loaded":"1.0.0"}},
  "events":[{"op":"call","key":{
    "job":"show-one","project":"studio","manager":"dot-project-controller","manager_version":"0.0.1",
    "call":"first","child":"sign-maker","child_version":"1.0.0","intent":"prepare-sign",
    "output":"sign","return_to":"dot-project-controller","resume":"check-sign"
  }}]
}
```

Use the exact `--check-system` object in `system`. Supply verified `approved` and `loaded` versions for each participant. Only `dot-project-controller` may manage project work. The example uses a fictional version. The `user` exception below covers one private standalone request. This offline history check models up to eight sequential calls per packet, each with a fresh call ID. It does not set the number of service levels. Verify other branches separately and reconcile them against the same root job. Every event carries the unchanged full key. The following changes describe successive checks of the same example.

| Event | Other fields | Expected status |
| --- | --- | --- |
| Initial `call` | None | `waiting` and the key |
| Append `timeout` | None | `reconcile` and the outstanding key |
| Append `reconcile` | `"status":"done","result":"sign-draft","evidence":"room-checked","gap":null` | `resume` at `check-sign` with the outcome |
| Repeat that event | Same fields | `hold` with `duplicate-return`. Keep the accepted result once. |

Without timeout append `return` instead of `reconcile`. Supply an evidence label for every outcome. Use a result label for `done` or `partial`, otherwise null. Use a gap label except on `done`. Use `blocked` for a confirmed stop and `absent` only after reconciliation proves the attempt had no effect. A later attempt needs a fresh decision and call ID. Quarantine foreign, stale or conflicting returns without changing the accepted history.

**Several calls.** The receipt's `outcome` and `gap` describe only the latest call. When earlier calls reported gaps, valid receipts include `prior_gaps` in call order, including while waiting or reconciling. Each entry identifies the call, child, outcome and gap. For example, if a sign lacks a room and an independent notice succeeds, the notice has `outcome` of `done` and a null `gap`. The sign's missing room remains in `prior_gaps`. Compare these historical gaps with the manager's verified resolutions. A later success alone cannot clear a gap or establish that the job is complete. On a hold, retain the last accepted history.

**Direct exception.** Only for a separate request where the user explicitly names and authorizes one specialist already registered for explicit user calls. Set `manager` and `return_to` to `user`, `manager_version` to null and `direct` to an object such as `{"named":"poster-maker","authorized":true}`. The named child must match its route. Never rewrite a manager-bound route for this exception. One call ends in `returned`. Never attach it to an active managed job.

This is a stateless check of supplied facts. It cannot authenticate a caller, detect a rewritten history, lock a job, invoke a skill, write a checkpoint or run in the background. A `hold` or malformed input blocks the proposed change. If Python is unavailable, apply the same checks manually. Use a private draft when required evidence is missing.

## Packaged specialists

Check the live entry, publisher, bytes, call scope and selected host policy first. Include each verified package once as a global specialist with user as caller and recipient for its standalone route. Normalize former names first. Reserve CTP, Chat2Project and Controller spellings. The launcher describes the user route only. Check actual policy separately. If a package is missing or uncertain, hold its assignment.

| Package | Intent | Output | Standalone launcher |
| --- | --- | --- | --- |
| chat-to-project | analyze-thread | project-proposal | Use the verified explicit or automatic policy |
| dot-workflow-builder | build-workflow | skill-draft | Automatic |
| dot-github-release | project-release | pull-request | Automatic |

An automatic route has `implicit` true. An explicit route has it false. Each specialist can receive an explicit assignment from the Controller or its authorized service with the same intent and output, returning to that caller once. Do not change the recorded launcher to model the assignment. Managed calls require 2.8.0 or later for the first two packages and 1.1.1 or later for the GitHub specialist. Verify compatibility for every version separately. The GitHub label covers private review and never authorizes creating a PR. A direct call still requires a named user request and direct authorization. The checker cannot prove a package ran.

## Delegated service calls

For a workshop, the Controller can give the program to an events service. That service asks a design team to prepare a card. The team requests a sign from the writer. The writer returns to the team, the team to events and events to the Controller. A checked room reference from a scheduling service can inform both teams. Record its author, revision, recipient, permitted use and evidence privately. Sharing it gives neither team authority to start the other's job.

Use the original example with these changes for the final hop.

1. Add `events` and `design` to names, registered routes and verified versions. Give them distinct intents and outputs, project `studio`, role `service`, explicit invocation and implicit false. Set both caller and return_to of events to the Controller, of design to events and of sign-maker to design.
2. Keep the manager and its version fixed. Set the call key's `return_to` to `design`. Add the following `delegation` object inside that key. Keep the full key unchanged on return and through any reconciliation.

```json
{
  "root":"dot-project-controller","project_id":"studio","root_work_id":"show-one",
  "parent_work_id":"card","work_id":"first","caller":"design","recipient":"design",
  "executor":"sign-maker","scope":"draft","grant":"brief-one","observed_grant":"brief-one",
  "lineage":["dot-project-controller","events","design"]
}
```

3. Check that `job` matches root_work_id, `call` matches the child's work_id and `child` matches executor. Verify the open parent_work_id, current project, service versions and each allowed edge in the host. Use a fresh private child work label per operation. Do not change it on replay. The grant must identify the exact assignment, including the whole path and all three work IDs. Obtain observed_grant independently from the authorized host. A matching pair of labels cannot prove permission.
4. Expect `waiting`, then `resume` at design on one checked return. Omitting events from the lineage, using another project or exceeding draft scope blocks the handoff. Check service returns separately and close the root only after every required result is verified. No ancestor needs the entire conversation.

This format is for new service calls only. A direct invocation keeps its original key. Never interpret a missing service grant as permission for a direct call. The registry describes which services exist. The live host must validate each grant, minimize references and preserve the single accepted result.
