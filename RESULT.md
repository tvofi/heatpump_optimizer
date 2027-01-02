partial
Not done: whole suites, `tests/closures.json` Linux re-recording, `tests/structure.py` budget check (especially `room_actuation.py` size), `tests/room_plant.py` closed-loop multi-weather 30 min runs, `mypy`, golden null control, and joins onto fixed `R13-SEAM-STEP-PASS`, `R13-POWER-LOOP`, `R13-TIMED-WISH`, and `R13-THERMOSTAT` (all three deps currently hold `request-changes` reviews on origin).
Branch: `refs/heads/handoff-wip/r13-nzone-actuation-agy` at `bcdf00ff4bf32df0207ebc083808d4ea7e0bff53`.
Base merge: `76aa64d25a884e64b6903db01aa4c22a9f93fd27` (`2f84075bd919` + `d54587cec616`).
Part 1: `ca061cca92144682089f04bc925f4ebbec1f45e5` — core thermostat dispatch, limits, POC 1-9, hold-ledger family, Point 2 carry, seams (`logs/part1.log`, rc 0, 31/31).
Part 2: `5a97863396e92e9329079b59b421187cc6323639` — zero-zone bit-identical null control and reader isolation (`logs/part2.log`, rc 0, 42/42).
Part 3: `bcdf00ff4bf32df0207ebc083808d4ea7e0bff53` — restart, clock, short-forecast, and silent-sensor guards (`logs/part3.log`, rc 0, 53/53).
Command (each commit): `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/nzone_actuation_checks.py` (rc 0 on all 3).
Stub seam: `ThermostatWishSeam` / `NoWishSeam` keeps `R13-THERMOSTAT` and `R13-TIMED-WISH` decoupled; `power_loop_active` keeps `R13-POWER-LOOP` decoupled.
Bug found and fixed while testing Part 1: R1 echo window originally used inclusive bounds around `before`, misclassifying an owed reading still at `before` as `ours`; tightened to strict interior and gated on `not standing.kept`.
Author: `hpo-fixer <70032254+tvofi@users.noreply.github.com>`.
