# Design: R11-ZERO-POWER-BUILDS-T3 (rev 2) — self-priced coil descent without `_co_optimize` or budget raises

Base: `origin/main` `94b29e25578a916950e934e108498efac0b157bb`. Predecessor design: `1c412a80cda9fcb9c40b640f0364766f6e7b8041` (`origin/design/r11-zero-power-builds-t3`, verdict `1c34794d`). Blocked prior handoff: `3cc86564406516b0ba16b724ed589576ff18e2d9` (`BLOCKED.md` at `4ae7c14997a43722d753707742a351d39d09908f`), superseding `6d20f7c8` (`e5dc864180`). `R11-SEAM-SOLVER-COOPT` is done; `After` is none. Line numbers below are at `94b29e2557`.

This revision closes both stops in `4ae7c149` at zero budget raises:
1. **D9 `cpu_ratio` (`986.3379 > 802.1454`, base `609.5964`):** `1c412a80`'s alternative 1 — skip `_co_optimize` coil replans on descended arms — combined with a fixed-point early exit in `_self_priced_rounds` (`atol=1e-4`, matching `_co_optimize:4299`), cutting 12 captured solves of `tests/replay/owner-2026-10-30-away.json` from `+57.1%` (`REV1`) and `+24.8%` (`ALT1_RAW`) to `-17.9%` vs base (`ss_desc 14 == 14`).
2. **`tests/structure.py` (`module_excess_loc 21611 > 21597` at `448d4ad113`; now `21592`):** moving the descended coil skip into `_co_optimize` (`arm: str = _OFF`), inlining `_self_priced_descent` into `_published_walk`, and applying six clean payments inside `optimizer.py` keeps `module_excess_loc = 21592` (`0` delta), `functions_cc_over_15 = 25` (`0` delta), `class_excess_loc = 16755 -> 16736` (`-19` downward `--record`, routine under `tools/policy/budget_raise_gate.py`), and `archscore dS +0.0000 NULL`.

## Defect and CPU diagnosis

On a coil install (`planner._dhw_coil_wood_forecast(h)` non-`None`), `HeatPumpOptimizer._co_optimize` (`optimizer.py:4278-4306`) builds its coil replan at the pre-replan pair `(space_power, dhw_power)` and adopts it on score with a re-solved `candidate_space`. If refused, the zero-power entry build (`optimizer.py:5961`) stands. Under `NPY_DISABLE_CPU_FEATURES` AVX512-off (`6d20f7c8`), the space re-descent shifts the published wood read by `1.1728 K / 0.009930 kW` (vs `0.0164 K / 0.000084 kW` AVX512-on, cap `_WF_WOOD_CAP_K` in `tests/plants.py:1002`), turning `tests/features_plan.py` T3 and `tests/features_model.py` P1 live checks red (class P2 against `_OFF`'s self-pricing loop at `:2208-2217`).

On `owner-2026-10-30-away.json` (`dhw_wood_coil_enabled`), cycles mostly take `0` warm solves in `_co_optimize` at base; warm `_solve_space` solves dominate CPU (`+50%` each). Keeping `_co_optimize` plus unconditional `_self_priced_rounds` (`REV1`) tripled descended space solves (`ss_desc 14 -> 43`). Alternative 1 without an early fixed-point check (`ALT1_RAW`) still ran `41` solves (`+24.8%`, leaving thin margin against `+31.6%` headroom). Adding `if np.allclose(built.schedule, dhw, atol=1e-4):` before `space_of` skips redundant warm solves (`12/12` cycles hit exact `array_equal`).

## Owning seam

`custom_components/heatpump_optimizer/optimizer.py`, `solver-coopt` (`_co_optimize`, `_published_walk`, `_avoid_priced_switches`, `_optimize_with_dhw`'s `arm_through`). `dhw_planner.py` (`_dhw_coil_wood_forecast`, `_build_dhw_requirements`) is called unchanged. Single owner.

## Shape

**`_co_optimize` (`optimizer.py:4245-4313`):** gains `arm: str = _OFF` (default preserves direct callers in `tests/features.py:99175`, `:99213` and `tests/guard_pins.py`; `arm_through` at `:6025-6028` passes `arm=arm`, adding `0` CC to `_optimize_with_dhw`). Immediately after the combi check (`:4285-4288`, disjoint from coils per `thermal_model.py:320-325`): `if arm != _OFF and wood_temps is not None: return space_power, dhw_power, status`. Shared predicate `_hot_water_pinned(opt, p_max, space, dhw)` replaces `:4272-4277`. Coil-absent solves and `_OFF` run unchanged.

**`_self_priced_rounds` and `_published_walk` (`optimizer.py:2196-2217`):**
- **`wood is None`:** calls `_avoid_priced_switches(opt, h, planner, space_of, objective, p_max, plan)` and returns `(*_walk_inputs(...), status)` — byte-identical.
- **`arm == _OFF` and `wood is not None`:** runs the unchanged `:2208-2217` loop (`space_demand=space`, `space_of(built.schedule, None)`, returns `None` if unconverged) directly inside `_published_walk` — byte-identical (preserving T1–T7's `_published_walk` build site).
- **`arm != _OFF` and `wood is not None`:**
  1. `_self_priced_rounds(opt, h, planner, space_of, objective, p_max, plan, ban)` starts from `(space, dhw, status) = plan`, `walked = _walk_inputs(opt, space, dhw, p_max)`, `score = None`. Each of `_SELF_PRICED_ROUNDS` rounds calls `_dhw_build(planner, h, p_max, space_demand=np.where(_hot_water_pinned(opt, p_max, space, dhw), p_max, space), wood_temps=planner._dhw_coil_wood_forecast(h, walked[2], walked[1]), placement_ban=ban)`.
  2. **Fixed-point check:** if `np.allclose(built.schedule, dhw, atol=1e-4)` (`_WF_ADOPT_ATOL`), skip `space_of`, set `dhw = built.schedule` when `np.array_equal(built.schedule, dhw)`, and `break` (`_dhw_build`'s `wood_temps` already came from `W(space, dhw)`). Otherwise run `space, status, score = space_of(built.schedule, space)`, `dhw = built.schedule`, update `prior, walked`, and `break` on `:2214`'s `W` convergence check. If unconverged, log residual at `DEBUG` and never withdraw (`_BOTH` is fallback). Set `opt._dhw_requirement = requirement`, compute `score = float(objective(space, dhw, None, opt._space_avail))` if `score is None`, and return `SimpleNamespace(score=score, plan=(space, dhw, status), requirement=requirement, built=built, walked=walked, avail=opt._space_avail)`.
  3. **Priced-switch pass (in `_published_walk`, `if arm != _OFF:`):** `kept = _self_priced_rounds(..., plan, None)`. Call `_avoid_priced_switches` (`wood_temps: np.ndarray | None = None` keyword added; 3-tuple return and positional signature unchanged — closes `avoid-signature-test-sites` without editing `tests/features.py`) with `wood_temps=planner._dhw_coil_wood_forecast(h, kept.walked[2], kept.walked[1])`. If `moved is not kept.plan`: compute `ban = duty_legs.switch_ban(kept.walked[0], _priced_stops(opt), _duty_floor(opt), _leg_rule(opt))`, run `moved = _self_priced_rounds(..., moved, ban)` (re-pricing with `ban` carried), and return `(*moved.walked, moved.plan[2])` only if `_hot_water_better` still ranks `moved` lower (`loopB-no-recompare`). Otherwise restore `opt._space_avail, opt._dhw_requirement = kept.avail, kept.requirement` and return `(*kept.walked, kept.plan[2])`.

```
arm_through(arm): space_of(entry D0) -> S0
  _co_optimize(arm=arm): combi | coil & arm!=_OFF -> return (S0, D0) | else pin/coil replan as base
  _published_walk:
    no coil         -> _avoid_priced_switches(wood=zero) -> W                    (byte-identical)
    coil, _OFF      -> :2208-2217 loop (space_demand=S, unconverged->None)       (byte-identical)
    coil, descended -> _self_priced_rounds(None, fp break) -> kept -> switch at W_A
                       -> moved? _self_priced_rounds(ban) -> _hot_water_better vs kept
```

**Invariants:** On a descended coil arm, `_wf_pair` returns `P = Q` (`last.built`, matching `P = B = Q` whenever `array_equal` or Round >= 1 solves `space_of`, and matching `tests/features_model.py:2130` `R2` within `1e-4` otherwise). `_OFF` and coil-absent solves are byte-identical. Only `_co_optimize` (`arm: str = _OFF`) and `_avoid_priced_switches` (`wood_temps: np.ndarray | None = None`) change private keyword-defaulted signatures.

## Alternatives lost on code

- **Keep `_co_optimize` on descended coil arms (`REV1` / `1c412a80`):** `+57.1%` CPU (`146.6 s` vs `93.3 s`) on 12 away solves (`43` vs `14` `ss_desc`), hitting the Cloud D9 `cpu_ratio` stop (`986.3 > 802.1`).
- **Skip `_co_optimize` without early `allclose` exit (`ALT1_RAW`):** still runs `41` descended space solves (`116.5 s`, `+24.8%` vs base) against `+31.6%` budget headroom.
- **Guard `arm == _OFF or entry_wood is None` inside `arm_through`:** adds `+2` CC to `_optimize_with_dhw` (`14 -> 16`), breaching `functions_cc_over_15` (`26 > 25`).
- **Require `np.array_equal` only without `atol=1e-4`:** small `<1e-4` continuous modulation ripples under wood-temp shifts would force extra warm `_solve_space` calls (`_co_optimize:4299` already sets `_WF_ADOPT_ATOL = 1e-4`).
- **Production gap cap, more rounds, ship least-residual round, fallback to entry build, drop switch candidate, weaken T3/P1 or pin NPY in CI:** unchanged from `1c412a80` (each deletes functionality, breaks `_BOTH` fallback, or hides the defect).

## Sibling sites (`git grep -n "_dhw_coil_wood_forecast(" -- 'custom_components/**'`)

| site | caller | after |
|---|---|---|
| `optimizer.py:483` | `_avoid_priced_switches` | `wood_temps` at `forecast(W_A)` on descended coil arms; zero-power read if `None` |
| `optimizer.py:2211` | `_published_walk` (`_OFF`) | unchanged (`_OFF` loop stays in `_published_walk`) |
| `optimizer.py:4278` | `_co_optimize` | skipped on `arm != _OFF and wood_temps is not None`; unchanged on `_OFF` and no-coil |
| `optimizer.py:5960` | `_optimize_with_dhw` entry | seed only on coils; never shipped by descended arms |

Trace & bug classes (`dev/audit/config/bugclasses.json`): `_dhw_coil_wood_forecast` reads `dhw_coil_active`, `wood_tank_temperature`, weather, `valve_targets`, `dhw_draw_rates`. `_walk_inputs` reads `clamp_planned_levels`, `min_electrical_power`, `opt._space_avail` (refreshed by `space_of` and restored on candidate refusal `:518`). `P2` closes; `N-solve-recompute` improves `-17.9%` on away; `N-swallowed-failure` at `:517` leaves self-priced `kept` standing.

## D12 matrix & local verification (candidate `6862`-line tree vs `94b29e2557`)

| setup / axis | after | local measurement (`arm64` macOS, single-thread BLAS) |
|---|---|---|
| no DHW / no coil | untouched | `direct_flow_carnot`, `wood_two_tank` golden payloads byte-identical; `185/185` `features_model.py`, `326/326` `features_plan.py`, `602/602` `guard_pins.py` PASS |
| coil, `_OFF` arm | byte-identical (`_published_walk`) | `wood_coil` `_OFF` walk byte-identical base vs candidate; T1–T7 PASS |
| coil, descended (`natural`, `no_buffer`, `forced_pins`, `clamped_stops`) | `_co_optimize` skipped; `_self_priced_rounds` | all 4 rows PASS `P1`: `0.0000 K / 0.000000 kW`, `P=B=Q=_self_priced_rounds` |
| coil, `const-8` natural | fixed-point exit / rounds | candidate `(True, True)` `0.0000 K / 0.000000 kW`, `P=B=Q=_self_priced_rounds`; note `BASE` carries `1.5657 K / 0.013257 kW` under `6d20f7c8` |
| synthetic `S0` drift (`warm_start is None` scaled `0.25x`) | self-pricing absorbs shift | `BASE`: `(False, False)` `2.6751 K / 0.053023 kW` (`P=_co_optimize`) -> candidate: `(True, True)` `0.0000 K / 0.000000 kW` (`P=_self_priced_rounds`) |
| coil, `_BOTH` unconverged (`_cr_dflip`) | ships round 3 build + req | `flips=3`, `shipped.dhw is dlast`, never `None` |
| coil, priced stops + adopted switch (`won=True/False`) | `ban` carried; re-compare `_hot_water_better` | both `won=True` (`ban` all 0, `kept[1] is B2.req`) and `won=False` (restored `kept.avail/req`) PASS `0.0000 K` |
| stale/missing top probe; combi store; zones/valve/cooling | predicate `None` -> as base; `combi` runs `:4285` | T6 stale-probe PASS; `thermal_model.py:320-325` disjoint; `features_plan.py` 326/326 PASS |

**Away CPU benchmark (12 solves of `tests/replay/owner-2026-10-30-away.json`, `OPENBLAS_NUM_THREADS=1`):**
`BASE` `93295.7 ms` (`ss_desc=14`, `builds=48`) | `REV1` `146577.8 ms` (`+57.1%`, `ss_desc=43`, `builds=77`) | `ALT1_RAW` `116455.7 ms` (`+24.8%`, `ss_desc=41`, `builds=65`) | `ALT1_FP` **`76617.9 ms` (`-17.9%` vs base, `ss_desc=14`, `builds=50`, `fp_close=12`, `fp_eq=12`)**.

## Structural ratchet payments, evidence, and carries

Zero budget raises. Measured `tests/structure.py` (`optimizer.py` `6862` lines exact) + `tools/audit/archscore` (`dS +0.0000 NULL`):
- **Payments (`-47` lines):** inline unpinned single-use `_space_breach_due` (`:756-772` + blanks) at `:5124-5126` (`-21`); delete orphaned `_MULTI_START_SOLVES` comment (`:1395-1404` + blank, `-11`); remove unused weather locals in `_optimize_space_only` (`:5701-5702`, `-2`); compact trajectory unpack (`:5800-5809` matching `:6054`, `-8`); single-line `np.asarray` in `_publish_breach_reports` (`:5127-5130`, `-3`); single-line `bounds` in `_optimize_space_only` (`:5727-5730`, `-2`). Spare `-5` lines if needed: `:5709-5710` (`-1`), `:5942-5943` (`-1`), `:5963-5967` (`-3`).
- **Metrics:** `module_excess_loc 21592 -> 21592`, `functions_cc_over_15 25 -> 25`, `class_excess_loc 16755 -> 16736` (`-19`). Run `python3 tests/structure.py --record` to record the **downward** `class_excess_loc` improvement cleanly (routine under `tools/policy/budget_raise_gate.py`, no raise). Re-anchor only moved mutation pins (`_co_optimize.CMP_BOUND.674746fd`, `_published_walk.GUARD_OFF.255b914a` per `4ae7c149`, confirmed via `mutation_table.py --pin-killed`).
- **Fixer verification still owed on x86 Linux:** run T3/`tests/features_plan.py` (adding the D12/non-convergence/switch-adoption rows, pointing `_published_walk` spies instead of removed `_self_priced_descent`, and pairing `last.built`), `tests/features_model.py` P1, and `tests/guard_pins.py` under both plain and `6d20f7c8`'s `NPY_DISABLE_CPU_FEATURES`; run `tests/replay.py --one tests/replay/owner-2026-10-30-away.json` (`<= 802.1454`) + interleaved 3-draw `tests/stress.py` medians; run `tests/env_drift.py --all origin/main` (`wood_coil` is `# may-drift` at `tests/golden/claimed_drift.txt:98`, never double-claim).
- **Hot files:** `optimizer.py`, `tests/features_plan.py`, `tests/features_model.py`, `tests/plants.py`, `tests/structure_budgets.json` (downward `--record`), `tests/mutation_ledger/` (moved pins), `docs/how-it-works.md` (states descended self-pricing without `_co_optimize`). **Serial:** first; `R11-COLD-RANK-BOUND-REMEASURE` keeps `after: R11-ZERO-POWER-BUILDS-T3`.
- **Carries closed:** `switch-comparator`, `combi-row-unreachable`, `avoid-signature-test-sites`, `loopB-no-recompare`, `p1-pair-loopB`, `R11-NIGHTLY-COLD-RANK` (`zero-power-builds`). Carried forward: `R11-ZERO-POWER-BUILDS-T3` (`spike-shape-remeasure`: fixer re-measures on x86 AVX512-off), `R11-COLD-RANK-BOUND-REMEASURE` (re-measure at merge-base), `R11-NIGHTLY-COLD-RANK` (`detector`, root-cause seat).
