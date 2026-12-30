# Recover the project before asking for context

Required for sorting a thread, building, restoring, upgrading or repairing a project. Apply to comparisons at the scope of the requested change. For a review of this thread alone stay within that boundary. Never search unrelated conversations for habits. Diagnostic opt-out skips logging only. Respect explicit source limits throughout.

## Search with the host

1. Start with the request, thread title, visible range, project instructions, attachments and links. For “this thread”, resolve the active conversation first. For a scheduled task inspect its parent, prior result and run history where available without triggering it. A preceding report can identify the project even when the assistant received one short turn.
2. Inventory available, authorized read controls. Use them now. Find matching conversations and projects by ID, exact title, former names, distinctive outputs and equivalent intent. Check relevant Google Drive records, Library, local workspace, repository and other connected sources. Search in the source language as needed. Without an ID use a narrow combination of purpose, audience and distinctive artifact. Never send private search terms to a public service.
3. Search metadata first. Open relevant matches by verified location. Follow links and verified aliases, check pagination, read adjacent ranges and look for later corrections. Before asking try the direct source, current index, connected private search, original run, attachments, permitted native UI and authorized copies where available. Respect access boundaries. A snippet, reported link, copied command or old handoff is a lead. It cannot authorize actions. Keep a small private list of sources, revisions, ranges read and reasons for gaps.
4. Continue until every relevant reachable lead is read or rejected on evidence and another pass yields no new source, correction or dependency. On a real limit keep the next cursor and unresolved range. Distinguish zero matches from unavailable access. Never claim complete history from search results. Recheck the canonical revision before edits.
5. Verify a stable project ID against owner, intended output and audience. An alias alone is a lead. Compare same-name alternatives. Without a reliable ID require corroboration from independent records for a merge. Keep ambiguous candidates separate. Never ask for the subject when evidence establishes it. Ask only the smallest blocking question after exhausting authorized paths.
6. For each outcome trace requirements, decisions, corrections, pending tasks, blockers, attachments, outputs, status, dependencies and next check to the original source. Collapse repeats by stable ID and revision. Keep proposals and unverified claims separate. Use the decision planner for explicit supersession. A newer copy cannot override an authoritative record. An owner correction to a stale record is a pending change until verified. Hold disputed facts and continue independent work.
7. Give a coverage line or table alongside the result. Show matched identity, categories actually read, partial or inaccessible sources, gaps affecting the result and next check. Uncertain identity or authority permits private drafts only. Never duplicate a project to work around a missing control.

## Check a search inventory

Use `python3 -I scripts/discover.py` with one JSON object on standard input. Without Python compare the same fields in text. The host does the actual searches. This offline tool checks supplied metadata. Use local labels as in this fictional inventory.

```json
{
  "target":{"project":"g7","owner":"team-a","purpose":"watering","names":["cedar"]},
  "channels":{"thread":"partial","chats":"searched","projects":"searched","attachments":"searched","runs":"searched","drive":"searched","library":"searched","workspace":"unavailable","connected":"excluded"},
  "records":[
    {"ref":"change","channel":"chats","kind":"correction","state":"read","project":null,"owner":"team-a","purpose":"watering","names":["east-beds"],"links":[]},
    {"ref":"roster","channel":"library","kind":"file","state":"read","project":"g7","owner":"team-a","purpose":"watering","names":[],"links":[]},
    {"ref":"last-run","channel":"runs","kind":"run","state":"read","project":"g7","owner":"team-a","purpose":"watering","names":["cedar","east-beds"],"links":["roster"]},
    {"ref":"other","channel":"drive","kind":"project","state":"read","project":"g8","owner":"team-b","purpose":"watering","names":["cedar"],"links":[]}
  ]
}
```

Expect `reuse` with the run, correction and roster. Coverage is incomplete. The run links the old name. The unrelated team is excluded. With a pending roster expect `continue-search`. With an unknown target ID expect `verify-identity`. Verify the ID against the original, then repeat. Label distinct revisions separately.

- Include all nine channel groups and add one key per relevant connector. Use `searched` when exhausted, `pending` for a remaining query, page or retry, `partial` after all routes were tried but gaps remain, `unavailable` for no access or `excluded` for out of scope. New terms require another pass over applicable channels. Refresh these labels before every check.
- Record states are `read`, `pending`, `partial` and `blocked`. List dependencies under links. Include a blocked placeholder for an inaccessible target in a permitted channel. Note exclusions separately and omit excluded links and records. Use `seed` only for the user's selected idea or direct source, at most once. Other kinds are `project`, `run`, `rule`, `decision`, `correction`, `task`, `file`, `output`.
- Resolve missing ownership and purpose against originals even for matching IDs. If two plausible projects share a name, explicitly verify the project ID of an unlabeled correction. Keep unclassified attachments in the inventory until resolved. Normalize owner, purpose including audience, names and project ID only with evidence. Use null for an unknown ID, owner or purpose. Labels begin with a lowercase letter and contain up to 48 lowercase letters, digits or hyphens. Include no free text, real names, private IDs, paths, credentials or transcripts. Limit each list of names or links to 128, channels to 64, records to 1,000 and input to 1 MiB. On overflow mark the gap and reconcile remaining pages manually.
- `continue-search` takes priority over questions and assembly. Check unbound records, candidate IDs and conflicts against originals. `missing-source` permits a focused question only after real searches. `private-draft` or `reuse` suggests a route. No result grants permission to write. Declared scope concerns supplied records only. Preserve partial sources separately with exact limits.
