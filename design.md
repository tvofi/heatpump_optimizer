# Design: R11-NIGHTLY-COLD-RANK — P2 re-cut: the all-off arm prices its hot water at its own walk (revision 5)

Base: origin/main `d1adf2a41311aacebc7b934aadd71fc076bbb1be` (contains P1, #4208 `00464f7d18`). Code read at the base and at the P2 fixer's head `45822d096a` (handoff/r11-nightly-slow-lane-4183-coldrank). Inputs read in full: design `eba2f64b5f` and its approval `880b787751`; BLOCKED.md at `f6d394e483` and `db992cb3fe`; verdict/4183 at `0abf9a250a` (the `blocked 7544061f` verdict). P1 stands as merged. Line numbers below are at the base unless marked `45822d096a`.

## The defect, restated from the measurement

On the all-off arm the space plan is fixed: `_lower_bound_start` of its scope, never descended. Its hot water still comes from the entry build (`_optimize_with_dhw`, optimizer.py:5909), priced at `_dhw_coil_wood_forecast(h)`: zero space power *and* zero hot-water power. In the arm, `_co_optimize` re-plans at `_dhw_coil_wood_forecast(h, space, dhw)`. It adopts that replan only on score, and the arm's re-solve returns the same lower bound, so the replan loses. The entry build then ships: the :4189-4192 row of P1's site table. Forced, that is 0.0622 K and 5.8e-4 kW on all four kernels (BLOCKED.md). Both P1 caps are breached, so this is a credited-draw defect as well as a wood-only gap (verdict note 2). The :4171 row (coil credits nothing at the true wood, so no replan happens) and the :492 row (`_avoid_priced_switches`, priced at `_dhw_coil_wood_forecast(h)`) are reachable on the same arm by the same route.

**Unreachability is refuted, not assumed.** The arm exists to win on the day the wood tank carries the house (`_lower_bound_start`'s docstring, D0-s3-02). The fixer measured the combi `_SA_ROWS` house shipping it naturally at 0, 5 and 9 °C. So the shape must make the publication impossible; showing the predicate unreachable is not an option.

## Shape (owning seam: optimizer.py, solver-coopt; callers unchanged)

**Invariant OFF-SELF-PRICED.** Every all-off result that `_lowest_arm` ranks carries a hot-water build with these properties:
- its `wood_temps` is `_dhw_coil_wood_forecast(h, S, D_prev)`, where S is the arm's shipped space plan and D_prev is `np.allclose(..., atol=1e-4)` to the schedule it ships;
- that build is the object published through `_realize_joint`;
- its requirement is the arm's `kept[1]`.

So P1's pairing yields P = B = Q = that build, with no allclose fallback to another build. No zero-power build (:5909, :492) and no unadopted entry can be the published object on this arm. When the arm cannot meet the invariant, it is withdrawn, never ranked. That makes the forced predicate unable to ship a violating plan: the plan never reaches `_better_objective`.

**Data flow, the all-off arm only** (`arm_through`, optimizer.py:5973 at `45822d096a`):

```
space_of(entry) -> S0   (unchanged: _lower_bound_start, no descent)
_co_optimize(...)       (unchanged: combi flux exchange; pin-contention replan)
coil absent  -> _avoid_priced_switches as today -> realize -> walk      (byte-identical to 45822d09)
coil present -> no switch candidate; self-pricing loop, at most 3 rounds:
                  wood_k = forecast(h, S_k, D_k)
                  D_k+1  = _dhw_build(planner, h, p_max, space_demand=S_k, wood_temps=wood_k)
                  S_k+1, status, score = space_of(D_k+1.schedule, None)   (no descent; refreshes _space_avail)
                  converged: allclose(D_k+1, D_k, 1e-4) and allclose(S_k+1, S_k, 1e-6)
                     -> ship D_k+1, _dhw_requirement = its requirement
                not converged after 3 -> arm returns None
_lowest_arm: off = through(_OFF, None); a None off is skipped; else _better_objective(shipped, off) as today
```

The loop always ships its own last build, even when round 1 converges, never the incoming entry object. "Coil present" means the arm's `_dhw_coil_wood_forecast` is not None. The descended arms, the space-only path, `_solve_space`, `_better_objective` and the tie rule are unchanged from `45822d096a`. No payload key, entity attribute or public signature changes. The loop is a module function beside `_lowest_arm`. It shares one "build at this walk" helper with `_co_optimize`'s replan (optimizer.py:4176-4196): the replan becomes that helper's one round. That sharing is the first line payment (below).

**Alternatives, each lost on code:**
- **Price the entry and :492 builds at their own walk on every arm.** This is the general zero-power-builds fix. The entry build precedes the space solve, so it cannot know S: the forecast would be circular. It would also move every coil golden on the descended arms. It is the `_co_optimize` seam's item, not P2's (carry below).
- **Gap check in production** (ship off only if its pricing gap is ≤ 0.05 K). This puts a test cap into production and still ships a mispriced plan up to the cap. The loop removes the mispricing.
- **No all-off arm on coil installs.** This drops the exact day D0-s3-02 adds the arm for (a house the wood tank carries), a measured-optimality loss.
- **Keep the switch candidate on the arm, then run the loop.** The loop's rebuild drops the candidate's placement ban, so the candidate is undone. Carrying the ban and its acceptance rule through the loop would double the arm's builds. Without a coil, :492 is not zero-power priced (`wood_temps` None), so the skip applies only with a coil.
- **The previous shape alone** (tie to descended): forced 0.0622 K / 5.8e-4 kW (BLOCKED.md).

## What the fixer keeps from `45822d096a`, and what changes

Resume from `45822d096a` (fixer.md). Merge origin/main by `remerge_main.sh` first.

- **Keep `ef2bcb5cc7`:** `_OFF`; `_lowest_arm` runs off first with `first=None`, then ranks it last; the `_solve_space` off branch; the fifth start's removal; the deleted rank's killed_by rows.
- **Keep `901ffaa66c`:** the tie, order and combi rows. Rewrite the docs/how-it-works.md paragraph to state the self-pricing loop and the withdrawal.
- **Keep `45822d096a`'s line payment.**
- **Rewrite the start_below_band line in tests/golden/claimed_drift.txt:** its text describes #4183's removed in-stage rank. The direction is re-measured, and `claims-for:` stays equal to `VERSION`.
- **Change:** `arm_through`'s off path (switch candidate skipped with a coil; the loop added); the shared build helper; `_lowest_arm` skips a None off arm.
- **tests/features.py:** its lines may only fall (tests/features_frozen_budgets.json). Any check that `45822d096a` grew there moves to tests/features_model.py (P1's home) or tests/features_plan.py.

## Evidence, by file (fixer.md steps 2–4)

All of these go in tests/features_model.py, in P1's `_wf_*` style: spies through `_wf_pair`/`_wf_verdict`, the site column printed. Every row runs under `cloud-setup.sh --kernels` on SkylakeX, Haswell, Sandybridge and Nehalem.

- **T1, the failing test first.** The BLOCKED probe's fixture (wood_coil, constant fade-8 kW external heat) is committed as a row, with `_better_objective` forced to return its right argument. Both P1 checks must pass, and the site must be the loop's build. Red at `45822d096a` (0.0622 K / 5.8e-4 kW).
- **T2:** T1 with `start_price > 0` and priced stops. The arm ships and no :492 build exists on it (spy count 0).
- **T3, withdrawal.** The build is spied to alternate two schedules. The off arm returns None, `_better_objective` never receives it (spy on its arguments), the descended arm ships, and P1 is green.
- **T4, natural:** P1's merged checks are unchanged and green.
- **Null control:** every coil-absent golden is byte-identical against `45822d096a` and against the base (`env_drift.py --all`, NO UNCLAIMED DRIFT). The const-8 row stays red before and after alike: it is the descended arm's :5909 row (1.5657 K at main), not this arm's.
- **Mutation targets:**
  - The convergence allclose made always-true: a pure-function row over a stub planner whose schedule moves with wood, where round 1 does not converge, fails.
  - Ship the incoming object instead of the last build: T1 fails on site.
  - The None return replaced by the last build: T3 fails.
  - The coil-present switch skip deleted: T2 fails.
  - `_better_objective` argument order: the kept tie row.
- **Cost, priced (no raise):**
  - Per coil cycle the arm adds at most 3 × (one `simulate_trajectory_with_dhw` + one `_dhw_build` + one no-descent scope) and drops one switch re-solve.
  - The fixer prints `_dhw_build` and simulation calls per cycle, and `tests/replay.py --one tests/replay/owner-2026-10-30-away.json` cpu_ratio and loop_cpu_ratio, at the base and at the head, interleaved in one container, three draws each, medians compared under `COST_BUDGETS`. It also runs tests/stress.py's per-scenario ratios.
  - loop_cpu_ratio already read over its entry on one draw at both trees (BLOCKED.md). A median over is a stop, never a raise.
- **Gate:** `tests/structure.py`, paid by code or a stop; scoped prepr only; `vacuous_probe.py` lines answered; `mutation_table.py --pin-killed`.

## D12 matrix (`enumerate.py d12-cells`; each row tested on four kernels; null control above)

| setup | all-off arm after the re-cut | row |
|---|---|---|
| no DHW | no arm (space-only path unchanged) | space-only goldens byte-identical |
| DHW, no coil, no buffer | as `45822d096a` | tie/order rows kept |
| DHW, no coil, buffer | as `45822d096a` | buffer row: finite objective, P1 n/a |
| DHW + wood coil, no buffer | self-pricing loop | T1, T3, T4 |
| DHW + wood coil, buffer | self-pricing loop | T1 variant with buffer |
| DHW + coil, priced stops | loop, no switch candidate | T2 |
| combi store (no coil) | flux exchange; ships naturally at 0/5/9 °C | combi row asserts room min ≥ the descended arm's and a lower achieved objective |
| forced-on pins | off = pin floor; loop re-scopes S | pin row with a coil, S converged |
| two zones, mixing valve, cooling | through bounds and objective | one row each: finite objective, ranked |

## Hot files, serial position, carries

Hot files: optimizer.py, tests/features_model.py, tests/features_plan.py, docs/how-it-works.md, tests/golden/claimed_drift.txt. Serial position: P1 (merged) → P2 (#4183). No p1/p2 grader split is owed: P2 registers no grader.

Carry: R11-NIGHTLY-COLD-RANK (item zero-power-builds: the descended arms' :5909 and :492 rows, reached naturally by the const-8 wood_coil fixture at main, 1.5657 K / 0.013257 kW; owner: the `_co_optimize` seam, routed by the orchestrator; out of P2's arm)
Carry: R11-NIGHTLY-COLD-RANK (item combi-off-ship: the combi house ships the all-off arm naturally, predicted_cost 6.00 vs main's 7.75 at 0 °C; this follows D0-s3-02's lowest-achieved-objective rule; P2's body states it with the room-min control, for the orchestrator's ruling before merge)
Carry: R11-NIGHTLY-COLD-RANK (item cost-baseline: the three-draw median comparison above)
