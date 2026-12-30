# What we checked in 2.1.0

All scenarios below use invented details. These are maintainer tests. We have no independent user result to report for these examples.

## Isolated assistant trials

We used separate Codex conversations. For the first five rows the assistant received only the [standalone file](Chat-to-Project.md) and the relevant request from [the exercise](TRY.md), or just the handoff where indicated. The routing trials used the skill available in the test environment.

| Trial | What happened |
| --- | --- |
| Turn a messy discussion into a sign | The first draft used Saturday at 11 am at Oak Hall. It kept entry free and required no sign-up. |
| Change the venue and repeat | The sign moved to Pine Hall. Repeating the correction kept one current sign and one proposed chat. |
| Start over from just the instructions and opener | A fresh assistant returned the Pine Hall sign at 11 am without registration or a raffle. The calendar date remained open. |
| Two confirmed prices | The assistant held the price line and supplied a five-step table checklist. Confirming free entry resolved the conflict. A repeat left the checklist unchanged. |
| Ask for a poster from an inaccessible chat | The assistant requested the agreed facts and left the missing event details as placeholders. |
| Review a thread in ordinary language | A request in Russian led to a review of decisions and remaining work. The assistant read the skill without being given its name. |
| Compare a thread with an existing brief | The assistant identified the venue as the change. A proposed raffle stayed out of the brief. |
| Send the short command CTP in a work conversation | The assistant reviewed a seed exchange, retained the correction to 2 pm and flagged the missing venue. |
| Translate a quoted instruction | The assistant translated the text without starting a project. |

A separate exercise moved a beginner workshop from Saturday to Sunday. The monthly log retained one telescope of unknown condition on the correction and repeat.

## A defect we could reproduce

In [2.0.0](https://github.com/lifeosgit/publication-factory/pull/11), dropping an output's required input from a revised decision map could make blocked work appear ready. In 2.1.0 the planner compares the map with the last reviewed one. A missing link keeps the output on hold and prevents accepting the damaged map as the new baseline. The independent task stays ready. Restoring the link and resolving the conflict changes just the affected output. Repeating the correction changes nothing.

Try the [price example](../skills/chat-to-project/references/Decisions.md). For the automated version, see [the regression tests](../tests/test_project_plan.py) and [the extracted ZIP check](../tests/test_project_package.py). A first input without a previous map still needs a human check for missing requirements.

## What the checks establish

[Repository checks](MAINTENANCE.md#rebuild-and-verify) compare the portable file, installed bundle sources, links and examples. [Feedback tests](../tests/test_ctp_feedback.py) use fictional metadata to exercise repeated deliveries, edited comments, incomplete scans, uncertain scope and stale records. They do not contact GitHub.

These trials did not move or delete chats, publish a sign or validate printing. A host may choose a different skill or make no selection. We have not verified automatic selection in every ordinary chat, language, device or account. If a result differs, [share a fictional case](../FEEDBACK.md) with the version and how you started it.
