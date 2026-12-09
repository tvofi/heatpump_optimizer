# Design: R11-NIGHTLY-COLD-RANK — the all-off plan as a no-descent arm (re-cut of D0-s3-02 for #4183)

Base: origin/main `d6da72aa8cd948f5033e91d65ad52e43b4f6c1d4`. Code read there and at #4183's head `7544061ff488bdf568a1498ed7c3c1116c703e47` (code head `59f1136e7bf22798a8f8a3895545085310607911`). No predecessor. Inputs: BLOCKED.md `b03c100996` on handoff-wip/r11-nightly-slow-lane-4183-red4; verdict/4183 `0abf9a25` (blocked `7544061f`); #4183 body `## Red checks`.

## Cause, restated as the invariant that broke

`_co_optimize` prices the wood-tank coil (`_dhw_coil_wood_forecast`, `_dhw_planner_draws`) from the cold space plan, then re-solves space warm from that plan and publishes the re-solve. The coil agreement (tests/features.py, check `the wood temps the DHW planner prices the coil at are the published plan's`, cap 0.05 K; its draws twin, cap 2e-4 kW) therefore holds only while the warm descent stays near its start. A descended start is near a stationary point; the undescended all-off plan the cold rank ships (`optimizer.py` at #4183's head, the `warm_start is None` line after `_commit_runs`) is not, so the warm descent leaves it: CI job 148304641227 reads 1.1728 K / 0.009930 kW, and the forced predicate reads 3.51-4.24 K on all four kernels. Descending from the all-off plan when it wins (BLOCKED.md's candidate) still reads 0.144 K on Haswell: a second descent from a 300-iteration-truncated plan moves it again.

**Invariant this design keeps by construction:** a published space plan that is the all-off plan was never descended from, at any stage, so the plan every coil forecast of its pipeline was priced from *is* the published plan.

## Shape

The all-off plan stops being a candidate inside one space solve's commit stage and becomes a **whole arm** of the hot-water path: the arm whose every space solve returns the all-off plan as it stands. It runs through the unchanged `arm_through` pipeline — `_co_optimize` (coil and contention re-plan, combi `_combi_flux_exchange`), `_avoid_priced_switches`, the published walk — and is ranked against the descended arm(s) by `_lowest_arm` on the same achieved objective (`objective_value` of the published walk) every arm is already ranked on, through `_better_objective`, ties to the descended arm.

Interfaces (one module, custom_components/heatpump_optimizer/optimizer.py; no payload key, entity attribute or public signature changes):

1. `_solve_space`'s `arm` gains one value, the all-off arm (a new module constant beside `_BOTH`, `_OPERAND`, `_UNPRICED`). On it `_solve_space` rescopes for its `dhw_plan` as today, then skips the start set, `_relaxed_plans` and `_commit_runs`: power is `_lower_bound_start(bounds)` of that scope (zero where free, a forced-on pin's floor where one holds), `self._space_avail` is that scope's, the score is that scope's true objective of that plan, and the status is the string `_solver_status` gives a converged solve (the fixer confirms by reading `_solver_status`'s tail which strings the coordinator latches as failures, and uses none of them). `warm_start` is ignored on this arm, so `_co_optimize`'s warm re-solve and `_avoid_priced_switches`'s re-solve both return the all-off plan again: no descent anywhere on the arm.
2. #4183's cold rank after `_commit_runs` (head lines 5144-5145) is deleted. #4183's removal of the fifth start (`starts.append(_lower_bound_start(bounds))` on main) stays: the mandate's no-descent cut is kept, and no `COST_CUTS` entry or budget raise is taken.
3. `_lowest_arm` runs the all-off arm once, from the same entry `_arm_state`, **before** the descended arm(s), and returns `_better_objective(descended, all_off)` — descended on the left, so a tie keeps today's plan. Running it first keeps the descended arm's coil forecast the last one recorded when the descended arm wins (the common case).

Flow before: cold `_solve_space` (4 starts, descents, commit, rank all-off) → `_co_optimize` prices coil from it → warm re-solve **descends away** → publish. After:

```
_lowest_arm
  ├─ restore entry ─ arm_through(all-off): _solve_space→off ; _co_optimize(prices coil from off; re-solve→off) ; _avoid_priced_switches(re-solve→off) ; walk → objective_value
  ├─ restore entry ─ arm_through(both[, operand, unpriced]): unchanged from main minus the fifth start
  └─ _better_objective(descended, all-off) ; restore winner's _arm_state
```

Invariants kept: the hot-water-absent path is untouched; every published plan is ranked on the one achieved objective; ties ship the descended plan; the all-off arm costs no L-BFGS-B descent.

## Alternatives, each with why it lost

- **#4183's head, rank inside the cold commit stage**: breaks the invariant (CI red above; forced 3.51-4.24 K).
- **Descend from the all-off plan when it wins** (BLOCKED.md): Haswell 0.144 K over the cap under the forced predicate, and it re-adds the descent the mandate removed.
- **Rank after `_co_optimize` inside it**: duplicates the coil, contention and combi re-plans `arm_through` already sequences, misses `_avoid_priced_switches`, and ranks on the space objective rather than the published walk's.
- **Warm re-solve also ranks its warm start as it stands**: no guarantee — where it loses, the re-solve still descends away from the plan the coil was priced on; and it moves every warm solve's goldens.
- **Skip the warm re-solve when the cold solve shipped all-off**: ranks the all-off plan against the descended plan's pre-exchange score, so it can ship a pair that scores above the co-optimised one.

## Sibling sites (by command)

`grep -n "_lower_bound_start\|_lowest_arm(\|_better_objective(\|_arm_state(\|solve_space(" custom_components/heatpump_optimizer/optimizer.py` at the fix's base. The space-only path's own lower-bound start (`_space_only_starts`) descends and is out of scope: no coil there. `_arm_state` is traced to its tail: every attribute the all-off arm's pipeline writes (`_space_avail`, `_dhw_requirement`, `_combi_dhw_fraction`, and any other the trace finds in `_co_optimize`, `_avoid_priced_switches`, `_combi_flux_exchange`) must be in its save/restore set, or the arm leaks state into the descended arm; a missing one is fixed in `_arm_state`, pinned. dev/audit/config/bugclasses.json's class checks over the solver seam run on the new `_lowest_arm` call.

D12 matrix (`python3 tools/audit/enumerate.py d12-cells`; the axes this reaches are DHW, coil, combi store, priced stops, pins; a row each):

| setup | all-off arm | tested by |
|---|---|---|
| DHW absent | never runs (space-only path) | space-only goldens byte-identical |
| DHW, no coil, no combi | runs; DHW re-plans only on contention (none at all-off) | `start_below_band` golden; new row in tests/features_plan.py |
| DHW + wood coil | runs; coil priced from off, published off | coil-wood block (all kernels) + the natural failing test below |
| DHW + combi store | runs; flux exchange against off, no re-solve | `R11-OUTSIDE-START-APPROACH` combi row extended to assert the arm's plan is the lower bound |
| priced stops, `branch_descents` | ranked after both/operand/unpriced, ties to descended | the `branch_descents=True` row in tests/features_plan.py |
| forced-on pins | off = pin floor, not zero | new row: pinned step stays at its floor on the all-off arm |
| buffer, two zones, mixing valve, cooling | reach only through the objective and bounds | one row each that the arm runs and ships a finite objective |

Null control: unconfigured DHW keys behave exactly as main; with the all-off arm's call removed from `_lowest_arm`, the published plan of every golden is byte-identical to #4183's head minus its cold rank.

## Evidence plan, by file

- **(a) measurement:** the tests/features.py coil-wood block under `bash tools/audit/seat/cloud-setup.sh --kernels` (SkylakeX, Haswell, Sandybridge, Nehalem): both checks pass unforced, and pass with the all-off arm forced to win (perturbation: `_better_objective` returns the all-off arm), gap ≤ 0.05 K and ≤ 2e-4 kW on every kernel. That forced run is the finder's harness at both ends: at #4183's head the forced rank fails every kernel. Check 1 currently pairs the *last* forecast with the published run; it is changed to pair the forecast fed to the build whose schedule is the published DHW (as check 2 already pairs draws), inside tests/features_frozen_budgets.json's freeze (one line of headroom: replace, never add). Null control for that edit: at main and at #4183's head the re-paired check prints the same gap as the old pairing, every kernel; if it does not, stop and report.
- **Failing test first** (tests/features_plan.py, not tests/features.py): a wood-coil house the tank already carries (D0-s3-02's own case: the coil scenario with the external heat held high) where the cold rank fires naturally at `7544061f` — print both scores to prove it fires — and the coil gap exceeds 0.05 K there; it passes at the fix. No scenario found within the time box is a stop with the scores tried.
- **(b) measurement:** `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub OPENBLAS_NUM_THREADS=1 python3 tests/replay.py --one tests/replay/owner-2026-10-30-away.json`, merge base and fix in parallel on one box, reported as cycle CPU on a common reference (`cpu_ratio` × `ref_ms`) and projected onto the scheduled Nightly's main readings against tests/replay.py's `COST_BUDGETS` entry; plus, uncommitted, a count of `_dhw_build` and `simulate_trajectory_with_dhw` calls per cycle at both ends (the all-off arm's whole added cost). CI's `tests / replay` and the Nightly slow lane are the authority. Over budget is a stop, not a raise.
- **Goldens:** `GOLDEN_MODE=drift GOLDEN_REF=<merge-base> python3 tests/env_drift.py --all <merge-base>`; a moved value-bearing fixture is claimed in tests/golden/claimed_drift.txt per dev/governance/rules/claim-files.md, its direction stated.
- **Mutation proof targets:** the all-off arm's branch in `_solve_space` (STMT_DEL of its `_space_avail` line; the lower-bound return), its call in `_lowest_arm` (STMT_DEL, BOOLOP), the argument order of that `_better_objective` (ties: a features_plan row with equal objectives requires the descended plan). #4183's three `killed_by` rows for the deleted rank line are removed with it.

## Order a fixer builds in

1. Failing natural test at `7544061f`. 2. Re-paired check 1 with its null control. 3. Delete the cold rank; add the all-off arm to `_solve_space`. 4. `_lowest_arm` runs it first, ranks it second. 5. `_arm_state` trace and any restore it needs. 6. D12 rows. 7. Kernels sweep, forced and unforced. 8. Owner replay. 9. Goldens, mutation, `tests/structure.py` (pay `class_excess_loc`/`module_excess_loc` by code, no raise), scoped prepr.

Hot files, serial position: optimizer.py, tests/features_plan.py, tests/features.py, docs/how-it-works.md (its #4183 paragraph describes the commit-stage rank and is rewritten); this re-cut lands on #4183's own branch, after: none.

Carry: dismissed: the kernel-sweep non-reproduction (process state (d) of `cloud-setup.sh --kernels`) is recorded in #4183's `## Red checks` and is the root-cause seat's, not this design's.
