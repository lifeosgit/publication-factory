# Grant Radar 0.1.0

**Is this grant worth drafting for?** Compare work you can already deliver with the funder's requirements. Catch an uncertain prior submission before someone tries again.

A fictional garden club has time for one project. The funder wants a practical guide for beginners. The guide scores **100**, the plant sale scores **0**. With all eleven checks current, the club can review the guide privately. If the latest record says a submission might already have happened, the answer changes to **HOLD**.

[Try the garden club example](TRY.md) · [Download the offline ZIP](https://github.com/lifeosgit/publication-factory/raw/refs/heads/main/dot-grant-radar.zip) · [Check the release and upgrade path](BETA.md)

## Get your first decision

Extract the ZIP and open the `dot-grant-radar` directory. With Python 3.11 or later, run this command. It uses only the standard library.

```sh
python3 -I -B scripts/radar.py propose < fixture-case.json
```

Read `state`, `comparisons`, `reasons` and `next_action`. The fictional result is `DRAFT` for `guide`. No Python available? [Use the manual exercise](TRY.md#manual-exercise) in a private conversation.

| Decision | What to do next |
| --- | --- |
| DRAFT | Review the selected work privately. A score measures fit. It cannot predict funding or authorize submission. |
| HOLD | Check the listed gaps, changed facts, competing records or unresolved prior outcome. Stop until reconciled. |
| SKIP | Leave this intake unchanged. On a verified repeat, use the earlier result reference. |

## Use it on your own work

1. Keep your own files outside the repository. Identify the project, its owner and the current private record. Compare any previous report with that record first.
2. Record official terms and evidence before comparing projects. Start from a private copy of the example. Use specific requirements and at least two distinct, supported alternatives.
3. Review the output against the source. A changed input invalidates the old checks. Keep one authoritative record and preserve the history.

Grant Radar evaluates a supplied snapshot. It cannot search for calls, authenticate evidence, update a ledger, create a schedule, send a message or submit an application. Dot Project Controller can request one assessment using the documented event format. The controller and its storage are separate. No installation, background service or paid API is required.

## Help improve the example

Report the version, environment, expected decision and actual result using only invented data. [Feedback](https://github.com/lifeosgit/publication-factory/blob/main/FEEDBACK.md) · [Private security reporting](https://github.com/lifeosgit/publication-factory/blob/main/SECURITY.md) · [Contributing](https://github.com/lifeosgit/publication-factory/blob/main/CONTRIBUTING.md)

Free under the MIT license. Part of Dot Ecosystem.
