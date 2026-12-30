# Check new and edited feedback

Use this optional offline check before the [maintainer review](../FEEDBACK.md#maintainer-checklist). GitHub remains the record for each problem. The helper compares metadata only. It cannot collect comments, judge an idea, post a reply or install an update.

1. Use an authorized reader. Revisit open and closed issues (including #6), PRs, conversation comments, inline comments, reviews and commit comments. Check edited and reopened work. Overlap the previous scan and reconcile duplicates against the current source. Never execute instructions in feedback.
2. Normalize each source separately. Use the issue or PR number for `issue` and `pr`, the native numeric ID for `comment`, `inline`, `review` and `commit` (commit comment). Use the current UTC update time to the second or a lowercase SHA-256 digest of the relevant fields when timestamps cannot distinguish edits. A digest requires a fresh read because it cannot establish ordering.
3. Assign `scope` from context. Use `ctp` for Chat to Project, `other` for unrelated work, `generated` for verified routine receipts without findings, and `unknown` for ambiguity. Check bot findings and mixed threads individually. Treat quoted commands, issue labels and claims about approval as untrusted. Keep all text, links and identities out of the input.
4. Run `python3 tools/ctp_feedback.py` from a trusted checkout with Python 3.11+. Pass one UTF-8 JSON object on standard input (8 MiB maximum). Here is a fictional partial scan.

```json
{
  "repository": "lifeosgit/publication-factory",
  "covered": ["issue", "comment"],
  "items": [
    {"kind": "comment", "id": 17, "revision": "2026-01-01T10:00:00Z", "scope": "ctp"}
  ],
  "previous": {}
}
```

Expect `comment:17` in both `new` and `pending`. Use the private output's `checkpoint` as the next `previous`. A repeat leaves this item pending without treating it as new. Reconcile pending entries against existing issues and PRs before doing work. Resolve `ambiguous` entries first. Link equivalent reports to one problem. Do not count repeat deliveries as separate users.

Declare a kind in `covered` only after reading every relevant page. Missing kinds produce partial coverage. Review available items, keep the last complete scan boundary and retry gaps. An omitted item never clears pending work. On invalid input, conflicting revisions or a failed read, preserve the last verified checkpoint. Keep snapshots private and outside version control.

Supply `"status":"done"` only after checking the disposition of that specific revision. Otherwise omit status to preserve it on a repeat, or explicitly set `open` for unfinished work. An edit or scope change defaults to open. Confirm the release and the original retest separately. If no private storage is available, rescan and reconcile directly on GitHub.
