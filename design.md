# R11-HOTFIX-SOLVE-COST: design note, revision 2

Answers `Design review: revise d001a7074e` point by point (§R). Base 17c0fdfc7927e2872870825bb03cc9a2f3d098fb, no predecessor (`After: none`), code read at the base. Figures are snapshots at the base, re-run with the carry-0 scripts; the fixer re-measures at its own merge base (§6).

**Status: shape decided (§4). The fixer's dispatch waits on one owner ruling (§4.3), because every measured width of the shape ships a plan the true objective scores higher.** The verdict routed exactly this case to the owner before a third note.

## 1. Cause, measured

Probe: a seat script (scratch, not committed; reproducible from this description). It captures the first `_relaxed_plans` call of `_optimize_with_dhw`'s first space solve (scope, starts, hot-water plan) and the horizon, rebuilds `_solve_objectives` with one term removed at a time, and along relaxed run 1's evaluated points compares each term's change with its forward-difference gradient (production step `_LBFGSB_FD_EPS`, one-sided at a bound) and with a central difference along the step. Scenario shoulder/tariff+pv+cycle.

| arm | run 1 nit / nfev | 5 starts, nfev/nit | without the capacity term |
|---|---|---|---|
| base, committed charges | 32 / 108 | 3.49 | **1.52** |
| base, `_charge_runs` patched to None | 66 / 94 | 1.35 | 1.41 |
| 908956ba3c (null control, pre-#3805) | 66 / 94 | — | — |

- The base with `_charge_runs` returning None reproduces 908956ba3c bit for bit (scenario evaluations 1640 both; run 1 identical). So the whole regression on this scenario is the commit of hot-water charges, and the null control's tree and the uncommitted arm agree.
- Removing the **capacity term** (`HeatPumpOptimizer._grid_terms`, i.e. `tariff.peak_cost_smooth` / `tariff.peak_cost_batch`) brings committed backtracking back to the uncommitted ratio; removing it from the uncommitted arm moves almost nothing. Energy, comfort and terminal ablations do not separate the arms; the duty-switch term is absent here (no priced stop).
- The kink is the **threshold hinge** in the window excess (tariff.py `_peak_excess`, `np.maximum(0.0, windows - bill.threshold_kw)`; batch twin in `peak_cost_batch`), not the top-k switch. Along run 1, pairs 10–30 alternate: metering window 15 (steps 60–63, hot-water step 63) crosses the 3.0 kW threshold and back, the capacity term's step change halves each time (0.148, 0.076, 0.040, 0.028, …) while its central difference at the start point is 0 — a line search backtracking onto a one-sided slope of 20 per kW excess. Window 20 (hot-water steps 80–82) does the same at pair 33. Committed charges run at 4.8 kW (p_max 6.0) on 11 steps instead of 19 lower levels, so the space draw the descent wants in those hours lands the window exactly on the hinge, which is where the optimum lies.

## 2. Owning seam (answers R2)

Owner: optimizer.py, `HeatPumpOptimizer._grid_terms` and the two capacity operands of `_solve_objectives` (optimizer.py:5527 and optimizer.py:5575), chosen per descent exactly as `_descent_pair` already chooses the start term. tariff.py gains one pure function beside `peak_cost_smooth` (the solver-only surrogate it already owns), reusing `_window_means_batch`, `billed_windows`, `_day_peaks_batch` and `_plateau_aware_topk_sum_batch`; it holds no state and no caller but `_grid_terms`. `tests/seam_map.json` has no entry for either module. **No write path into dhw_charges.py or runs.py**: the spikes touched neither, and `commit_charges`' plan reaches the solve unchanged.

## 3. Sibling sites (step 5)

`git grep -n "peak_cost_smooth(\|peak_cost_batch(\|capacity(\|capacity_batch(\|_grid_terms(" -- custom_components` at the base: the surrogate's only consumers are `_grid_terms` (optimizer.py:4260-4264) and its two operands above. `_solve_objectives` serves both `_optimize_with_dhw` and `_optimize_space_only`, so an engaged space-only solve's descent (optimizer.py:5652) takes the shape too: covered, and the sweep below includes it (no space-only scenario moved). The billed figure `tariff.peak_cost` is untouched.

## 4. Shape

**4.1 Decided: the descent prices the capacity threshold as a softplus hinge.** On a descent (`descent` truthy, i.e. the relaxed and unpriced multi-starts and nothing else), the capacity operand replaces `max(0, w − threshold)` by `τ·log(1 + exp((w − threshold)/τ))` per metering window, everything downstream unchanged. The true objective (`descent` None) keeps `peak_cost_smooth`, so `_commit_runs`, `_resolved_runs`, candidate scoring and `objective_value` are unchanged in definition. Interfaces: the two capacity closures take the `descent` argument the start and switch operands already take; no payload key, entity attribute or published figure changes. Invariant kept: the scalar and batch twins stay row-for-row bit-identical (tests/features.py `_grad_parity` and the #948 grid extend to the new arm). Flow is unchanged: `_optimize_with_dhw` → `_solve_space` → `_relaxed_plans` (descent: softened) → `_commit_runs` (true objective).

**4.2 Measured (spike, off-ref).** Sweep evaluations and the true objective of the shipped plan per scenario that moved; nothing else moved.

| τ (kW) | shoulder/tariff+pv+cycle evals | sweep evals | true objective, base → spike |
|---|---|---|---|
| base | 3172 (pre-#3805 1640) | 43118 | — |
| 0.05 | 1790 | 42628 | +0.67 % … +0.84 % on all 4 movers |
| 0.01 | 2112 | (subset) | +0.18 %, +0.26 %, winter/tariff+cycle +1.37 % |
| 0.002 | 1992 | (subset) | +0.004 %, +0.16 %, winter/tariff+cycle +0.003 %; winter evals 1086 → 1266 |

A global variant (true objective softened too) cut sweep evaluations to 41846 and moved 8 scenarios (all capacity-tariff), with every plan now scored by the softened term, so its objective is not comparable: lost, it changes what every capacity-tariff plan is scored by.

**4.3 Owner ruling owed before dispatch.** The cost is located at a kink the optimum sits on: any surrogate that smooths it moves the relaxed end point, and the true-objective polish does not return it to the hinge. Of seven arms measured over two notes (A, B, global, three widths), none is both cheaper and not dearer. The options are: (i) this shape at the smallest width that passes the per-scenario check, shipping plans dearer by at most the spike's figures (justified in the body as the price of the solve budget); (ii) keep the plan and raise a budget the brief refuses (`SOLVE_BUDGET_RATIO`, `SWEEP_BUDGET_RATIO`, replay `COST_CLASS_BUDGETS` ref31 in tests/replay.py); (iii) accept the red. The note recommends (i) at τ = 0.002; the ruling is the owner's (brief: "plan unchanged or the change justified").

## 5. Alternatives (lost, by code)

- A warm start (revision 1): +5 L-BFGS-B calls per engaged scenario; call count.
- B split descent (revision 1): seeds from the uncommitted bounds, dearer on all 8 engaged scenarios (+12 % on one); state ownership — the relaxed scope stops matching the plan it commits.
- Global softening (§4.2): changes the true objective of every capacity-tariff solve, 8 movers; blast radius.
- Smoothing the top-k selection instead: not the kink (§1: central difference 0 at a single-window crossing).

## 6. Evidence plan, by file (answers R4)

Every threshold is an enumerator the fixer re-runs; no figure above is a threshold.
1. **Failing test** (tests/stress.py, the sweep's own per-scenario check): `sweep_counts.py` on the merge base with optimizer.py's `_charge_runs` patched to return None gives the per-scenario bound E₀ for shoulder/tariff+pv+cycle; the test fails at the merge base (evaluations ≥ 1.5·E₀) and passes at the fix head (≤ 1.25·E₀). The fixer records E₀ and both counts in the body.
2. **Finder's harness, both ends**: carry 0's `sweep_counts.py` on merge base and fix head, `cmp_counts.py` between them; every differing scenario must be an engaged tariff scenario, and the sweep total must fall.
3. **True objective per engaged scenario**: `sweep_counts.py` extended by one field, the shipped `objective_value`, on merge base and fix head; each mover's delta goes in the body against the owner's ruling (§4.3).
4. **Null control for the meter**: the brief's solver-tolerance change (moves 36 of 54 scenarios, not re-run here) plus this note's: `_charge_runs` → None must leave the fix head's shoulder/tariff+pv+cycle count at E₀ ± the shape's own effect on an uncommitted plan.
5. **Goldens**: capacity-tariff engaged fixtures will move; claimed in tests/golden/claimed_drift.txt with direction (claim-files.md), never re-recorded.
6. **Mutation target**: the descent condition on the two capacity operands (optimizer.py:5527, optimizer.py:5575) — forcing it false must fail step 1, forcing it true must fail tests/features.py's true-objective parity.

## 7. Hot files, ordering, carries (answers R3)

Hot file optimizer.py. design/R11-DHW-CANDIDATE-STAGE: merged as #3995 (ab27c2fd85 is an ancestor of the base): not in flight. design/R11-SEAM-solver-coopt: in flight as draft #4037, which changes `_relaxed_plans` (an arm argument) and `_better_objective`; this shape touches `_grid_terms` and `_solve_objectives`' capacity operands, so the functions do not overlap and no `after:` edge is needed. #4037's arms run only where a stop is priced, which no mover here does. Whichever merges second re-runs §6.1–6.3 at its merge base. #3960's +6…+53 % on */2z/space* stays out of scope (orchestrator decision, verdict). Process state (d), #3885: round-end triage. Carries owed: none.

## Notes for the fixer

The spike edited only the two closures in `_grid_terms` and the two operand calls; the helper belongs in tariff.py, not optimizer.py. Keep the batch twin's `above` filter correct: a softplus excess is never exactly zero, so every row is chargeable.

## R. Revise points

R1 shape-undecided: §1 names the term and §4.1 the shape; §4.3 is the owner ruling the verdict routed. R2: §2. R3: §7. R4: §6.

Seat time: over the L box. Seat tokens: not reported by the harness.
