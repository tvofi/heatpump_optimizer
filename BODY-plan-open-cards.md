`plan_audit.py` refuses when `check_scopes.py --open-cards` ends with an error, but nothing noticed if that refusal was lost. The self-test now runs the real `open_cards` over a planted tree whose `check_scopes.py` fails. Part of #4628; no code outside the self-test changes.

## Head

`72da46eab1b6afc45013520a013d051f6c848f00`

## Mutation proof

With `raise SystemExit(` replaced by `str(` in the refusal of `open_cards` in `tools/audit/seat/plan_audit.py`, the self-test ends with exit code 1 and one named failure:

```
  FAIL open_cards refuses when check_scopes.py --open-cards ends with an error ({'C1'}, '')
```

## Null control

The same mutant at the base commit leaves the self-test green, which is the defect. At this head, unmutated, the self-test is green, and its own control reads the cards on exit codes 0 and 1, which are no error.

## Figures

`python3 tools/audit/seat/plan_audit.py --self-test`

## Red checks

none

## Forward-carry

`tools/audit/seat/plan_audit.py`: the refusals for `score.py --diff`, `replan.py` and a failed measurement have no live control at this head, and the new check does not pin the arguments `open_cards` passes. Carry: #4628

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
