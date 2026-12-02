# R11-SEAM-solver-coopt — design note

Designer seat. Base 4a08b5f060f92ac203d9de0300dcf4c541545906 (origin/main at dispatch). Predecessor R11-OUTSIDE-START-APPROACH, pull request 3907, open, handoff head 909299b612: its optimizer.py diff against this base touches none of `_co_optimize`, `_better_objective`, `_avoid_priced_switches`, `_relaxed_plans`, `_commit_runs` or `_solve_space`; it rewrites the `heat_space` line after `_avoid_priced_switches` in `_optimize_with_dhw` to `_shipped_and_received`, a textual neighbour of this change (rebase, no revision). R11-OUTSIDE-HYBRID-SOURCE's approved note (design/R11-OUTSIDE-HYBRID-SOURCE 4f7c96badd) adds a fuel term inside `objective`; it changes no comparison, and this design compares through that same objective, so neither constrains the other. Rests on outside pull request 3529 by Bankaifan (the two-descent stage); credit Bankaifan and pull request 3529 in every commit message and body.

## 1. Measurement at the base (the choice rests on it)

**(a) The scan reproduces, every kernel, null at zero.** `r11_honest_starts_runs.py scan`, OpenBLAS pinned per class. Days of 13 (outdoor -8..4 degC) where the two-descent solve's published objective sits above its better one-descent arm by more than 1e-4:

| kernel | duty-cycle | modulating clamped | largest excess | null days moved |
|---|---|---|---|---|
| SkylakeX | 3 [-3,-2,2] | 6 [-8,-6,-5,-1,0,2] | 0.1127 | 0 / 0 |
| Haswell | 2 [-3,-2] | 6 [-8,-6,-5,-1,0,2] | 0.1018 | 0 / 0 |
| Sandybridge | 2 [-3,-2] | 3 [-6,-5,0] | 0.1021 | 0 / 0 |
| Nehalem | 2 [-3,-2] | 3 [-6,-5,0] | 0.1018 | 0 / 0 |

Days common to all four: duty-cycle -3, -2 (excess 0.0566, 0.0608); modulating -6, -5, 0.

**(b) Cost of the by-construction fix.** Spike `coopt_cost.py` on this ref (run from the repository root with `PYTHONPATH=tests/hastub:custom_components:tests:dev/audit/harnesses`), the scan's cells, `OPENBLAS_NUM_THREADS=1`, `time.process_time` per whole `optimize` call. Arms are whole solves: *both* (the tree), *operand* and *unpriced* (every stage call descends once, on that objective alone, as a fix would run it). *fix2* = `_better_objective(operand, unpriced)`; *fix3* = `_better_objective(both, fix2)`. Mean CPU s per priced-stop solve, Haswell / Nehalem:

| install | both (today) | fix2 | fix3 | days above better arm: both / fix2 / fix3 |
|---|---|---|---|---|
| duty-cycle | 2.71 / 2.74 | 2.89 / 2.98 | 5.60 / 5.72 | 2 / 0 / 0 (both kernels) |
| modulating clamped | 3.02 / 3.12 | 3.23 / 3.34 | 6.25 / 6.46 | 6, 3 / 0 / 0 |

fix2 publishes above today's solve on modulating -2 degC by 0.1152 (both kernels) and -3 degC by 0.0052 (Nehalem): it trades one excess for another. fix3 is never above today's or either arm, by construction. Null (empty pair): arms ship one plan, CPU unchanged within noise (1.78 / 1.56 s, 1.04 / 1.15 s). Spike `first_share.py`: the first stage call's two descents are 65 % of a priced-stop solve's CPU (1.72 of 2.67 s, 1.88 of 2.89 s; Haswell), and a solve makes 1 to 3 stage calls.

Pi-class (`D9-criteria.md`, F = 5, assumed there; B1 = 60 s of solver CPU per cycle): today 13.6–15.6 s per priced-stop solve; fix3 unshared 28.0–32.3 s; fix3 sharing the first call's descents (section 2) at most that, about 65 % of today's solve not repeated. Only solves that price a stop pay (`start_price > 0` and a learned stop): the second descent's own gate.

**(c) The alternative contract.** Per-stage-call lowest is what the stage already holds (R11-DHW-CANDIDATE-STAGE, pull request 3995). Stated as the contract, the published objective then promises only that no stage call shipped above its own lower descent; the published solve is path dependent and sits above a pipeline the tree already computes the first step of on 5 to 9 of 26 cells per kernel, by up to 0.1127. Zero cost.

**Choice: fix3, sharing the first call's descents.** fix2 is cheaper (+7 %) but regresses today's figure on 1–2 cells; (c) leaves a measured 0.06–0.11 excess published as optimal. fix3 is the only one whose published objective is at most both today's and each arm's, by construction, and its worst case leaves B1 headroom for one priced-stop solve per cycle; the fixer measures the shared variant and the cycle total before handoff (section 5).

## 2. Shape — owner optimizer.py

Owner: `optimizer.py`, the chain `_solve_space` → `_co_optimize` → `_avoid_priced_switches` in `_optimize_with_dhw`, judged by `_better_objective`. Caller only: `dhw_planner.py` (each branch re-calls `_dhw_build` exactly as today, no planner change); no second owner.

- `_relaxed_plans` and `_solve_space` take a descent arm (both, operand, unpriced; default both, today's behaviour). Operand runs the first descent only; unpriced runs the free descent only and returns its own result. Off the gate (no priced stop) every arm is today's single descent.
- `_solve_space` also accepts the first call's relaxed plans, so the operand and unpriced branches commit `relaxed[:1]` and `relaxed[-1:]` of the both branch's first call through `_commit_runs` instead of descending again. Deterministic inputs make that bit-equal to the spike's arms; the fixer asserts it.
- In `_optimize_with_dhw`, where the gate holds: run the three branches (first `solve_space`, `_co_optimize`, `_avoid_priced_switches`, each branch's later stage calls on its own arm), each from the same snapshot of `_space_avail` and `_dhw_requirement`. Score each branch with the published `achieved_objective` expression (extracted into one helper both the comparison and the publish read, so they cannot differ, combi flux included), wrap as a record carrying `objective_value`, and choose with `_better_objective` (lower finite, ties keep the earlier: order both, operand, unpriced, so a tie ships today's plan). Restore the winner's `_space_avail` and `_dhw_requirement`, then publish once.
- `_better_objective`'s annotation widens to anything with `objective_value`; its body does not change.

Invariants: (i) published objective ≤ each branch's, every cell; (ii) off the gate, bit-identical to the base; (iii) the both branch is today's solve bit for bit; (iv) the shipped `_space_avail` is the one the shipped plan was scored with.

```
_optimize_with_dhw ─ LP dhw plan ─┬─ both:     solve_space(arm=both) → _co_optimize → _avoid_priced_switches → score
                                  ├─ operand:  commit(relaxed[:1])  → _co_optimize → _avoid_priced_switches → score
                                  └─ unpriced: commit(relaxed[-1:]) → _co_optimize → _avoid_priced_switches → score
                                     _better_objective(both, operand, unpriced) → restore state → publish once
```

## 3. Alternatives that lost

- **Branch at `optimize` over whole results** (`_better_objective(solve(), solve(), solve())`, as `_repair_throttled_buffer_caps` does): repeats the hot-water LP, the publish simulation, the baseline and the repair rounds per arm, and every per-solve attribute the solve writes is left by the last run, not the winner. More calls, more state to restore.
- **Branch only the first call, later calls on both descents**: cheaper, but does not hold invariant (i) against the scan's arms, which restrict every call; the property is then argued, not constructed.
- **fix2 and (c)**: section 1.
- **The gate widening** in carry 0: not kept. It moved the excess to another cell; fix3 makes the gate's extent irrelevant to the property. Not re-measured.

## 4. Sibling sites

`git grep -n -e "_relaxed_plans(" -e "_commit_runs(" -e "solve_space(" -e "_better_objective(" -e "_space_avail = " -e "_dhw_requirement = " -- custom_components/heatpump_optimizer/optimizer.py`. In: the stage call in `_solve_space`, the three `solve_space` calls (first, `_co_optimize`, `_avoid_priced_switches`), every writer of the two attributes (each branch must restore). Out: the space-only path's `_commit_runs` call — no re-plan follows its stage call, so per-call lowest is already final there; the repair loop's `_better_objective` — whole results, unchanged.

## 5. Evidence plan

- Failing test first (`tests/features.py`, beside the `_dsp_` duty-switch tests): the scan's duty-cycle cell at -2 degC (excess 0.0608, all four kernels): published objective ≤ min(operand arm, unpriced arm) + 1e-9. Red at the base. Second test: published ≤ today's both-only solve on the scan's modulating -2 degC cell (fix2's regression, 0.1152).
- Finder's harness at both ends: `r11_honest_starts_runs.py scan` under `cloud-setup.sh --kernels`: 0 days above at the head, every kernel; and a `coopt` mode added from this ref's spike measuring CPU per arm and per solve.
- Null control: the scan's empty pair, arms ship one plan, 0 of 13 days; plus off-gate goldens bit-identical.
- Cost: `r11_honest_starts_runs.py stress` (stress.py's ratio) at base and head; state seconds per priced-stop solve ×5 against B1.
- Mutation targets: the arm switch in `_relaxed_plans` (each side), the relaxed-plan reuse in `_solve_space`, each branch in the arm list, the state restore, the gate that runs branches, the shared score helper's call in the comparison.
- `tests/guard_pins.py`: the `_better_objective` pin (its four calls) and the `_co_optimize` pins are re-derived if either function's text moves.
- Goldens: only priced-stop fixtures can move, and only downward in objective; claim each in `tests/golden/claimed_drift.txt` with direction "lower objective".

## 6. Hot files, order, carries

Hot: optimizer.py. After R11-OUTSIDE-START-APPROACH (pull request 3907); R11-OUTSIDE-HYBRID-SOURCE and R11-OWNER-WOOD-COST-SAVING land first when ready; rebase and re-measure section 1 at the merge base. The structure ratchet's `module_excess_loc` counts optimizer.py: pay by moving the branch loop's helper out of `_optimize_with_dhw`, or ask for the raise before push. Received: carry 0 (items 00652efb) and carry 1 (items 1ecbd3b9), both closed by this change. No p1/p2 split: no pinned grader registers anything new.

## Notes for the fixer

- Scan arms and spike arms agree bit for bit at the base on every cell read; assert the shared-descent branches equal the spike's operand and unpriced arms before trusting the reuse. Carry: R11-SEAM-solver-coopt
- The scan's day set differs by kernel (modulating -8, -1, 2 only on SkylakeX and Haswell); key the failing test on a day common to all four. Carry: R11-SEAM-solver-coopt
- Run the spike with `OPENBLAS_NUM_THREADS=1` and nothing else heavy on the host when reading CPU; the figures above ran beside the scan on 4 cores. Carry: R11-SEAM-solver-coopt
