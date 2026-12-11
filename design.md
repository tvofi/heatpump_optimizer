# Design: R11-NIGHTLY-COLD-RANK — P2 re-cut: the all-off arm prices its hot water at its own walk (revision 6)

Revises design `2627c50df06cc3ea462b8ab6aedce753c209e4a3` against verdict `2285a016fb` (`revise 2627c50d class-open`). Changed: the invariant and loop now price at the walk's inputs (revise point 1, clamped install). The D12 matrix gains the clamped rows and the wood-reading rows (revise point 2), and the verdict's three fixer notes are carries. Everything else stands as reviewed.

Base: origin/main `d1adf2a41311aacebc7b934aadd71fc076bbb1be` (contains P1, #4208 `00464f7d18`). Code read at the base and at the P2 fixer's head `45822d096a` (handoff/r11-nightly-slow-lane-4183-coldrank). origin/main is now `9fcab2c0e8`. Its optimizer.py hunks since the base are R11-OUTSIDE-HYBRID-SOURCE-P2's (`_source_capped`, the source-cost terms). None of them touch `arm_through`, `_realize_joint`, `_shipped_and_received` or `_dhw_coil_wood_forecast`, so the shape below is unaffected. The fixer still runs `remerge_main.sh` first and re-reads that diff (designer.md step 9). Inputs read in full: design `eba2f64b5f` and its approval `880b787751`; BLOCKED.md at `f6d394e483` and `db992cb3fe`; verdict/4183 at `0abf9a250a` (the `blocked 7544061f` verdict). P1 stands as merged. Line numbers below are at the base unless marked `45822d096a`.

## The defect, restated from the measurement

On the all-off arm the space plan is fixed: `_lower_bound_start` of its scope, never descended. Its hot water still comes from the entry build (`_optimize_with_dhw`, optimizer.py:5909), priced at `_dhw_coil_wood_forecast(h)`: zero space power *and* zero hot-water power. In the arm, `_co_optimize` re-plans at `_dhw_coil_wood_forecast(h, space, dhw)`. It adopts that replan only on score, and the arm's re-solve returns the same lower bound, so the replan loses. The entry build then ships: the :4189-4192 row of P1's site table. Forced, that is 0.0622 K and 5.8e-4 kW on all four kernels (BLOCKED.md). Both P1 caps are breached, so this is a credited-draw defect as well as a wood-only gap (verdict note 2). The :4171 row (coil credits nothing at the true wood, so no replan happens) and the :492 row (`_avoid_priced_switches`, priced at `_dhw_coil_wood_forecast(h)`) are reachable on the same arm by the same route.

**Unreachability is refuted, not assumed.** The arm exists to win on the day the wood tank carries the house (`_lower_bound_start`'s docstring, D0-s3-02). The fixer measured the combi `_SA_ROWS` house shipping it naturally at 0, 5 and 9 °C. So the shape must make the publication impossible; showing the predicate unreachable is not an option.

## Shape (owning seam: optimizer.py, solver-coopt; callers unchanged)

**Walk inputs.** W(S, D) is what `arm_through` hands `simulate_trajectory_with_dhw`. First `_realize_joint(clamp, S, D, p_min, p_max)` gives (S~, D~). Then the walk receives heat = `_shipped_and_received(self, S~, D~, self._space_avail)[2]` and D~. On an unclamped install with no approach or duty legs, W(S, D) = (S, D), the same objects. On a clamped install (`compressor_modulation=on_off`, `levels_clamped`), D~ is `project_planned_levels(D)` and S~ is `project_space_against(S, D~)` (optimizer.py:179-195 at `45822d096a`). In that case W differs from (S, D), and the walk reads the projected pair.

**Invariant OFF-SELF-PRICED (against what `_realize_joint` returns).** Every all-off result that `_lowest_arm` ranks carries a hot-water build B with these properties:
- `B.wood_temps` is `_dhw_coil_wood_forecast(h, *W(S, D_prev))`, where S is the arm's space plan and D_prev is `np.allclose(..., atol=1e-4)` to the realised schedule it ships. So the coil read B priced is the read of the walk that publishes;
- `B.schedule` is the one input to the one `_realize_joint` call whose output carries the shipped `dhw`. P1's `_wf_pair` requires that call to be unique (`_wf_one` over joints, tests/features_model.py:1859). On an unclamped install `_realize_joint` returns `dhw` itself, so a second call on the last build would match twice and refuse;
- its requirement is the arm's `kept[1]`.

So P1's pairing yields P = B = Q = that build, with no allclose fallback to another build. No zero-power build (:5909, :492) and no unadopted entry can be the published object on this arm. When the arm cannot meet the invariant, it is withdrawn, never ranked. That makes the forced predicate unable to ship a violating plan: the plan never reaches `_better_objective`.

**Data flow, the all-off arm only** (`arm_through`, optimizer.py:5973 at `45822d096a`):

```
space_of(entry) -> S0   (unchanged: _lower_bound_start, no descent)
_co_optimize(...)       (unchanged: combi flux exchange; pin-contention replan)
coil absent  -> _avoid_priced_switches as today -> realize -> walk      (byte-identical to 45822d09)
coil present -> no switch candidate; self-pricing loop, at most 3 rounds:
                  (H_k, D~_k) = W(S_k, D_k)                         (realise, then received heat)
                  wood_k = forecast(h, H_k, D~_k)
                  D_k+1  = _dhw_build(planner, h, p_max, space_demand=S_k, wood_temps=wood_k)
                  S_k+1, status, score = space_of(D_k+1.schedule, None)   (no descent; refreshes _space_avail)
                  (H_k+1, D~_k+1) = W(S_k+1, D_k+1)
                  converged: allclose(D~_k+1, D~_k, 1e-4) and allclose(H_k+1, H_k, 1e-6)
                     -> ship (S~_k+1, D~_k+1, H_k+1) as computed in that round; _dhw_requirement = D_k+1's
                        (arm_through does NOT call _realize_joint again on this path)
                not converged after 3 -> arm returns None
_lowest_arm: off = through(_OFF, None); a None off is skipped; else _better_objective(shipped, off) as today
```

The loop always ships its own last build, even when round 1 converges, never the incoming entry object. Convergence is tested on the realised walk inputs, the pair the walk reads, and not on the planner's levels. So on a clamped install the forecast that priced D_k+1 was taken at a pair allclose to the one published. W is one helper: `arm_through`'s non-loop path calls it once in place of its current `_realize_joint` + `_shipped_and_received` lines, and the loop calls it each round, so the two cannot drift. The walk then runs on the W of the last round, so exactly one `_realize_joint` output is the shipped object.

"Coil present" means the arm's `_dhw_coil_wood_forecast(h)` is not None. That is false in two cases (dhw_planner.py:812 at `45822d096a`): the coil is inactive, or `h.initial_state.wood_tank_temperature` is None. The second case is a configured coil whose top wood probe reads stale or missing: `wood_mean_temperature` (external_heat.py:79-94) returns None when top is None, and coordinator.py's two-tank reader then falls back to the single-tank abstraction. Both cases take the coil-absent branch. The predicate is evaluated once per arm. Within one solve it cannot change between rounds: the None test reads only `h.initial_state`, which the loop never writes. The pure row in the evidence below shows this rather than assuming it, so the loop carries no unreachable mid-loop None branch for the mutation table to flag as vacuous. The descended arms, the space-only path, `_solve_space`, `_better_objective` and the tie rule are unchanged from `45822d096a`. No payload key, entity attribute or public signature changes. The loop is a module function beside `_lowest_arm`. It shares one "build at this walk" helper with `_co_optimize`'s replan (optimizer.py:4176-4196): the replan becomes that helper's one round. That sharing is the first line payment (below).

**Alternatives, each lost on code:**
- **Price the entry and :492 builds at their own walk on every arm.** This is the general zero-power-builds fix. The entry build precedes the space solve, so it cannot know S: the forecast would be circular. It would also move every coil golden on the descended arms. It is the `_co_optimize` seam's item, not P2's (carry below).
- **Gap check in production** (ship off only if its pricing gap is ≤ 0.05 K). This puts a test cap into production and still ships a mispriced plan up to the cap. The loop removes the mispricing.
- **No all-off arm on coil installs.** This drops the exact day D0-s3-02 adds the arm for (a house the wood tank carries), a measured-optimality loss.
- **Keep the switch candidate on the arm, then run the loop.** The loop's rebuild drops the candidate's placement ban, so the candidate is undone. Carrying the ban and its acceptance rule through the loop would double the arm's builds. Without a coil, :492 is not zero-power priced (`wood_temps` None), so the skip applies only with a coil.
- **The previous shape alone** (tie to descended): forced 0.0622 K / 5.8e-4 kW (BLOCKED.md).
- **Clamped install: converge on the planner's (S, D) and add only a test row** (verdict point 1's first option). On `on_off` the walk reads `project_planned_levels(D)`. A build priced at unprojected D then carries the projection's difference into the coil read, so the P1 wood cap holds only where the projection happens to be small. Pricing at W removes the difference by construction, and on an unclamped install W is the identity. The clamped row is kept as the test of it.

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
- **T5, clamped install.** The T1 fixture with `clamp_planned_levels` True (`compressor_modulation=on_off`) and the arm forced. Both P1 caps are asserted, with P = B = Q = the loop's last build, on four kernels. Non-vacuity first: the row asserts that `_realize_joint` changes the shipped pair on this fixture (`max |D~ - D| > 1e-3`). If it does not, the fixer raises `p_min` until it does and records the value. The row also asserts that the published `dhw` is the output of exactly one `_realize_joint` call. It is red with the loop priced at (S_k, D_k) instead of W, which is the mutation target below.
- **T6, coil configured, wood reading absent.** The T1 fixture with `h.initial_state.wood_tank_temperature = None` (`CONF_WOOD_TANK_TOP_ENTITY` configured but stale or unavailable; `wood_mean_temperature` then returns None whatever `CONF_WOOD_TANK_BOTTOM_ENTITY` reads, so the row runs once with bottom present and once with it absent). It asserts three things. First, the loop's build spy counts 0. Second, the switch candidate path runs as at `45822d096a`. Third, the shipped schedule, status and achieved objective are byte-identical to `45822d096a`'s on the same fixture, run in the same container by `git worktree` at that SHA, with the arrays compared by `tobytes()`. P1's caps are n/a here: the build's `wood` is None, and the walk takes the single-tank fallback. The row also asserts that the published walk applies no coil credit (applied draws equal raw). If that is red, it is a defect at `45822d096a` outside this arm, so the fixer stops and reports it rather than repairing it inside P2.
- **Pure row, predicate stability.** At the T1 and T6 fixtures, `_dhw_coil_wood_forecast(h, H, D)` is None-or-not identically for `(None, None)`, for the entry pair and for a perturbed pair (every level +0.5 kW). This is the measurement behind the "evaluated once" claim above.
- **Null control:** every coil-absent golden is byte-identical against `45822d096a` and against the base (`env_drift.py --all`, NO UNCLAIMED DRIFT). That includes clamped no-coil goldens: W is the same two calls in the same order there. The coil-configured, wood-reading-None cell (T6) is byte-identical to `45822d096a` too. Its control is the predicate mutation above: the row must go red with the predicate read as "coil active" only, or the row is vacuous. The const-8 row stays red before and after alike: it is the descended arm's :5909 row (1.5657 K at main), not this arm's.
- **Mutation targets:**
  - The convergence allclose made always-true: a pure-function row over a stub planner whose schedule moves with wood, where round 1 does not converge, fails.
  - Ship the incoming object instead of the last build: T1 fails on site.
  - The None return replaced by the last build: T3 fails.
  - The coil-present switch skip deleted: T2 fails.
  - `_better_objective` argument order: the kept tie row.
  - The loop's forecast taken at (S_k, D_k) instead of W(S_k, D_k): T5 fails on the wood cap.
  - `arm_through` calls `_realize_joint` again after the loop: T1 refuses in `_wf_pair` (two joints).
  - The coil-present predicate read as "coil active" only, ignoring the None wood reading: T6 fails (build spy count above 0).
  - The cost line also prices W: two array projections and one `_shipped_and_received` per round, measured inside the three-draw median below. It is not a separate budget.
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
| DHW + coil, clamped (`compressor_modulation=on_off`) | loop priced and converged at W; ships the loop's realised pair, the walk reads that pair | T5 |
| DHW, no coil, clamped | as `45822d096a` (W is the same two calls `arm_through` makes today) | clamped no-coil row: shipped schedule byte-identical to `45822d096a` |
| DHW + coil configured, top wood probe stale/missing, bottom either way (`wood_mean_temperature` returns None when top is None, external_heat.py:79-94) | coil-absent branch: no loop, switch candidate kept, single-tank fallback; as `45822d096a` | T6, run with bottom present and with bottom absent |
| DHW + coil, top probe only (bottom absent) | the reading is `top - 5.0`, not None: loop | T1 variant with the bottom probe absent |
| combi store (no coil) | flux exchange; ships naturally at 0/5/9 °C | combi row asserts room min ≥ the descended arm's and a lower achieved objective |
| forced-on pins | off = pin floor; loop re-scopes S | pin row with a coil, S converged |
| two zones, mixing valve, cooling | through bounds and objective | one row each: finite objective, ranked |

## Hot files, serial position, carries

Hot files: optimizer.py, tests/features_model.py, tests/features_plan.py, docs/how-it-works.md, tests/golden/claimed_drift.txt. Serial position: P1 (merged) → P2 (#4183). No p1/p2 grader split is owed: P2 registers no grader.

Carry: R11-NIGHTLY-COLD-RANK (item zero-power-builds: the descended arms' :5909 and :492 rows, reached naturally by the const-8 wood_coil fixture at main, 1.5657 K / 0.013257 kW; owner: the `_co_optimize` seam, routed by the orchestrator; out of P2's arm)
Carry: R11-NIGHTLY-COLD-RANK (item combi-off-ship: the combi house ships the all-off arm naturally, predicted_cost 6.00 vs main's 7.75 at 0 °C; this follows D0-s3-02's lowest-achieved-objective rule; P2's body states it with the room-min control, for the orchestrator's ruling before merge)
Carry: R11-NIGHTLY-COLD-RANK (item cost-baseline: the three-draw median comparison above)
Carry: R11-NIGHTLY-COLD-RANK (item coil-goldens: the null control above covers coil-absent goldens only. The loop changes the all-off arm's achieved objective on every coil golden, which can flip `_better_objective`. Run `env_drift.py --all`. Claim any coil-present drift by direction in tests/golden/claimed_drift.txt with `claims-for:` equal to `VERSION`, or state in the body that none moved. A fixture claimed here is never also may-drift.)
Carry: R11-NIGHTLY-COLD-RANK (item outer-plan-fields: after `_lowest_arm`, `_optimize_with_dhw` still reads the entry build's `floor_temps`, `ready_temps`, `draw_rates` and `windows_text` (`45822d096a`:5910-5914), and the settle reads `dhw_floor_temps[-1]`. A shipped loop build publishes its schedule and requirement beside the entry build's other fields. That matches today's adopted `_co_optimize` replan, so it is not P2's defect. T1 and T5 also assert that the published DHW floor is the loop build's requirement (`kept[1]`).)
Carry: R11-NIGHTLY-COLD-RANK (item withdrawal-rate: T3's withdrawal drops the D0-s3-02 arm on the cycle it fires. The fixer prints the count of coil cycles that withdraw the arm, out of all coil cycles, in `tests/replay.py --one tests/replay/owner-2026-10-30-away.json` and in tests/stress.py, at the head. The count goes in the body's `## Figures` with its enumerator, so a D0 loss is measured, not assumed zero. A non-zero count is reported to the orchestrator under the combi-off-ship ruling, not repaired inside P2.)
Carry: R11-NIGHTLY-COLD-RANK (item clamped-noncoil-pricing: on a clamped install the descended arms' builds are also priced at the unprojected pair through `_co_optimize`'s replan (optimizer.py:4176 at `45822d096a`). This is the zero-power-builds seam's item, routed beside it. P2 does not change those arms.)
