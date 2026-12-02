# R11-SEAM-solver-coopt — design note (revision 2)

Designer seat. Base 4a08b5f060f92ac203d9de0300dcf4c541545906 (origin/main at dispatch). Answers `Design review: revise 412c06fafa cost-unpriced` (design-verdict/R11-SEAM-solver-coopt 45fe3a27f6). Predecessor R11-OUTSIDE-START-APPROACH, pull request 3907, open, fix head 909299b612: its optimizer.py diff touches none of `_co_optimize`, `_better_objective`, `_avoid_priced_switches`, `_relaxed_plans`, `_commit_runs`, `_solve_space` or the `optimize` ladder sites below; it rewrites the `heat_space` line after `_avoid_priced_switches` to `_shipped_and_received`, a textual neighbour (rebase, no revision). R11-OUTSIDE-HYBRID-SOURCE's note (design/R11-OUTSIDE-HYBRID-SOURCE 4f7c96badd) adds a fuel term inside `objective`; this design compares through that same objective. Rests on outside pull request 3529 by Bankaifan (the two-descent stage): credit Bankaifan and pull request 3529 in every commit message and body.

## 1. Measurement at the base

**(a) The scan reproduces, every kernel, null at zero** (unchanged from revision 1, `r11_honest_starts_runs.py scan` under `cloud-setup.sh --kernels`; days of 13 above the better arm by more than 1e-4):

| kernel | duty-cycle | modulating clamped | largest excess | null days moved |
|---|---|---|---|---|
| SkylakeX | 3 [-3,-2,2] | 6 [-8,-6,-5,-1,0,2] | 0.1127 | 0 / 0 |
| Haswell | 2 [-3,-2] | 6 [-8,-6,-5,-1,0,2] | 0.1018 | 0 / 0 |
| Sandybridge | 2 [-3,-2] | 3 [-6,-5,0] | 0.1021 | 0 / 0 |
| Nehalem | 2 [-3,-2] | 3 [-6,-5,0] | 0.1018 | 0 / 0 |

**(b) Cost per inner solve.** The shared-cost spike committed on this ref (the scan's 13 cells, Haswell, `OPENBLAS_NUM_THREADS=1`, one core per install by `taskset`, `time.process_time`): every stage call of every arm timed; *shared* = both + (operand less its first stage call) + (unpriced less its first stage call), each term measured on the same cell. Mean host CPU s per inner solve, Pi s at F = 5 (`D9-criteria.md`, an assumption there):

| install | today (both) | fix3 unshared | fix3 shared | shared − today |
|---|---|---|---|---|
| duty-cycle | 2.72 → 13.6 | 5.51 → 27.6 | 3.74 → 18.7 | 1.02 → 5.1 |
| modulating clamped | 2.94 → 14.7 | 6.08 → 30.4 | 4.19 → 21.0 | 1.25 → 6.3 |

fix3 days above the better arm: 0 of 13 on both installs. fix2 (operand and unpriced only) publishes above today's solve on modulating -2 degC by 0.1152 (revision 1's `coopt_cost.py`): refused.

**(c) Inner solves per cycle.** One `optimize` per cycle (coordinator.py's `_await_optimize`; what-if solves are on demand). Each `_solve()` in `optimize` is one `_optimize_with_dhw` call, and the priced-stop gate is configuration, so every call in a gated cycle is gated:

- first solve, always: optimizer.py:4658 "_warm_start_starts", 1 solve;
- pin release, manual space or hot-water pins only: optimizer.py:4697 "result = _solve()" and optimizer.py:4735 "result = _solve()", 0–3 rounds plus 1 abandon solve;
- hold candidate, a smart-write valve on a store tank with no pins: optimizer.py:4768 "candidate = _solve()", 0–1;
- cap repair, power caps under throttling: optimizer.py:5324 "solve(extras)", 0–3 rounds of 2.

Typical 1 (every scan cell measured 1); hold 2; worst without pins 8; worst with pins 11. Cycle totals, modulating figures, later rungs assumed to cost the first (they carry no warm-start seed, so not more):

| solves per cycle | 1 | 2 | 3 | 4 | 5 | 8 | 11 |
|---|---|---|---|---|---|---|---|
| today | 14.7 | 29.4 | 44.1 | 58.8 | 73.5 | 117.6 | 161.7 |
| fix3 unshared, every rung | 30.4 | 60.8 | — | — | — | — | — |
| fix3 shared, every rung | 21.0 | 42.0 | 63.0 | 84.0 | 105.0 | 168.0 | 231.0 |
| **chosen** (shared, first solve, no pins, no cap repair) | 21.0 | 35.7 | today | today | today | today | today |

B1 is 60 Pi s. Today already exceeds it from 5 solves per cycle (a pre-existing D9 figure, not this group's). Branching every rung moves the first crossing from 5 solves to 3; unshared, to 2.

**(d) The alternative contract.** Per-stage-call lowest (what the stage holds since pull request 3995), zero cost; the published objective then promises only that no stage call shipped above its own lower descent, and sits above a single-arm pipeline on 5–9 of 26 cells per kernel by up to 0.1127.

**Choice: fix3 shared, run on the cycle's first solve only, and only when no rung that changes the solve's constraints can follow it** (no manual pins, no power caps under throttling). Those cycles make at most 2 solves (first plus hold candidate): 18.7–21.0 Pi s, 35.7 with the hold, inside B1. Every other cycle runs today's solve bit for bit and keeps the (d) contract. Published property: on a branched cycle the published objective is at most each one-descent arm of the first solve; the hold candidate is adopted only strictly below that, so the property survives it. On pin-release and cap-repair cycles each rung solves different constraints and the rung ships per-stage-call lowest; the result's documentation says so.

**If the cost fails at the head.** Before handoff the fixer measures, at the merge base and the head, the branched cycle on the scan's cells and on one smart_write store cell (the hold rung): if the head's first-solve figure × 5 exceeds 30 Pi s (half of B1, so the hold rung still fits), or the hold cycle's exceeds 60, the fixer ships nothing, reports the figures as `revalidation failed`, and the group returns to design for (d).

## 2. Shape — owner optimizer.py

Owner: `optimizer.py`, the chain `_solve_space` → `_co_optimize` → `_avoid_priced_switches` in `_optimize_with_dhw`, judged by `_better_objective`; `optimize` decides which solve branches. Caller only: `dhw_planner.py` (each branch re-calls `_dhw_build` as today; no planner change, no second owner).

- `optimize`: the first `_solve()` passes a branch flag, true only when the priced-stop gate holds and `space_pins`, `dhw_pins` are None and caps are not throttled; every other `_solve()` passes false. `_Horizon` gains that one boolean field (default false).
- `_relaxed_plans` and `_solve_space` take a descent arm (both, operand, unpriced; default both). `_solve_space` also accepts the first stage call's relaxed plans, so the operand and unpriced branches commit `relaxed[:1]` and `relaxed[-1:]` of the both branch's first call through `_commit_runs` without descending again.
- `_optimize_with_dhw`, when the flag is set: three branches (both, operand, unpriced) from one snapshot of `_space_avail` and `_dhw_requirement`, each through its own later stage calls, `_co_optimize` and `_avoid_priced_switches`; each scored with the publish's `achieved_objective` expression, extracted into one helper both read; chosen by `_better_objective` (lower finite, ties keep the earlier, order both, operand, unpriced); the winner's state restored; publish once.
- `_better_objective`'s annotation widens to anything with `objective_value`; its body is unchanged.

Invariants: (i) on a branched solve, published ≤ each branch; (ii) flag false → bit-identical to the base; (iii) the both branch is today's solve bit for bit; (iv) the shipped `_space_avail` is the one the shipped plan was scored with.

```
optimize ─ first _solve(branch = gated ∧ no pins ∧ no throttled caps) ─► _optimize_with_dhw
            ├─ both:     solve_space(arm=both) → _co_optimize → _avoid_priced_switches → score
            ├─ operand:  commit(relaxed[:1])  → _co_optimize → _avoid_priced_switches → score
            └─ unpriced: commit(relaxed[-1:]) → _co_optimize → _avoid_priced_switches → score
               _better_objective → restore state → publish once
         ─ later _solve() rungs (hold, pin release, cap repair): branch = false, today's path
```

## 3. Alternatives that lost

- **Branch every rung**: crosses B1 at 3 solves per cycle (63.0), where today crosses at 5; adds 6.3 Pi s per rung.
- **Branch the first solve unconditionally**: a 4-solve cycle (hold plus one cap round) goes 58.8 → 65.1, over B1 where today is inside, to bound a solve whose constraints the next rung replaces.
- **Branch at `optimize` over whole results**: repeats the hot-water LP, the publish simulation and the ladder per arm, and leaves per-solve attributes from the last run.
- **Branch only the first stage call**: cheaper, but does not hold invariant (i) against arms that restrict every call.
- **fix2, (d)**: section 1. **The gate widening** in carry 0: not kept; fix3 makes the gate's extent irrelevant to the property.

## 4. Sibling sites

`git grep -n -e "_relaxed_plans(" -e "_commit_runs(" -e "solve_space(" -e "_better_objective(" -e "_space_avail = " -e "_dhw_requirement = " -e "_solve(" -- custom_components/heatpump_optimizer/optimizer.py`. In: the stage call in `_solve_space`; the three `solve_space` calls; every writer of the two attributes (each branch restores); the four `_solve()` call sites in `optimize` and the repair loop's `solve()` (the first sets the flag, the rest pass false). Out: the space-only path's `_commit_runs` (no re-plan follows its stage call); the repair loop's `_better_objective` (whole results, unchanged).

## 5. Evidence plan

- Failing test first (`tests/features.py`, beside the `_dsp_` duty-switch tests): scan duty-cycle cell at -2 degC (excess 0.0608, all four kernels): published ≤ min(operand, unpriced) + 1e-9, arms computed by the harness's own wrapping of `_relaxed_plans`; red at the base on the objective. Second: published ≤ today's both-only solve on modulating -2 degC (fix2's regression, 0.1152). Third: a pinned cell and a throttled-cap cell are bit-identical to the base (the flag's off side).
- Finder's harness at both ends: `r11_honest_starts_runs.py scan` under `cloud-setup.sh --kernels`, 0 days above at the head; a `coopt` mode built from the shared-cost spike, printing CPU per inner solve and solves per cycle, plus the hold cell.
- Null: the scan's empty pair, 0 of 13 days, arms ship one plan; off-flag goldens bit-identical.
- Cost: section 1's rule, base and head, ×5 against B1, in the body under `## Figures`.
- Mutation targets: the flag's condition in `optimize` (each conjunct), the flag false at the later rungs, the arm switch in `_relaxed_plans` (each side), the relaxed-plan reuse, each branch, the state restore, the shared score helper's call.
- `tests/guard_pins.py`: the `_better_objective` and `_co_optimize` pins re-derived if their text moves.
- Goldens: only priced-stop fixtures with no pins and no throttled caps move, objective down; smart_write store fixtures may also change which plan the hold rung adopts (the bar is the branched objective). Claim each in `tests/golden/claimed_drift.txt` with its direction.

## 6. Hot files, order, carries

Hot: optimizer.py. After R11-OUTSIDE-START-APPROACH (pull request 3907); R11-OUTSIDE-HYBRID-SOURCE and R11-OWNER-WOOD-COST-SAVING land first when ready; rebase and re-measure section 1 at the merge base. `module_excess_loc` counts optimizer.py: a helper moved within the module does not pay it; move it out of the module or ask for the raise before push. Received: carry 0 (items 00652efb), carry 1 (items 1ecbd3b9), both closed by this change on branched cycles and stated as (d) on the rest. No p1/p2 split.

## Notes for the fixer

- The failing test computes the operand and unpriced arms independently of the production arm switch, or mutating the switch moves both sides; at the base it goes red on the published objective, not on a missing parameter. Carry: R11-SEAM-solver-coopt (item 5c1e8a2f)
- A branch helper moved out of `_optimize_with_dhw` but kept in optimizer.py lowers `class_excess_loc`, not `module_excess_loc`. Carry: R11-SEAM-solver-coopt (item 9b47d013)
- The shared score helper reads the weather and publish walk R11-OUTSIDE-HYBRID-SOURCE's invariant (vii) binds once it lands; one helper for comparison and publish. Carry: R11-SEAM-solver-coopt (item e2d6b4a8)
- Assert the shared branches equal the spike's operand and unpriced arms bit for bit before trusting the reuse; key tests on a day common to all four kernels. Carry: R11-SEAM-solver-coopt
- Section 1(b) is Haswell only; revision 1 read Nehalem 1–4 % slower per solve. Measure CPU with nothing else heavy on the host. Carry: R11-SEAM-solver-coopt
