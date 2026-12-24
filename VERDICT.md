Fix review: merge b333f8f2d1e4fb6d4f699d9b21f33f243baddfad

bus-nonce: e9ec55ba13bcc2b7d0fa34427e856eb7

pending-ci: gate

A delta from d7d852bfa712, which I gave merge (`probe/pre-4879-d7d852bf-local`). That verdict stands for the change itself. Nothing blocks on code, tests or harness.

**Merge after #4843, #4907, #4855, #4845 and #4880.** It holds #4880 at 0869de2783ba and with it the four below. This head lands inside c93e03691396, which holds it unchanged.

## The delta: one merge, no other commit

- b333f8f2d1 merges #4880's new head. No file is resolved by hand; the ledger driver merged the closures and the budgets.

This pull request's own patch, measured against the layer below it before and after, is the same in 61 files. The 62nd is the budget file, which is measured instead.

## Checked for a clash git cannot see

- #4855 changes the parameters of ten functions and removes one constant, `DHW_INLET_MAX_AGE_MINUTES`. No line this pull request adds names any of them, and no line #4855 adds names a function whose parameters this pull request changes.
- Every module of the integration imports at this head.

## Measured at this head

- All 21 structure budgets, by `tests/structure.py`'s own `measure()`: each equals its recorded value.
- `tools/audit/check_scopes.py`'s check on dimension D5 passes: seat s2 holds 4160 units, cap 4500.
- At this head P1 reads 75 of 75, `P2` 33 of 33 and P7 31 of 31. Every other class was counted at the top of the stack, 9b4ee1c904, whose tree holds this one: none is above its record.

Not run at this head by me: `tests/structure.py`'s self-checks, the feature suites, `tests/entities.py`, `tests/validate.py`, `tests/stress.py`, the closure derivation, the mutants and the gate. The cloud test owes them.

## Notes

- Note: the notes of the earlier verdicts stand unchanged. Carry: dismissed: already carried by the verdict on d7d852bfa712
