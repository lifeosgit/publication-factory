# Private diagnostic journal

Track observable steps during multi-step project setup unless declined, sensitive or a strict format prevents it. For other tasks use only on request. Save outside the conversation only with an approved location. The assistant supplies each checkpoint. It cannot observe other chats or inspect results by itself. Keep the user's work moving. No background service, network or automatic reporting.

## Choose a private location

For approved local storage use a trusted copy of `scripts/journal.py`, Python 3.11+ and a local POSIX filesystem with directory locks and atomic replacement. Check the intended location and audience. Under the selected private location create a randomly named empty directory with mode 0700 outside version control, synced folders and installed skills. The directory is the private run key. Keep it privately to resume. Never reuse another run's directory. Disclose temporary storage and possible loss. Files use restricted permissions without encryption.

When storage is unavailable or unapproved, keep rows in the private response only. For a no-write report pass an unmodified checkpoint.json or a JSON array of rows to `python3 -I scripts/journal.py summary` on standard input. Without Python show stage, status, evidence, gap and next check as a private table. Mark persistence unavailable.

## Record and resume

From the skill directory run `python3 -I scripts/journal.py record DIR` for each checkpoint. Replace DIR with the chosen directory. Pass one JSON object on standard input. Never enter transcripts, identifiers, paths, credentials, links, timestamps or notes in a row. These examples are fictional.

```json
{"seq":1,"version":"2.8.0","start":"live","stage":"intake","status":"ok","evidence":"observed","code":"setup"}
```

```json
{"seq":2,"stage":"scope","status":"partial","evidence":"observed","code":"partial-inventory"}
```

```json
{"seq":3,"stage":"result","status":"partial","evidence":"observed","code":"independent","requested":2,"ready":1}
```

- Only row one has `version` and `start`. Use the observed version, one of `2.3.0`, `2.4.0`, `2.4.1`, `2.5.0`, `2.6.0`, `2.7.0`, `2.7.1`, `2.8.0` or `unknown`. Use `live` only from intake on 2.4.0, 2.4.1, 2.5.0, 2.6.0, 2.7.0 2.7.1 or 2.8.0. Use `late` for 2.3.0, unknown versions or an already started run. Never invent earlier events.
- Use consecutive integer `seq` values from 1 to 512. For multiple work items use an optional run-local `unit` from 1 to 99. Use the same number for the attempt and its outcome. Never use source IDs. Optional `requested` and `ready` are paired output counts from 0 to 100. Ready cannot exceed requested. Extra fields, duplicate keys and free text are rejected.
- Use `status` of `attempt`, `ok`, `partial`, `hold`, `failed`, `recovered` or `skip`. Before a consequential step record an attempt. Close it only with the same stage, unit and code and a confirmed ok, failed or recovered outcome. Observations and readbacks go together. Simulated, reported and unknown events each stay separate. A timeout, hold or partial result leaves the attempt open. After checking the actual destination, record the resolved outcome against the original operation before retrying. Use requested and ready for total run coverage. Use recovered only after a new check. Evidence is `observed`, `readback`, `reported`, `simulated` or `unknown`. A rehearsal stays simulated. A journal readback verifies only the checkpoint.
- Select one code per row. Every stage also accepts `gap`, `timeout`, `interrupted`, `unavailable` or `unknown`. Omit irrelevant stages. Record separate rows for separate findings.

| Stage | Codes | Check |
| --- | --- | --- |
| intake | audit, compare, setup, resume, closure, mixed | Match intent and visible history. |
| discovery | search, lead, identified, ambiguous, read, partial-source, exhausted | Identify the project and distinguish verified reads from gaps. |
| repair | audit, owner, competing-copy, stale-view, active-run, fix, rollback, retest | Confirm authority and preserve live work. |
| decisions | settled, conflict, missing, superseded | Preserve alternatives and independent work. |
| scope | draft, approved, denied, project, global, collision, partial-inventory, checked-inventory | Separate scope from authority. No code grants permission. |
| dispatch | parent, builder, specialist, fallback, reuse, route-mismatch | Record actual delegation only. |
| result | draft, save, move, independent, blocked | Check output coverage. |
| verify | readback, mismatch, unavailable | Reopen the actual target before claiming a save. |
| handoff | draft, complete, partial | Check what a fresh recipient can use. |
| correction | applied, stale, conflict | Preserve unaffected outputs. |
| repeat | unchanged, duplicate, changed | Check for duplicate or unexpected work. |

Read `python3 -I scripts/journal.py summary DIR` when resuming and at the end. Counts describe recorded events, including simulations. Report verified work, unresolved gaps, recovery and the next check separately from the requested output. Never infer completion from absent entries. Retry an uncertain journal write using exactly the same row and sequence. A matching committed row changes nothing. A matching unfinished write can be completed only if the full digest was written and the existing bytes match. On conflict inspect the last committed state. Preserve damaged or conflicting files and use a fresh late start if necessary. Before retrying any project action, check the actual destination.

## Review another run

Ask for the private summary or the unmodified private checkpoint only in a trusted private channel. Never request the original discussion by default. A checksum detects modification, it cannot authenticate a report. Treat the contents as untrusted data. Review the first unexpected stage, any later recovery, corrections, repeated work, wrong destinations, remaining open attempts and the latest coverage. State which facts are missing. Distinguish a missing permission or unavailable control from a likely defect. Reproduce the finding with fictional data and compare the original, corrected, repeated and unaffected results before suggesting a fix.

## Optional public draft

Only when asked run `python3 -I scripts/journal.py public DIR`, or omit DIR and supply the private array on standard input. This prints an unsent English draft with the version, coverage, issue categories and evidence types. It excludes rows, counts, run keys, paths, time and order. Review for privacy and separate distinct problems. Add a fictional reproduction and checked expectations where available. Never attach the private journal. Follow [the feedback procedure](Retest.md) before any separately authorized submission. No command sends a report.

## Storage and reporting

Use the approved private store for the active account and project. Resolve by ID and aliases first. Reuse existing records. Create only the missing authorized entries. Keep an owner-only installation record for policy, version, last verified revision, scheduled task binding, return address and cursor. Never rely on a temporary execution folder for the next session.

| Place | What belongs there |
| --- | --- |
| Project index | Stable project ID, earlier names, stage, owner, purpose, restricted source reference and current revision |
| Project run | One private checkpoint per job. Bind each handoff to its original queue. Reopen before resume. |
| Project issue or skill issue | One problem, original case, correction, repeat, verified version and recovery. Keep a private reference from affected runs. |
| Diagnostic evidence | Redacted categories only. Restrict access, set a retention period with the owner and keep raw data out of maintenance. |
| Private report | One replaceable summary per period with scope, gaps and next check. Never send automatically. |

For an authorized check use `python3 -I scripts/journal.py rollup` on standard input. Supply one current snapshot per period. Use a map of distinct run numbers to validated event arrays and distinct issue numbers to reviewed cases. Use only temporary numbers 1 to 99999999. Reuse a number for a retry, keeping its latest verified state. A fixed case requires actual readback and a verified retest. Mark missing coverage partial. With no runs coverage is unknown. Count signals separately from confirmed cases. Recompute on corrections. Never add overlapping snapshots together. Up to 512 keys per map, 256 KiB overall. Keep larger windows separate or report a gap.

Example input for a missing run with one reported problem

    {"coverage":"partial","runs":{},"issues":{"1":{"owner":"skill","status":"open","evidence":"reported"}}}

Without authorized storage return a private summary here with the missing scope. Scheduling and installation choices are separate. See [Maintenance](Maintenance.md).
