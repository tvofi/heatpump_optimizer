# D17-s3-02: a heating block lets the room fall to 15.25 degrees

A heating block ends at the floor the README names: the house's lowest comfort temperature less economy's 1.5 degrees, never under 15, from `zone_solver.widened_floor`, on the band before it was widened.

## Ran

- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s3/h_findings.py F2` (harness on `refs/heads/handoff/audit-r13-find-B13`): `f2_release_below_economy_floor` 2.25 K on main, -0.25 K with the patch, that is a quarter of a degree above the floor.
- `tests/block_duty.py` 286 and `tests/boost_duration.py` 75: pass, so neither sees the change.
- `tests/features_actuation.py`: **two checks fail**, on main none. Both expect the old 15 degrees: "R11-D12-no-indoor-house" (the cold rails read a stand-in house as unknown) and "R11-D12-no-indoor-learners x resume margins". Read each before changing it: what they protect, that a house without an indoor sensor is never read as a room at the floor, has to stay.

## Left for the fixer

The imports inside the function are for the prototype only. The second zone: today one room is read. README.md and docs/dashboard-card.md already say the economy floor.

## Base and use

Made on main `080843615d9`. Apply with `git apply -p0 PATCH.diff`. It is a prototype: it was written to measure, it has no new test and no review. The fixer writes the failing test first and owns the final form.

Not run for any of the five: `tests/features.py`, the full suite, `tests/structure.py` and the budgets, closures, mutation, hassfest, a real Home Assistant.
