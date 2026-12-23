Fix review: merge 974945da633ec9a7a9bd6b3a193a42d4682ea448

Round 1, full review. Merge base `ed93672c04138000de371b57df5c5c09f228bab3`, which is main's tip. pending-ci: gate

## What was checked and holds

- **The values are the ones ruled.** Cards `E12-T-closure_slip_ceiling`, `E12-T-band_lead_time`, `E12-T-band_closure_slip` and `E12-T-band_tokens_per_change` in the round-12 evaluation each record tvofi's ruling as value 0.2. `E12-T-band_model_gap` records that it stays unset, and it does.
- **Nothing else moved** (ev/readers.txt). Putting the four new values into the merge base's `objective.json` gives this head's file exactly. The only other change is this pull request's delivery row.
- **The values reach their readers.** `plan_audit.moved` now decides `lead_time`, `closure_slip` and `tokens_per_change`: against 10.0, a reading of 2.0 is down, 8.0 to 12.0 is a tie and 13.0 is up. `round_metrics.py` reads `closure_slip_ceiling` through the same key.
- **It agrees with decision 0018**, which places these values in `objective.json` and treats a null as unset.
- No budget, `VERSION`, manifest version, notes heading or claim file is touched.

## Notes

- Note: approval: `.github/CODEOWNERS` gives this file to `@tvofi`, so the merge needs that review. Carry: dismissed: the merge seat holds it
- Note: card-merge-sha: the body leaves recording each card's merge commit in `EVALUATION.json` as a step after the merge. Carry: R12-OBJECTIVE-THRESHOLDS

## Not run

- `check_scopes.py --round 12` was stopped at 55 s on a loaded machine without a result.
- The self-tests of `plan_audit.py`, `round_metrics.py` and `regret_oracle.py`, `tests/entities.py` and the full gate: not run. pending-ci: gate

RESULT threshold_values_changed=4
RESULT other_values_changed=0
