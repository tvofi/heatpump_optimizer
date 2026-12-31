`plan_audit.py` refuses when a measurement in a work tree ends with an error, but nothing noticed if that refusal was lost. The self-test now drives the real `_py` with a child that fails and compares the whole refusal message. Part of #4628; no code outside the self-test changes.

## Head

`ca865dca679ac094a4cd39e5b961879befc0b66f`

## Mutation proof

With `raise SystemExit(` replaced by `str(` in the refusal of `_py` in `tools/audit/seat/plan_audit.py`, the self-test ends with exit code 1 and one named failure:

```
  FAIL a measurement that ends with an error is refused with its tree and stderr ''
```

## Null control

The same mutant at the base commit leaves the self-test green, which is the defect. At this head, unmutated, the self-test is green.

## Figures

`python3 tools/audit/seat/plan_audit.py --self-test`

## Red checks

none

## Forward-carry

`tools/audit/seat/plan_audit.py`: the refusals for `score.py --diff`, `replan.py` and `check_scopes.py --open-cards` have no live control at this head. The new check drives exit status 1 only, so a refusal narrowed to positive statuses would pass it. Carry: #4628

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
