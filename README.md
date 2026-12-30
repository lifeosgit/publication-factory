# Dot Ecosystem

Free MIT skills for dot in ChatGPT, ChatGPT Work and Codex. Independent of OpenAI.

| What do you have? | What can you leave with? |
| --- | --- |
| A long discussion full of corrections | [Chat to Project](chat-to-project/README.md) gives you a current brief, first draft and next action. |
| An older project with conflicting copies | [Project Repair](chat-to-project/README.md#repair-an-existing-project) inside Chat to Project helps you find where to edit and which outputs need a refresh. |
| The same multi-step job completed twice | [Dot Workflow Builder](chat-to-project/README.md#turn-repeated-work-into-a-skill) turns the method into a private skill draft with fictional checks. |
| A photo of an object | [Treasures](KEEP.md) separates what you can see from what needs research and drafts a publication plan. Use [Research Factory](setups/Research-Factory.md), [Content Factory](setups/Content-Factory.md) or [Publication Factory](setups/Publication-Factory.md) separately. |

[Turn a conversation into a project](chat-to-project/README.md) · [Work from a photo with Treasures](#treasures--from-a-photo-to-a-publication-plan) · [All setups](PORTFOLIO.md)

## Chat to Project

Turn a conversation into a project brief, decision log, next actions and a first draft. **Chat to Project** is a free MIT agent skill for dot in ChatGPT, ChatGPT Work and Codex. It helps you pick up a long discussion in a fresh chat without losing corrections.

**Paste this into your assistant** or [open the installation guide](START.md).

```text
Install Chat to Project and Dot Workflow Builder for me and check both. If you cannot install them, use Chat to Project here. https://github.com/lifeosgit/publication-factory/blob/main/START.md
```

Ask “Review this thread” for decisions or “What should we add to the project from this conversation?” for just the changes. [View the skill folder](skills/chat-to-project/) · [Release data for tools](chat-to-project/release.json)

**Where did we leave off?** You ask for the Cedar Garden volunteer rota. The original chat is missing. A previous automation run under the old name, East Beds, records a correction from 8 to 9 am. The project ID matches. Another team's Cedar Garden has a different ID. [Try the exercise](chat-to-project/TRY.md#recover-a-volunteer-rota).

> **Cedar Garden · Saturday watering**\
> 9 am · One volunteer still needed

In 2.5.0, before asking you for details or assembling a project, the assistant checks relevant sources it can actually read in the permitted account and reports gaps. Say “Use only this chat” to limit the search. Installation grants no new access or background monitoring.

**Where do I fix it?** You corrected an item's height to 14 cm in your catalog. Both printed labels still say 12 cm. [Project Repair](chat-to-project/TRY.md#repair-a-handmade-catalog) keeps one editable item record and shows how to regenerate both labels with a reference to that record. It's included in Chat to Project.

**Before.** You agreed on a free Saturday book swap at 10 am at Oak Hall with no sign-up. Later you changed the time to 11 and moved to Pine Hall. A volunteer suggested registration. Which details belong on the sign?

**After.** If the brief already has the correct time, you get one venue change. The registration idea stays out. Ask for the sign and the result is ready to use.

> **FREE BOOK SWAP**\
> Saturday at 11 am · Pine Hall\
> Families welcome · No sign-up needed

Repeating the correction leaves one current sign. If two organizers confirm different prices, work on the room layout can continue while the price waits for a decision.

**Did the save work?** A timeout leaves you with a finished sign and no confirmation. The [private journal](chat-to-project/QUALITY.md) flags the unfinished save. Reopen the destination. If the correct sign is there, record the check and keep one copy.

[**Try it with one file**](chat-to-project/Chat-to-Project.md) · [**Install for dot or Codex**](chat-to-project/README.md#install-once-for-repeat-use) · [Reproduce the checks](chat-to-project/TRY.md) · [What our tests cover](chat-to-project/EVIDENCE.md)

## Dot Workflow Builder

**Before.** For each show a club organizer filters unconfirmed performances, puts confirmed ones in time order, checks durations and rewrites the program.

**After.** Chat to Project spots two completed editions. Give it a 15-minute waltz at 6 pm, a 10-minute tango at 6:15 and a tentative samba. You get a 25-minute program ending at 6:25, plus a skill draft that can check the next set of notes. Changing the time twice on one show still counts as one job.

**Where should it run?** Two programs for the same club justify a club-only draft. Once approved, its coordinator can request a program and receive it back once. Another club asking for a program gets no access to that workflow. [Try the scope checks](chat-to-project/TRY.md#check-who-can-call-the-skill).

[Run the example](chat-to-project/TRY.md#turn-repeated-work-into-a-skill) · [Inspect the builder](skills/dot-workflow-builder/SKILL.md) · [Compare six source projects](chat-to-project/RESEARCH.md) · [Installation](START.md)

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
