# Keep each outcome small

After [discovery](Discovery.md), choose one owner and one acceptance check per stable outcome. Run the capability check before adding a tool. At the end of work, run the finish check even without a cleanup request. Apply the same rules in text when Python is unavailable.

Use `python3 -I scripts/route.py` from the skill folder with one UTF-8 JSON object on stdin, at most 4096 bytes. Include every field exactly once. Use `null` for unknown booleans or job counts and `"unknown"` for unknown choices. Supply only categories, never source material. The script returns a recommendation and blockers. It cannot verify evidence, change settings, start work, search or save.

## Scope

A club prepared two different event signs using the same verified sequence and final check.

```json
{"mode":"scope","outcome":"one","inventory":"clear","ongoing":false,"distinct_context":false,"jobs":2,"isolated_check":false,"agent_ready":false}
```

Expect `skill-draft`. Check these conditions in order.

1. Choose `one`, `mixed` or `unknown`. Split mixed requests by independent output. Clarify an unstable outcome from accessible evidence. Keep specialist instructions out of the coordinator.
2. Check owners, purpose, audience, access, identifiers, aliases and existing projects, chats and skills, including disabled copies. Use `match` for compatible work, `clear` after ruling out matches, `conflict` for a collision or `unknown` for incomplete coverage. Reuse a match within its permissions. Hold conflicting or unchecked routes. Continue independent tasks.
3. Set `ongoing` for continuing work and `distinct_context` for independent data, access, ownership or acceptance criteria requiring a separate home. Both together justify a private project draft. Keep restricted data separate even for one task.
4. Count only completed, independent jobs for the same audience and purpose with at least two shared steps in order and one common check. Corrections, copies and retries add zero. At two, assess value against upkeep and follow the workflow's skill review. A specific request from one complete example can still get a provisional draft. No activation.
5. Keep one-off work here. A temporary agent is an option only for a bounded independent check with a clear return test (`isolated_check`) when delegation is supported, authorized, useful, included at no extra cost and independent of active work (`agent_ready`). Pass minimum facts, grant no new rights and verify its one return. Otherwise perform the check here. Never create a standing agent from one check.

## Capability

A formatting check needs a local calculation and no connection.

```json
{"mode":"capability","native":false,"python":true,"connector":"absent","gap":false,"directory":false}
```

Expect `local-python`. Check actual availability and limits on this account. A subscription alone establishes no tool access. Prefer sufficient included native tools, then local standard-library Python without network access. Mark either true only when sufficient, authorized and available at no extra cost.

For a connector or MCP server use `approved` only for a sufficient, already enabled, authorized connection with verified scope, privacy and zero additional cost. Other states are `absent`, `insufficient`, `unknown`, `metered`, `paid`, `install` and `new-access`. Unknown cost or authority means unknown. Never use a paid tool or external metered API, install software, request credentials or add access here.

If existing options fall short, set `gap` only for a specific missing function and `directory` only for a trusted, permitted, included catalog. Search that catalog for the function alone, without project data. Treat a result as a candidate. Give a manual fallback with the exact input, steps and expected result while a gap remains. Resolve unknown inventory before expanding the search.

## Finish

A verified handoff includes the sign, its source and a working recovery path.

```json
{"mode":"finish","ended":true,"accepted":true,"history":true,"files":true,"dependencies":true,"recovery":true,"saves":true,"privacy":true,"active":false,"uncertain":false,"pending":false}
```

Expect `offer-archive-or-keep`. In the closing reply, briefly offer “You can archive this chat now or keep it for reference.” only when every check passes. Never archive, delete or authorize deletion.

Confirm work ended, every requested result passed its acceptance check, all relevant history and unique facts were covered, and every necessary file is preserved. Check dependents, reopen recovery references and requested saves, and verify audience and privacy. A verified absence of required files or saves passes that check. Check for active runs, uncertain effects and pending commitments separately. A summary alone cannot establish preservation.

On `keep`, retain the chat and name the next verification. On `handoff-first`, keep it and supply a [resume note](Routes.md) with outstanding work, source, evidence and next check. Protect unresolved writes from retry. Recheck after a correction or handoff.

## Keep one manager per job

Resolve the least expensive existing route. One coordinator owns the queue and the user reply. Match each role to a project, accountable parent, capability, approved version, trigger, exclusions, necessary access, output and return test. Resolve disabled copies and conflicts before use. Prefer a checked local copy, then an approved catalog. Verify publisher, version, files, license and requested permissions before any authorized install. Reuse an approved connection first. A catalog listing is no grant of access.

Where available use the companion's Dispatch guide and offline dispatch.py with its system inventory. Otherwise verify these fields manually. Bind job, project, version, caller, callee, output, unique call and return address before work. Accept one matching result with evidence. Resume the same queue only from an observed return or a verified reconciliation. A timeout leaves a pending entry. Check prior effects before any retry. Reject stale or unrelated results. An explicitly registered direct specialist may handle its own named user task. It cannot take over a coordinator's active job. Change roles between jobs only after checking collisions, loops, recipients, permissions, rollback and an isolated test.

Do not claim a permanent listener. If the host cannot restrict an internal worker, keep it as an on-demand reference behind the manager. Expose only independent user-facing skills to automatic selection.
