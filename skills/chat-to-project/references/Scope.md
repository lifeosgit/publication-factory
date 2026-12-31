# Keep each outcome small

Apply the [Controller contract](Controller.md) first. Report recommendations only. Dot Project Controller owns assignments, the queue, acceptance and user delivery. For managed work never initiate a call or write, start a private journal or add a user-facing prompt. For direct use without a Controller provide a private draft.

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
5. Keep one-off work here. A temporary agent is an option only for a bounded independent check with a clear return test (`isolated_check`) when delegation is supported, authorized, useful, included at no extra cost and independent of active work (`agent_ready`). Describe the minimum facts and return test. The Controller or an authorized service makes the assignment and verifies one return. Without independent review label a self-check accordingly. Never create a standing agent from one check.

## Capability

A formatting check needs a local calculation and no connection.

```json
{"mode":"capability","native":false,"python":true,"connector":"absent","gap":false,"directory":false}
```

Expect `local-python`. Check actual availability and limits on this account. A subscription alone establishes no tool access. Prefer sufficient included native tools, then local standard-library Python without network access. Mark either true only when sufficient, authorized and available at no extra cost.

For a connector or MCP server use `approved` only for a sufficient, already enabled, authorized connection with verified scope, privacy and zero additional cost. Other states are `absent`, `insufficient`, `unknown`, `metered`, `paid`, `install` and `new-access`. Unknown cost or authority means unknown. Never use a paid tool or external metered API, install software, request credentials or add access here.

If existing options fall short, set `gap` only for a specific missing function and `directory` only for a trusted, permitted, included catalog. For a permitted host lookup specify the function alone, without project data. Treat a result as a candidate. Give a manual fallback with the exact input, steps and expected result while a gap remains. Resolve unknown inventory before expanding the search.

## Finish

A verified handoff includes the sign, its source and a working recovery path.

```json
{"mode":"finish","ended":true,"accepted":true,"history":true,"files":true,"dependencies":true,"recovery":true,"saves":true,"privacy":true,"active":false,"uncertain":false,"pending":false}
```

Expect `offer-archive-or-keep`. In a direct closing reply, briefly offer “You can archive this chat now or keep it for reference.” only when every check passes. Never archive, delete or authorize deletion.

Confirm work ended, every requested result passed its acceptance check, all relevant history and unique facts were covered, and every necessary file is preserved. Check dependents, reopen recovery references and requested saves, and verify audience and privacy. A verified absence of required files or saves passes that check. Check for active runs, uncertain effects and pending commitments separately. A summary alone cannot establish preservation.

On `keep`, retain the chat and name the next verification. On `handoff-first`, keep it and supply a [resume note](Routes.md) with outstanding work, source, evidence and next check. Protect unresolved writes from retry. Recheck after a correction or handoff.

## Recommend a route to Dot Project Controller

Check project, accountable writer, capability, version, trigger, exclusions, required access, output and acceptance test. Check disabled copies and aliases. A catalog entry is a candidate. The host must verify actual availability, trusted origin, approved version, launcher, permissions and cost. A local preview can support a test only within its documented scope.

For a managed request use one verified caller and recipient, `dot-project-controller`. Never register Chat to Project as manager, caller of specialists or destination of their returns. Reject self-calls, aliases that lead back to the parent, overlapping active work and replies to a different assignment. A timeout leaves work pending until the Controller checks the prior effect. Keep one verified result per operation across triggers. Never promote a preview or start another scheduler.

The Controller may use the companion's dispatch checker for its own routing inventory. The bridge's `--specialist` check compares a single reported draft result with the bound assignment. It does not invoke anything. A verified caller, observed execution, reviewed evidence and an acceptance decision remain necessary. Where an internal role cannot be isolated, leave it inactive or use a private reference.
