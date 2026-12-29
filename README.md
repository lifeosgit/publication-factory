# Publication Factory

**One shop update. A draft for each channel. A way to check what changed.**

Publication Factory is an open-source setup for your **dot in ChatGPT**. Attach one file and give it a note. Your dot prepares drafts for different audiences, shows which facts support them and flags what you still need to confirm. You decide what goes live.

This is our [first step toward a library of everyday workflows for dot](ROADMAP.md). The project includes guides for 13 channels, an example you can try in three languages and an offline checker for teams reviewing files.

[Get the setup](Publication-Factory.md) · [English / Українська / Русский](QUICKSTART.md) · [Try the pilot](PILOT.md) · [Contribute](CONTRIBUTING.md) · [MIT](LICENSE)

## The room holds eight. How many seats are left?

**We don't know.** “Eight seats left” turns a fact about the room into a promise the owner never made.

In the [fictional brief](examples/demo/BRIEF.md), Fold & Field asks readers what they want to learn at a paper repair workshop. The owner supplied the time and capacity, with no booking figures.

| Audience | Sample draft |
| --- | --- |
| Facebook Page | Which page would you mend first? Join Fold & Field for a paper repair workshop on Saturday at 11:00. Capacity: 8. What would you like to learn? |
| Telegram | Saturday · 11:00<br>Fold & Field paper repair workshop<br>Capacity: 8<br>What would you like to know? |

Now the owner changes the start time to **12:30**. Both drafts should change. The capacity stays at eight. Availability, price, location and booking details remain unknown. Repeat the correction and you should still have just two current drafts.

These are [worked examples](examples/demo/publication.json). Compare them with what your own dot produces.

## Try it in a private conversation

1. Open [Publication-Factory.md](Publication-Factory.md), choose **Download raw file** and review it.
2. Use **+** to attach it to a private conversation with your dot in ChatGPT.
3. Send the first message, then the correction.

> Run the Fold & Field demo. Give me a Facebook Page draft and a Telegram draft. List unsupported claims. Keep everything in preview.

> The workshop now starts at 12:30 on Saturday. Update both drafts. How many seats are left?

The exercise needs no extra server, code installation or social login. The attachment supplies instructions in this conversation. You may need to attach it again later. This version prepares previews only. [Setup and reuse](INSTALL.md) · [Using your dot](https://help.openai.com/en/articles/20001530-getting-started-with-your-dot)

## Why publish the source?

A shop owner can spot a misleading word. A translator can show where it crept in. A developer can turn that example into a test. The next person can download the improved setup without learning how to run the test suite.

The project gives contributors three things they can reuse under [MIT](LICENSE).

- **Editable instructions for 13 channels.** Each [channel guide](playbooks/channels/index.md) covers audience, creative choices and review. [Marketplace](playbooks/channels/marketplace.md) has its own checklist.
- **A reproducible build.** A [builder](tools/package.py) turns the reviewed source files into one attachment. Contributors can verify that the download matches the source.
- **An optional review step for teams.** Two [JSON schemas](contract) connect a source packet to its draft plan. The [offline checker](tools/check.py) detects a changed invitation or a plan tied to an earlier packet. A person still checks the meaning of the words.

## A correction you can reproduce

The [workshop test](tests/test_workshop.py) changes the time in a temporary copy of the invitation. The old review fails. After a simulated review of the corrected source, the old draft plan still fails. Only the updated packet and matching plan pass together. The result is two drafts with no authorization to publish.

Run from a trusted checkout with Python 3.11+ and the standard library.

```sh
python -m unittest discover -s tests -p test_workshop.py -v
python tools/check.py examples/demo/handoff.json --plan examples/demo/publication.json
python tools/package.py --check
python -m unittest discover -s tests
```

The tests check files, examples and review rules. Live assistant behavior needs a [separate pilot](PILOT.md). This early release has no verified external adoption figures yet.

## From the maintainer

I'm [Maksym Babii](https://github.com/lifeosgit), the primary maintainer. I'm building an independent collection of ready-to-use setups exclusively for dot. My goal is to make this the first place people turn to automate recurring work at home or in a small business.

My plan is to teach each workflow in public, invite people to break it with realistic examples, and show how their reports improve the next release. I would welcome guidance from experienced maintainers and the OpenAI community on evaluating assistant behavior across languages. [The roadmap](ROADMAP.md) explains how I plan to use Codex to maintain the open project.

**A useful first contribution** is one example where a draft makes a stronger claim than the original note. [Share a fictional example](https://github.com/lifeosgit/publication-factory/issues/new?template=first-use.md) or [send a correction](CONTRIBUTING.md).

[Handoff format](HANDOFF.md) · [Profile audit](playbooks/profiles.md) · [Change history](CHANGELOG.md) · [Security](SECURITY.md) · [Independent project and license](NOTICE.md)
