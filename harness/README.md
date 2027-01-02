Scripts beside `design.md`; run from a checkout's root with `PYTHONPATH=tests/hastub:tests:custom_components:<this folder>`.

- `month.py` (`month.txt`, `summary.py`; `events.txt`, `restart.txt`, `pump.txt`, `leaky.txt`): a month without a solve, 16 kinds of house (`kinds.py`, from R13-SEAM-OBJECTIVE).
- `independent.py` (`independent.txt`, `independent_cop.txt`): the same in `tests/house_plant.py`'s house.
- `cycle_loop.py` (`cycle/`): the whole update cycle with its solver; main's tree for `main-*`, the prototype's for `carried-*`. From the live review, with a thermostat twin for the independent house. Where a `carried-*` file has no CARRIED line, its truth is the paired `main-*` run's stated saving less its error: both pay the same bill. In `carried-mild-house-room-2-0.txt` the truth is the model's house, not the twin: use the `main-*` file.
- `saving_house.py`: the step as these scripts use it; the product shape is on `design/r13-saving-house-wip`. `cost.py` runs in that tree.
