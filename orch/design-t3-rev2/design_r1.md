# Design: R11-ZERO-POWER-BUILDS-T3 — every arm on a coil ships its own self-priced build

Base: origin/main `448d4ad113fb51cbe2f724f69d3194282d7a5e78`. The code was read there. No predecessor handoff head exists: After is none, and R11-SEAM-SOLVER-COOPT is done. Inputs read in full: BLOCKED.md at `6d20f7c8` (fixer-r11-hotfix-features-plan-t3, base `e5dc864180`) and design `5c457b70` (R11-NIGHTLY-COLD-RANK P2 r6, carry zero-power-builds at its design.md:116). Line numbers below are at the base.

## The defect, from the measurement

On the descended arms, `HeatPumpOptimizer._co_optimize` (optimizer.py:4283) builds the coil replan at `_dhw_coil_wood_forecast(h, space_power, dhw_power)`, which is the pre-replan pair. It then adopts the replan on score together with `candidate_space`, a fresh descent (:4307-4310). If the replan loses, the entry build ships instead. The entry build (:5965) and the priced-switch candidate (:488) are both priced at `_dhw_coil_wood_forecast(h)`, zero power. So on any coil install the published walk reads a wood trajectory that no shipped build was priced at. The gap equals how far the last space solve moved. That distance depends on numpy's SIMD dispatch (BLOCKED.md findings 2 and 4):

- AVX512 on: 0.0164 K / 0.000084 kW
- AVX512 off: 1.1728 K / 0.009930 kW
- cap: `_WF_WOOD_CAP_K` (tests/plants.py)

The all-off arm already ships only its own self-priced build, through `_published_walk` (:2201), or is withdrawn. The descended arms decide the same fact by a different predicate. That is class P2 in dev/audit/config/bugclasses.json.

**The spike (its patch is the appendix; never merges).** It patches `_published_walk` so the descended arms run the same loop: build at the coil read of W(S, D), re-descend warm-started, and stop when W repeats or after `_SELF_PRICED_ROUNDS`. The spike ran from tests/ with `PYTHONPATH=hastub:.`, using BLOCKED.md's two runners and its NPY_DISABLE_CPU_FEATURES value. In every case below the baseline is the base without the patch.

| runner | NPY dispatch | base, no patch | with the spike |
|---|---|---|---|
| T3 block (features_plan.py:6565 up to `# T5: clamped`) | AVX512 off | FAIL: 1.1728 K / 0.009930 kW, `P=_cr_flip` | T3 passes |
| T3 block | AVX512 on | all 6 pass | T3 passes |
| features_model.py P1 block (lines 1-62 plus :2000-2096) | AVX512 off | 2 of 2 FAIL, `P=_co_optimize` | 2 of 2 pass |
| features_model.py P1 block | AVX512 on | 2 of 2 pass | 2 of 2 pass |

With the spike, the T3 block's only failure is T2 ("priced-switch arms []"), because the spike drops the switch candidate on the descended arms. The shape below keeps that candidate.

On some T-row fixtures the loop does not converge within 3 rounds. In those runs the per-round displacement of D is already 0.0000. The last round's residual, `max|forecast(W_k) - priced_k|`, is between 0.0038 and 0.0166 K, under the cap. So the descended arm's fallback is not hypothetical, and it is not unbounded.

## Owning seam

optimizer.py, the solver-coopt seam (`_co_optimize`, `_published_walk`, `_avoid_priced_switches`, `arm_through`). It only calls dhw_planner.py (`_dhw_coil_wood_forecast`, `_build_dhw_requirements`), and that module is unchanged. One owner, so this is not a stop.

## Shape

**One helper, `build at walk`** (a module function beside `_published_walk`). Given (S, D) it does three things:
- it takes W = `_walk_inputs(opt, S, D, p_max)`;
- it builds with `_dhw_build(planner, h, p_max, space_demand=np.where(pinned(S, D), p_max, S), wood_temps=forecast(h, W[2], W[1]), placement_ban=ban)`;
- it returns (build, requirement).

`pinned` is `_co_optimize`'s rule (:4278-4282), moved into the helper.

**Self-pricing loop, every arm, when coil present.** Coil present means `entry_wood is not None`, the predicate the all-off arm uses today. Starting from the arm's incumbent (S, D), the loop runs at most `_SELF_PRICED_ROUNDS` rounds. Each round:
- builds via the helper;
- re-solves space: `space_of(build, None)` on the off arm (no descent, exactly as today), or `space_of(build, S)` on a descended arm (warm start);
- re-takes W after the solve, because `_walk_inputs` reads the `_space_avail` that the solve refreshes;
- tests convergence as `_published_walk` does today (:2219).

The loop always ships its own last round and never the incoming object. On convergence, every arm ships it with `_dhw_requirement` set to that round's requirement. On non-convergence:
- the off arm returns None and is withdrawn (unchanged, T3);
- a descended arm (`_BOTH`, `_OPERAND`, `_UNPRICED`) ships its last round. It cannot be withdrawn, because `_BOTH` is the solve's fallback.

The last round's residual is logged at DEBUG next to the round count. Its bound is a test assertion, never a production cap.

**`_co_optimize`.** On coil present the coil replan branch is deleted (:4283-4288 and the coil half of the guard at :4293), because the loop's round 1 is that replan, priced at W instead of at the pre-replan pair. The pin-contention replan without a coil, the combi flux exchange and `_hot_water_better` adoption are unchanged. Its replan calls the helper, so pin contention is decided once. On a coil, adoption on score against a mispriced incumbent is replaced by the loop: the incumbent fails its own pricing, so it is not a valid comparator.

**The priced-switch candidate (:488) on a descended arm with a coil.** The candidate is priced at `forecast(W(incumbent))`, not at zero power. When `_hot_water_better` adopts it, its `ban` is carried into every round of the loop through `placement_ban`, so the loop does not undo it. The off arm stays as it is (no candidate on a coil).

**The entry build (:5965)** stays the seed. On a coil it can no longer be a published object, because every arm ships a loop round. With no coil, `wood_temps` is None and nothing changes.

**Data flow, one arm, after** (`arm_through`, :6025):

```
space_of(entry D0) -> S0
_co_optimize: combi exchange | no coil: pin replan (helper, adopt on score) | coil: return (S0, D0)
_published_walk:
  no coil         -> switch candidate as today -> W -> walk                      (byte-identical)
  coil, off arm   -> loop, no descent; unconverged -> None                       (as today)
  coil, descended -> switch candidate priced at W(S0,D0), ban kept -> loop, warm-started descent;
                     unconverged -> last round
_lowest_arm: unchanged
```

**Invariants.**
- With a coil, the build that P1's pairing returns (`_wf_pair`: P = B = Q) is the shipped arm's last loop round. Its `wood_temps` is the coil read of W one round earlier. On convergence that is allclose to the published W. Otherwise the gap is the logged residual.
- With no coil, every result is byte-identical to the base.
- No payload key, entity attribute or public signature changes.

## Alternatives, each lost on code

- **Production gap cap** (ship only when the residual is at or under 0.05 K): this puts a test cap in production, and the `_BOTH` arm has nothing to fall back to when the cap trips.
- **More rounds until convergence**: the planner places blocks discretely, so D can alternate (T3's `_cr_flip` stub is that case) and no fixed point need exist. The spike's non-converged rows already have dD = 0.0000; it is heat at atol 1e-6 that moves (class P4 territory). Extra rounds buy CPU and still need this fallback.
- **Ship the least-residual round instead of the last**: each earlier round would need its `_arm_state` snapshot restored (`_space_avail`, requirement), which is a second ranked object inside the arm. The measured last-round residual is under the cap.
- **Fall back to the entry build**: it is priced at zero power (:5965), which is the defect.
- **Weaken T3 or P1, or pin NPY dispatch in CI**: refused by the brief. Pinning would also hide the mispricing on users' CPUs.
- **Drop the switch candidate on descended coil arms** (the spike's shortcut): this deletes working functionality (T2 goes red), and carrying the ban costs no extra build.

## Sibling sites (`git grep -n "_dhw_coil_wood_forecast(" -- 'custom_components/**'`)

| site | caller | after |
|---|---|---|
| optimizer.py:488 | priced-switch candidate | priced at W(incumbent) on descended coil arms; ban carried into the loop |
| optimizer.py:2216 | all-off loop | becomes the shared helper (off arm unchanged) |
| optimizer.py:4283 | `_co_optimize` coil replan | deleted; loop round 1 replaces it |
| optimizer.py:5965 | entry build | seed only; never published on a coil |

Every state the forecast reads: `dhw_coil_active` and `h.initial_state.wood_tank_temperature` (the predicate), weather, `valve_targets`, `dhw_draw_rates`. `_walk_inputs` reads `clamp_planned_levels`, `min_electrical_power` and `opt._space_avail`. The last is refreshed by every `space_of`, so W is taken only after the solve of the same round (this mutation is listed below). Class checks: P2 is closed by the shared predicate. N-solve-recompute is priced under Cost. N-swallowed-failure: `_co_optimize`'s `except` logs at DEBUG (:4314), and the loop raises nothing new into it.

## D12 matrix (`python3 tools/audit/enumerate.py d12-cells`; null control: coil-absent goldens byte-identical, `env_drift.py --all`)

| setup | behaviour after | row |
|---|---|---|
| no DHW | space-only path untouched | space-only goldens byte-identical |
| DHW, no coil (buffer present or absent) | as base | goldens byte-identical |
| DHW and coil, no buffer | descended loop | T3 and P1 green, both NPY settings |
| DHW, coil, buffer | descended loop | P1 variant with buffer |
| coil, priced stops | candidate at W, ban carried | T2 unchanged; new row: ban held in the shipped D |
| coil, clamped (`on_off`) | loop at W (projected pair) | descended clamped row: P1 caps; red with the forecast at raw (S, D) |
| coil configured, wood top probe stale or missing | predicate None: as base | byte-identical row, bottom probe present and absent |
| coil, top probe only | loop | P1 variant |
| combi store | flux exchange unchanged; the loop runs if coil present | combi row: finite objective, room min no lower than base |
| forced-on pins | `pinned` in the helper | pin row with coil: pins kept, P1 caps |
| zones, mixing valve, cooling | through bounds and objective | one row each: finite, ranked |

## Evidence, by file (fixer.md steps 2-4)

Every row is run locally under both NPY settings, plain and with BLOCKED.md's NPY_DISABLE_CPU_FEATURES value, and the body prints both.

- **Failing tests first: the existing T3 and the tests/features_model.py P1 checks.** Both are red at the base with AVX512 off (figures above). No new assertion is needed for the defect itself.
- **tests/features_plan.py, new rows:**
  - const-8 wood_coil natural row (carry figure 1.5657 K / 0.013257 kW; re-measure at the merge-base): red at the base, green at the head.
  - `_BOTH` non-convergence row: alternating builds through `_cr_flip`'s spy pattern. The arm ships a plan, never None; `_lowest_arm` returns it; the residual is printed and under the cap.
  - Descended priced-stops row: the shipped D is zero on every banned step a pin does not force.
  - Descended clamped row.
- **Goldens:** coil goldens move on the descended arms. Claim each one by direction in tests/golden/claimed_drift.txt (or card_claimed_drift.txt), with `claims-for:` equal to `VERSION`. None may be both claimed and may-drift. Never re-record.
- **Mutation targets:**
  - the descended loop ships the incoming object: T3 and P1 go red with AVX512 off;
  - the descended non-converged branch returns None: the non-convergence row has no plan;
  - the convergence test made always-true: the const-8 row and the non-convergence residual;
  - the ban not carried: the priced-stops row;
  - the forecast at (S, D) instead of W: the clamped row;
  - W taken before the round's solve: P1 on the const-8 row;
  - the coil predicate read as `dhw_coil_active` only: the stale-probe row's byte-identity.
- **Cost (D9):** each descended arm on a coil adds at most `_SELF_PRICED_ROUNDS` times (forecast simulation + build + warm-started solve + W), less the deleted coil replan solve. The fixer prints `tests/replay.py --one tests/replay/owner-2026-10-30-away.json` cpu_ratio and loop_cpu_ratio, plus tests/stress.py ratios: base against head, interleaved, three draws each, medians against `COST_BUDGETS`. A median over budget is a stop, never a raise.
- **Gate:** `tests/structure.py`, paid by the helper sharing (the deleted replan branch and `_published_walk`'s loop body); scoped prepr only; `vacuous_probe.py` lines answered; `mutation_table.py --pin-killed`.

## Hot files, serial position, carries

Hot files: optimizer.py, tests/features_plan.py, tests/features_model.py, tests/plants.py, tests/golden/claimed_drift.txt, docs/how-it-works.md (the coil-pricing paragraph states the loop on every arm). Serial position: first; no `after` edge. No p1/p2 grader split is owed, because no grader is registered.

Carry: R11-NIGHTLY-COLD-RANK (zero-power-builds, roster carries 6 and 9, is received and closed by this group; the clamped-noncoil-pricing item at design `5c457b70` is covered by the clamped row above)
Carry: R11-NIGHTLY-COLD-RANK (detector: CI detects this class only when a shard draws a non-AVX512 CPU. tools/audit/seat/cloud-setup.sh `--kernels` varies only OPENBLAS_CORETYPE and cannot see numpy's dispatch axis. A root-cause seat (defect-root-cause.md, second trigger) owes the cost test for an NPY-dispatch axis, outside this fixer)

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
