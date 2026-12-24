Fix review: merge b333f8f2d1e4fb6d4f699d9b21f33f243baddfad

pending-ci: gate

A delta from d7d852bfa712, which I gave merge (`probe/pre-4879-d7d852bf-local`). That verdict stands for the change itself. Nothing blocks on code, tests or harness.

**Merge after #4843, #4907, #4855, #4845 and #4880.** It holds #4880 at 0869de2783ba and with it the four below.

## The delta: one merge, no other commit

- b333f8f2d1 merges #4880's new head. No file is resolved by hand; the ledger driver merged the closures and the budgets.

This pull request's own patch, measured against the layer below it before and after, is the same in 61 files. The 62nd is the budget file, which is measured instead.

## Checked for a clash git cannot see

- #4855 changes the parameters of ten functions and removes one constant, `DHW_INLET_MAX_AGE_MINUTES`. No line this pull request adds names any of them, and no line #4855 adds names a function whose parameters this pull request changes.
- Every module of the integration imports at this head.

## Measured at this head

- Structure budgets: `tests/structure.py` is green at this head for the author; I did not repeat it.
- Dimension D5's seat units are green at this head for the author; at 9b4ee1c904, the top of the stack the same `scopes.json` stands. I did not finish that check here.
- At this head P1 reads 75 of 75 and P7 31 of 31. Every other class was counted at the top of the stack, 9b4ee1c904, whose tree holds this one: none is above its record. `P2` alone ran out of time there on a loaded machine; it read 33 of 33 before this delta, and the cloud test owes it.

Not run at this head by me: `tests/structure.py`'s self-checks, the feature suites, `tests/entities.py`, `tests/validate.py`, `tests/stress.py`, the closure derivation, the mutants and the gate. The cloud test owes them.

## Notes

- Note: the notes of the earlier verdicts stand unchanged. Carry: dismissed: already carried by the verdict on d7d852bfa712
