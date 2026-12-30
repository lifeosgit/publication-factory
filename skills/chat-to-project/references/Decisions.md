# Trace a correction to its outputs

Use the same reasoning on paper or with Python 3.11+. Build a small table of confirmed decisions and required inputs. Use scoped keys such as `swap.entry` and `class.entry`. Keep the source of each ID in the private brief. Leave proposals, quotes and unknown values out of the decision list. Translate synonyms to the same key only when the scope matches. Do not supply raw conversations, private identifiers or secrets.

1. Give each confirmed decision a stable ID. Reuse it on a repeat. Preserve earlier rows. A correction names exactly the earlier decisions it replaces on the same key. Without that evidence keep competing values active. Compare strings exactly after checking meaning and units.
2. List each output once with all its required keys. Include affected brief sections, instructions, openers and tests. Use separate IDs for independent portions of an output. Empty needs mean the task has no declared blockers.
3. Compare each output to its previous inputs. Hold only those with missing or disputed keys. Revise changed ready drafts. Keep the rest and verify the actual text for stale values or omitted requirements. A repeat with no relevant change should add nothing.

## Offline check

From the trusted skill folder, pass one reviewed UTF-8 JSON object to `python3 scripts/plan.py` on standard input. No network, files or packages are needed by the helper. Use structured input, never interpolate content into shell commands. IDs and keys accept ASCII letters, digits, dots, underscores and hyphens. Values are nonblank strings. Limit input to 1 MiB.

```json
{
  "decisions": [
    {"id": "a", "key": "swap.entry", "value": "free"},
    {"id": "b", "key": "swap.entry", "value": "$5"}
  ],
  "outputs": [
    {"id": "price", "needs": ["swap.entry"]},
    {"id": "layout", "needs": []}
  ]
}
```

Expect the price held, the layout ready and both IDs visible in conflicts. Ask which entry rule applies. If the organizer explicitly chooses free in place of both, append `{"id":"c","key":"swap.entry","value":"free","replaces":["a","b"]}`. Keep the other rows and output IDs. Put the earlier full object under `previous` without nesting its own previous. Only price should change. Repeat with the revised object as previous and expect an empty changed list.

## Lost requirements

Keep the last reviewed object as `previous`. Try changing the price output above to `"needs": []` without resolving the conflict. The planner must report `removed_needs`, hold price, and keep layout ready. When `accept_baseline` is false, never use that incomplete input as the next previous object. Repeat against the same earlier baseline until the link is restored. A true flag means only that this structural comparison allows the input to be considered. Review the requirements before accepting it, especially on the first run. An intentional scope change requires reconciliation with the user and a separately reviewed baseline.

Exit 0 means a valid comparison, including unresolved cases. Read current, conflicts, missing, ready, held, changed and unchanged. Exit 2 means reconcile invalid input, duplicate IDs or lost history before relying on the plan. If the helper cannot run, show the same comparison in text and say the automated check was unavailable. This check cannot establish source authority, complete coverage, accurate prose or a saved change.
