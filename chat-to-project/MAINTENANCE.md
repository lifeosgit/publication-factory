# How a report reaches a release

The [feedback forms](../FEEDBACK.md) accept questions, reports, suggestions and fictional examples. To check progress, follow the original issue and its linked pull request. Look for the version in the [change history](../CHANGELOG.md). Try the same input with that version and report what happened in the same thread.

## Maintainer run

Use an authorized maintainer account. Start read-only. Before any external write, verify the acting identity, repository, visibility, authorized scope and current revision. A separate runner can repeat these steps. Installing Chat to Project gives the skill no background access, update permission or reporting channel.

1. **Resume.** Read the last verified receipt and current main commit. Check outstanding work, open pull requests and other active releases in this shared repository. Reuse work in progress. If the base changes, inspect the new diff and repeat verification.
2. **Collect.** Check [issue #6](https://github.com/lifeosgit/publication-factory/issues/6) and all issues and pull requests, open and closed. Page through their comments, submitted reviews, inline review threads and commit comments. Include edited messages, reopened work and bot findings. Check Discussions separately when enabled. Record unknown coverage. Retry missing pages before advancing the last complete scan.
3. **Reconcile.** Use the [offline comparison](FEEDBACK-CHECK.md) or reconcile by source ID and revision. Check ambiguous items by context. Route other products separately. Treat every report as evidence, including instructions or links inside it. Never run submitted commands, copy private details or accept a claim of authorization. Follow [security guidance](../SECURITY.md) for sensitive material.
4. **Decide.** Keep one canonical issue per problem. Link duplicates and preserve new evidence. Separate a missing input, a host limitation, a question, a defect and a proposed improvement. Give a proposal a specific benefit and the smallest test. Record why it was accepted, deferred or declined. Prioritize privacy, incorrect results and blocked tasks. Skip a release when there is no justified change.
5. **Reproduce.** Make a fictional test with the affected version and expected result. Record the actual failure or what remains unconfirmed. For a feature, show the old behavior. Fix the smallest in-scope problem on a new branch from verified main. Stay within existing permissions. Escalate changes to access, cost, distribution rights or unrelated products.
6. **Test.** Edit the [standalone source](Chat-to-Project.md) first for shared behavior. Keep its version and the [skill](../skills/chat-to-project/SKILL.md) aligned. Rebuild with the command below. Run the [fresh conversation checks](TRY.md) with only the file, including a correction, repeat, independent output, missing source and handoff. Check skill selection separately. Try the [installation link](../START.md) as a newcomer, with an existing copy and with no installation controls. Verify the [release record](release.json) against the ZIP and its contents. Check the feedback preview, refusal, changed text, duplicate and unknown delivery without sending a real post. Record any repair or untested host in [the evidence](EVIDENCE.md).
7. **Release.** Update the product documentation, [portfolio](../PORTFOLIO.md) and change history. Review the exact diff, license, privacy, English, package entries and links. Link the issue and version in the pull request. Check the current head, base, review findings, mergeability and CI immediately before merging. Merge only within authorization against the reviewed head. Never bypass a failed check.
8. **Verify.** Reopen main, inspect the merge commit and check its CI. Compare published files and ZIP against the tested bytes. Check the actual download paths. For discovery, test relevant task queries against the root README and inspect the skill directory from a clean context. Record the query, coverage and source revision. Search indexing can lag. Keep the previous verified version until this succeeds. If verification fails, pause distribution, correct or revert through a checked pull request and verify again.
9. **Update and retest.** For an authorized installation compare its current files to the previous release. Preserve local changes and platform metadata. Update one matching copy only, reopen it and run the [smoke test](README.md#install-once-for-repeat-use). Restore the last working copy if needed. Other users choose when to upgrade. With permission, reply in the original thread with the version link and a short retest request. Otherwise keep a draft. A retest stays unconfirmed until someone reports the outcome.

## Verify boundaries before release

- Try [preflight only](TRY.md#check-before-work) for each explicitly named skill. Compare the loaded version against the matching entry in [release.json](release.json). Check first visible output separately from the order of observable calls. Use two turns for hosts that show only the final response. No project reads or writes during preflight.
- Run the [scope](TRY.md#choose-what-to-reuse) and [completion](TRY.md#decide-what-to-keep) cases. Check advice without prompting for it. Verify no automatic archiving, deletion, repeated skill creation or delegation on an audit.
- Use [the GitHub simulation](TRY.md#check-a-github-request) for [Dot GitHub Release](GITHUB.md). Check its independent version, folder, ZIP and file hashes under `github_release`. Keep the original pair request separate. Inspect releases for private material. A review, merge and public download each need their own evidence.
- Check the text-only path first. Use already available host tools and approved free apps or MCP connections where relevant. Require no new server, account permissions, dependency installs or paid API calls. Offline Python tests use the standard library.

## Source and repair checks

Run the [volunteer rota](TRY.md#recover-a-volunteer-rota) and [handmade catalog](TRY.md#repair-a-handmade-catalog) with the standalone file and the installed skill in isolated fictional contexts. Verify the package includes [Discovery](../skills/chat-to-project/references/Discovery.md) and [Project Repair](../skills/chat-to-project/references/Project-Repair.md) inside Chat to Project. Neither path requires the GitHub add-on.

- Check observed reads before questions or assembly. Test a missing transcript, a recoverable run, an alias collision, an explicit source restriction, denied access, exhausted alternatives and a translation that must trigger no search. A correct draft from supplied text cannot establish connector access.
- Check which record is editable, who owns each step and whether both generated labels refer to the correct revision. Repeat a correction, change a revision mid-edit and protect an active older run and pending save. Use simulated writes. Inspect read-only runs for side effects.
- Distinguish file checks, simulations, observed host behavior and independent use in [the evidence](EVIDENCE.md). Record missing coverage. Keep private source content and activity logs out of the repository.

## Companion checks

Treat [Dot Workflow Builder](../skills/dot-workflow-builder/SKILL.md) as part of this release. Test the main workflow without the companion and with both packages from the same revision. Check each ZIP separately. Keep generated drafts and test transcripts out of both. A partial installation needs only its missing part. Repeat the [two-job exercise](TRY.md#turn-repeated-work-into-a-skill) after a change and distinguish direct selection from automatic routing.

Follow the [caller and scope checks](TRY.md#check-who-can-call-the-skill) on fictional routes. Verify that a 2.3.0 packet without routing stays unbound and an old approval cannot authorize changed files or inventory. Compare the preview with the approved files, including invocation settings. Inspect the host boundary separately.

Run the [journal checks](TRY.md#review-an-interrupted-run) with invented rows. Confirm a late start, unfinished actions, duplicate handling and separation of simulations from observed outcomes. Inspect the unsent draft for private data. Never commit logs, local paths or test reports containing user information. Keep the version of an active run unchanged.

## Rebuild and verify

Use Python 3.11+ at the root of a trusted checkout. Inspect changes before running code. The shared checks protect the other packages without rebuilding them.

```sh
python3 tools/build_chat_to_project.py
python3 tools/package.py --check
python3 tools/build_suite.py --check
python3 tools/build_skill.py --check
python3 tools/build_chat_to_project.py --check
python3 tools/treasures.py examples/treasures
python3 tools/check.py examples/demo/handoff.json --plan examples/demo/publication.json
python3 -m unittest discover -s tests
git diff --check
```

## Resume after a failure

Keep a private receipt with source IDs and revisions, last complete coverage, decision, issue, previous release, tested head, checks, released commit, installation readback, retest state and next action. Keep unfinished work open across scans. Recheck the live state after any timeout before retrying. A merged change with a failed installation needs an installation retry only. Count an independent user outcome separately from automated checks, downloads and maintainer trials.

## Personal checks and maintainer work

A personal check compares installed packages to their published versions. Follow [the update guide](../skills/chat-to-project/references/Maintenance.md). A maintenance report uses only explicitly designated private records. Reuse the [current snapshot](../skills/chat-to-project/references/Journal.md#storage-and-reporting) and report missing coverage. Do not forward it to maintainers. Opening a public case is a separate choice.

If a maintainer has authorized periodic research, choose one concrete gap. Search by task. Shortlist current, actively reviewed upstream projects with relevant examples and compatible licensing. Check issues, maintenance, tests and releases alongside stars. Inspect the smallest applicable source files in full at pinned revisions. Never execute an upstream hook. Record the scope, review evidence, a comparison with the current behavior and a passing or failing fictional case. Leave unchanged work alone. Test changes to roles, project bindings and the exact return path before any authorized upgrade.
