# Private maintenance · Chat to Project 2.8.0

Installation starts no timer. Checks are manual by default. Updates require approval by default. There is no telemetry, public reporting or background service in this package.

## Install and check once

> Install only Chat to Project here and verify it. Keep scheduled reports off and ask before updates.

Use the [installation guide](https://github.com/lifeosgit/publication-factory/blob/main/START.md) for the requested package and host. Resolve one target by account, workspace, installed name and aliases. Reuse a current copy. Protect customizations and the last working version. Inspect the files at one verified main revision before using supported private installation controls. Reopen the installed copy, compare the files and launcher, then try the fictional seed exchange in a fresh chat. Report what ran and any missing evidence. Without installation controls offer the standalone file for this chat.

## Optional private report

> Every Monday at 9 am in my local time, show me a private summary here of my authorized project and skill checks. Check the upstream release weekly. Ask me before any update.

1. A one-time check needs no recurring task. After installation offer **off**, **daily** or **weekly** once if no preference is known and the user allows choices. Silence leaves settings unchanged. Resolve the local time, day if weekly, time zone, private destination, permitted sources and scope. Obtain explicit consent for that schedule. A report request grants no update permission.
2. Use an available, authorized host scheduler only. Look up one stable binding for this owner, workspace and installation or approved group. Match by identity across renamed and paused tasks. Keep cadence out of the key. Reuse a match, change its settings in place or pause it on explicit “off”. On duplicates, an incomplete search or an uncertain write, reconcile before any retry. Reopen the task and verify its ID, scope, cadence, destination, status and next run. Without this evidence label scheduling unverified. Without a scheduler give the manual check.
3. Use the [private rollup](Journal.md#storage-and-reporting) if available. Count distinct runs, bugs and diagnostic categories for the requested period. Separate project issues from skill issues, unresolved from verified fixes and simulations from observed results. Deduplicate retries. Give coverage, unknowns and one next action. Missing private records mean **unknown**. Never infer zero. Keep content, identifiers, personal details and journals out of the report. Never send it elsewhere.
4. For an approved weekly upstream comparison, check the [release record](https://github.com/lifeosgit/publication-factory/blob/main/chat-to-project/release.json) once per week even with daily reports. Reuse the same task. Show the installed and available versions, evidence date, changes, risks and recommendation. Do not silently increase the frequency or add another package. A scheduled task receipt cannot prove a completed check.

## Update decision

Use the top-level record for Chat to Project, `companion` for Dot Workflow Builder and `github_release` for Dot GitHub Release. Check each authorized package separately. Match the installed bytes against **their own** previous release and the candidate against its verified revision, including the launcher and archive where applicable. [Preflight](../scripts/preflight.py) covers workflow bytes only. Inspect the exact diff and host capabilities. A checksum alone cannot establish trust.

**Ask** is the default. Only an explicit, revocable **auto** choice for the exact installation can make a compatible stable patch eligible. Require a trusted source, verified files, unchanged local copy, idle work, unchanged permissions and no new access, cost or external action. Hold unknowns, prereleases and conflicts. Never downgrade. Ask about minor or major changes separately. “Stop automatic updates” restores ask. “Stop reports” pauses the bound task. Respect both when requested.

Before an authorized change, recheck consent, identity, revision, compatibility and rollback availability. Respect host confirmations. Keep an active run on its original version. Replace only the matching copy. Reopen, compare and smoke-test it before claiming success. On failure restore the previous verified copy within permission and report the result. Reconcile uncertain writes first.

## Offline example

From the skill folder run `python3 -I -B scripts/maintenance.py` with this fictional JSON on standard input. The result recommends asking about the patch and reusing the weekly task.

```json
{
  "package": "chat-to-project",
  "repository": "https://github.com/lifeosgit/publication-factory",
  "installed": "2.7.0", "candidate": "2.7.1",
  "trusted": true, "verified": true, "customized": false,
  "active": false, "compatible": true, "access_changed": false,
  "binding": "garden", "schedule": "weekly", "schedule_consent": true,
  "tasks": [{"binding": "garden", "schedule": "weekly"}]
}
```

Use reviewed facts only. Supply a private local alias in `binding` and a complete list of relevant task bindings and cadences. Use `[]` only after confirming none exist. Use `null` for unknown evidence. Omit `schedule` to leave existing tasks untouched. Explicit `off` requires schedule consent. The helper checks cadence only. Verify the exact time, zone, task instructions and private recipient in the host before reuse.

Only set `policy` to `auto` and `auto_consent` to true after verifying separate authorization for that binding. Set `verified` only after both file checks above. Set `compatible` only after reviewing the diff, any cost or external effects, host support and the rollback path.

The helper compares inputs offline. It cannot authenticate evidence or consent, fetch a release, schedule a task, write files or update a skill. A plan grants no authority. Without Python, apply the same checks by hand.
