Fix review: merge 0869de2783bab260ac8f5e53090296f22b427fad

pending-ci: gate

A delta from 1a24eebb8e2a, which I gave merge (`probe/pre-4880-1a24eebb-local`). That verdict stands for the change itself. Nothing blocks on code, tests or harness.

**Merge after #4843, #4907, #4855 and #4845.** It holds #4845 at 60257e5051c0 and with it the three below.

## The delta: one merge, no other commit

- 0869de2783 merges #4845's new head. No file is resolved by hand; the ledger driver merged the closures, the budgets and one recorded run time.

This pull request's own patch, measured against the layers below it before and after, is the same in 31 files. The 32nd is the budget file, which is measured instead.

## Checked for a clash git cannot see

- #4855 changes the parameters of ten functions and removes one constant, `DHW_INLET_MAX_AGE_MINUTES`. No line this pull request adds names any of them, and no line #4855 adds names a function whose parameters this pull request changes.
- Every module of the integration imports at this head.

## Measured at this head

- Structure budgets: `tests/structure.py` is green at this head for the author; I did not repeat it.
- Dimension D5's seat units are green at this head for the author; at 9b4ee1c904, the top of the stack the same `scopes.json` stands. I did not finish that check here.
- At this head P1 reads 75 of 75 and P7 31 of 31. Every other class was counted at the top of the stack, 9b4ee1c904, whose tree holds this one: none is above its record. `P2` alone ran out of time there on a loaded machine; it read 33 of 33 before this delta, and the cloud test owes it.

Not run at this head by me: `tests/structure.py`'s self-checks, the feature suites, `tests/entities.py`, `tests/validate.py`, `tests/stress.py`, the closure derivation, the mutants and the gate. The cloud test owes them.

## Notes

- Note: the notes of the earlier verdicts stand unchanged. Carry: dismissed: already carried by the verdict on 1a24eebb8e2a
