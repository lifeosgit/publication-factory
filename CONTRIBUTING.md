# Contribute to Treasures

You can help without code. Try the [pilot](PILOT.md), open a [report](https://github.com/lifeosgit/publication-factory/issues/new/choose), or pick a task from the [roadmap](ROADMAP.md).

## A useful first change

Write in English. Try the owl exercise and show a claim that a photograph alone cannot support. Or take the fictional workshop. Replace its opening time. Show what each draft should now say, and one unsupported claim it should avoid. For a channel correction, link the platform's original guidance, describe the account type and state the date and region. Preserve numbers, negatives and uncertainty.

## Editing the source

Contributions are welcome under the [MIT License](LICENSE). By submitting a contribution for inclusion, you agree to provide it under the same license. You retain your copyright.

Read [the terms](NOTICE.md) first. Use only your own work or material you have permission to share under those terms. Remove private links, account identifiers and client data. Use a topic branch, keep one issue per pull request and explain how someone else can test it. Do not edit the generated attachment by hand.

1. Edit a source under modules/, SKILL.md, a playbook or a template. Add a synthetic case for a behavior change.
2. Review the exact source diff and the list in PACKAGE.txt. Regenerate the input hashes only after checking the changes. Never add local customer files to the list.
3. Run the following from a trusted checkout with Python 3.11 or later.

```sh
python tools/record.py
python tools/package.py
python tools/package.py --check
python tools/build_suite.py
python tools/build_suite.py --check
python tools/treasures.py examples/treasures
python -m unittest discover -s tests -v
python tools/check.py examples/demo/handoff.json --plan examples/demo/publication.json
```

4. Review the generated diff and open a pull request with the results. Describe any tests you could not run.

A maintainer checks the underlying change, the generated attachment, privacy and compatibility before merging. A passing script cannot verify truth or live account access. Do not post real drafts or contact third parties to test a change.
