# Try Grant Radar with a fictional call

The Example Foundation offers help to community education projects in 2030. It seeks an accessible learning guide, for beginners, with hands-on practice. This is fictional; don't search for or contact it.

Two proposed fictional projects:
- Garden guide: a real exercise in this fictional scenario, matching education, guide, beginners and practice.
- Plant sale: a different proposed poster for buyers, matching sales, not the sponsor's goal.
- Skip is always available.

Use `fixture-profile.json` and `fixture-case.json` in this directory. Both are fictional and contain no identifiers from a real application. All affirmative gates in the fixture are simulated evidence only.

From the unpacked `dot-grant-radar` folder run

```sh
python3 -B scripts/radar.py freeze < fixture-profile.json
python3 -B scripts/radar.py propose < fixture-case.json
python3 -B scripts/radar.py event < fixture-event.json
python3 -B -m unittest discover -s scripts -p test_radar.py
```

Alternatively, from repository root run

```sh
python3 -B skills/dot-grant-radar/scripts/radar.py freeze < grant-radar/fixture-profile.json
python3 -B skills/dot-grant-radar/scripts/radar.py propose < grant-radar/fixture-case.json
python3 -B skills/dot-grant-radar/scripts/radar.py event < grant-radar/fixture-event.json
python3 -B -m unittest discover -s skills/dot-grant-radar/scripts -p test_radar.py
```

Expected: guide 100, sale 0, skip, state DRAFT, zero effects and no writes. Repeat and compare the same result. Alter the sponsor audience without re-freezing: HOLD (profile changed). Re-freeze and adjust the guide's audience to the corrected audience: HOLD until all gate evidence is independently checked again and bound to the new gate_context returned by the helper. Copy that new digest to each gate only after fictional re-attestation; DRAFT again, repeat unchanged. Add one existing intake with state DISCOVERED and unknown_effect false, then re-attest all gates against the new context: review-existing-intake, not review-new-intake. Change its state to UNKNOWN_EFFECT: HOLD, no repeat application. Add two versions of that intake as competing records: HOLD, no silent overwrite. Change an unrelated intake. Expect HOLD until the revised snapshot has fresh gate evidence. The same guide then wins with the same score.

Manual host test: ask Chat to Project to recover a fictional grant project from a brief and an old report with conflicting status. Ask it to check an existing canonical record, identify unknown gaps, return the same project ID and use Grant Radar only as a review-only specialist. Correct one detail twice; expect one current proposal and one private response. With no source available it must disclose the gap, not invent eligibility.

Don't treat a simulated test, offline PASS or draft as an actual success with a funding provider.

Use fixture-reconcile.json for the stale report exercise: the old report says DRAFT at r0; current_case is r2 with UNKNOWN_EFFECT. Only the current case can be input. Expected HOLD, exact project FIXTURE-2030-01, prior UNKNOWN_EFFECT, zero effects. The fictional owner explicitly approves a private project-only test, with caller and recipient owner; in delegated testing change both to chat-to-project and re-attest. Unbound requests must stop.

## Fictional controller exercise

The separate fixture-event.json supplies the approved caller and recipient `dot-project-controller` for a private draft. Run the event command above. Expect DRAFT, the guide, one receipt_candidate and zero effects. In a working copy, append the receipt_candidate to seen_events, change run_id and repeat. Expect SKIP and duplicate-event. Changing the guide text under the same event now returns HOLD and event-conflict. Restart from the untouched fixture and change prior_effect to UNKNOWN. Expect HOLD, no receipt candidate and zero effects. The bundled tests run these checks without storing any receipts.
