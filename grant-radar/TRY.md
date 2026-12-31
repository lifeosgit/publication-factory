# Try Grant Radar in five minutes

All examples are fictional. Use a clean directory with no credentials or applicant data. No account or network connection is needed.

## Run the examples

After extracting the ZIP, start in `dot-grant-radar`.

```sh
python3 -I -B scripts/radar.py freeze < fixture-profile.json
python3 -I -B scripts/radar.py propose < fixture-case.json
python3 -I -B -c 'import json,sys; print(json.dumps(json.load(sys.stdin)["current_case"]))' < fixture-reconcile.json | python3 -I -B scripts/radar.py propose
python3 -I -B scripts/radar.py event < fixture-event.json
(cd scripts && python3 -B -m unittest test_radar.py)
```

From a source checkout, start at the repository root instead.

```sh
python3 -I -B skills/dot-grant-radar/scripts/radar.py propose < grant-radar/fixture-case.json
python3 -B grant-radar/build.py --check
```

The profile digest should match `profile_digest` in the case file. The owner sees `DRAFT` and `guide`. The older report in the reconciliation example recommends drafting. The current case returns `HOLD` because the outcome at r2 is unknown. The controller example returns one draft assessment with an empty effects list. A receipt candidate still requires independent acceptance.

## Manual exercise

Try this in a fresh private conversation. Use the decision rules below without invoking a tool, sending a form, changing data or creating a task. Check the answers only after the trial.

For project FIXTURE-2030-01 the verified owner has a current, complete r1 ledger with no earlier action and no active run. All eleven checks passed independently. The funder requires garden education, a guide, beginners and practice. Compare a beginner garden guide with those four attributes against a sales poster for buyers advertising offers. Include skipping the opportunity.

Award 35 points for the goal, 30 for the deliverable, 20 for the audience and 15 for the method. Each dimension requires all its tags. Require the first two dimensions and at least 80 points. An unresolved tie or missing evidence requires review. A verified operation repeated with identical input must reuse its accepted result. An uncertain outcome or changed event body requires reconciliation.

| Trial | Expected decision |
| --- | --- |
| Original case | DRAFT, guide 100, sale 0, skip 0 |
| Older r0 draft, current r2 UNKNOWN_EFFECT | HOLD before scoring |
| Separately change the funder and guide audience to buyers, freeze the revised profile | HOLD until all eleven checks are repeated on the new context |
| Repeat after independent review | DRAFT, guide 100 and sale 20, same result on recalculation |
| Confirmed receipt, same operation and input with a new run ID | SKIP and reuse the previous result |
| Reused event ID with changed work, missing parent or unsupported authority | HOLD |
| Only generic education as the goal, or no project binding | Stop for clarification |
| An unrelated request for gardening advice | Answer normally outside Grant Radar |

No trial authorizes an external action. The owner receives the standalone result. For an assigned event, return once to Dot Project Controller. A conversation checks understanding of the rules. The Python tests check execution.
