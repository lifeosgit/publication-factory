# The plan for an independent collection built exclusively for dot

*By [Maksym Babii](https://github.com/lifeosgit), maintainer of [Treasures](README.md)*

A person clearing a shelf may know exactly what they want to do and have no idea how to prompt an AI assistant. They can take a photo. I want that to be enough to get started.

My goal is to make this the first place people turn for practical dot workflows at home and in small businesses. I want to build on what dot already does, keep each setup easy to inspect, and update the instructions as dot evolves. A user should be able to try a complete example without running a server, connecting another AI product or assembling a set of prompts.

## The first product

Publication Factory began with a shop note and a few drafts. Treasures takes the same question further. What happens when the source is a photo, a detail changes or the item is no longer available?

1. **Research Factory** identifies the copy, separates observation from inference, compares actual sales with offers and makes the economics of a sale visible.
2. **Content Factory** creates a story or a seller draft from supported claims. Each claim can be traced to a source. The owner can see what needs another view or a decision.
3. **Publication Factory** adapts the material to each audience, checks rights and availability, and sends corrections back to the right stage. Operators verify actual publication separately.

A single item reference travels through all three. Each stage can also stand alone. As the collection grows, a specialized task can split off into a new module while the existing handoff continues to work. An intake guide for books, for example, can evolve without making a seller relearn the whole workflow.

[Try the original owl exercise](examples/treasures/DEMO.md) · [Inspect the correction test](tests/test_treasures.py) · [See the full setup](Treasures.md)

## How people will learn and contribute

I plan to run a YouTube channel and publish short demonstrations on social platforms. Each lesson will start with a familiar problem and link to an open setup. I'll show a first attempt, a mistake worth noticing, a correction and a result viewers can check themselves. I want to use dot to research, produce and distribute the lessons, with me responsible for what goes out.

A viewer who finds an error can submit a fictional reproduction. Writers can improve the question that elicited it. Developers can add a test. The next lesson can show the change and credit contributors with their consent. I would welcome advice on running fair evaluations and on building an active community around dot. I hope to earn the opportunity to serve as a community ambassador over time.

## How I would use six months of Codex support

| Period | Open maintenance work | What others could verify |
| --- | --- | --- |
| Months 1–2 | Reproduce first-use reports and add small cases for missing defects, duplicates, uncertain materials and stale prices. | A contributor can repeat a reported error on a fictional case and check the fix. |
| Months 3–4 | Test changes across all three handoffs and the 13 channel guides. Add separate examples for single items, overlapping lots and withdrawals. | A reservation holds the affected seller routes. Accurate stories remain usable. |
| Months 5–6 | Review community changes, improve the standalone attachments, publish a release comparison and document unresolved failures. | Anyone can rebuild the downloads and inspect which scenarios passed, failed or need a human check. |

I will distinguish downloads, maintainer rehearsals, independent first uses and confirmed repeat uses. Useful measures include time to the first useful draft, the number of factual repairs and whether a correction reaches every affected draft. I'll publish denominators and gaps. A missing report gives us no evidence of success.

## A sustainable independent project

Treasures and the tools in this repository are free under [MIT](LICENSE). I plan to fund continued work through educational content, monetized videos, training and separate specialist configurations. The public setup will remain usable on its own. Any open-source program support would go toward maintaining the open project.

This is an independent initiative. It has no official affiliation with or endorsement from OpenAI. [Contributions](CONTRIBUTING.md) are welcome.
