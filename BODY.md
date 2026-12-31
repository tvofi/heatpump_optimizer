The `plan_audit.py` self-test now drives `run_end_to_end` with a failed `score.py --diff`, so removing that refusal fails a named check. Before this, the self-test stayed green without the guard. Part of #4628.

## Head

`d4e1ce6db9209a99c2399186383cd4048c9bb8d0`, on base `112bd310b5b679d64438fc0fd9a51d33cde693bb`.

## Mutation proof

The change only adds lines, so the mutant was applied by hand: in `tools/audit/seat/plan_audit.py`, `raise SystemExit(f"score.py --diff refused` became `str(f"score.py --diff refused`. `python3 tools/audit/seat/plan_audit.py --self-test` then exits 1:

```
  FAIL run_end_to_end refuses a failed score.py --diff
plan_audit self-test: 116 checks, 1 failed
```

Unmutated: `plan_audit self-test: 116 checks, 0 failed`.

## Null control

At the base, the same mutant leaves the self-test green: 115 checks, 0 failed (`trial.py plant plan-score-diff` reads `LIVE`).

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
