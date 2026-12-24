Fix review: merge 0437a8e4b41f43930f3579ec0a1f9dbbdd0ef058

bus-nonce: 16f5daf40ad0fbaa2faa09d9611bd83a

pending-ci: gate

A delta from 60257e5051c0, which I gave merge (`probe/pre-4845-60257e50-local`), itself a delta from 453644b5877d. Those verdicts stand for the change itself. Nothing blocks on code, tests or harness.

**This head lands three pull requests.** Main already holds #4843. This head brings in #4907 at f57c26031647 and #4855 at 3333c94416fe, which are their live heads, each on its own verdict.

## The delta: three merges, no other commit

- 741a5378f0 merges #4855's stacked head. One file is resolved by hand, `tests/features_inputs.py`: #4855's section stands where this side had only a blank line, and both sides are whole. No top-level name is set by both sections, and none is lost.
- 60257e5051 merges #4843's new head, which adds three closure entries. Only `tests/closures.json` needed the ledger driver.
- 0437a8e4b4 merges main 29be5a7849, which is on main. No line is resolved by hand; the ledger driver merged `tests/closures.json` and gave this branch's file back unchanged. Over 60257e5051 the tree gains 11 delivery rows and 10 files under `tools/audit/seat/`, and nothing else: no production, test, budget or configuration file differs.

This pull request's own patch, measured at 60257e5051 against the layers below it before and after, is the same in 81 files. In `coordinator.py` and `tests/features_inputs.py` only the surrounding lines moved: the added and removed lines are identical. The budget file is measured instead.

## Checked for a clash git cannot see

- #4855 changes the parameters of ten functions and removes one constant, `DHW_INLET_MAX_AGE_MINUTES`. No line this pull request adds names any of them, and no line #4855 adds names a function whose parameters this pull request changes.
- Every module of the integration imports. `tests/features_inputs.py` passed 216 of 216 for the author at 741a5378f0, whose tree differs from 60257e5051 only in closure records; I did not rerun it.

## Measured at 60257e5051, whose production code, tests and budgets are this head's

- All 21 structure budgets, by `tests/structure.py`'s own `measure()`: each equals its recorded value.
- Dimension D5's seat units are green at 60257e5051 for the author. The files main adds were not counted again here.
- P1 reads 75 of 75, `P2` 33 of 33 and P7 31 of 31. Every other class was counted at the top of the stack, 9b4ee1c904, whose tree holds this one: none is above its record.

Not run at this head by me: `tests/structure.py`'s self-checks, the feature suites, `tests/entities.py`, `tests/validate.py`, `tests/stress.py`, the closure derivation, the mutants and the gate. The cloud test owes them.

## Notes

- Note: the notes of the earlier verdicts stand unchanged. Carry: dismissed: already carried by the verdicts on 453644b5877d and 60257e5051c0
- Note: `tools/audit/classes/n_staleness.py` still names `DHW_INLET_MAX_AGE_MINUTES`, which #4855 removed. The entry is unused and the count is right without it. Carry: dismissed: an unused table entry with no effect on any count
