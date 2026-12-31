# Dot Ecosystem

**Turn a messy note or a photo into something you can use.** Ask your dot in ChatGPT for the result in your own words. You can get a first draft without code, a GitHub account or a server.

**Before** · “The book swap was at 10 am. We changed it to 11 am on Saturday. It's free. Someone suggested tickets. Can you make a sign?”\
**After** · **FREE BOOK SWAP · Saturday at 11 am**. The assistant asks for the venue and leaves the ticket idea off the sign.

## Try it with one file

1. Open [**Dot-Start.md**](Dot-Start.md). Review the instructions. Choose **Download raw file** and attach it to a private chat, or paste the text.
2. Add a note, part of a conversation or a photo you can share. Say what you want back. Try the swap above if you have nothing handy.
3. Say “Pine Hall is confirmed” twice. Look for one updated sign and no extra task.

**Prefer a link?** Copy the address of [Dot-Start.md](Dot-Start.md) from this version. Send it with “Use this file in this chat. Sort these notes and give me the first draft.” Include your notes. If your assistant cannot open the link, paste the file instead. A link or attachment starts no installation or monitoring.

[Choose a specific job](PORTFOLIO.md) · [Use Treasures for a batch](#treasures--from-a-photo-to-a-publication-plan) · [Prepare a skill with your assistant](controller/Unpack.md) · [Install for repeat use](START.md) · [See how services work together](controller/README.md)

## Pick a workflow if you want more

Free MIT workflows for dot in ChatGPT, ChatGPT Work and Codex. Independent of OpenAI. Each can help with a private draft on its own.

| What do you have? | What can you leave with? |
| --- | --- |
| A long discussion full of corrections | [Chat to Project](chat-to-project/README.md) gives you a current brief, first draft and next action. |
| One conversation about several projects | [Sort a mixed thread](chat-to-project/TRY.md#one-thread-several-projects) turns one corrected time into a sign update and a separate request for a published guide. An unrelated idea stays in the backlog. |
| An older project with conflicting copies | [Project Repair](chat-to-project/README.md#repair-an-existing-project) inside Chat to Project helps you find where to edit and which outputs need a refresh. |
| The same multi-step job completed twice | [Dot Workflow Builder](chat-to-project/README.md#turn-repeated-work-into-a-skill) turns the method into a private skill draft with fictional checks. |
| A project ready for GitHub review | [Dot GitHub Release](chat-to-project/GITHUB.md) checks a proposed checkpoint or release. Optional and read-only by default. |
| A grant call and two possible projects | [Grant Radar](grant-radar/README.md) compares fit and flags a possible repeat submission. [Try the garden club example](grant-radar/TRY.md). |
| A photo of an object | [Treasures](KEEP.md) separates what you can see from what needs research and drafts a publication plan. Use [Research Factory](setups/Research-Factory.md), [Content Factory](setups/Content-Factory.md) or [Publication Factory](setups/Publication-Factory.md) separately. |

**One request, several services.** For a box of finds, [Treasures](Treasures.md) can carry a checked item card into a story, a design brief and channel drafts in one chat. In a connected setup, [Dot Project Controller](controller/README.md) oversees the request. Treasures can assign smaller jobs within its approved scope. Each result goes back to the service that asked. The Controller checks the outcome and returns one answer. The connected example needs a host that can run these services. The attachment alone prepares private drafts.

## Chat to Project

**Before** · A free family book swap on Saturday moves from 10 to 11 am, then from Oak Hall to Pine Hall. A volunteer suggests registration. The organizer confirms that no sign-up is needed.\
**After** · The brief, handoff and printable sign all use the confirmed details.

> **FREE BOOK SWAP**\
> Saturday at 11 am · Pine Hall\
> Families welcome · No sign-up needed

**For repeat use** see [installation](START.md). This preview pairs Chat to Project and Dot Workflow Builder 2.8.0. The request below follows the released main branch. Check the version your assistant finds. For this preview, use the [file in this branch](chat-to-project/Chat-to-Project.md).

```text
Install Chat to Project and Dot Workflow Builder for me and check both. If you cannot install them, use Chat to Project here. https://github.com/lifeosgit/publication-factory/blob/main/START.md
```

Ask **“Review this thread”** for decisions, **“What's changed since the brief?”** for updates or **“Turn this into a project”** for a first draft and a handoff. On completion, look for [advice about keeping the original](chat-to-project/TRY.md#decide-what-to-keep). No chat is archived or deleted.

**Try the same thread twice.** Ask “Which projects already use this decision?” Recheck after the first result is saved and verified. Expect only outstanding changes. [Update choices](START.md#choose-your-update-settings) are separate from installation.

**What did the plan miss?** [Try a dictated request](chat-to-project/TRY.md#catch-a-missing-request) with a correction, two destinations and a paused project. A status report should distinguish planned work from observed results.

**Check before work.** Select the skill explicitly and ask “Preflight only. Show the loaded version, checked release, mode, target and gaps. Stop.” Read the response, then send the task separately. Use this [two-turn check](START.md#check-before-work) if the app displays only final replies.

**Missing history?** The assistant checks relevant sources within your permissions and reports gaps. Say “Use only this chat” to restrict the search. Try [a missing rota](chat-to-project/TRY.md#recover-a-volunteer-rota), [two stale catalog labels](chat-to-project/TRY.md#repair-a-handmade-catalog) or [a save that timed out](chat-to-project/QUALITY.md). Installation grants no access or monitoring.

[**Try it with one file**](chat-to-project/Chat-to-Project.md) · [**Install for dot or Codex**](chat-to-project/README.md#install-once-for-repeat-use) · [Reproduce the checks](chat-to-project/TRY.md) · [What our tests cover](chat-to-project/EVIDENCE.md) · [Skill folder](skills/chat-to-project/) · [Release data](chat-to-project/release.json)

## Dot Workflow Builder

**Before** · A club repeats the same steps for every show. Filter out tentative acts, sort by start time and check durations.\
**After** · A 15-minute waltz at 6 pm and a 10-minute tango at 6:15 give a 25-minute program ending at 6:25. The tentative samba stays off the program.

Two completed editions can justify a private club skill draft. Two corrections to the same show count as one job. First [check for an existing method](chat-to-project/TRY.md#choose-what-to-reuse). A temporary agent can handle an independent review where supported. A different audience with its own records may need a separate project.

[Run the example](chat-to-project/TRY.md#turn-repeated-work-into-a-skill) · [Check who can call the skill](chat-to-project/TRY.md#check-who-can-call-the-skill) · [Inspect the builder](skills/dot-workflow-builder/SKILL.md) · [Compare six source projects](chat-to-project/RESEARCH.md) · [Installation](START.md)

## Dot GitHub Release

For a project checkpoint or release on GitHub, request [this optional skill](chat-to-project/GITHUB.md) separately. It starts read-only. Keep private notes and journals out of public releases. A local copy or open pull request cannot prove publication.

```text
Install only Dot GitHub Release for me and check it. Keep GitHub read-only. https://github.com/lifeosgit/publication-factory/blob/main/START.md
```

## Treasures · From a photo to a publication plan

[**All setups**](PORTFOLIO.md) · [Chat to Project](chat-to-project/README.md) · [Feedback and examples](FEEDBACK.md)

**What could you say about this owl if all you had was a picture?**

<img src="examples/treasures/owl.jpg" width="400" alt="AI-generated example of a brass-colored owl on a rectangular base against a teal background">

*Fictional exercise. The color is visible. The material, the height and a missing felt pad under the base need other evidence.*

Treasures is a set of instructions for your **dot in ChatGPT**. Bring a photo of something you found. Your dot helps identify it, look for comparable sales, tell a story and prepare posts for different audiences. Correct one detail and you can see which drafts need to change.

[**Install Treasures once**](KEEP.md) · [**Get Treasures.md**](Treasures.md) · [Try the owl](examples/treasures/DEMO.md) · [Project vision](ROADMAP.md) · [Contribute](CONTRIBUTING.md) · [MIT](LICENSE)

## Try it in a private conversation

1. Open [Treasures.md](Treasures.md), choose **Download raw file** and review the instructions.
2. Attach that one file to a private conversation with [your dot](https://help.openai.com/en/articles/20001530-getting-started-with-your-dot). You can also attach the [synthetic owl image](examples/treasures/owl.jpg). The exercise includes written notes for people without image access.
3. Send the first message, review the results and try the correction.

> Run the owl exercise. Prepare a Facebook Page story and a Telegram post. Show where each claim comes from. Can I list this item for sale?

> I measured again. It is 16 cm tall, and it is now reserved. Update both drafts. What should happen to the seller listing?

Both drafts should change from 18 to 16 cm. The missing pad stays in the description. The metal remains unknown. The separate seller offer stays on hold. Repeat the correction and check that you still have two current drafts.

**Try your own find.** Attach a photo you have permission to use. Remove personal labels and location details first.

> Help me identify this find. What should I photograph next? Compare completed sales with asking prices if you can. Suggest whether to sell it alone or in a bundle. Prepare a story and a separate seller preview. Show what I still need to confirm.

The setup runs in conversation. It needs no extra server, code installation, social login or second AI assistant. Search and file production depend on your available tools. Without access, dot should show the gap and the next useful check. For repeat use, [install the skill or keep the file in a private project](KEEP.md). The setup prepares drafts. It cannot authorize real posts, sales or account changes.

## Three factories, one physical item

Each factory is available as a separate attachment. Use just the one you need, or use the [complete setup](Treasures.md) to carry one item through all three.

| Download | What it does | What you get |
| --- | --- | --- |
| [1 · Research Factory](setups/Research-Factory.md) | Matches photos to physical copies, checks identifying marks and condition, compares sold and asking prices, and estimates net proceeds. | An Item Card with evidence, defects, unknowns and a selling decision. |
| [2 · Content Factory](setups/Content-Factory.md) | Turns the evidence into copy, photos or production plans, a carousel or a video treatment, with rights and accessibility checks. | A Creative Pack linking claims and media to the item. |
| [3 · Publication Factory](setups/Publication-Factory.md) | Adapts each piece to a destination, keeps offers separate from stories and tracks corrections, placement evidence and outcomes. | A Publication Plan with drafts, holds and an operator checklist. |

**For a box of mixed finds** use the [category checks](modules/research/CATEGORIES.md) and [43 operating checks](modules/research/OPERATIONS.md). Two identical covers may belong to different copies. Try [two bundles with a shared copy](examples/treasures/DEMO.md#two-bundles-one-shared-copy). Reserve it twice and check that only the affected offers go on hold.

**For a shop** use the [13 social channel guides](playbooks/channels/index.md), [profile audit](playbooks/profiles.md), [portfolio guidance](modules/publication/WORKFLOW.md) and [seller guide](modules/publication/SELLER.md). After a separately authorized publication, compare observations at the same post age. Feed corrections back to the item, the creative work or the channel guide. A shipped order and a payout each need their own evidence.

## Follow the evidence

Compare the [Item Card](examples/treasures/item.json), [Creative Pack](examples/treasures/creative.json) and [Publication Plan](examples/treasures/plan.json). The optional [checker](examples/treasures/CHECK.md) catches a changed image, mixed versions and broken references in the owl exercise. A person still decides whether the copy is true.

From a trusted checkout with Python 3.11+ and the standard library, run

```sh
python tools/treasures.py examples/treasures
python tools/offer_check.py
python tools/build_suite.py --check
python tools/package.py --check
python -m unittest discover -s tests
```

These checks concern files and examples. Independent use in dot is a [separate evaluation](PILOT.md). No adoption figures are claimed.

## Build with us

I'm [Maksym Babii](https://github.com/lifeosgit), the independent maintainer. My aim is to make everyday work in dot easy enough to start with an ordinary photo or note. Treasures grew out of Publication Factory. The original [workshop example](QUICKSTART.md) and [v1 handoff](HANDOFF.md) remain available for people who just want to turn a shop update into drafts.

A useful first contribution is a fictional example that makes a draft overstate what a photo proves. [Report a case](https://github.com/lifeosgit/publication-factory/issues/new?template=try.yml) or [send a change](CONTRIBUTING.md).

[Roadmap](ROADMAP.md) · [Change history](CHANGELOG.md) · [Safety and privacy](SECURITY.md) · [Project notice](NOTICE.md)
