Fix review: merge 23c22b5d99e97b1c280d581b64eeede94b135b33

pending-ci: gate

A delta from a9550790016d, which I gave merge (`probe/pre-learners-admission-f-a9550790-local`); that verdict stands. One commit on top changes two rows of `tests/structure_budgets.json`: `module_excess_loc` goes down from 21328 to 21291, and `recorded_at` names main b3809bfe1ab7, which this head holds. I counted the lines past 2000 per module myself and got the same 21291. No production line, test or text changes. Nothing blocks on code, tests or harness.

The author reports that `tests/structure.py` found no violation at a9550790016d, only this one improvement not recorded.

## Not run by me

`tests/structure.py`, the whole of any test script, `tests/class_ratchet.py`, `tests/entities.py`, the closures, the mutants and the gate.
