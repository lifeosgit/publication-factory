# Project Repair

Use within Chat to Project when asked to diagnose, repair, migrate or bring an existing project up to date. This includes manual projects, older setups and maintenance in a later work thread. During ordinary work apply the same checks to touched objects and their dependants. An audit alone never permits edits. Return findings, proposed changes, verification and gaps once to the requesting coordinator. It owns the final response.

## Follow the failure to its source

1. Complete the parent's discovery first. Confirm the actual project, version, current owner, baseline, active jobs and any unknown effects. Reopen current records. Keep the existing project. Never start another instance to investigate a live one.
2. Trace a failing output backwards through its consuming view, transformation, tool version, write path and authoritative field. Record the first divergence and the smallest fictional case that reproduces it. Distinguish a data error from a broken integration, missing access or an unresolved decision. Compare confirmed corrections using [the decision planner](Decisions.md). Check caller and recipient conflicts with the builder's existing system review if available.
3. Use one editable location per object or field group and one approved write interface. Keep existing database records there. Use stable references in instructions, chats and views. Render a required external copy from the approved fields and track its origin and revision privately. Never maintain a second description. When copies disagree, preserve both and reconcile authority and unique details before any migration. Never pick a winner by age alone.
4. Inventory the actual project tools, adapters, tests and schedules. Reuse the existing responsible role, skill and access boundary. Map each recurring outcome to its existing scheduler, owner, trigger, job key and verified last effect. A second job doing the same work is a conflict. A missing capability calls for a narrow proposal. No new department, timer or extra data store is implicit.
5. Reproduce on a safe fixture. Fix the owning record, schema, script, template or adapter and its test. Rebuild only affected views. Never patch a published value or leave a shadow script as the solution. If a repair touches an active job or uncertain effect, hold it, reconcile the run and its destination and finish independent work.
6. For an authorized repair, preserve a recoverable revision, preview the scoped diff and recheck revisions immediately before writing. Apply through the approved interface only. Reopen the source, generated views and actual destination. Compare the original failure, correction, exact repeat and an unaffected case. A repeat should add no writes. On mismatch stop, preserve concurrent work and restore only an authorized, verified safe revision. Otherwise supply the exact remaining change and mark the gap. Never call an unverified migration complete.

## Offline structural check

Use `python3 -I scripts/repair.py` in the trusted skill folder with one reviewed JSON object on standard input. No network, file access to the project, writes or installation. With no Python, check the same table privately. Use temporary labels only, never real values, credentials, links or raw paths. Labels start with a lowercase letter and contain up to 64 lowercase letters, digits or hyphens. Normalize equivalent names and purposes before comparing.

```json
{
  "project": "workshop",
  "coverage": "checked",
  "objects": [
    {"id":"item","aliases":["card"],"class":"operational","owner":"catalog","writer":"editor-vtwo","masters":{"store":"rthree"},"writers":{"editor-vtwo":"store","old-tool":"note"}},
    {"id":"hours","aliases":[],"class":"shareable","owner":"desk","writer":"desk-app","masters":{"calendar":"rone"},"writers":{"desk-app":"calendar"}}
  ],
  "views": [
    {"id":"poster","audience":"internal","mode":"editable","needs":{"card":["store","rtwo"]}},
    {"id":"welcome","audience":"public","mode":"derived","needs":{"hours":["calendar","rone"]}}
  ],
  "jobs": [
    {"id":"refresh","purpose":"sync-items","writer":"editor-vtwo","targets":["item"],"state":"idle","effect":"none"}
  ]
}
```

- Use `checked` only for the verified scope, including the affected upstream and downstream dependencies. Use `partial` for missing relevant inventory. Distinguish a genuinely empty list from an inaccessible one.
- Each object represents one authoritative unit. Class is `personal`, `technical`, `operational` or `shareable`. Verify the actual storage boundary and audience separately. Personal data requires a restricted reader. Only approved shareable fields can feed public views. Never supply secrets. Keep connection settings in existing configuration, credentials in the host's protected store and business records in their own system.
- `owner` is the responsible role and `writer` the approved versioned write interface. Use null for an unknown role or writer. `masters` maps each claimed authoritative location to its verified revision. `writers` maps every actual write path to its destination, including unapproved tools. Empty maps expose missing routes. IDs and aliases are unique.
- A view uses `derived` or `editable`, an audience of `restricted`, `internal` or `public`, and dependencies mapped to [location, revision]. Jobs describe write workflows. Use one purpose per logical effect. Targets refer to objects. Use `active` or `unknown` for ongoing work or uncertain effects. Use `idle` or `disabled` only after checking the actual run state. Record `effect` separately as `verified` after a destination readback, `none` for verified absence or `unknown` when uncertain. Even a disabled job can have an unresolved effect. Keep disabled jobs visible for comparison.
- Put the last reviewed inventory without nesting under `previous`. Preserve canonical IDs and earlier inputs. Compare only within the same project. Reconcile missing records, changed authority or intentional scope changes before accepting a new baseline. Never drop a previous dependency to clear a warning.

Expect a hold for the unapproved item writer, a stale editable poster and a dependent job. Hours and welcome remain independent. Simulate repairing the integration by removing the old writer from the fixture, making the poster derived and refreshing its input to the current revision. Compare with the original under `previous`. Only item and poster changed. Repeat against the corrected inventory and expect an empty `changed` list.

`held` names findings by affected record. `ready` lists records with no detected structural conflict. `changed` and `unchanged` compare metadata, independently of holds. A first inventory counts all records as new. Compare the previous and current holds to identify recovered records. A ready or disabled entry never directs execution. `accept_baseline` means the supplied structure passed. It cannot prove coverage, authority, safe content or permission. Invalid input exits nonzero. Fix the inventory before relying on results.
