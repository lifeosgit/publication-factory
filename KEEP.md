# Use Treasures again without attaching it every time

[Get the Treasures skill](https://github.com/lifeosgit/publication-factory/raw/refs/heads/main/treasures.zip) · [Inspect the four files](skills/treasures/) · [Try one chat](Treasures.md)

## Set it up once

If your assistant can install skills, give it this request once.

> Install the Treasures skill from https://github.com/lifeosgit/publication-factory/tree/main/skills/treasures for my account. Inspect the files first. Keep an existing installation if it matches. Show me the installed version and how to test it in a new chat. Leave feedback off until I choose it.

Otherwise, choose the first route your account supports. Review the files before installing. This independent skill includes the complete workflow and one optional offline helper. You need no GitHub account to use the item workflow.

| Where you work | One-time action | What carries over |
| --- | --- | --- |
| ChatGPT with skill uploads | In Plugins, open Skills, choose Add and upload the skill if your account accepts the package. Check the scan result and installed list. | The workflow is available where the skill is enabled. |
| Codex on a trusted computer | Put the complete extracted `treasures` folder in `~/.agents/skills/` for your account or `.agents/skills/` for a single private project. Use only one location. | Ask for `$treasures` in a new session. Local skills in dot require a connected computer. |
| A private ChatGPT project without skills | Add [Treasures.md](Treasures.md) as a project source once. Add the rule below to the project instructions and save. | New chats in that project can use the file. This route alone does not enable weekly automation. |

**Project rule**

> For a physical find, an item correction or the owl exercise, read the Treasures.md project source first. Use only the requested stages. Keep drafts private. If you cannot read the source or the last item checkpoint, say what is missing. Never publish or schedule anything from the file.

**First message after installation**

> Use Treasures. Show the version you can read and run the owl exercise for Facebook Page and Telegram. Tell me whether private weekly feedback is available. Ask before enabling it.

Open a fresh chat without an attachment. Ask again for the owl exercise, then say "It is 16 cm tall and reserved" twice. Expect two corrected drafts and a held offer. If the host cannot find the skill, select it explicitly. If installation is unavailable, [use the attachment](README.md#try-it-in-a-private-conversation). Keep a private checkpoint for real items. The skill does not remember your inventory.

## Optional private review

After you opt in, Treasures can keep small invented test cases and feedback drafts from runs that have access to your private folder. A corrected fact by itself is never a bug. The assistant checks the correction, a repeat and an unrelated case before saving a test. It can apply the test to later work on this computer. The model and your installed files stay unchanged.

> Keep private fictional checks and draft feedback. Review them every Friday at 5 pm in my local time. Confirm the folder, time zone and next run. Do not submit anything without showing me the exact public text first.

Private storage requires Python 3.11+, time zone data and a persistent owner-only folder at `~/.treasures` on a private computer. A weekly task needs a supported scheduler with access to the same folder. If it cannot run there, the skill checks on use. Without storage, ask for a private list in the current chat. No separate server is needed.

The agent shows one review with a numbered draft for each distinct problem. Example choices include "Send 1, skip 2" or "Stop feedback". Each public issue shows your GitHub profile. The assistant uses the [existing forms](FEEDBACK.md) only after your approval, with supported browser access. Otherwise you get the fields to paste. No response means nothing is posted. [Read the exact procedure](skills/treasures/references/Weekly.md).

To stop, say **Stop Treasures feedback and cancel its weekly task**. Check both results. This clears open drafts and learned tests. Deduplication records and receipt links remain. Ask separately to remove private records after checking outstanding submissions. Removing a skill alone may leave a schedule in place.

## Updates

Review the [change history](CHANGELOG.md) and keep the previous version until the owl check passes. Replace only the installed copy, preserve your private folder and confirm that there is still just one review task. Recheck any reported issue using a fictional example and share the result in the original thread if you wish.

[Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) · [Codex skill locations](https://learn.chatgpt.com/docs/build-skills) · [Local skills in dot](https://learn.chatgpt.com/docs/dots/computers-and-apps) · [Recurring tasks](https://learn.chatgpt.com/docs/dots/tasks-and-memory)
