Fix review: merge b570a55da75661b9d9bc6a610a07a7251110a6a1

Round 3, a delta review over 28cae1ef670763ce53caef43dd3ec921cc6ff36d (merge verdict on refs/heads/probe/pre-4857-28cae1ef). The new head merges the batch below (d1924d8eb4) into 353959a2278ff5e0f3d51c3452cc728888b84483. No block on code, tests or harness.

RESULT own patch, old head against its merge base and new head against the batch below: 98 files on both sides. Only `tests/features_model.py` (two separator lines) and `tests/structure_budgets.json` (offsets, the deltas are the same) differ.

## The resolution

- `manual_plan.py`: the import lines are the union of both sides. Every name is used: an AST pass finds no import unused here that main does not already have. Dropping `comparable_ts` from the line is killed by `tests/manual_plan.py` with a NameError.
- `tests/manual_plan.py` and `tests/features_model.py`: both sides' checks are kept, and the moved block is the same text.
- `tests/structure_budgets.json`: merged by driver. `tests/structure.py` passes on the finished tree.
- The actuator rule still bites on the merged tree: `_planned_duty` returning `both` instead of `manual_plan.fixed_duty` is killed by three named `fixed_mode_manual_pins` checks (`ev/mutdelta.txt`).

## Prior findings

- Still open, unchanged: the local-time conversion of the return instant in `away.comfort_lookup` is unpinned. The delta does not touch it. Carry: R12-SEAM-solver-dhw-legs
- Still open, unchanged: `supply_hold.tank_reason` and `boost._dhw_floor` compare a combi store with the raw tap minimum. Both predate this PR. Carry: R12-SEAM-actuation-lifecycle
- The three notes of round 2 (carry-missing for the between-cycles pin limit, class-rule, stale-figure) are about the body, which the merge does not change. They stand as notes.

## Runs on this head

- `tests/wood_advisor.py`: ALL 32 wood-advisor checks PASSED
- `tests/manual_plan.py`: ALL 174 manual plan checks PASSED
- `tests/block_duty.py`: ALL 283 BLOCK DUTY CHECKS PASSED
- `tests/structure.py`: STRUCTURE RATCHET PASSED
- `tests/features_inputs.py`: ALL 176 FEATURE CHECKS (inputs) PASSED
- `tests/features_model.py`: ALL 345 FEATURE CHECKS (MODEL SEAM) PASSED
- `tests/typing_ruler.py`: ALL 12 typing-ruler source checks PASSED
- `tests/features_surface.py`: ALL 856 FEATURE CHECKS (surface) PASSED
- `tests/finite_boundary.py`: ALL 138 FINITE BOUNDARY CHECKS PASSED
- `tests/config_flow_steps.py`: ALL 1048 checks PASSED
- `tests/guard_pins.py`: ALL 636 GUARD PIN CHECKS PASSED
- `tests/features_actuation.py`: ALL 208 FEATURE CHECKS (ACTUATION SEAM) PASSED
- `tests/entities.py`: ALL 3269 ENTITY CHECKS PASSED
- `env_drift.py --all` against the batch below: no unclaimed drift, no stale fixture, 57 scenarios (Haswell kernel).
- `VERSION`, the manifest version and the notes are untouched, and `git merge-tree` against origin/main 6502411cdb is clean.

## Not settled when this was written

- pending-ci: gate. No CI run exists for this stacked head, and at 353959a2 the CodeQL, `tests / mutation`, `governance / env-matrix` and `governance / instrument-self-tests` runs had no conclusion when read. The owed re-runs of round 2 stay owed.
- Not re-run: round 1's production mutants and the finders' harnesses, because the PR's own production diff is the same.
