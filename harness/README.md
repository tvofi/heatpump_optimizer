Scripts beside `design.md`; run from the prototype's tree (`design/r13-saving-house-wip`) with `PYTHONPATH=tests/hastub:tests:custom_components:<this folder>`.

Second round, on the prototype's own step (`saving_house.py` here only calls it):
- `test_second_source.py` (`second_source.txt`: this prototype, then round 1's): the test that fails first, one zone and two.
- `arms.py` (`rules.txt`): every rule for the surprise side by side in the reviewer's house. `big30` is rule 4, `speed10r1` rules 4 and 5, `even10` the day's mean, `learn1` the slope on warmth.
- `reviewer.py` (`reviewer.txt`): the reviewer's `rev.py`, its snapshot carrying the valve target and the source, with sets for gas, valve and the solver (`KINDS=<this folder>`).
- `combi.py` (`combi.txt`): a combi store with taps and charge.
- `month.py` (`month.txt`, `summary.txt`; `events.txt`, `restart.txt`, `pump.txt`): a month without a solve, 16 kinds of house (`kinds.py`, from R13-SEAM-OBJECTIVE). `pump.txt` is 30 days now, 15 before.
- `independent.py` (`independent.txt`, `independent_cop.txt`): the same in `tests/house_plant.py`'s house.
- `cycle_loop.py` (`cycle/round2-*`): the whole update cycle with its solver, a boiler with `gas=PRICE`, its entity unread with `unread=N`. `round2-gas*-old` ran in round 1's prototype. The step was split into functions while these ran; `reviewer.txt`, `combi.txt` and the test read the same before and after.
- `cost.py` (`cost.txt`).

First round, kept for the rows of today's booking: `cycle/main-*` (main's tree), `cycle/carried-*` (round 1's prototype), `leaky.txt`.
