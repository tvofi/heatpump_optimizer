# Design: R11-ZERO-POWER-BUILDS-T3 — every descended arm on a coil ships its own self-priced build

Revise round 1 of design `1f76cda741` against verdict `0bfd31bf` (design-verdict/r11-zero-power-builds-t3). Base: origin/main `448d4ad113fb51cbe2f724f69d3194282d7a5e78` (origin/main is still that SHA when this note was written; optimizer.py does not differ between them). There is no predecessor handoff head: After is none, and R11-SEAM-SOLVER-COOPT is done. Inputs read in full: BLOCKED.md at `6d20f7c8` (base `e5dc864180`) and design `5c457b70` (carry zero-power-builds, its design.md:116). Line numbers are at the base.

**Revise point 1 is closed by the verdict's first fix: the all-off arm stays byte-identical.** `_co_optimize` is not changed on any arm. The all-off arm's loop keeps `space_demand=space` and no descent. A new off-arm byte-identity row pins this under both NPY settings. Nothing in this shape changes the off arm on a coil, so no product trade-off is owed.

## The defect, from the measurement

On a descended arm, `HeatPumpOptimizer._co_optimize` (optimizer.py:4283) builds the coil replan at `_dhw_coil_wood_forecast(h, space_power, dhw_power)`, which is the pre-replan pair. It then adopts that replan on score together with a fresh descent (:4307-4310). If the replan loses, the entry build ships instead. The entry build (:5965) and the priced-switch candidate (:488) are both priced at `_dhw_coil_wood_forecast(h)`, which is zero power. So on any coil install, the descended arm's published walk reads a wood trajectory that no shipped build was priced at. How large the gap is depends on numpy's SIMD dispatch (BLOCKED.md findings 2 and 4):

- AVX512 on: 0.0164 K / 0.000084 kW, which passes.
- AVX512 off: 1.1728 K / 0.009930 kW, which fails.
- The cap is `_WF_WOOD_CAP_K` (tests/plants.py).

The all-off arm already ships only its own self-priced build through `_published_walk` (:2201), or it is withdrawn (finding 3: that withdrawal is correct). Two arms decide the same fact by different predicates: class P2 (dev/audit/config/bugclasses.json).

The spike (patch in the appendix; it never merges) adds the self-pricing loop on the descended arms only and leaves `_co_optimize` and the off arm untouched. Under AVX512 off it turns T3 and both features_model.py P1 checks green. Under AVX512 on, everything that was green stays green. These figures were taken on the spike's shape, which has no `pinned` mask, no carried ban and no switch candidate on descended coil arms. They are evidence that the shape is reachable. They are not evidence for the shape as built, which the fixer re-measures (step 6).

## Owning seam

optimizer.py, solver-coopt (`_published_walk`, `_avoid_priced_switches`). It only calls dhw_planner.py (`_dhw_coil_wood_forecast`, `_build_dhw_requirements`), which stays unchanged. `_co_optimize` and `arm_through` are read but not edited. There is one owner, so this is not a stop.

## Shape

**`_published_walk`, coil present** (`wood is not None`, today's predicate):

- **Off arm (`_OFF`): unchanged, byte for byte.** It builds at `space_demand=space` and `wood_temps=forecast(h, W[2], W[1])`, re-solves with `space_of(build, None)`, and returns None when unconverged.
- **Descended arm (`_BOTH`, `_OPERAND`, `_UNPRICED`)** runs three steps:
  1. **Loop A from the incumbent (S, D)** that `_co_optimize` returns. That incumbent is unchanged and may be its own coil replan, which now serves only as a seed. Each round does four things:
     - It takes W = `_walk_inputs(opt, S, D, p_max)`.
     - It builds with `_dhw_build(planner, h, p_max, space_demand=np.where(pinned, p_max, S), wood_temps=forecast(h, W[2], W[1]), placement_ban=ban)`. Here `pinned` is `_co_optimize`'s rule (:4278-4282) evaluated on this arm's (S, D), and `ban` is None in loop A.
     - It re-solves with `space_of(build, S)`, warm-started.
     - It re-takes W after that solve, because `_walk_inputs` reads `_space_avail`, which the solve refreshes. It then tests convergence as at :2219.

     The loop runs at most `_SELF_PRICED_ROUNDS` rounds. The arm always ships its last round with that round's requirement. A descended arm is never withdrawn, because `_BOTH` is the solve's fallback.
  2. **The priced-switch candidate, against a self-priced incumbent.** `_avoid_priced_switches` takes a new keyword `wood_temps` (default None, which means `_dhw_coil_wood_forecast(h)`, as today). It is called on loop A's result with `wood_temps=forecast(W_A)`. Its `kept_requirement` is then loop A's own requirement, priced at the walk it publishes up to the logged residual. That closes the fixer note on the comparator (below).
  3. **Loop B, only if the candidate is adopted.** Loop B runs the same rounds from the candidate's (S, D), with the candidate's `ban` carried into every round's `placement_ban` so the loop cannot undo it. The adopted candidate was priced at W_A and not at its own walk, so it is not shipped as it stands; loop B's last round is shipped. To return the ban, `_avoid_priced_switches` gains a fourth return slot (the ban or None). Both of its call sites are inside `_published_walk`.
- **`pinned` on the descended arms only.** On `_OFF`, S is `_lower_bound_start` (:5188-5189), so `pinned` would be true on every step DHW takes at the ceiling. The off arm therefore keeps `space_demand=space` (verdict 1b).
- **No coil:** `_avoid_priced_switches` is called as today with `wood_temps=None`, and W and the walk are unchanged, byte-identical.

**Data flow, one arm, after** (`arm_through`, :6025, not edited):

```
space_of(entry D0) -> S0 ; _co_optimize unchanged (combi exchange | pin/coil replan adopted on score)
_published_walk:
  no coil          -> switch candidate (zero-power wood, as today) -> W              (byte-identical)
  coil, _OFF       -> loop, space_demand=S, no descent; unconverged -> None           (byte-identical)
  coil, descended  -> loop A (pinned mask, warm start) -> switch candidate at W_A vs loop A
                      -> adopted: loop B with ban carried -> last round ; else loop A's last round
```

**Invariants.**
- On a descended coil arm, the build that P1's pairing returns (`_wf_pair`) is the shipped arm's last loop round. Its `wood_temps` is the coil read of W one round earlier. On convergence that matches the published W at atol. Otherwise the gap is the residual logged at DEBUG next to the round count. Its bound is a test assertion, never a production cap.
- The off arm, and every arm without a coil, is byte-identical to the base.
- No payload key, entity attribute or public signature changes. Two private signatures change, both in `_avoid_priced_switches`: a keyword argument and a return slot.

## Alternatives, each lost on code

- **Delete `_co_optimize`'s coil replan on descended arms** (the shape in `1f76cda741`). That needs an arm parameter on a method whose off-arm call must stay byte-identical, and it moves away from the measured spike, which kept `_co_optimize`. It saves one build and one solve per descended coil arm. It becomes the revision if the D9 medians come in over budget (step 6).
- **Production gap cap** (ship only at a residual ≤ 0.05 K): this puts a test cap in production, and `_BOTH` has no fallback for when the cap trips.
- **More rounds until convergence:** discrete block placement can alternate (`_cr_flip`), so no fixed point need exist. In the spike's non-converged rows dD was already 0.0000. Extra rounds cost CPU and still need this fallback.
- **Ship the least-residual round:** this needs `_arm_state` snapshots (`_space_avail`, requirement) restored per round, which is a second ranked object inside the arm.
- **Fall back to the entry build:** it is priced at zero power (:5965), which is the defect itself.
- **Candidate first, priced at W(S0, D0), against the unlooped incumbent:** the incumbent's `kept_requirement` is then priced at zero power or at the pre-replan pair, so the comparison is against a mispriced object.
- **Drop the switch candidate on descended coil arms:** this deletes working functionality (T2 goes red).
- **Weaken T3 or P1, or pin NPY dispatch in CI:** the brief refuses both.

## Sibling sites (`git grep -n "_dhw_coil_wood_forecast(" -- 'custom_components/**'`)

| site | caller | after |
|---|---|---|
| optimizer.py:488 | priced-switch candidate | at `forecast(W_A)` on descended coil arms; as today elsewhere |
| optimizer.py:2216 | all-off loop | unchanged; the descended loop is a sibling branch |
| optimizer.py:4283 | `_co_optimize` replan | unchanged; on descended coil arms its result is loop A's seed |
| optimizer.py:5965 | entry build | unchanged; on a coil it is never shipped by a descended arm |

The forecast reads `dhw_coil_active`, `h.initial_state.wood_tank_temperature`, weather, `valve_targets` and `dhw_draw_rates`. `_walk_inputs` reads `clamp_planned_levels`, `min_electrical_power` and `opt._space_avail`. The last of these is refreshed by every `space_of` and restored by `_avoid_priced_switches` on refusal (:523), so the descended branch re-takes W after the candidate pass. Class checks:
- P2: closed, because both arm kinds ship a self-priced round.
- N-solve-recompute: priced under Cost.
- N-swallowed-failure: the candidate's `except` (:521-522) logs at DEBUG. When it fires, loop A's result stands, and that result is self-priced.

## D12 matrix (`python3 tools/audit/enumerate.py d12-cells`; null control: coil-absent and off-arm goldens byte-identical, `env_drift.py --all`)

| setup | behaviour after | row |
|---|---|---|
| no DHW | untouched | space-only goldens byte-identical |
| DHW, no coil, buffer present/absent | as base | goldens byte-identical |
| coil, off arm | as base | **new: off-arm byte-identity on the wood_coil fixture**, `_published_walk(_OFF)` result and T3's off-arm figures and withdrawal (1.1728 K), equal base vs head, both NPY settings |
| coil, no buffer, descended | loop A | T3 and P1 green, both NPY settings |
| coil, buffer, descended | loop A | P1 variant with buffer |
| coil, priced stops | candidate at W_A, then loop B with ban | T2 unchanged; new row: shipped D zero on every banned step no pin forces |
| coil, clamped (`on_off`) | loop at W (projected pair) | descended clamped row: P1 caps; red with the forecast at raw (S, D) |
| coil configured, top probe stale or missing | predicate None: as base | byte-identical row, bottom probe present and absent |
| coil, top probe only | loop A | P1 variant |
| combi store | coil cannot be active (`combi_tank_active` needs `not dhw_coil_active`, thermal_model.py:320-325) | combi goldens byte-identical only; no loop row |
| coil, forced-on pins, descended | `pinned` mask in loop rounds | pin row: pins kept, P1 caps |
| zones, mixing valve, cooling | through bounds and objective | one row each: finite, ranked |

## Evidence, by file (fixer.md steps 2-4). Every row runs under both NPY settings: plain, and with BLOCKED.md's NPY_DISABLE_CPU_FEATURES value

- **Failing tests first:** the existing T3 and the tests/features_model.py P1 checks, red at the base with AVX512 off. BLOCKED.md's harness serves as the finder's harness. The null control is AVX512 on.
- **Re-measure on the shape as built** (fixer note 3) before citing any figure: T3, P1, and the non-convergence residual, all under both settings. The spike's 0.0038–0.0166 K range belongs to the spike's shape and is cited nowhere until it has been re-measured.
- **New rows in tests/features_plan.py:**
  - Off-arm byte-identity (above).
  - const-8 wood_coil natural row (carry figure 1.5657 K / 0.013257 kW, re-measure at the merge-base): red at base, green at head.
  - `_BOTH` non-convergence row through `_cr_flip`'s alternating spy: the arm ships a plan, never None, `_lowest_arm` returns it, and the residual prints under the cap.
  - Descended priced-stops row.
  - Descended clamped row.
  - Switch-comparator row: the incumbent passed to `_hot_water_better` on a descended coil arm has `kept_requirement` equal to loop A's last requirement.
- **Goldens:** only descended-arm coil goldens may move. Claim each by direction in tests/golden/claimed_drift.txt (or card_claimed_drift.txt), with `claims-for:` = `VERSION`, and never re-record. An off-arm or coil-absent golden that moves is a defect in the fix, not a claim.
- **Mutation targets:**
  - The descended branch ships the incoming object: T3 and P1 go red with AVX512 off.
  - Non-converged returns None on a descended arm: the non-convergence row.
  - Convergence always true: const-8 and the residual.
  - Ban not carried into loop B: priced-stops.
  - Forecast at (S, D) instead of W: clamped.
  - W taken before the round's solve: P1 on const-8.
  - `pinned` applied on `_OFF`: the off-arm byte-identity row.
  - Candidate called with default `wood_temps` on a coil: switch-comparator row.
  - Coil predicate read as `dhw_coil_active` only: stale-probe byte-identity.
- **Cost (D9):** each descended coil arm adds up to 2 × `_SELF_PRICED_ROUNDS` × (forecast + build + warm-started solve + W). Run `tests/replay.py --one tests/replay/owner-2026-10-30-away.json` for cpu_ratio and loop_cpu_ratio, plus the tests/stress.py ratios: base vs head, interleaved, three draws each, medians against `COST_BUDGETS`. A median over budget is a stop for a design revision (alternative 1), never a raise.
- **Gate:** `tests/structure.py` (pay in the loop body shared by the two loops; if a raise is the only way, ask the owner before the push), scoped prepr only, `vacuous_probe.py` lines answered, `mutation_table.py --pin-killed`.

## Hot files, serial position, carries

Hot files: optimizer.py, tests/features_plan.py, tests/features_model.py, tests/plants.py, tests/golden/claimed_drift.txt, docs/how-it-works.md (its coil-pricing paragraph states that descended arms self-price too). Serial position: first (orchestrator ruling 2026-12-13, in this seat's brief). R11-COLD-RANK-BOUND-REMEASURE (hot file optimizer.py, seam `_off_breaches_hot_water`) takes `after: R11-ZERO-POWER-BUILDS-T3` and stays unstarted. Its bound reads the off arm's published walk, which this shape keeps byte-identical, and the descended arm's `dhw_shortfall_k`, which this shape moves. It re-measures at its merge-base after this group merges. No p1/p2 grader split is owed, because no grader is registered.

Carry: R11-ZERO-POWER-BUILDS-T3 (switch-comparator: closed in the shape, loop A before the candidate; row and mutant above)
Carry: R11-ZERO-POWER-BUILDS-T3 (combi-row-unreachable: closed; the row is now combi byte-identity only)
Carry: R11-ZERO-POWER-BUILDS-T3 (spike-shape-remeasure: owed by the fixer before any figure is cited; Evidence, second bullet)
Carry: R11-COLD-RANK-BOUND-REMEASURE (after edge on this group; descended `dhw_shortfall_k` moves on coil fixtures, the off arm's does not; re-measure at its merge-base)
Carry: R11-NIGHTLY-COLD-RANK (zero-power-builds, roster carries 6 and 9: received and closed by this group; clamped-noncoil-pricing at `5c457b70` is covered by the clamped row)
Carry: R11-NIGHTLY-COLD-RANK (detector: CI sees this class only when a shard draws a non-AVX512 CPU; cloud-setup.sh `--kernels` varies OPENBLAS_CORETYPE only and cannot see numpy's dispatch axis; a root-cause seat owes the cost test for an NPY-dispatch axis, outside this fixer)

## Appendix: the spike patch (imported after line 61 of each runner; `SPIKE=off` is the baseline)

```python
from heatpump_optimizer import optimizer as om
_orig = om._published_walk
def pw(opt, h, planner, space_of, objective, p_max, plan, arm, wood):
    if arm == om._OFF or wood is None:
        return _orig(opt, h, planner, space_of, objective, p_max, plan, arm, wood)
    space, dhw, status = plan
    walked = om._walk_inputs(opt, space, dhw, p_max)
    for k in range(3):
        f = planner._dhw_coil_wood_forecast(h, walked[2], walked[1])
        built, req = om._dhw_build(planner, h, p_max, space_demand=space, wood_temps=f)
        space, status, _ = space_of(built.schedule, space)
        prior, walked = walked, om._walk_inputs(opt, space, built.schedule, p_max)
        if np.allclose(walked[1], prior[1], atol=1e-4) and np.allclose(walked[2], prior[2], atol=1e-6):
            break
    opt._dhw_requirement = req
    return (*walked, status)
om._published_walk = pw
```
