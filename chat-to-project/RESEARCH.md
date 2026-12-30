# When does a task deserve its own skill?

**Chat to Project 2.3.0 · Dot Workflow Builder · 30 December 2026**

Correcting a book swap sign twice still gives you one sign. Preparing a sign and a volunteer checklist for each of several events may reveal a reusable method. The useful part is how to check conflicting details and update both outputs. The venue and date belong to each event.

## What we looked for

We searched GitHub for skill creation, installation, testing and learning from repeated work. We selected widely starred projects and the OpenAI examples relevant to Codex. Stars measure attention to a whole repository. They cannot tell us how many people used a particular skill or whether it helped.

| Pinned source and scope | Repository stars | Text files | Lines | License in scope |
| --- | ---: | ---: | ---: | --- |
| [obra/superpowers](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195/skills/writing-skills) · writing-skills | 345,988 | 11 | 3,002 | MIT |
| [affaan-m/ECC](https://github.com/affaan-m/ECC/tree/e6e43109fa6c1226ccdfa479bb968d3fa311b21e) · selected commands and skills | 332,109 | 11 | 1,249 | MIT |
| [anthropics/skills](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070/skills/skill-creator) · skill-creator | 213,729 | 18 | 5,656 | Apache 2.0 |
| [openai/codex](https://github.com/openai/codex/tree/cfbdbdcc4a6308425c91e70d30fca332f1bdd530/codex-rs/skills/src/assets/samples) · skill-creator and skill-installer | 140,724 | 15 | 1,904 | Apache 2.0 |
| [ComposioHQ/awesome-claude-skills](https://github.com/ComposioHQ/awesome-claude-skills/tree/be2a406907dbc61b73e6827ded415c96139d13a2/skill-creator) · skill-creator | 82,519 | 5 | 889 | Apache 2.0 |
| [openai/skills](https://github.com/openai/skills/tree/49f948faa9258a0c61caceaf225e179651397431/skills/.system) · skill-creator and skill-installer | 30,919 | 14 | 2,044 | Apache 2.0 |

We verified the downloaded files against Git blob IDs and reviewed 74 text files line by line. The 14,744 lines include licenses and repeated files. Three PNG icons received file checks only. We ran no third-party code and bundled none of these files.

The ECC sample covers skill-create in both command directories, learn, learn-eval, evolve, skill-scout, skill-host-compat and continuous-learning. It excludes the background learning runtime. All five Composio files match [an earlier Anthropic revision](https://github.com/anthropics/skills/tree/83291af582d21f5418854fa628a76686203c2f7a/skill-creator) byte for byte.

## What changed in the design

| Decision | Source observation |
| --- | --- |
| Finish the requested work first. Look for separate examples of the same method and check whether an existing skill already covers it. | [Superpowers on one-off tasks](https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/skills/writing-skills/SKILL.md#L47-L59) · [ECC on overlap](https://github.com/affaan-m/ECC/blob/e6e43109fa6c1226ccdfa479bb968d3fa311b21e/commands/learn-eval.md#L79-L103) |
| Describe the task in the user's words. Test a similar request that should leave the builder idle, such as “Fix the date on this sign.” | [Anthropic on trigger tests](https://github.com/anthropics/skills/blob/719bc4d770751e89b8937629f83a2f87bcdef070/skills/skill-creator/SKILL.md#L337-L358) |
| Keep examples fictional. Check a fresh result against the original approach, including what happens when one fact is missing. | [Baseline comparison](https://github.com/anthropics/skills/blob/719bc4d770751e89b8937629f83a2f87bcdef070/skills/skill-creator/SKILL.md#L169-L204) · [Codex on independent testing](https://github.com/openai/codex/blob/cfbdbdcc4a6308425c91e70d30fca332f1bdd530/codex-rs/skills/src/assets/samples/skill-creator/SKILL.md#L203-L229) |
| Keep drafting and installation separate. Check for an existing copy before writing and verify what the host can actually load. | [OpenAI installer checks](https://github.com/openai/skills/blob/49f948faa9258a0c61caceaf225e179651397431/skills/.system/skill-installer/scripts/install-skill-from-github.py#L276-L297) |

## How we read reviews

[Codex #13600](https://github.com/openai/codex/pull/13600) had one approval and four inline comments on the creator instructions. [Anthropic #547](https://github.com/anthropics/skills/pull/547) had two approvals and one inline comment. The twelve inline comments on the skill creation command in [ECC #2653](https://github.com/affaan-m/ECC/pull/2653) came from bots and the author. These examples document development activity. Independent user outcomes require separate evidence.

[Try a fictional task](TRY.md) · [See our test results and limits](EVIDENCE.md) · [Report a problem](../FEEDBACK.md)

## Routing study for 2.7.0

We read two additional files end to end at pinned revisions. The selection was based on task fit and repository attention. It was a review of 169 lines, with no upstream code execution or imported hooks.

| Source file | Scope | Test selected |
| --- | --- | --- |
| [Agent Orchestrator](https://github.com/OrchestratorInc/agent-orchestrator/blob/a297ba0add2e151a0edeb7a1bb240c0655bc1360/integrations/grok-bot/skills/ao-orchestrator/SKILL.md) | 44 lines, Apache-2.0 repository | A correction reaches the existing owner. A reply for another call cannot advance this one. |
| [Planning with Files](https://github.com/OthmanAdi/planning-with-files/blob/04f1cc362ef46a5d59fa32bb2177af4ebb7daf0a/skills/planning-with-files/SKILL.md) | 125 lines, MIT repository | Recheck the task after interruption. Keep a single owner for shared information and separate evidence for each return. |

Our implementation keeps those checks offline with explicit project and revision labels. A host must verify the real sources and preserve receipts. No repository popularity metric can establish that a handoff was correct.
