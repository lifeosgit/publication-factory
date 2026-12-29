# A collection of everyday workflows for dot

Publication Factory is the first open release. Our aim is to become the most useful independent source of ready-to-use setups for people who already have a dot in ChatGPT. We start with a shop owner writing an announcement. The same design could help someone at home turn a changing family schedule into a reliable plan.

Each setup should work inside dot with the capabilities available to the user. It should come with a small fictional exercise, an expected result, a correction and a way to tell whether the correction worked. People who use the setup should be able to report a mistake in plain language.

## What the first project contributes

The [editable instructions](SKILL.md), [two JSON schemas](contract), [checker](tools/check.py), [attachment builder](tools/package.py) and [test cases](tests) are available under the [MIT License](LICENSE). Other maintainers can use the same pattern to test an instruction change, see which source it depends on and distribute an updated file.

For example, the [workshop exercise](PILOT.md) tests whether a model confuses capacity with availability. The [file checks](tests/test_workshop.py) answer a different question. If the invitation changes after review, can the old plan still pass against the new packet? Both questions matter when an owner corrects a post.

## What I would do with six months of Codex support

I'm Maksym Babii. As primary maintainer I review changes, maintain the examples and decide what goes into the downloadable setup. These are proposed milestones. Progress will be visible in issues, pull requests and release notes.

| Period | Open maintenance work | What someone else could verify |
| --- | --- | --- |
| Months 1–2 | Use Codex to reproduce first-use reports and turn recurring errors into small fictional fixtures. Check a workshop, a shop update and a schedule correction in English, Ukrainian and Russian. | A public table of prompts and expected outcomes, with real observations, failures and untested cases identified separately. |
| Months 3–4 | Review changes across all 13 channel guides. Add tests for stale source files, partial corrections and translations that change a quantity or a time. | A contributor can run the relevant test, inspect a failing example and compare the fix with the original report. |
| Months 5–6 | Check proposed releases for unintended files, schema changes and discrepancies between the source and the downloadable setup. Publish a walkthrough that follows a reported problem through to a fix. | A clean checkout reproduces the attachment. Release notes link to the tests and explain what still needs human review. |

Codex would help with the public repository. The person using the setup needs only dot for the ordinary drafting exercise. Maintainers review proposed changes and keep private customer materials out of reproductions.

## How we will learn from users

[First-use reports](https://github.com/lifeosgit/publication-factory/issues/new?template=first-use.md) and [repeat trials](https://github.com/lifeosgit/publication-factory/issues/new?template=pilot.md) are voluntary. We want to know which step people got stuck on, how long it took to reach a useful draft, and whether a second task worked without help. We will count a repeat only when someone reports actually doing it.

We will distinguish a download, a maintainer rehearsal, an independent trial and a repeat use. We will include failures and the number of attempts behind each published result. A missing report stays unknown. Please use fictional examples only and avoid sharing account details.

## Teaching and community

We plan to teach through YouTube and shorter social tutorials. A typical episode would show the original note, an ambiguous phrase, the correction and the updated public example. We hope to earn the opportunity to represent the community as ambassadors for dot in the future. We are independent and have no official appointment or endorsement.

We would value advice on multilingual evaluation, accessible examples and mentoring first-time contributors. We welcome [pull requests](CONTRIBUTING.md) from writers, reviewers, translators and developers.

This project stays available under MIT. We plan to support the wider effort through educational media, training, implementation services and separate specialist setups. Participation here is free. Any program support requested for open-source maintenance would be dedicated to that work.
