Fix review: merge 60257e5051c01dcb1b026cf63aa7cba0be44a453

pending-ci: gate

A delta from 453644b5877d, which I gave merge (`probe/pre-4845-453644b5-local`). That verdict stands for the change itself. Nothing blocks on code, tests or harness.

**Merge after #4843, #4907 and #4855.** It holds #4843 at 08e01e51082a, #4907 at f57c26031647 and #4855 at 3333c94416fe, each on its own verdict.

## The delta: two merges, no other commit

- 741a5378f0 merges #4855's stacked head. One file is resolved by hand, `tests/features_inputs.py`: #4855's section stands where this side had only a blank line, and both sides are whole. No top-level name is set by both sections, and none is lost.
- 60257e5051 merges #4843's new head, which adds three closure entries. Only `tests/closures.json` needed the ledger driver.

This pull request's own patch, measured against the layers below it before and after, is the same in 81 files. In `coordinator.py` and `tests/features_inputs.py` only the surrounding lines moved: the added and removed lines are identical. The budget file is measured instead.

## Checked for a clash git cannot see

- #4855 changes the parameters of ten functions and removes one constant, `DHW_INLET_MAX_AGE_MINUTES`. No line this pull request adds names any of them, and no line #4855 adds names a function whose parameters this pull request changes.
- Every module of the integration imports at this head. `tests/features_inputs.py` passed 216 of 216 for the author at 741a5378f0, whose tree differs from this head only in closure records; I did not rerun it.

## Measured at this head

- All 21 structure budgets, by `tests/structure.py`'s own `measure()`: each equals its recorded value.
- Dimension D5's seat units are green at this head for the author; at 9b4ee1c904, the top of the stack the same `scopes.json` stands. I did not finish that check here.
- At this head P1 reads 75 of 75 and P7 31 of 31. Every other class was counted at the top of the stack, 9b4ee1c904, whose tree holds this one: none is above its record. `P2` alone ran out of time there on a loaded machine; it read 33 of 33 before this delta, and the cloud test owes it.

Not run at this head by me: `tests/structure.py`'s self-checks, the feature suites, `tests/entities.py`, `tests/validate.py`, `tests/stress.py`, the closure derivation, the mutants and the gate. The cloud test owes them.

## Notes

- Note: the notes of the earlier verdicts stand unchanged. Carry: dismissed: already carried by the verdict on 453644b5877d
- Note: `tools/audit/classes/n_staleness.py` still names `DHW_INLET_MAX_AGE_MINUTES`, which #4855 removed. The entry is unused and the count is right without it. Carry: #4855
