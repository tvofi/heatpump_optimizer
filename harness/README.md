Scripts beside `design.md`; run from the prototype's tree (`design/r13-saving-house-wip`) with `PYTHONPATH=tests/hastub:tests:custom_components:<this folder>`.

Third round, on the last prototype:
- `run_all.sh <this folder> <output folder>`: every row of the note. The rows ran on 0229e10210; after it one line moved into a function of its own and comments changed. The 19 rows of `opens`, `airing` and `nights` were repeated on the last commit and are equal to the digit.
- `test_airing.py` (`airing.txt`): fails first on round 2's prototype (851de85b61), by 67 and 66. `test_guard.py` (`guard.txt`): the fault in the step, and the rain. `test_second_source.py` (`second_source.txt`).
- `houses.py` (`houses.txt`, `solver.txt`): the second reviewer's `rev2.py` with more houses, and every rule on the same house. "none stated" is the month row's own; the figure is what it would have said. `limit.txt`: the share of rule 4 at a fifth, a quarter and a third.
- `reviewer.py` (`reviewer.txt`): the first reviewer's `rev.py`, its snapshot carrying the valve target and the source. NONE STATED: rule 7.
- `month.py` (`month.txt`, `summary.txt`; `events.txt`, `restart.txt` over 15 days, `pump.txt`): a month without a solve, 16 kinds of house (`kinds.py`, from R13-SEAM-OBJECTIVE). It does not pass the ledger, so rule 7 is not in it.
- `combi.py`, `independent.py`, `cost.py` and their outputs; `cycle_loop.py` (`cycle/round3-*`): the whole update cycle with its solver.

Kept from before: `arms.py` (`rules.txt`) runs on round 2's prototype only; `cycle/round2-gas*-old` and `cycle/carried-*` ran on round 1's, `cycle/main-*` on main; `leaky.txt`.
