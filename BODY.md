`plan_audit.py --self-test` stayed green with `_replan`'s exit-code refusal removed. It now drives the real `_replan` against a planted `replan.py` that writes a projection and then exits 3, and fails by name when the refusal is gone.

Closes #4628

## Head

`36e295212927b0a1c3949ef646347514a336ccab`

## Mutation proof

`raise SystemExit(f"replan.py refused` changed to `str(f"replan.py refused` in `tools/audit/seat/plan_audit.py`, then `--self-test` exits 1 with:

```
  FAIL _replan refuses when replan.py ends with an error ''
```

## Null control

At base `112bd310b5b679d64438fc0fd9a51d33cde693bb` the same mutant leaves `--self-test` green (`trial.py check`, arm `mutant-at-base`).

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
