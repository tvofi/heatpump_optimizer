Fix review: merge 2206bc3650eb929d9d352888f3404fdcf182825e

pending-ci: gate

Cheaper peak-charge bisection for batch B. The verdict on ff18f69f (this group's earlier head, commit 2b7e302a) carries over. Read since then: one commit, `tests/guard_pins.py` and three deleted mutation records. Production is byte for byte the same, so everything measured there holds: every peak charge of the 8 stress and 5 golden scenarios that ask for one, and of 13,500 made-up tables, is the same to the bit as at the base.

- **The missing test is in.** `_mts_pin_bisection_reads` now has a row whose root lies under the first row's bracket and one whose root lies over it. The fault it missed, the lower end taken without its check, turns it red now. Seven of the eight faults I planted are caught; the eighth changes nothing, as a stopped row stops again (ev/planted.txt).
- **The three deleted records** belong to lines this branch rewrote or indented anew: the clip and the return of `_logistic_weights`, and the early stop of the batched bisection, which was recorded as equivalent. The new lines need their own records in batch D's proof run. Carry: R12-NZONE-SOLVER
- **The time claim is still not shown.** On my machine this scenario's solve gets about 6 to 8 % cheaper, and the changed function never took more than about a fifth of it. The body owes the cloud's reading before 53 to 58 % is written anywhere. Carry: R12-NZONE-SOLVER

Not run: `tests/guard_pins.py` as a script, `tests/stress.py`, the golden comparison, `tests/features.py`, `tests/entities.py`, `tests/structure.py`, the mutants.
