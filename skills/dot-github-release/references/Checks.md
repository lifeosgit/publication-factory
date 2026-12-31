# Offline receipt check

Run `python3 -I scripts/check.py` in the skill folder. Paste one JSON block and send EOF. Use UTF-8, at most 16 KiB, with no arguments or extra fields. The checker only compares assertions. It cannot inspect a repository, scan for secrets, verify rights, authorize a change or publish anything.

## Public release

This fictional receipt should return `public_review` for a proposed pull request.

```json
{
  "target": "public", "visibility": "public", "repo_confirmed": true,
  "current_version": "1.2.3", "loaded_version": "1.2.3",
  "reviewed_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "staged_sha256": "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "scope_confirmed": true, "secrets_clear": true, "personal_data_clear": true,
  "branch": "topic", "pull_request": "new", "head_current": true,
  "prior_action": "clear", "tests_passed": true, "evidence_checked": true,
  "first_use_checked": true, "discovery_checked": true,
  "upgrade_checked": true, "feedback_checked": true,
  "rights_checked": true, "examples_checked": true, "package_checked": true
}
```

## Private checkpoint

This fictional receipt should return `private_review` for an existing PR. A private checkpoint confers no permission to publish.

```json
{
  "target": "private", "visibility": "private", "repo_confirmed": true,
  "current_version": "1.2.3", "loaded_version": "1.2.3",
  "reviewed_sha256": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
  "staged_sha256": "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
  "scope_confirmed": true, "secrets_clear": true, "personal_data_clear": true,
  "branch": "topic", "pull_request": "matched", "head_current": true,
  "prior_action": "clear", "tests_passed": true, "evidence_checked": true
}
```

## Review before filling in the fields

Keep names, URLs, paths, credentials, user content and the actual diff out of the receipt. Obtain the facts privately. Use literal `true` only for verified checks. Omit missing facts. Never copy the sample hashes into a real receipt.

| Fields | Evidence required |
|---|---|
| `target`, `visibility`, `repo_confirmed` | Intended audience and freshly observed GitHub visibility agree. Confirm the account, owner and repository identity, including any rename. Never change visibility to resolve a mismatch. |
| `current_version`, `loaded_version` | Current and actually loaded workflow versions, both in numeric A.B.C form. Resolve mismatches outside active runs. |
| `scope_confirmed`, `reviewed_sha256`, `staged_sha256` | Existing permission covers this destination, action and reviewed content. Compare lowercase SHA-256 values for the same complete binary-safe diff format against the same base, including generated files. Recheck after any edit. |
| `secrets_clear`, `personal_data_clear` | Inspect content, metadata, archives and reachable changes for secrets, personal information and unintended private material, even on a private branch. |
| `branch`, `pull_request`, `head_current` | Separate topic branch. Use `new` only after ruling out an existing PR, or `matched` for the exact existing one. Verify the expected base and topic tips and any PR head again immediately before acting. |
| `prior_action` | Use `clear` only after checking for pending or completed work. Use `active` or `uncertain` to hold. Use `verified_repeat` only after reading back the same completed action on the exact target and revision. |
| `tests_passed`, `evidence_checked` | Required checks passed and the evidence matches this revision. Keep simulations separate from live results. |
| Public only | Verify license and redistribution rights, fictional examples and exercises, and package contents including applicable builds and checksums. |

The JSON output contains `readiness`, `next_action` and `holds`. Exit 0 indicates review or `repeat`. For a repeat, reuse the receipt and do nothing. Exit 1 means hold for missing or conflicting facts. Exit 2 means hold for invalid input. Every hold blocks retries until resolved. No exit code grants authority.

## Compare the proposed and reviewed snapshots

For a trusted local checkout, use a complete binary diff against the verified base, including the staged index. Pass the bytes directly to the trusted script without storing the diff in chat. In a shell with pipeline error handling, set BASE to the verified full commit ID and SKILL to the trusted skill directory.

```sh
git diff --cached --binary --full-index --no-color --no-ext-diff --no-textconv "$BASE" -- | python3 -I "$SKILL/scripts/snapshot.py"
```

Verify both exit statuses, all intended paths, new files, modes, deletions and the base separately. Repeat immediately before the authorized action. The two hashes must match. A diff omits unstaged and untracked work. The helper cannot detect a truncated stream, inspect binary contents or verify the base. It flags a few review categories without showing values. Inspect all changes and resolve every flag manually. Never treat empty flags as clearance. Keep the hashes in private review metadata only. For an empty change first verify the prior effect. For a connector, compare the complete reviewed tree and exact staged bytes with the same trusted representation twice. Never substitute a partial API diff or the sample values.

Public receipts also need the four checks in [Public first use and upgrades](Delivery.md#public-first-use-and-upgrades). Earlier receipts without these checks require a new review. Do not infer them from successful CI. Existing private receipts require no promotion checks.

## Private review for a delegated service

A service can request a private draft review of a proposed public or private change. Add a `handoff` object to the original receipt for this route. Include `caller`, `recipient`, `project_id`, `work_id` and `delegation`. Get these from the checked assignment. Both routing fields name the immediate service.

The [delegation check](../scripts/delegation.py) expects the Controller as `root` and the first entry of `lineage`. List the registered service path in order, ending at the caller. Include distinct `root_work_id`, `parent_work_id` and `work_id`, the same `project_id`, `caller` and `recipient`, `executor` of `dot-github-release`, `scope` of `draft`, the assignment's `grant` and an independently checked `observed_grant`. The host verifies the current roles, parent job, exact work, revision, versions and authority at every hop. Never trust a packet to provide its own permission.

A verified new service request can return only `draft_review`. Return the evidence once to that service. A failed handoff check holds the operation. Preserve the service binding on retry. The original receipt format remains available for standalone and direct Controller checks. A separate authorized operation is required for any GitHub write.
