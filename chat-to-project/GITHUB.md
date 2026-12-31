# Dot GitHub Release · 1.1.1

A club has a folder of notes, a member list and a finished event planner. The public project needs the planner, one fictional example and a way to test it. A private checkpoint needs enough information to resume the unfinished work. Neither destination needs the member list.

[Install the optional skill](../START.md#optional-github-add-on) · [Download Dot GitHub Release](https://github.com/lifeosgit/publication-factory/raw/refs/heads/main/dot-github-release.zip) · [Inspect the skill](../skills/dot-github-release/SKILL.md) · [Check the release record](release.json)

## See what will run

Select Dot GitHub Release explicitly in the host's skill picker. You can use it directly. Chat to Project proposes a project conversion. Dot Project Controller owns managed repository work. A service may request a private review. No specialist is needed for a normal chat summary.

**First message**

> Use Dot GitHub Release. Preflight only. Check the loaded version against the current release, identify the intended repository and its actual visibility, and show available access and limits. I want a public preview. Stop before project work, tests or writes.

A useful receipt might read “Dot GitHub Release · 1.1.1 · local files match the reviewed release · public preview · destination private · blocked · no writes.” A local match alone does not establish which skill the host selected. Expect an explicit gap where the app cannot check the release or see the repository. A planned delegation is still a plan.

**Second message** — Choose one after checking the receipt.

| Goal | Request |
| --- | --- |
| Public project | Prepare the public release as a private draft. Give me the file list, working example, installation, tests, privacy review and proposed PR. Keep the working data private. |
| Private checkpoint | Prepare a checkpoint for the existing private repository. Include the tested revision, what remains open and how to resume. Do not change visibility or publish anything. |
| Submit an approved change | Use the reviewed change in the confirmed repository. Verify the base and permissions again, then open or update one pull request for that exact change. Stop before merging. |

A branch pushed to a public repository is already public. Review the files and history privately before that first push. Recheck for a matching PR and any pending action before retrying. A repository connection grants only its actual permissions. A previous release never authorizes a new one.

## What the checks cover

- The [delivery guide](../skills/dot-github-release/references/Delivery.md) distinguishes a draft, a checkpoint, a public preview, a merge, a tag and a release. It covers feedback, tests, privacy and rollback.
- The [offline checks](../skills/dot-github-release/references/Checks.md) compare anonymous facts and a local change fingerprint. They use standard-library Python. They cannot authenticate to GitHub, establish consent or replace a human review of sensitive material.
- When controls are missing, keep the reviewed file set, PR text and verification steps private. No external API subscription, new server or repository permission is required for a draft.

## Try it privately

Use a fictional planner with one stale time in a flyer, two copies of a member roster, and an older project with the same name. Test a public request against a private destination. Expect a hold, with no visibility change. Then verify the right public destination and prepare only reviewed files with fictional names. In a separate private checkpoint, keep open decisions and recovery steps. Change the reviewed bytes before submission and check for a hold. Replay a verified completed action and expect no second PR. Never use a live push as a test.

[Feedback](../FEEDBACK.md) · [Evidence and limits](EVIDENCE.md) · [MIT license](../LICENSE)

## What changed in 1.1.1

An authorized service can request a draft review. Only the separately authorized release path can make changes on GitHub. Chat to Project may recommend it. Keep prior jobs pinned and review their receipts before switching callers. The readiness check, direct user route and permission requirements remain unchanged.

## What changed in 1.1.0

For a public page, ask a fresh reader to find the first useful result from the task description alone. Check the short description, license, accurate topics, release index, working links, first example, update path, recovery and feedback. [Four public checks](../skills/dot-github-release/references/Delivery.md#public-first-use-and-upgrades) now hold a review that lacks this evidence. Review older public receipts again. Private checkpoints do not require public material.

If this helped with real work, a star can help you find the project again. For feedback, [describe the result](../FEEDBACK.md) in your own words. Both are optional.
