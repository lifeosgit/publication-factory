# Publication Factory

**Give your dot one shop update. Get different posts for different readers, with a list of missing facts.**

A paper repair class has eight seats. How many are still available? The brief never says. Publication Factory helps your dot keep that distinction when it turns an update into drafts for different channels.

[Get the one-file setup](Publication-Factory.md) · [English · Українська · Русский](QUICKSTART.md) · [See the 13 channels](playbooks/channels/index.md) · [Contribute](CONTRIBUTING.md) · [MIT License](LICENSE)

## Try it with your dot in ChatGPT

1. Open [Publication-Factory.md](Publication-Factory.md), use **Download raw file**, then review it.
2. In your private conversation with your dot, use **+** to attach that file.
3. Send this request.

> Run the Fold & Field demo. Give me a Facebook Page draft and a Telegram draft. List unsupported claims. Keep everything in preview.

A good preview might look like this:

| Channel | Draft |
|---|---|
| Facebook Page | Which torn page would you save first? Fold & Field is running a paper repair workshop on Saturday at 11:00. The room holds eight people. What would you like to learn? |
| Telegram | Saturday · 11:00. Fold & Field paper repair workshop. Capacity: 8. What questions do you have about repairing paper? |

Try changing the start time. Both drafts should change. Price, venue, remaining seats and booking instructions should stay unknown. These are fictional examples.

The setup runs in your dot conversation. No extra server, code editor, social login or separate automation service is required for an ordinary note. File access depends on your account. A chat attachment does not guarantee permanent installation. The first version prepares previews, with no live posting, paid calls triggered by the package, or profile edits. [Setup details](INSTALL.md) · [How to use your dot](https://help.openai.com/en/articles/20001530-getting-started-with-your-dot)

## Beyond two drafts

- Use a [channel card](playbooks/channels/index.md) to adapt a hook, call to action or evidence request. Marketplace has a separate checklist.
- Review a profile against fourteen [checks](playbooks/profiles.md). The [182-row worksheet](examples/demo/profile-audit.csv) starts entirely unverified.
- For teams with a reviewed packet, check [file identity and draft references](HANDOFF.md). The checker catches a changed file and a plan for an older revision. People still verify the wording, rights and approval.

## What we want to build

I’m **Maksym Babii**, the maintainer. Publication Factory is our first community project. Our goal is to become a trusted independent resource for people building everyday routines around their dot, from small businesses to households. We want someone to try a setup, see exactly where it fails and help improve the next version.

Our first priorities are reliable one-file setup, clearer evidence for claims and useful examples in more languages. We welcome reproducible reports, community teaching, accessibility feedback and advice from experienced maintainers and the OpenAI community. We would value guidance on evaluating dot workflows, building an inclusive contributor community and finding opportunities to teach others.

This is an independent project. We do not claim a partnership, an ambassador appointment or an endorsement. The examples are rehearsals. We have no verified external adoption figures to report.

## Help improve the next release

This project is open source under the [MIT License](LICENSE). You can use, change, share and sell copies. Keep the copyright and permission notices in copies or substantial portions. [Pull requests](CONTRIBUTING.md) are welcome for examples, translations, tests and fixes.

[Try a pilot](PILOT.md) · [Report a reproducible issue](https://github.com/lifeosgit/publication-factory/issues/new/choose) · [See the roadmap](ROADMAP.md)

For maintainers, the source includes editable Markdown, two schemas, a deterministic attachment builder and a Python 3.11+ test suite. These are development tools. End users work in dot. From a trusted checkout:

```sh
python -m unittest discover -s tests -v
python tools/check.py examples/demo/handoff.json --plan examples/demo/publication.json
python tools/package.py --check
```

Expect one asset, two drafts and no authorization to publish. For a failure case, change the invitation in a separate copy of the demo and rerun the check against that copy. The changed asset must be rejected.

[Security](SECURITY.md) · [Change history](CHANGELOG.md) · [Use and licensing](NOTICE.md)
