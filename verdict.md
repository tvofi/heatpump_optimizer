Fix review: merge 0cef5d1fad7bce355aee96e1306a54a9d80546cc

Round 3, a delta review over d7bd2488e2c120f28673ec6a77ea4eaccef149d7 (merge verdict on refs/heads/probe/pre-4842-d7bd2488). The new head merges the batch below (b570a55da7) into d7bd2488. No block on code, tests or harness.

RESULT own patch, old head against its merge base and new head against the batch below: 108 files on both sides, no line differs.

## The resolution

- `tests/entities.py`: both groups of registry rows are kept, with the same text, in a new order.
- `tests/wood_advisor.py`: both groups of checks are kept, with the same text. 37 checks pass, the 33 of the old head plus the 4 from below.
- `wood_fuel._scan_wood_night`, merged by git: it has this PR's `raw_heat_prices` and the batch's UTC comparisons, and I read them as independent. A None price read as free heat is still killed by two named `R12-WOOD-NIGHT-1` checks (`ev/mutdelta.txt`). Null: 20000 seeded all-finite plans give the digest `b928230149b8658bdcff77fc85fb42c4a7248698` on main, on the batch below and on this head, the value round 2 recorded (`ev/night_null.txt`).

## Findings

- Prior finding, unchanged and not introduced here: the display unit in `scenario_offer._extract_series`. Carry: #4732
- Outside this PR's diff: putting the wood-night window back on local wall time survives `tests/wood_advisor.py`. That line comes from the batch below (#4808). Carry: dismissed: not this pull request's line, and #4808 has its own review

## Runs on this head

- `tests/manual_plan.py`: ALL 174 manual plan checks PASSED
- `tests/wood_advisor.py`: ALL 37 wood-advisor checks PASSED
- `tests/structure.py`: STRUCTURE RATCHET PASSED
- `tests/features_model.py`: ALL 347 FEATURE CHECKS (MODEL SEAM) PASSED
- `tests/block_duty.py`: ALL 283 BLOCK DUTY CHECKS PASSED
- `tests/features_inputs.py`: ALL 177 FEATURE CHECKS (inputs) PASSED
- `tests/typing_ruler.py`: ALL 12 typing-ruler source checks PASSED
- `tests/features_surface.py`: ALL 863 FEATURE CHECKS (surface) PASSED
- `tests/finite_boundary.py`: ALL 140 FINITE BOUNDARY CHECKS PASSED
- `tests/config_flow_steps.py`: ALL 1048 checks PASSED
- `tests/guard_pins.py`: ALL 636 GUARD PIN CHECKS PASSED
- `tests/entities.py`: ALL 3271 ENTITY CHECKS PASSED
- `env_drift.py --all` against the batch below: no unclaimed drift, no stale fixture, 57 scenarios (Haswell kernel).
- `VERSION`, the manifest version and the notes are untouched, and `git merge-tree` against origin/main 6502411cdb is clean.

## Not settled when this was written

- pending-ci: gate. No CI run exists for this stacked head. At d7bd2488 the last `gate` was queued; an earlier one had failed only because other runs were still being judged.
- Not re-run: round 2's mutants outside `_scan_wood_night` and the finders' harnesses, because the PR's own diff is the same line for line.
