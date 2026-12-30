# Chat to Project

Turn a long conversation into a project brief, reusable instructions and a useful first result. Pick up an [unfinished project](#find-the-current-decisions) or [repair an existing one](#repair-an-existing-project) while preserving its history.

**Paste one line into ChatGPT, dot or Codex.**

```text
Install Chat to Project and Dot Workflow Builder for me and check both. If you cannot install them, use Chat to Project here. https://github.com/lifeosgit/publication-factory/blob/main/START.md
```

[Installation help](../START.md) · [Try without installing](Chat-to-Project.md) · [Examples and checks](TRY.md) · [Release data for agents](release.json)

## Which job do you need?

| Before | Ask in the chat | What you get |
| --- | --- | --- |
| The sign says 10 am at Oak Hall. Two corrections are buried in the discussion. | “Turn this chat into a project and give me the sign.” | **Free book swap · Saturday, 11 am · Pine Hall · No sign-up.** A short brief and an opener let someone else continue. |
| Your brief already has 11 am. The venue changed. A volunteer proposed a raffle. | “What should we add to our project from this thread?” | Change Oak Hall to Pine Hall once. The raffle stays a proposal. Repeating the update adds nothing. |
| One organizer says entry is free. Another confirmed $5. | “Sort out this thread. What can we finish?” | Keep the admission line open. Arrange the welcome and browsing tables now. Ask which price applies. |
| The first astronomy workshop moves to Sunday. The same discussion contains a monthly equipment log. | “Update the handoff.” | The workshop moves. The log still lists one telescope in unknown condition. |
| The Studio team has made two signs. The Gallery team asks for a sign too. | “Where should the sign maker run?” | Keep the draft in Studio. Only the approved caller in Studio can request and receive its sign. |
| The assistant tried to save a brief, then the connection dropped. | “Check the run before retrying.” | The [private journal](QUALITY.md) shows an open attempt. Reopen the destination. If the latest brief is there, confirm it once and skip the retry. |

These are fictional exercises. [See the checks and their limits](EVIDENCE.md) or [run the same cases](TRY.md).

[**Get the single file**](Chat-to-Project.md) · [Plain text](https://raw.githubusercontent.com/lifeosgit/publication-factory/main/chat-to-project/Chat-to-Project.md) · [Try the book swap](TRY.md) · [Share a result](https://github.com/lifeosgit/publication-factory/issues/new?template=try.yml)

**[Download the skill](https://github.com/lifeosgit/publication-factory/raw/refs/heads/main/chat-to-project.zip)** · [Inspect its instructions](../skills/chat-to-project/SKILL.md) · [Check the decision planner](../skills/chat-to-project/references/Decisions.md)

Free · MIT · Version 2.5.0 · No code, extra server or GitHub account needed to try it

## Find the current decisions

> Set up Cedar Garden's volunteer rota. We used to call it East Beds. Give me the next shift and what we still need.

The first chat may be missing. A past automation run can still show that the organizer moved Saturday watering from 8 to 9 am. If the project ID, team and task match, the draft can say **Saturday watering · 9 am · One volunteer needed**. A different team using the same name keeps its own schedule. [Try the missing transcript](TRY.md#recover-a-volunteer-rota).

Before asking you a question or assembling any project setup, conversion, repair or upgrade, the assistant must [check the available sources](../skills/chat-to-project/references/Discovery.md). The app performs the reads. The skill supplies the instructions.

1. Respect explicit limits such as “Use only this chat.” Otherwise check the current discussion and attachments, related accessible chats and projects, the originating automation and its run history, connected Drive, Library, the approved workspace and other relevant connected sources. Search only within the permitted account and audience. Discovery is read-only.
2. Open relevant matches. Check stable IDs, aliases, purpose and ownership. Trace decisions, corrections, tasks, outputs and dependencies to their sources. A title or a search hit alone cannot settle a conflict.
3. Report what was read and where evidence is missing, restricted or incomplete. Keep unresolved choices open and finish independent work. Ask only for a detail that still affects the result after the permitted checks. No tool can recover history it cannot access.

## Repair an existing project

> Repair our handmade catalog. Two labels disagree with the item record. Show what should change and where. Keep it read-only.

Suppose the editor confirmed a height of 14 cm in the catalog. The shelf and packing labels still say 12 cm. [Project Repair](../skills/chat-to-project/references/Project-Repair.md) works inside Chat to Project, even for a project built by hand. The standalone file also covers repair. No third skill is needed.

| Role | Where the work belongs |
| --- | --- |
| Catalog editor | Correct the item in one editable record. If the record already says 14 cm, leave it alone. |
| Label maker | Generate both labels from that record. Store a derived copy only with a reference to its source and revision. |
| Reviewer | Check both drafts against the source. Flag older copies and preserve the original history. |

Keep an active run on its current version and leave pending actions open until verified. A read-only review gives the repair plan and drafts. For an authorized change, recheck the source revision first and reopen the results afterward. [Try two stale labels and a pending save](TRY.md#repair-a-handmade-catalog).

## Turn repeated work into a skill

After each of two workshops you checked the latest room and time, made a sign and checked it against the notes. Ask **“Turn this thread into a project and give me the first result.”** Chat to Project can now draft a reusable sign maker alongside the sign. The next workshop supplies its own details. Two corrections to one sign still make one job.

The [Dot Workflow Builder companion](../skills/dot-workflow-builder/SKILL.md) produces a private SKILL.md, a launcher and fictional checks. An audit only identifies a candidate. If you already have an equivalent skill, reuse it. If you want a provisional draft from one worked example, ask directly. Nothing in your chat is sent to this repository.

**Before activation**, review one proposed route. For example, Chat to Project explicitly asks the Studio sign maker for a sign and gets one checked draft back. If you also asked for an invitation translation, Chat to Project handles that separately. If another skill already owns the sign, resolve the overlap first. A global workflow needs a portable method demonstrated in at least two distinct projects, a complete inventory check and approval.

[Download the companion](https://github.com/lifeosgit/publication-factory/raw/refs/heads/main/dot-workflow-builder.zip) · [How the offline builder works](../skills/dot-workflow-builder/references/Build.md) · [What we learned from six projects](RESEARCH.md)

## Review a run privately

Multi-step setup records short checkpoints from intake unless you opt out or the work is sensitive or needs a strict format. Without approved private storage they stay in the conversation, marked unsaved. If work is already underway on 2.3.0, [start a journal midway](QUALITY.md) without changing versions. Earlier steps stay unknown. A private checkpoint never goes into a public report.

## Ask in your own words

See [the test record](EVIDENCE.md) for earlier checks of automatic selection in **English and Russian**. Selection depends on the host.

After installation, try **“Review this thread”** to list decisions and unfinished work. Ask **“What from this chat belongs in the existing project?”** for just the changes. Ask **“Turn this into a project”** for the full setup. A direct **CTP** command in a work conversation requests an audit. Use the same intent in your own language.

The host chooses whether to load the skill. If it misses your request, select Chat to Project with `@` where available. In Codex use `$chat-to-project`. Some CLI versions see only the skill name and location during initial selection. [How selection works](https://learn.chatgpt.com/docs/build-skills). A quoted example, a Git branch question or a request to translate a sentence should stay with that task. The skill cannot monitor other chats or recover inaccessible history.

## Install once for repeat use

Try [the one-link guide](../START.md) first. If your assistant cannot finish installation, use the matching route below. Review the contents first. Choose one route per host. Availability depends on the account, workspace and computer. Installing a workflow does not give it your history or project permissions.

| Where you work | Setup | Check in a new conversation |
| --- | --- | --- |
| dot or ChatGPT with Skills | Open **Plugins → Skills → Add** and upload the ZIP where supported. Check the scan and installed list. You can also ask your assistant to inspect and install the [skill folder](https://github.com/lifeosgit/publication-factory/tree/main/skills/chat-to-project). | Select Chat to Project and ask for its version and seed exchange smoke test without attaching a file. |
| Local Codex | Extract the complete `chat-to-project` folder into `~/.agents/skills/` for your account or `.agents/skills/` for one trusted project. Check for existing copies first. | Ask “Use $chat-to-project to run the seed exchange smoke test.” Check for one current sign at 2 pm. |
| Private project without skill installation | Add the [single file](Chat-to-Project.md) to project sources. Save the project rule below if supported. | Ask for a small setup and check that the assistant can read the file. If it cannot, attach it directly. |

To add the companion manually, repeat the matching installation route separately with `dot-workflow-builder.zip` or the `dot-workflow-builder` folder. Ask for Dot Workflow Builder by name or use `$dot-workflow-builder` in Codex. Run [the two-job check](TRY.md#turn-repeated-work-into-a-skill). The main skill and standalone file still work alone.

**Project rule**

> Read Chat-to-Project.md when I ask to review a thread, recover open work, compare a discussion with a project or prepare a handoff. Use it for project setup, conversion, repair and upgrades. Before asking project questions or preparing the setup, check relevant sources within my limits and report gaps. Draft here by default. Preserve the original and verify each authorized save.

**For everyday use**

> Use Chat to Project. Process this thread. Recover the decisions and open work, check what we can reuse and give me the first useful result. Leave the source in place.

### If you want to give feedback

After a successful task, your assistant can ask what worked or what to change. You can skip it. A positive answer does not post anything. If you want to share, review the exact English comment, public destination and account. Only an explicit approval of that preview allows one post. A connected assistant with GitHub write access can submit and verify the link. Otherwise you get text to paste. [Privacy, feedback and retests](../FEEDBACK.md#chat-to-project).

### Included tools

The skill includes the complete single-file workflow. An optional [feedback check](../skills/chat-to-project/scripts/feedback.py) compares a proposed public post with the approved version offline. It never contacts GitHub. The optional [offline planner](../skills/chat-to-project/scripts/plan.py) checks explicit decisions and dependencies with Python 3.11+. It reads reviewed JSON from standard input, makes no network requests and saves nothing. With no Python, use the same check in text. The app must perform any source lookup. A saved skill does not retain your work.

**Upgrading the builder from 2.3.0?** An older input without a route is unbound. Add the project evidence, inventory and caller details in the [builder guide](../skills/dot-workflow-builder/references/Build.md). Review the new preview and approve the exact revision before ZIP export or use. A revision identifies the reviewed plan. Only the owner can approve it. Installation needs its own authorization.

To update, compare the [change history](../CHANGELOG.md) with the installed version, keep the previous package and replace only that copy. Run the fresh-chat check again. If it fails, restore the previous version and keep the original conversation. Removing the skill leaves your project and drafts alone.

[ChatGPT skills guide](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) · [Codex skill locations](https://learn.chatgpt.com/docs/build-skills)

## Start in the conversation you want to keep

1. Open [Chat-to-Project.md](Chat-to-Project.md), review it and select **Download raw file**.
2. Attach it in that private conversation in ChatGPT Work or with your dot. On a phone you can also copy the [plain text](https://raw.githubusercontent.com/lifeosgit/publication-factory/main/chat-to-project/Chat-to-Project.md) and paste it above your request. Starting elsewhere? Name the project or describe your idea. If a source remains unavailable after the checks, a short excerpt with sensitive details removed may be enough.
3. Send one of these messages.

**Preview first**

> Use Chat to Project on this conversation. Give me the complete setup here and do the first useful task. Keep everything in draft.

**Set it up for me**

> Use Chat to Project on this conversation. Create or update my private project, add the brief and instructions, and start only the working chats we need. Keep this original here. Verify each change and give me the missing pieces to paste if you cannot save something.

**Keep the history inside the project too**

Add “Move the original chat named [title] into my private project [name] if eligible. Check its history and pin state afterward.” Replace both names. Review who can see the destination and which memory setting it uses before moving anything.

**No project controls?** The setup still works as text. On the web, create a private Project, add the brief as a source, paste the instruction block in **Project settings**, then start each chat with its opener. If **Move to project** is missing, leave the original where it is and use the handoff. You can also paste the brief, instructions and opener into one private chat. Check [OpenAI's Projects guide](https://help.openai.com/en/articles/10169521-projects-in-chatgpt) and [dot guide](https://help.openai.com/en/articles/20001530-getting-started-with-your-dot) for current controls.

**Check before relying on it.** Can someone start with only the new instructions and first message? Did the latest correction reach the result? Reopen anything marked saved. Model behavior, visible history and permissions vary. This attachment cannot grant access or guarantee identical results.

[Worked example and other checks](TRY.md) · [Suggest a change](https://github.com/lifeosgit/publication-factory/issues/new?template=idea.yml) · [Send a fictional example](https://github.com/lifeosgit/publication-factory/issues/new?template=example.yml) · [All setups](../PORTFOLIO.md)

[How changes reach a release](MAINTENANCE.md) · [Check new and edited feedback](FEEDBACK-CHECK.md)
