# R11-HOTFIX-SOLVE-COST: design note

Status: **incomplete: shape not decided.** Two shapes were spiked and measured, and both lose (see §4). The cost has been located but its cause in the objective has not. §6 names the next measurement. This note hands the group back to the orchestrator; it does not dispatch a fixer.

Base: 69c36b44489d7f647ab64725fc361f0b33a6f4a2 (= origin/main when read). There is no predecessor (`After: none`). Evidence branch handoff/r11-nightly-reds-1203 at 185454bb9f: its three commits carry no notes file and no "Red 2" section. The bisect below was re-run here with the carry-0 scripts (sweep_counts.py, cmp_counts.py) and a caller-attribution wrapper around `HeatPumpOptimizer._solve_space` and `_lbfgsb_run`. Every figure below is a snapshot at this base; re-measure at your own merge base.

## 1. The red, at its check

Nightly slow job 143921244027 (main 7c9ffb609d) failed 2 of 122 stress checks. The first is the per-scenario CPU check: shoulder/tariff+pv+cycle exceeded its budget (ratio printed in the log). The second is the sweep ratio, over `SWEEP_BUDGET_RATIO`.

## 2. Bisect (solver evaluations, `SolverWork.evaluations`; deterministic)

| pair | scenarios differing | sweep evals | notable |
|---|---|---|---|
| 908956ba3c → 274078eab0 (#3805) | 8, all `*cycle` (engaged) | 40216 → 42072 | shoulder/tariff+pv+cycle 1640 → 3172 (1.93x, not the brief's 2.6x); winter/cycle and winter/pv+cycle 1196 → 1600; three scenarios got cheaper; plans differ on all 8 |
| 91dff0fd91 → 958c1df78f (#3960) | 9, all `*/2z/space*` | 42072 → 43118 | +6..+53 % evaluations, 2 more L-BFGS-B calls each, plans identical |
| 958c1df78f → base | 0 | 43118 | — |

#3960 belongs to another seam: `HeatPumpOptimizer._optimize_space_only`'s two-zone continuation, which deliberately adds one L-BFGS-B start (#3881). This group does not own it (designer.md step 2). Carry: dismissed: a priced, plan-neutral cost of #3881's fix in a seam this group does not own; the orchestrator rules whether it needs its own group. With #3805's excess removed, the sweep would sit about 1.5k evaluations under base, which leaves the sweep ratio's margin thin.

## 3. Where #3805's cost lands (measured, shoulder/tariff+pv+cycle)

- All 3172 evaluations are in the **first** `solve_space` of `_optimize_with_dhw`, on the committed DHW plan (11 charging steps instead of 19). `_co_optimize` and `_avoid_priced_switches` add none here. On winter/cycle, `_co_optimize` now runs its re-solve, adding 368 evaluations and 5 calls.
- The relaxed multi-start (`_relaxed_plans`, its 10 runs) holds the bulk: 1468 → 3054 evaluations. **Its iterations fell, 529 → 421 nit; evaluations per iteration rose, 1.39 → 3.6.** One run in the runs-commit stage (`_resolved_runs`) ends `ABNORMAL` after nit=1 and nfev=46. The extra work is therefore line-search backtracking, not a longer descent. At the end point of each relaxed run, the secant slope along −g at a 1e-2 step is 0.51–0.82 under the committed plan, against 0.06–0.38 before. The landscape is stiffer along descent directions. Which objective term does this under committed full-power charges is **not established** (§6).
- The true objective does improve: 27.40 → 21.44 on this scenario. #3805's plan is the better one, and a fix may not give it back.

## 4. Shapes tried (spikes off-ref, not committed; diffs reproducible from the descriptions)

A. **Warm start.** Descend on an uncommitted plan from a second runs-free `DhwPlanner`, as `_combi_flux_exchange` already builds one. Then descend on the committed plan from that result. Sweep 43118 → **46990**, shoulder/tariff+pv+cycle 3172 → 2500, every engaged scenario +5 calls. Lost on call count: the warm solve is still a multi-start (`_solve_space` keeps the extra starts), and it runs on the same stiff landscape.

B. **Split descent.** `_relaxed_plans` runs on the uncommitted plan's scope, with its plans clipped to the committed headroom. `_commit_runs` runs on the committed plan. Sweep 43118 → **42096**, shoulder/tariff+pv+cycle 3172 → **1552**, simulate steps −3.6 %. **Lost on price optimality.** The shipped true objective is worse on all 8 engaged scenarios: shoulder/tariff+cycle 18.80 → 21.05 (+12 %), winter/tariff+cycle 155.20 → 158.77, shoulder/tariff+pv+cycle 21.44 → 21.66. Seeds from the uncommitted landscape sit in the wrong basin for the committed one. The brief allows a changed plan only with justification, and a dearer plan has none.

Not tried: raising either ratio, `SOLVE_BUDGET_RATIO`, or the replay ref31 class budget. All of these are refused by the brief.

## 5. Owning seam (provisional)

Optimizer.py owns the order of solves: `_optimize_with_dhw` → `_solve_space` → `_relaxed_plans`/`_commit_runs`. `dhw_charges.commit_charges` and `runs` are callees and stay unchanged under both spiked shapes. `tests/seam_map.json` has no entry for these modules. If §6 puts the cause in an objective term, the owner moves to that term's module, and the note must be re-cut.

## 6. Next measurement (owed before any shape)

1. Per objective term, compare the batched gradient with a central difference along the L-BFGS-B search directions of relaxed run 1, under the committed and the uncommitted plan (`_descent_pair`'s pair, `_space_scope`'s bounds). The term whose secant/gradient mismatch or curvature grows with the committed plan is the cause. The null control is the same probe on 908956ba3c. The probe moves nothing there if the term only matters under committed plans.
2. If the cause is a kink or stiffness the commit introduces, for example a joint-draw term where space + DHW meets a level, the fix shape is to smooth or rescale that term. The plan then stays at or below the base objective, and plan-neutrality is checked per scenario with cmp_counts.py plus the true-objective score.
3. Acceptance, for the fixer's failing test: shoulder/tariff+pv+cycle evaluations ≤ 1640 (its pre-#3805 count, re-measured); sweep evaluations under base; no engaged scenario's shipped true objective above base. The meter's null control is a solver-tolerance change: the brief reports it moves 36 of 54 scenarios (not re-run here).

## 7. Process

State (d). #3885 took stress.py off pull requests, so neither regression met its gate at PR time. Carry: round-end triage (brief), not built here.

Seat time: over the 1 h L box (two spikes).
