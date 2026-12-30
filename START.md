# Install Chat to Project

Want a project brief, decisions and a usable first draft from one conversation? Copy the line below into **ChatGPT, dot or Codex**. Both skills are free under the MIT license. No form or GitHub account is needed to try it.

```text
Install Chat to Project and Dot Workflow Builder for me and check both. If you cannot install them, use Chat to Project here. https://github.com/lifeosgit/publication-factory/blob/main/START.md
```

This adds **Chat to Project** for the conversation and **Dot Workflow Builder** for repeatable work. The companion can draft another skill privately. Installing it does not install any skills it drafts. To get only Chat to Project, ask for it by name with the same link.

If prompted, review what will be installed and confirm in your app. Then open the conversation you want to keep and ask **“What did we decide and what still needs doing?”**

**If your assistant cannot open this page**, [download Chat to Project](https://github.com/lifeosgit/publication-factory/raw/refs/heads/main/chat-to-project.zip) and [Dot Workflow Builder](https://github.com/lifeosgit/publication-factory/raw/refs/heads/main/dot-workflow-builder.zip). Upload each ZIP separately in **Plugins → Skills → Add** where available. No Skills menu? [Open this single file](https://raw.githubusercontent.com/lifeosgit/publication-factory/main/chat-to-project/Chat-to-Project.md), attach it or paste its contents into your chat and ask the same question. This last option works for that conversation only.

You never need to paste a password, token or private chat into GitHub. Installation does not turn on sharing, reporting or a schedule.

**Already working on a project?** Keep its current version through the task. You can [start a private journal midway](chat-to-project/QUALITY.md) without upgrading. For new multi-step setups, 2.4.0 keeps brief checkpoints in the conversation unless you skip them or approve private storage. Installing the pair gives no approval to activate a generated workflow.

## For the assistant handling an installation request

1. Check the user's own request. A link alone is a reference. If intent is unclear ask “Install this skill or try it here?” Use visible host capabilities and the user's selected destination. Ask only about a real missing choice. There is no profile questionnaire, project setup or memory requirement.
2. Verify the source is the public **lifeosgit/publication-factory** repository. Read [the release record](https://github.com/lifeosgit/publication-factory/blob/main/chat-to-project/release.json), [skill entry](https://github.com/lifeosgit/publication-factory/blob/main/skills/chat-to-project/SKILL.md) and included files. Use one revision for the record, package and files. Review the instructions and the optional offline Python helpers in each requested package before installing. Tell the user briefly that the skill works on selected discussions and may offer an optional public feedback draft. It does not post without approval. Verify the file list and, where possible, SHA-256 values against the record. Stop on mismatch, a blocked scan or an unexpected source. A matching checksum checks consistency only.
3. Look for each requested name, `chat-to-project` and optionally `dot-workflow-builder`, in the user's installed skills. Reuse a matching current copy. For an older unmodified copy, ask whether to update if the user has not already requested an update. Protect edits, newer releases and ambiguous copies. Keep the last working version until verified. Install only the requested skill folders. A request naming Chat to Project alone covers only that skill. The repository root contains another workflow.
4. In ChatGPT or dot, use the host's supported personal skill installer for the [skill folder](https://github.com/lifeosgit/publication-factory/tree/main/skills/chat-to-project) and, when requested, the [companion folder](https://github.com/lifeosgit/publication-factory/tree/main/skills/dot-workflow-builder) or their reviewed ZIPs. In local Codex use `$skill-installer` with each requested folder URL. Respect platform confirmations and workspace rules. Never run remote shell commands, install dependencies or request wider access. No GitHub sign-in is needed for a public download.
5. Reopen each installed entry and check its name, version and listed files separately. Verify the companion against the companion section of the same release record. Try the [two-job check](chat-to-project/TRY.md#turn-repeated-work-into-a-skill) for the builder. If only one install succeeds, keep that copy and report which part remains. Try the seed exchange check in a clean context when available. The sign should say Saturday at 2 pm with no invented venue. Repeat the time change and keep just one sign. Never create a project, post feedback or move a chat as a test. Distinguish a verified install, an already current copy, a pending scan and an unverified attempt. Do not retry an uncertain write before checking.
6. If installation is unavailable, use [the standalone workflow](https://github.com/lifeosgit/publication-factory/blob/main/chat-to-project/Chat-to-Project.md) here when requested. Label this “This chat only”. If there is no source conversation or idea, ask for just that. If the source cannot be read, give the direct file link above. Never report an installed skill from a file attachment or assume other chats can see it.

[Examples](chat-to-project/README.md) · [What was tested](chat-to-project/EVIDENCE.md) · [Source](skills/chat-to-project/SKILL.md) · [License](LICENSE)
