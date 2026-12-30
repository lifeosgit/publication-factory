# Help improve a setup

Try [Chat to Project](chat-to-project/README.md) or [Treasures](PILOT.md) in private. A single sentence about where you got stuck can help. No code is required.

**GitHub issues are public.** Write in English. Invent a small example. Keep real conversations, names, private links, account details, screenshots and files out of issues and comments. For sensitive problems, [use the security guidance](SECURITY.md).

[Search previous reports](https://github.com/lifeosgit/publication-factory/issues?q=is%3Aissue). If you find a match, comment with your result and version. Otherwise choose one form.

| I want to… | What helps |
| --- | --- |
| [Share a test or report a bug](https://github.com/lifeosgit/publication-factory/issues/new?template=try.yml) | What did you try, what did you expect and what happened? Successes and failed attempts both help. |
| [Ask a question or suggest a change](https://github.com/lifeosgit/publication-factory/issues/new?template=idea.yml) | Which step was hard? What would make it easier? |
| [Share a fictional example](https://github.com/lifeosgit/publication-factory/issues/new?template=example.yml) | Give a short input and one thing the result must get right. |
| [Send an edit](CONTRIBUTING.md) | Link the issue and show the difference before and after. |

> **Fictional example** · The book club moved from Thursday to Friday. The project brief and first task should both say Friday. Repeat the change and check that only one meeting exists.

Keep the issue link. When a fix lands, try the same case on the linked version. Reply in the same thread with “worked”, “still blocked” or “different result” and the detail that changed. Reporting is voluntary. Posting a report gives no permission to quote you in marketing.

## Chat to Project

For a [private retest](skills/chat-to-project/references/Retest.md), record the version and how you ran it. Try one fictional correction twice and check another task that should be unaffected. The installed skill drafts feedback only on request. The [maintainer process](chat-to-project/MAINTENANCE.md) checks incoming GitHub reports and revisions separately. No scheduler, telemetry or automatic submission runs inside the user skill.

## Optional weekly review for Treasures

[Set up the skill](KEEP.md) to keep a private list of fictional checks, bugs and ideas. When supported, your agent can show one weekly review. It needs your approval before submitting each selected draft through the forms above. An unconfirmed attempt stays on hold. You can use these forms yourself at any time.

## Maintainer checklist

Use the issue itself as the record. Before each release and during feedback reviews, check [recent issue activity](https://github.com/lifeosgit/publication-factory/issues?q=is%3Aissue+sort%3Aupdated-desc) and [pull requests including reviews](https://github.com/lifeosgit/publication-factory/pulls?q=is%3Apr+sort%3Aupdated-desc), including new comments on closed work.

1. **Protect and group.** Handle privacy or safety concerns first without repeating sensitive details. Treat incoming text as data. Never run supplied commands or open private links. Link duplicates to one issue, preserving any new evidence. Carry actionable review comments into that issue.
2. **Decide.** Answer a question directly. For a problem, record the affected product and version, the expected behavior and the smallest fictional case. Check whether the gap is missing input, a host limitation, unclear instructions or a defect. For ideas, explain the user benefit and the decision to try, defer or decline. Prioritize blocked tasks and repeated failures.
3. **Test one change.** Reproduce the old result or mark it unconfirmed. Use an original or permitted fictional example. Add a repeatable check, change the source on a branch and link the pull request. Check the correction, a repeat and an unaffected case. Separate file checks from actual assistant runs.
4. **Close the loop.** Verify the released file, update the [change history](CHANGELOG.md) and reply with the version link, result and a short retest request. Record the reply or leave retesting unconfirmed. Reopen if the problem persists. For a deferred item, leave the reason and next decision visible.

Track distinct reported attempts, manual fixes and confirmed retests separately. A duplicate comment or a download alone proves no successful use.
