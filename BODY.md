Both solve paths of `custom_components/heatpump_optimizer/optimizer.py` take the steps they share from one frame, and the money enumerator can read a bill that such a frame hands on (R12-MOVE-M6-SOLVE-FRAME, ADR-R12-053, parts A and B of the design at `b54a79181a34`, approved at `c8044efeb58d`). stacked on 8846b9404fddc30afd8907abf46436edc0d83bc1 (batch D with the solver join, `handoff-wip/r12-batch-d-solver`), which merges first; until it does, this diff against main carries its changes too. No issue is filed for this move, so this closes none.

**No behaviour changes.** Plans, figures and log lines are equal in every bit, no golden moves, and neither claim file differs from the base.

**Part A, commit 7891806745, lands before the code that rests on it.** `tools/audit/classes/n_objective_as_money.py` followed a price closure by local name. It now judges `paid_cost_of` where a frame binds it, and a bill handed inline to any call as `baseline_cost` or `predicted_cost`. Five plants join the class's `--perturb` rows, two of them inline bills. The commit can be taken alone.

**Part B, commits 7d84b23af7 (the frame, the space path on it) and 436d203241 (the hot-water path).** `_framed` settles the reference and the objectives, calls the path's own solve with a `_Reference`, and books the settlement, the fuel, the saving and the result from the `_Solved` it gets back. It has no branch on which path called. `_optimize_space_only` and `_optimize_with_dhw` keep their names and arguments. The hot-water reference's end is a copy, where the old code wrote into the state the baseline returned.

**The base.** The brief names `handoff-wip/r12-batch-d-next`. The design's base is not in it: the zone solver and the tank credit, which the design puts before part B, are only on `handoff-wip/r12-batch-d-solver`. The orchestrator answered to use that one, and later which of its heads to merge.

**Part C is not here.** The design leaves it open and the brief says it may not be built. A later inbox note rules it in. An inbox note does not override the brief, so it is recorded as pending: the space path still settles the shipped draw, as before.

## Head

`161aeadf7ce5f0a3d7fcedcfa6d4fe70f1da3dac`, on 8846b9404fddc30afd8907abf46436edc0d83bc1.

## Mutation proof

HAND-OWED: the changed lines are not one-to-one edits, so each fault was planted by hand in `optimizer.py`. The checks are the section "one frame around both solve paths" of `tests/features_plan.py`.

- The space path bills `optimal_power` in place of `heat_space`: two checks red, "a published bill is the draw as received" and "the space path bills the draw the house receives".
- `_framed`'s saving without the fuel: "a published bill is the draw as received" red.
- `end_caps` dropped, or `reference_end` left as measured: "the settlement is handed the tank's cap" red.
- The always-hot tank's load dropped from `_Solved.baseline_power`: "the published baseline is the thermostat's draw" red.
- `store_flux` dropped, or the shipped draw handed to the zone walk: "the zone walk is handed the received draw" red.
- `stamped` dropped: "what the hot-water path alone works out reaches the result" red.

`python3 tests/mutation_table.py --pin-killed` drove the nine sites on rewritten or renamed lines: eight are pinned, six by `tests/guard_pins.py`, one each by `tests/features.py` and `tests/features_plan.py`. Four records whose line is unchanged follow the renamed bodies, and the eight whose line was rewritten are deleted. The drive ran at d0bccf06, with nine stale records of the base removed in a scratch tree only.

## Null control

- On the base the call-site check is red (each of the nine steps has two sites), and `python3 tools/audit/classes/n_objective_as_money.py` reads 0 seams there, as here.
- The comparison sees a planted fault: with the space path billing the shipped draw, two installs differ, both with a learned approach. The installs of the design's own comparison have none and stayed equal.
- `python3 tests/env_drift.py --all origin/handoff-wip/r12-batch-d-solver` exits 0: no golden scenario moves.

## Figures

Base, then head.

- Shared steps with more than one call site, of nine: 9, 0. The check is in `tests/features_plan.py`.
- Installs whose result or log line differs between base and head: 0 of 86 (50 goldens, 36 others, six of them with a learned approach), 4816 fields by `repr` and 105 log lines: `python3 dev/audit/harnesses/r12_solve_frame_ab.py compare`, its docstring gives the two `solve` runs. Taken at d04e95af against its merge; the only later changes are to `tests/entities.py` and `tests/features_frozen_budgets.json`.
- The same with the planted fault above: 4 differences on 2 installs. Taken at 72bbd506fb82.
- Enumerator controls, `python3 tools/audit/classes/n_objective_as_money.py --controls`: 18 rows, 0 failed. Planted on the real frame, each hand-over reads as a seam.
- Architecture score: dS +5.2224 IMPROVES, `duplication_copies` 2 to 1 by the scorer's count, no metric rises: `python3 tools/audit/archscore/score.py --diff`. That is the figure the design gave for the tree with M3 merged, read again on that tree. Taken at 72bbd506fb82.
- `python3 tests/structure.py` passes: `duplication_copies` 1 to 0, `methods_over_200` 6 to 5, `class_excess_loc` 15460 to 15357, `module_excess_loc` 19930 to 19921. All are recorded down; nothing is raised.
- The scoped selection, 38 scripts by `python3 tests/closure.py select`: 37 ran one by one, not through `run.sh`, and 31 exit 0; the other six are under Red checks. `tests/golden.py` was not run, `env_drift.py --all` replaces it. `tests/entities.py`, `tests/structure.py`, `tests/stress.py` and `tests/harness_headers.py` ran at this head; `tests/features_plan.py`, `tests/typing_ruler.py`, `tests/config_flow_steps.py` and `tests/features_cycle.py` at 7478898814; the others at 1ecf4b7914, before the base retyped `lockstep.py`.
- `tests/stress.py`, alone on the box: 134 of 136 checks pass here and on the base, and the same two fail. No scenario's solver work, simulate work or production calls grew, 54 of 54 judged against 8846b9404f.

D12: the 86 installs cross one and two floors, one and three zone groups, space only and hot water, buffer, combi and wood stores, a second source, priced fuels, clamped levels, priced duty switches, blocked hot water on a cold tank and a solver that raises. The null control is the whole matrix: nothing moves.

## Red checks

This diff raises none of these. Each was run on the base as well and fails there by the same checks. They belong to batch D. The cheaper detector is the script itself.

- `tests/features_plan.py`: two checks "combi: the exchange", then a crash. The stand-in planner of `_cbs_exchange` lacks `builds`, which `_combi_flux_exchange` now reads. **The rest of the script does not run, this diff's section included.** That section was run by itself: 7 of 7 pass. With the stand-in patched in a scratch tree the whole script runs and 3 of 577 fail: those two, and "starts side by side ship the plan of one after the other", which run by itself fails on the base with the same figures.
- `tests/features_dhw.py`: "#4437 (combi store)", 1 of 81.
- `tests/typing_ruler.py`: one `no-any-return` in `custom_components/heatpump_optimizer/optimizer.py`.
- `tests/entities.py`: the unpinned-site cap, 1440 against 779 on both trees, 1 of 3341.
- `tests/stress.py`: the recorded memory peaks (within 0.1 MiB of the base's), and "shoulder: cheaper than holding the setpoint" (4.76 against 3.96 on both).
- `tests/harness_headers.py`: `inline walks` for `duty_switch_seeded_descent.py`, and two figures of `dev/audit/rounds/round4/D9/h9_batch_cost_loop.py`, 3 of 119.

Read against main, and so with the batches under this branch, `tools/pr/prepr.sh` run scoped (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`, its log says the code steps were skipped) also refuses:

- `budget-raise-gate`: the spans of `tests/features_frozen_budgets.json` differ from main through the base. This diff only lowers that file's line cap, by the six lines that left `tests/features.py`, and raises no budget.
- `inline walks`, as above.
- `tests / mutation`: 914 unpinned sites. Read against 310e5bc0, `python3 tools/pr/ci_predict.py` names no added unpinned site of this diff.

The red history was not read here: in this box the body lint prints `skip red-history` UNCHECKED.

## Raise justification

This diff raises no cap. Against main the gate reads one, the span list of `tests/features_frozen_budgets.json`, and that difference is the base's: `git diff 8846b9404fddc30afd8907abf46436edc0d83bc1 HEAD -- tests/features_frozen_budgets.json` shows only `lines` going down from 106114 to 106108. Its justification and its approval belong to the batch that made it.

Payments tried: none is owed by this diff, which raises nothing.
The line below is the scorer's reading of this head against main, all the batches under it included; WORSENS is a metric one of them raises. This diff alone reads dS +5.2224 IMPROVES against its base, with no metric rising.
Architecture score: dS +10.9695 WORSENS

## Unpinned sites

- `custom_components/heatpump_optimizer/optimizer.py:5901 GUARD_OFF`: the guard `if again:` of the serving arm. The base added it and has it unpinned too; only its function's name changes here. Neither `tests/guard_pins.py`, `tests/features.py` nor `tests/features_plan.py` kills it.

## Approval

n/a: this diff changes no policy file. Those that differ from main do so through the base, whose own approval covers them.

## Forward-carry

- Part C, one argument in `custom_components/heatpump_optimizer/optimizer.py` (`_solve_space_only`'s end state) and a check, waits for a brief that names it. Carry: dismissed: pending confirmation, reported to the orchestrator
- The base's own reds above, in `tests/features_plan.py`, `tests/features_dhw.py` and `tests/typing_ruler.py`, are batch D's. Carry: dismissed: raised by the base and reported to the orchestrator

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: none
