# BLOCKED: r11-nightly-slow-lane-4183-coldrank (PR #4183, P2 of R11-NIGHTLY-COLD-RANK)

Stop by design.md P2 step 6 (design/r11-nightly-cold-rank eba2f64b5f, approved at design-verdict 880b787751) and its verdict's first note: a shipped all-off arm that publishes a zero-power build (rows :4171, :4189-4192 or :492 of P1's site table) is a stop, carrying the per-kernel gap and the published site under item zero-power-builds.

Code: `45822d096a` on handoff/r11-nightly-slow-lane-4183-coldrank (BLOCKED.md rides only on handoff-wip). It is 7544061f merged with origin/main 00464f7d18 (#4208's P1), plus the design's P2 shape: the in-stage rank is deleted, `_OFF` is an arm `_lowest_arm` runs first (first=None), `_solve_space` returns `_lower_bound_start` on it undescended, and `_better_objective(descended, off)` ranks them, with ties going to the descended plan. #4183's killed_by rows for the deleted rank are removed. tests/features.py's cold check is rewritten in place. tests/features_plan.py gains the off/tie rows and the combi row's all-off assertion. docs/how-it-works.md is rewritten.

## The refusing measurement

Command (scratch probe; it execs P1's own `_wf_*` pairing from tests/features_model.py on the same wood_coil fade-8 kW fixture; `force` makes `_better_objective` ship the all-off arm, the reviewer's forced predicate moved to the arm's rank):

    bash tools/audit/seat/cloud-setup.sh --kernels python3 coil_probe.py <worktree> {no|force} fade8

Natural (P1's checks, every kernel): green.

    SkylakeX    0.0000 K  0.000000 kW  P=B=Q=_co_optimize
    Haswell     0.0164 K  0.000084 kW  P=B=Q=_co_optimize
    Sandybridge 0.0002 K  0.000002 kW  P=B=Q=_co_optimize
    Nehalem     0.0430 K  0.000067 kW  P=B=Q=_co_optimize
    cloud-setup kernels: ran SkylakeX Haswell Sandybridge Nehalem

Forced (the all-off arm ships): red on every kernel, the same figure on each.

    fade8: wood_ok=False draws_ok=False space_sum=0.000 zero_steps=96/96 | max |priced - published coil read| 0.0622 K over 96 steps; max |credited - applied| 0.000580 kW over 96 steps (96 coil calls); P=_optimize_with_dhw B=_optimize_with_dhw Q=_co_optimize
    (x4: SkylakeX, Haswell, Sandybridge, Nehalem)

Published site: the entry build (optimizer.py `_optimize_with_dhw`, `_dhw_build(... wood_temps=planner._dhw_coil_wood_forecast(h))`). The arm's `_co_optimize` replan (Q) has a schedule outside the 1e-4 adoption tolerance and is not adopted, so this is the :4189-4192 row (or :4171). The 0.0622 K gap is the zero hot-water-power wood forecast against a walk that runs the hot water. Both caps are breached (draws 5.8e-4 > 2e-4 kW), so per the verdict's second note this is a credited-draw defect as well as a wood gap. For comparison, #4183's head (7544061f) under its forced predicate read 3.51-4.24 K (design.md P2 alternatives).

The fix sits in the entry build's / `_co_optimize`'s seam (price the entry build at the arm's own walk, or adopt the arm's replan), outside P2's approved shape. That makes it a design question for the orchestrator. It is not this seat's departure to make (fixer.md step 17, "a departure is raised, not made").

## Also measured (for whoever resumes)

- The natural pre-existing gap at main: wood_coil with a constant 8 kW external heat is red at origin/main 00464f7d18, at the pre-change merge and at this head alike (1.5657 K, 0.013257 kW; P=B=_optimize_with_dhw, Q=_co_optimize; shipped plan descended, 109.5 kWh). This is the same zero-power-builds row reached naturally, independent of #4183. Carry: R11-NIGHTLY-COLD-RANK (item zero-power-builds)
- D12 (c): the "cold ranking fires" wood-coil row. At this head the cold ranking is gone. The natural fixtures that reach the all-off arm's win are the forced row above and the combi row. The const-8 row is red before and after alike, so it cannot serve as the before-red/after-green row.
- Combi store (D12 row): with this head's arm, the combi `_SA_ROWS` house ships the all-off arm at every outdoor temperature probed (0 / 5 / 9 degC). Its objective is lower than the descended both arm's: 16.93 vs 22.77, 20.07 vs 22.62, 21.92 vs 22.14. Room minimum is unchanged. predicted_cost at 0 degC is 6.00 vs main's 7.75. This is a material behaviour change for combi installs (space schedule all zero, compressor all labelled hot water). It needs the orchestrator's or the owner's eye before it ships.
- Golden drift vs 00464f7d18 (`env_drift.py --all`): NO UNCLAIMED DRIFT, 56 scenarios. start_below_band still moves (218 leaves; claim present, its text describes #4183's old rank).
- tests/features_plan.py at this head: ALL 203 FEATURE CHECKS (PLAN SEAM) PASSED. tests/features_model.py: exit 0 (P1's checks green, natural).
- (b) owner replay (`python3 tests/replay.py --one tests/replay/owner-2026-10-30-away.json`, two draws, same container, concurrently): this head cpu_ratio 521.5125 / 500.6338, loop_cpu_ratio 0.2251 / 0.2049, peak_kib 2894.3 / 2889.7. Pre-change merge d5b99183b3: cpu_ratio 533.2458 / 511.2875, loop_cpu_ratio 0.2349 / 0.2174. COST_BUDGETS: cpu_ratio 589.6842, loop_cpu_ratio 0.2154. cpu_ratio is under budget on both draws. loop_cpu_ratio is over on the first draw at both trees alike, so it is environmental, and the draws run concurrently. No budget is raised.

Question: P2's all-off arm publishes the entry build priced at a zero-power wood forecast whenever it ships on a wood-coil install (0.0622 K / 5.8e-4 kW on all four kernels). Does the orchestrator route the entry-build pricing fix (zero-power-builds) ahead of P2, or amend P2's shape so that the all-off arm prices its hot water at its own walk?

Carry: R11-NIGHTLY-COLD-RANK (item zero-power-builds)

## body_push.sh exit 4 (CARRY-LANDED), at code head 45822d096a

Command: `bash tools/audit/seat/body_push.sh r11-nightly-slow-lane-4183-coldrank BODY.md`; the body is kept at handoff-wip/r11-nightly-slow-lane-4183-coldrank-body 05f04cfd62. The relay folds the two carries (R11-NIGHTLY-COLD-RANK, item zero-power-builds) and re-runs body_push.sh.

```
fill-red: `## Red checks` already names tests / mutation; nothing written
ref_privacy (body) ok: no host identity in the body
review-packet handoff: no group at 45822d096a3c, 0 live, 0 dispatched carries, 0 refused
CARRY-MISSING R11-NIGHTLY-COLD-RANK body item 37a22cf0: not in its brief or carries: '- The all-off arm publishes the zero-power entry build when it ships on a wood-coil install (0.0622 '
CARRY-MISSING R11-NIGHTLY-COLD-RANK body item d4cb77aa: not in its brief or carries: "- The combi store's plan moves to all-off (space schedule zero) under the arm; to be ruled with the "
CARRY-LANDED: 2 missing
body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
body_push: REFUSED CARRY-LANDED
body_push: refused body kept at handoff-wip/r11-nightly-slow-lane-4183-coldrank-body 05f04cfd627e859354e5a3944e3009ff16bee8b4
```
