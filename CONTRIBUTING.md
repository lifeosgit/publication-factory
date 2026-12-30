# Contribute to Chat to Project and Treasures

You can help without code. [Share a test, suggestion or fictional example](FEEDBACK.md), try the [Treasures pilot](PILOT.md) or pick a task from the [roadmap](ROADMAP.md).

## First use for every product

Show one small, fictional before and after near the start. Give people one ordinary sentence to try with a shareable photo, note or file. Supply a usable private result without setup, a text fallback, a correction to repeat and an honest limit. Keep installation optional. Test the product by itself and in a service chain. Explain what each recipient gets and who checks it. Keep scripts and setup details out of the first task. Record any step that needed help. Never infer time saved from an internal exercise.

## A useful first change

Write in English. For [Chat to Project](chat-to-project/README.md), correct a date in a fictional discussion. Check the first task and repeat the correction. Flag any stale dates or duplicate tasks.

For Treasures, try the owl exercise and show a claim that a photograph alone cannot support. Or take the fictional workshop. Replace its opening time. Show what each draft should now say, and one unsupported claim it should avoid. For a channel correction, link the platform's original guidance, describe the account type and state the date and region. Preserve numbers, negatives and uncertainty.

## Editing the source

Contributions are welcome under the [MIT License](LICENSE). By submitting a contribution for inclusion, you agree to provide it under the same license. You retain your copyright.

Read [the terms](NOTICE.md) first. Use only your own work or material you have permission to share under those terms. Remove private links, account identifiers and client data. Use a topic branch, keep one issue per pull request and explain how someone else can test it. Review feedback using the [maintainer checklist](FEEDBACK.md#maintainer-checklist).

### Chat to Project

Edit the [standalone source](chat-to-project/Chat-to-Project.md) directly. Test it in a fresh conversation with a fictional input and only this attachment. Check one correction and a repeat. Record what you observed, the host and any unavailable tools. Edit the skill entry, guides or offline planner under skills/chat-to-project as needed. For Dot Workflow Builder, edit the companion under skills/dot-workflow-builder and exercise two completed jobs, a retry and an existing match. Run `python tools/build_chat_to_project.py` to refresh the embedded workflow, both ZIPs and their release record. Keep the one-file source authoritative. Check the conflict case in [TRY.md](chat-to-project/TRY.md) and test the extracted skill without repository context. Continue with [checks for all contributions](#checks-for-all-contributions).

### Treasures and Publication Factory

The attachment files are generated. Make changes in their sources.

1. Edit a source under modules/, SKILL.md, a playbook or a template. Add a synthetic case for a behavior change.
2. Review the exact source diff and the list in PACKAGE.txt. Regenerate the input hashes only after checking the changes. Never add local customer files to the list.
3. Regenerate the attachments from a trusted checkout with Python 3.11 or later.

```sh
python tools/record.py
python tools/package.py
python tools/build_suite.py
```

### Treasures skill

Review the skill instructions, weekly procedure and optional offline helper under skills/treasures. After building the attachments, run `python tools/build_skill.py` to refresh the embedded Treasures reference and the upload package. Only the four named files belong in that package. Never include a private state folder. Run the [fresh-chat exercise](KEEP.md) separately and report the actual host and any gaps.

### Checks for all contributions

Use a trusted checkout and Python 3.11 or later.

```sh
python tools/package.py --check
python tools/build_suite.py --check
python tools/build_skill.py --check
python tools/build_chat_to_project.py --check
python tools/treasures.py examples/treasures
python -m unittest discover -s tests -v
python tools/check.py examples/demo/handoff.json --plan examples/demo/publication.json
```

Review the complete diff and open a pull request with the results. Describe any tests you could not run.

A maintainer checks the underlying change, the generated attachment, privacy and compatibility before merging. A passing script cannot verify truth or live account access. Do not post real drafts or contact third parties to test a change.
