# Build a draft from a reviewed pattern

Use Python 3.11+ only when available. From the skill directory, feed the JSON below to `python3 -I scripts/build.py` on standard input. Review the three files. To obtain a ZIP, pass the same input with `--zip` and capture binary stdout to a new private destination only when requested. Check exit status before saving. No network, dependencies, persistent state or installation. Keep input out of version control and shell history.

```json
{
  "mode": "detect",
  "privacy": "reviewed",
  "decisions": "settled",
  "inventory": {"coverage": "checked", "names": [], "matches": []},
  "name": "workshop-sign",
  "steps": {
    "check": "Resolve the latest confirmed room and time for this workshop.",
    "compose": "Write one sign with the workshop title, time and room.",
    "verify": "Compare each detail with the latest confirmed notes."
  },
  "runs": [
    {"job": "first", "kind": "complete", "steps": ["check", "compose", "verify"]},
    {"job": "second", "kind": "complete", "steps": ["check", "compose", "verify"]}
  ],
  "draft": {
    "title": "Workshop Sign",
    "trigger": "prepare a workshop sign from event notes",
    "exclude": "translate a workshop invitation",
    "inputs": "a workshop title, time and room",
    "output": "one ready-to-print sign",
    "check": "the title, time and room match the current notes",
    "example": "Make a sign for Weaving at noon in Elm Hall.",
    "expected": "Weaving at noon in Elm Hall.",
    "correction": "Move Weaving to Oak Hall.",
    "corrected": "Weaving at noon in Oak Hall.",
    "missing": "Weaving at noon without a room",
    "near_miss": "Translate the workshop invitation."
  }
}
```

- First decide whether the work is complex enough and belongs to one purpose, audience and procedure. Supply one row per independent job with local anonymous labels. Reuse the job label for every correction or retry. Reserve `complete` for observed final outcomes. Other kinds are `correction`, `retry`, `quote` and `pending`. Never count invented examples as observations.
- Use `detect` for discovery, `request` for an explicit draft request with one complete worked example, or `decline` to skip. Keep steps in execution order. List all same-purpose runs including exceptions. The helper checks the ordered shared steps, allowing extra incidental steps. Investigate divergence before generalizing.
- Set `privacy` to `reviewed` only after stripping identifying details, inspecting each instruction for unsafe content and replacing test data with fiction. Set `decisions` to `settled` after resolving corrections. Use `pending` otherwise. The helper checks text shape. It cannot establish truth, privacy, authorization or semantic similarity.
- List installed names and aliases relevant to the proposed name or purpose. Set `matches` to the canonical names with equivalent behavior. Use `unknown` coverage when inventory access is incomplete. A draft remains possible but ZIP export waits. Recheck the actual destination before any save.
- Use short plain phrases without markup, links or control characters. Use lowercase words joined by hyphens for identifiers. For a valid workflow outside these limits, prepare the files in text and run the same checks. A malformed packet never justifies bypassing a hold.
- For `reuse`, compare with the current skill. For `insufficient`, finish the job without a new skill. For `hold`, name the conflict and ask only for the missing decision. For `draft`, inspect all files and run the cases. A successful build proves only that the files were assembled.
