# From beta to Grant Radar 0.1.0

This release covers the offline Python assessment, deterministic package and fictional examples. Test host integration separately. No connected application service is included.

## Upgrade or roll back

Keep the working ledger, evidence, operation IDs, prior receipts and last verified package separately. Unpack 0.1.0 into an empty directory. Check the archive SHA-256 against `local_zip_sha256` in `grant-radar/release.json` at the same release revision. Run [the examples](TRY.md) before using your own private copy.

Beta event-v1 packets stop at HOLD. Reconcile in-flight actions and old receipts against the original authoritative records before switching. Preserve the original IDs and verified outcomes. Never relabel a packet, clear the history, invent a receipt or flip a verification flag to force an upgrade. Rebuild the v2 snapshot from verified sources. Reassess vague tags and repeat every affected check. If migration is incomplete, pause the integration.

To roll back, disconnect the new adapter, preserve any new decisions privately and restore the earlier bundle in isolation. Reconcile history before resuming. Avoid running two writers.

## Reproduce acceptance

From a clean source checkout, run `python3 -B grant-radar/build.py --check`. It rebuilds in memory, checks every archived file, runs the extracted tests and fixtures and compares both outputs with the committed copies. Maintainers use `--refresh` only after reviewing input changes. Review the complete diff and unpacked ZIP before a release.

| Boundary | Acceptance test |
| --- | --- |
| Input and privacy | Only fictional records, documented files and the MIT license in the archive |
| Decision | Original guide wins, stale approvals hold, corrected evidence restores the decision, ties hold, weak fit skips |
| Identity | Unknown owner, placeholder work, alias conflict and missing assignment fields cannot produce a draft |
| Current record | A newer unknown outcome stops work before scoring |
| Return | A modified return fails verification, a confirmed replay reuses its reference and conflicting history stops the operation |
| Host | Run the manual exercise in each intended conversation environment. Verify actual installation and dispatch separately before relying on automation. |

For a retest, report the version, environment, fictional example, correction, repeat and observed effects. Follow the [feedback guide](https://github.com/lifeosgit/publication-factory/blob/main/FEEDBACK.md). Keep private inputs and receipts local.
