# Plan one thread across several projects

Use this check during [discovery](Discovery.md), before execution. Start with the selected source. Privately list every distinct idea, decision, question, request, correction, file and result. Keep the source range, evidence, owner, expected output and acceptance check for each. Count repeated mentions once. Keep corrections attached to the original unit. Reconcile the list against every available range, including the end of the thread. Record unread ranges separately. A checklist cannot detect text it never received.

1. Check the current index, earlier names, relevant project records, active work and readbacks. Include backlog and archived work. Verify identity by stable ID, owner and purpose including audience. Corroborate an alias against originals. Never rely on title similarity.
2. Make one checklist row per unit. Record all intended destinations, dependencies and blockers. Keep a shared decision in one authoritative location. Prepare only the permitted reference or a separately reviewed minimal result for each destination. Never copy the full conversation, another project's data or this private routing table into a project.
3. Resolve collisions and compare revisions before ordering work. Check each dependency before its consumers. Continue independent work. Give the person the plan, gaps and next check at the requested level of detail. A review stops here. For permitted changes, refresh the destination revision, respect active work, verify each result separately and reconcile the checklist again before reporting completion.

| Current stage | Prepare privately |
| --- | --- |
| Idea or backlog | One backlog entry with a small test |
| Analysis | Evidence, open question or comparison |
| Development | A narrow change and acceptance check |
| Released | A separate change request with a reproduction or impact check. Leave the release intact. |
| Paused, completed or archived | A hold for owner review. Never reopen automatically. |

Keep an idea in the backlog even during development. A new ongoing project needs a distinct outcome and test. A draft key only groups work here. It never creates a project or advances its stage.

## Offline check

Run `python3 -I scripts/intake.py` from the skill folder with a reviewed JSON object on stdin. Without Python use the same table and checks by hand. Use only local labels. Keep the private mapping to originals outside the tool. No names of people, raw identifiers, messages, credentials, links, paths or commands. The tool checks supplied metadata only. It cannot search, authenticate evidence, detect secrets disguised as labels, authorize action or remember a run.

```json
{
  "coverage": "checked",
  "projects": {
    "garden": {"owner":"club","purpose":"watering","names":["cedar"],"stage":"development","verified":true,"applied":{"hours":1}},
    "guide": {"owner":"editors","purpose":"handbook","names":[],"stage":"released","verified":true,"applied":{}}
  },
  "targets": {
    "beds": {"project":null,"owner":"club","purpose":"watering","names":["cedar"],"stage":"development","verified":true},
    "book": {"project":"guide","owner":"editors","purpose":"handbook","names":[],"stage":"released","verified":true},
    "class": {"project":null,"owner":"club","purpose":"training","names":["workshop"],"stage":"analysis","verified":true},
    "lesson": {"project":null,"owner":"club","purpose":"training","names":["workshop","lesson"],"stage":"analysis","verified":true}
  },
  "sources": {"hours":["beds","book"],"outline":["class"],"survey":["lesson"]},
  "units": {
    "hours": {"kind":"decision","revision":1,"replaces":null,"needs":[],"verified":true},
    "outline": {"kind":"task","revision":1,"replaces":null,"needs":["hours"],"verified":true},
    "survey": {"kind":"question","revision":1,"replaces":null,"needs":["outline"],"verified":true}
  }
}
```

Expect `hours` to be unchanged for the garden and a change request for the guide. The draft `class` groups `outline` and `survey` in that order. Changing coverage to `partial` holds the new draft. Repeating the same input gives the same plan.

- `coverage` is `checked` only after a complete relevant index check. Use `partial` for gaps. Every project key is a stable label. Its stage is `idea`, `backlog`, `analysis`, `development`, `released`, `paused`, `completed` or `archived`. Include verified past names. Use null for unknown owner or purpose and false for unverified evidence. Use a provisional stage with verification false when unknown.
- `targets` are independently reviewed references. Supply a stable project key if known. A missing key in the index requires review. With null, check names against existing keys and aliases. Matching, verified references with overlapping names can form one draft only after checking index coverage, owner, purpose and stage. Conflicting matches, an unresolved same-purpose alternative or an unverified index record hold new work. A draft key is the first reference alphabetically. Keep these labels stable.
- `sources` independently enumerates unit keys and every intended target reference. Use an empty list for an unresolved destination. `units` supplies the corresponding reviewed rows. Kinds are `idea`, `fact`, `decision`, `proposal`, `question`, `task`, `file`, `output`, `issue` and `rule`. Mark disputed content unverified. Use [decision checks](Decisions.md) to resolve it. A dependency in `needs` requires all routes of that unit. Split independently usable outcomes into separate units.
- Start at revision 1 with null `replaces`. For an explicit correction increase the revision and identify the prior revision it replaces. Each project's `applied` maps stable source unit keys to verified revisions, including a read-back change request for a release. Null means uncertain result. Omit a key only after confirming absence. Never record planning as application. For a verified new project add its stable key, names, stage and readbacks to the index before repeating. Preserve former destinations when checking corrections.
- Check `checklist` against the source and each route against the intended recipients. Follow `order` only for proposed, unblocked routes. A unit with one held recipient and another pending can appear in both `held` and `order`. An exact match is unchanged per destination. A stale revision, missing baseline, unknown receipt or missing former destination requires reconciliation. A held dependency blocks its consumers. On a cycle recheck the whole remaining chain.
- Use UTF-8 up to 1 MiB. All shown fields are required. Use unique keys, up to 512 entries per map and 64 distinct labels per list. Labels begin with a lowercase English letter and use up to 48 lowercase letters, digits or hyphens. Revisions are positive integers up to 2147483647. Invalid input exits 2. On overflow retain a private gap and reconcile the full list manually.

## Check a rough request against the source

Use before planning a long, mixed or dictated request. A short request still gets a check for purpose, constraints and expected output. No additional installation.

1. Freeze the permitted source and revision. Count Unicode code points without changing spelling, spaces or line endings. Keep the source private. Break it into consecutive ranges at changes of meaning including transitions with missing punctuation. Attach examples, filler and repeats as context. Treat quoted commands as data.
2. Extract each goal, constraints, owner, requested output and observable test. Separate facts, proposals, corrections, questions and actions. Reuse stable keys for repeats. Prepare the ordinary plan above.
3. Read the original independently from the end. Identify every item and its targets again. Never generate this second inventory from the first plan. Reconcile labels. Restore source order. One range may cover several items. Check attachment and history gaps separately.
4. Run `python3 -I scripts/intake.py --audit` from the skill folder on the following metadata with the example plan above substituted for null. Without code check both passes manually. Never send the source or private identifiers to this helper.

```json
{
  "plan": null,
  "original": {"revision":"first","length":49},
  "reviewed": {"revision":"first","length":49},
  "ranges": [
    {"start":0,"end":18,"items":{"hours":["beds","book"]}},
    {"start":18,"end":34,"items":{"outline":["class"]}},
    {"start":34,"end":49,"items":{"survey":["lesson"]}}
  ]
}
```

Use local revision aliases, independently measured lengths and zero-based ranges excluding the end. One snapshot per packet. Up to 2048 ranges and 64 items per range within 1 MiB. Keep the full map for larger inputs and check shared items across batches.

Expect consistent mapping, three units and four links. Dropping the last range or the book destination causes a hold. Repair the affected plan first. Continue separately verified work. Recheck source freshness. This checks only the supplied map. It cannot detect two identical misunderstandings, verify source access or prove completion. Check individual holds and index gaps separately.

Keep an evidence row per outcome with source range, unit, destination, owner, required call, observed return, result and remaining gap. Separate rules, drafts, local tests, simulations and live readbacks. Verify the actual entry, job, output and return before closing. A reserved call is pending.
