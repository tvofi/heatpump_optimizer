Solver leftovers of removal group P09 (audit/r12-special-cases-judge b752a0e032): 125 production lines deleted, 28 added. Two items of the group stay, because the owner's no-setup-worse rule reads them as worse without them.

| item | what it was | outcome |
|---|---|---|
| M03 | descents on a batch with the supply ceiling lifted, run again under the law where one ends on refused heat (`_Descents`) | removed, with `lockstep.run_in_order`, `_turned` and `evaluations_in_order`, which served only it. The starts now share batches from the first |
| M05b | up to three re-solves around heating no leg serves | one, then what is left is cleared |
| M11 | the buffer-cap repair's own fallback for a plan without hot water | one level for both, padded by the existing `_padded_nonneg`; no test of the hot water. `_with_buffer_exo` is untouched (R12-OWNER-COMBI-LAYERED) |
| M22 | the wood tank's limit in the plan's own draws | removed; the walk keeps it (`apply_dhw_coil`) |
| C-COP, C-YIELD | the COP column store and the zero sleep | removed |
| M15 | `"buffer" in caps` | already gone at the base |
| **M08** | headroom through the part-load derate | **stays**, see below |
| **M01** | every descent's end is a candidate where a start costs | **stays**, see below |

No rule, constant, threshold or flag is added. `run_once` is untouched. No file of R12-ONE-ENGINE-P1 is touched.

**M08 stays.** Removed, 7 of 24 part-load rows cost more than both twice the standard error and the draws' standard deviation (12 price draws): worst `winter_two_zone_dhw` at derate 0.45, +0.46 % in 12 of 12 draws; `winter_two_zone_dhw` with legs at 0.15, +0.12 % with no hot water gained. In other rows it ends a short miss of hot water at the same time (breach 1611 to 0 at derate 0.45). It would also undo finding D2-s2-05, whose checks turn red. decision: orchestrator, whether the hot water it gains outweighs the bill.

**M01 stays.** Removed, the plan's own objective moves within the draws on all 86 rows tried. In the followed plant two of 39 rows are worse beyond the draws' spread in 8 of 8 draws, with a house that loses 10 % more than planned: `wear3_one_shoulder` +2.98 (one more start, spread 0.01) and `wear1_one_cold` +0.13 (spread 0.04). The mean over the rows is +0.01. The verdict on P08 blocks a group for one such row.

**Combination matrix.** What a removal can reach, and the row that drives it, old tree against new:

| axis | rows | result |
|---|---|---|
| one zone, two floors, with and without hot water, buffer, valve store, wood coil and wood tank, combi store, supply ceiling 35 to 55 C, derate, tariff, legs, clamped floor | 126 rows of the audit's `bench5.py`, two draws | every plan and figure equal; 5 rows make 1 to 2 descents more or fewer |
| zone groups, 2 to 8 zones, slab beside radiators, small tank | 32 rows of `r12_simplify_p08.py` | equal |
| a priced start: clamped, wear 1 and wear 3, one zone and two floors, with and without a valve store, three weathers | 39 rows of `r12_simplify_p09.py`, followed for a day, planned loss and 10 % more, 3 draws | 35 equal; four direct one-zone rows move, none beyond its spread, mean change -0.11 and -0.04. Those four at 8 draws: -0.31 |
| two floors followed, start not priced | 18 values at each loss | equal |
| wood tank at the form's smallest, 50 L | 15 solves | equal |
| the D12 covering array (`tests/generality_matrix.py --all`) | 81 solves of its rows and combi plants | equal; the script reports the same 28 combi failures on both trees |
| one-speed pump, actuators, cooling, room sources, sensors, tariffs | none: no removed line reads them; the plan they get is the one above | as today |

Null control: the three `free_two_*` rows price no start and are equal in every arm above, the removals of M01 included; all 57 golden fixtures equal the base's.

## Head

45e02aa3495d45016b1629143de6ec5054f490c8

Base 9e7ba119bd0eb19b2b76ecc0c2dbc0693f69d901, the head of `handoff/r12-simplify-p08`. Its review blocks that head (setup-worse, class-open); no repair was on the ref when this was handed off, so none is merged. This branch cannot merge before P08 does.

## Mutation proof

`mutant_run.py --probe`:

- PROOF custom_components/heatpump_optimizer/duty_legs.py:428 RETURN_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
- PROOF custom_components/heatpump_optimizer/dhw_planner.py:865 CONST_SWAP: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit

Killed by hand-driven probes over `tests/guard_pins.py` and `tests/features_surface.py`: `duty_legs.py` 425 GUARD_OFF, 427 CONST_SWAP and STMT_DEL; `optimizer.py` 1681 RETURN_DEL, 1684 CONST_SWAP, 1692 and 1693 STMT_DEL, 5231 STMT_DEL, 5604 LINE_REVERT. Three sites are pinned in the ledger (`serve_solved` twice, `_multi_start_minimize.descend`), recorded by `mutation_table.py --pin-killed`.

## Null control

Above, under the matrix. In `tests/features_plan.py`, starts run side by side and one after the other ship the same plan on as many evaluations; `served_heating`'s null, a served plan, is returned as it came with no re-solve.

## Figures

- `python3 dev/audit/harnesses/r12_simplify_p09.py --tree <base> --loop 1.1 --seeds 0,1,2` and the same without `--tree`: the followed rows; `--loop 1.0` for the planned loss; `--seeds 0,1,2,3,4,5,6,7` for the eight-draw rows. For M01's figures `_committed_ends` was taken down to `res.x`.
- `python3 dev/audit/harnesses/r12_simplify_p08.py --tree <base> --rows cut,mixed,floors,small_tank --seeds 0`: the zone rows; `--rows floors --loop 1.1` the followed ones.
- `bench5.py` (audit/r12-special-cases-a1 47dd676827) with its `lp_unmapped` and `winner_only` arms, rows added at derates 0.15 and 0.45 and with the levels clamped: M08 and M01.
- Branched solves: 30 to 53 descents at the base, never more here, one 48 to 45. The verdict's 37 is not met by the base either, since P08's continuation adds runs. Carry: dismissed: a bound older than P08's continuation
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all origin/main`: no unclaimed drift, no stale fixture. No claim is added.
- Architecture score: the instrument at this tree does not end on `hub_solve_writes`, on the base alike (over 7 GB). With the copy at bf4db539 that metric reads 0 on both; the other metrics, read with main's copy, are equal on both. dS +0.0000 NULL.
- `python3 tests/structure.py`: `class_excess_loc` and `module_excess_loc` fall and are recorded.

## Red checks

`body_push.sh` refuses this head, so this body stands on `handoff-wip/r12-simplify-p09-body`, as P08's does. Its predictor reads the branch against main: 13 reds, all from the base, which has 41. They are the conflict named below, `published_plan.py` missing from five closures, and mutation records without a site in `thermal_model.py` and `pump_schedule.py`. Against the base (`python3 tools/pr/ci_predict.py --base 9e7ba119bd`) none is predicted.

No pull request exists and no red history was read. `tests/entities.py` has four failures here, the same four on the base: the unpinned-site total over its cap (equal on both), and three of the confounded-learner census, whose list names lines the base moved. It ends only with a newer copy of the architecture score, as above. `check_scopes.py` refuses D5 s10, 4522 units at the base and 4519 here. The conflict with main in `tests/features_cycle.py` and `tests/features_frozen_budgets.json` is the base's too. 28 mutation records in the touched files named lines that earlier commits removed; they are deleted.

Tests that pinned a removed rule and changed with it: `features_model.py` (the lifted descents, the yields, the coil credit on an empty wood tank), `features_plan.py` (the COP memo, the turn-taking, one re-solve, the coil credit at a one-hour step no install plans at), `features_surface.py` (the COP column, one re-solve), `guard_pins.py` (the law of the first refused end). In `features.py` two result doubles gain the hot-water field and the scalar-call check counts per thread.

## Unpinned sites

- `optimizer.py` 1681 CONST_SWAP (the 0 a result without `nfev` reads): scipy's results always carry it; the default is the base's.
- `optimizer.py` 5231 LINE_REVERT: the old spelling of the same series. Equivalent, which is what a merge claims. 5234 and `dhw_charges.py` 447 LINE_REVERT were not driven: the first is the other half of that merge, the second names a function that is gone.

## Forward-carry

none

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
