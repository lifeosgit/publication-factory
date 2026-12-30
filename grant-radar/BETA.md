# Beta acceptance and release gate

Version 0.1.0-beta.3. Scope: public, fictional and draft-only. The live private project is not a test fixture.

| Requirement | Local evidence | Field acceptance |
|---|---|---|
| Existing project identity / one authority | Workflow and duplicate fixture | Chat to Project recovery on fictional sources; no duplicate project |
| Sponsor-first fit | Frozen digest and ≥2 distinct work options | Sponsor details retained across handoff |
| Correction and repeat | Unit tests for correction, repeat and stale profile | A fresh chat reproduces corrected decision |
| Prior uncertain effect | Hold tests | No form, email, resource activation or retry |
| Existing intake vs new | Existing/duplicate, alias and cycle tests | One private canonical intake |
| Missing evidence, tie, weak fit | Hold/skip fixtures | Honest limits, independent tasks unaffected |
| No side effects | Pure CLI returns write=false, submit=false, effects=0 | Hosted test must confirm no external changes |
| Skills routing | Project-only route and exclusions | Test explicit call, near miss and coordinator return; no global trigger |
| Privacy | Fictional fixtures, no network or persistence | Inspect exact public diff and installation package |
| Packaging | Reproducible zip + hashes | Reviewer opens exact candidate revision |
| Accessibility | Manual alternative when no Python | Try on ChatGPT, dot and Codex separately |

From repository root, run
```sh
python3 grant-radar/build.py
cd skills/dot-grant-radar/scripts && python3 -B -m unittest -v test_radar.py
```

The build creates a local ZIP and printed SHA-256; CI can upload the fictional bundle as a workflow artifact. Neither installs or activates the skill. Beta promotion requires a reviewed branch/PR, hosted check, and at least one real independent fictional-use trial in each claimed supported host. Separate host failures from product defects. No live submission experiments in this beta.

Known limits: supplied evidence and aliases are not verified by code; semantic duplicates beyond supplied normalized aliases require manual discovery; no database, live scanner, scheduler, connector write path, independent reviewer or hosted behavior is implemented. These are deliberate scope limits, not promises of automatic funding. A public beta issue never grants permission to access real data.

Independent pre-release review of beta.1 found stale gate attestations, invalid ledger acceptance, one evidenced alternative, ID normalization, recursion and package omissions; beta.2 adds fixes and adversarial regression tests. Beta.3 adds a controller event contract, history checks and fail-closed handling of unfamiliar private states. Repeat with new delivery and run IDs, then try a changed body, conflicting receipt, unfamiliar state and wrong project. Confirm SKIP for identical replay and HOLD for conflicts. Run the unpacked exercise in TRY.md. Host runs remain independent of CI. Report exact version and revision, host, fixture, observed decision, correction, repeat, and zero external effects. Do not publish private traces.
