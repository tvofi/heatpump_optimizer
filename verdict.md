Design review: revise 1f76cda741e3d59bba38a2662ea2762ce06556a3 product-tradeoff-regression

Reviewed from a detached worktree at 1f76cda741; code read at base 448d4ad113.

## Revise points

1. product-tradeoff-regression: design.md "Shape" / "Sibling sites" row optimizer.py:2216 / "Data flow" claim the all-off arm is unchanged ("off arm unchanged", "loop, no descent; unconverged -> None (as today)"). Two parts of the shape change it on a coil, and no finding names that change:
   (a) Deleting the coil replan in `_co_optimize` (optimizer.py:4283-4288, coil half of :4293) applies to every arm: `arm_through` (optimizer.py:6027-6031) calls `_co_optimize` on `_OFF` too, so the off arm's loop seed becomes the entry pair (S0, D0) where today it can be the adopted coil and pin replan.
   (b) The shared helper builds at `space_demand=np.where(pinned(S, D), p_max, S)`. The off arm's loop builds at `space_demand=space` today (optimizer.py:2216). On `_OFF`, S is `_lower_bound_start` (optimizer.py:5188-5189), so `pinned` (optimizer.py:4282) is true on every hot-water step where `space_headroom` (duty_legs.py:401-414) is at or under 1e-3, i.e. every step DHW takes at the ceiling. Each off-arm round's build therefore changes.
   The off arm is the arm whose withdrawal BLOCKED.md finding (3) rules correct, and `_off_breaches_hot_water` (optimizer.py:2195) reads its shortfall. Fix wanted, either of:
   - keep the off arm byte-identical: the coil-branch deletion and the `pinned` mask apply on descended arms only, the off arm keeps `space_demand=S` and today's `_co_optimize` pass, and an off-arm byte-identity row on a coil fixture is added (T3's off-arm figures and withdrawal unchanged, under both NPY settings); or
   - name the off-arm change, say why it must move with the fix, and add its evidence: a T3 off-arm withdrawal row under both NPY settings, and off-arm coil goldens added to the claim plan, which today names only the descended arms.

## Decisions routed

- decision: orchestrator: serial order against R11-COLD-RANK-BOUND-REMEASURE (not-started, hot file optimizer.py, seam `_off_breaches_hot_water`, the off-arm withdrawal bound). The note says "Serial position: first; no after edge" without naming it. Its bound reads the off arm's published walk, which this group's loop produces.

## Notes for the fixer (carried, not revise points)

- The priced-switch candidate on a descended coil arm is still adopted by `_hot_water_better` against the incumbent's `kept_requirement` (optimizer.py:480-519), which is the entry build's requirement priced at zero power. The note's own `_co_optimize` argument says a mispriced incumbent is not a valid comparator. State why that comparison is sound here, or price the incumbent at W before comparing. Carry: R11-ZERO-POWER-BUILDS-T3 (item switch-comparator)
- The D12 row "combi store | ... the loop runs if coil present" cannot be reached: `combi_tank_active` requires `not self.dhw_coil_active` (thermal_model.py:320-325). The row is the combi path's byte-identity only, and it pins nothing about the loop. Carry: R11-ZERO-POWER-BUILDS-T3 (item combi-row-unreachable)
- The spike's figures are for a shape without the `pinned` mask, without the carried `ban` and without the switch candidate. The T3 and P1 figures and the non-convergence residual (0.0038-0.0166 K) must be re-measured on the shape as built, under both NPY settings, before they are cited. Carry: R11-ZERO-POWER-BUILDS-T3 (item spike-shape-remeasure)

## Checked without a point

- Owning seam: solver-coopt functions only, all in optimizer.py; the four `_dhw_coil_wood_forecast(` sites (optimizer.py:488, 2216, 4283, 5965) match the tree.
- Evidence plan: T3 and P1 are red at the base with AVX512 off; the const-8 row is red at the base on any dispatch; the harness is BLOCKED.md's; the null control (AVX512 on) moves; the claim file named is tests/golden/claimed_drift.txt.
- Sibling designs: R11-SEAM-solver-coopt, R11-DHW-CANDIDATE-STAGE, R11-D12-clamped-caps and R11-OUTSIDE-HONEST-STARTS-RUNS are done in the roster at ad0be4b9. r11-nightly-cold-rank is carries-open, and this group receives its carries.
- Cost: six hot files, which fits size L.
- vacuous_probe.py was not run: there is no code (design-review.md).

TOKENS input_tokens=51 output_tokens=14623 cache_creation_input_tokens=75924 cache_read_input_tokens=2446342 turns=27
