# Design: R11-ZERO-POWER-BUILDS-T3 — self-priced descended coil arms without `_co_optimize` or budget raises

Revision of approved design `1c412a80cda9fcb9c40b640f0364766f6e7b8041` (verdict `1c34794d99651239e8168c573647eca59217447c`) after the D9 and `structure.py` stops on prior handoff `3cc86564406516b0ba16b724ed589576ff18e2d9` (`c316bd76d637b99ff911c0ae49599e611118d180`, `efdd62c4102e70005e790c25c667d4156f09c3e2`), recorded in `BLOCKED.md` at `4ae7c14997a43722d753707742a351d39d09908f`. Base: `origin/main` `94b29e25578a916950e934e108498efac0b157bb` (`VERSION` `10.4.6`). `After` is `none`; `R11-SEAM-SOLVER-COOPT` is done. Inputs read: `BLOCKED.md` at `6d20f7c8` (finding 1-5) and `4ae7c14997a43722d753707742a351d39d09908f`, plus `design/r11-nightly-cold-rank` `5c457b70` (`design.md:116`, roster carries 6 and 9, item zero-power-builds). Line numbers below are at `94b29e2557`.

**Zero-raise revision mandate:** take `BLOCKED.md` (`4ae7c14997`) alternative 1 (skip `HeatPumpOptimizer._co_optimize` on descended coil arms), cut the redundant round-0 space re-solve in `_self_priced_rounds` when `built.schedule == dhw`, keep `_avoid_priced_switches`'s existing 3-tuple signature (`tests/features.py` untouched), preserve every `tests/mutation_ledger` pin, and pay all added LOC cleanly in `custom_components/heatpump_optimizer/optimizer.py` with zero `structure.py` or `COST_BUDGETS` raise.

## The defect and the D9 / ratchet stops

- **Original defect (`BLOCKED.md` `6d20f7c8`):** On a descended coil arm, `_co_optimize` (`optimizer.py:4245`) builds at `_dhw_coil_wood_forecast(h, space_power, dhw_power)` (`:4278`, `:4293`), the pre-replan pair, and adopts a new space descent; the entry build (`:5960-5961`) and `_avoid_priced_switches` (`:483`) build at zero-power wood `_dhw_coil_wood_forecast(h)`. The published walk reads the coil at the shipped `(space, dhw)` pair, which no shipped build was priced at (class P2, `dev/audit/config/bugclasses.json`). Under AVX512 off (CI AMD EPYC 7763), T3 in `tests/features_plan.py` and the P1 live checks in `tests/features_model.py` read 1.1728 K / 0.009930 kW (cap `_WF_WOOD_CAP_K` 0.05 K, red); under AVX512 on they read 0.0164 K / 0.000084 kW (green).
- **D9 stop (`BLOCKED.md` `4ae7c14997`):** `3cc8656440` kept `_co_optimize` on descended coil arms AND ran `space_of(built.schedule, space)` on round 0 of `_self_priced_rounds` even when `built.schedule == dhw`. On `tests/replay/owner-2026-10-30-away.json` (`dhw_wood_coil_enabled=True`), that added two full L-BFGS-B solves per `_optimize_with_dhw` on steady-state cycles, pushing `cpu_ratio` from `609.5964` (`448d4ad113`) to `986.3379` vs budget `802.1454` (+62%).
- **Structure stop (`BLOCKED.md` `4ae7c14997`):** `3cc8656440` added +60 LOC and paid 34 LOC, ending at `module_excess_loc 21611 > 21597` (+14) while dropping two `tests/mutation_ledger/killed_by` pins.

## Owning seam

`custom_components/heatpump_optimizer/optimizer.py` (`solver-coopt`: `_optimize_with_dhw`, `_published_walk`, `_avoid_priced_switches`). Only calls `dhw_planner.py` (`_dhw_coil_wood_forecast`, `_build_dhw_requirements`), which stays unchanged; `_co_optimize` (`:4245`) stays unchanged. One owner, no stop.

## Shape

1. **Alternative 1 via `_coopt_due(arm, wood)`:** `return arm == _OFF or wood is None` (1-line helper keeps `_optimize_with_dhw` cyclomatic complexity at 15, within `functions_cc_over_15 25`; inlining `or` raises it to 16). In `_optimize_with_dhw` (`:6025`), `arm_through` (`:6021`) calls `self._co_optimize(...)` only when `_coopt_due(arm, entry_wood)` is true, otherwise handing `(space, optimal_dhw, status)` directly to `_published_walk`. Every `_OFF` arm and every coil-absent arm stays byte-identical.
2. **`_published_walk` (`:2196`):** Keeps `if arm != _OFF or wood is None:` (`:2205`) intact so `GUARD_OFF.255b914a` and `_co_optimize.CMP_BOUND.674746fd` stay pinned. For `wood is not None` (`arm != _OFF`), dispatches directly to `_self_priced_descent`.
3. **`_self_priced_rounds(opt, h, planner, space_of, p_max, plan, ban)`:** Runs up to `_SELF_PRICED_ROUNDS` rounds from `(space, dhw, status)`:
   - Reads `headroom = duty_legs.space_headroom(p_max, dhw, opt._space_avail, _duty_floor(opt))` and builds at `space_demand=np.where((dhw > 1e-6) & (space >= headroom - 1e-3), p_max, space)`, `wood_temps=planner._dhw_coil_wood_forecast(h, walked[2], walked[1])`, `placement_ban=ban`.
   - **No-op cut:** if `np.array_equal(built.schedule, dhw)`: sets `dhw = built.schedule` and breaks immediately without calling `space_of` (still records `opt._dhw_requirement = req` and returns `built.draw_rates`, `walked`, `avail=opt._space_avail`, `score=None` if broken on round 0).
   - Otherwise runs `space, status, score = space_of(built.schedule, space)`, sets `dhw = built.schedule`, updates `walked = _walk_inputs(opt, space, dhw, p_max)`, and checks `np.allclose` convergence (`:2214`). Never returns `None` (`_BOTH` is the fallback).
4. **`_self_priced_descent(opt, h, planner, space_of, objective, p_max, plan)`:**
   - **Loop A:** `kept = _self_priced_rounds(opt, h, planner, space_of, p_max, plan, None)`.
   - **Candidate pass:** calls `_avoid_priced_switches(..., kept.plan, wood_temps=planner._dhw_coil_wood_forecast(h, kept.walked[2], kept.walked[1]))`. `_avoid_priced_switches` (`:450`) keeps its exact 3-tuple return `(space, dhw, status)` and positional args, gaining only `wood_temps: np.ndarray | None = None` (`planner._dhw_coil_wood_forecast(h)` when `None`, `:483`). All callers in `tests/features.py:98794`, `:99266` and `tests/features_plan.py:6643` stay unchanged.
   - **Loop B (only if `moved is not kept.plan`):** computes `ban = duty_legs.switch_ban(kept.walked[0], _priced_stops(opt), _duty_floor(opt), _leg_rule(opt))`, runs `moved = _self_priced_rounds(opt, h, planner, space_of, p_max, moved, ban)`. Compares `kept` vs `moved` with `_hot_water_better`; whenever `score is None` (round-0 break), computes `float(objective(*plan[:2], None, avail))` using that round's saved `avail` (matching `:510`, zero L-BFGS-B solve). Restores `opt._space_avail, opt._dhw_requirement = kept.avail, kept.requirement` if `kept` holds.

```
Before: space_of(D0) -> _co_optimize(pre-replan wood, 1 solve) -> _published_walk(switched at 0-power wood) -> W
After (no coil / _OFF): identical path (_coopt_due is True; _avoid_priced_switches wood_temps=None; _OFF loop unchanged)
After (coil, descended): space_of(D0) -> loop A (break before space_of if D==dhw) -> switch candidate at forecast(W_A)
                         -> adopted: loop B (ban held) -> re-compare at _hot_water_better (objective(..., avail) if score None)
```

**Invariants:** Shipped `(space, dhw, heat, status)` on a descended coil arm publishes the walk of its final loop build (priced at the previous round's walk forecast, exact on fixed point or no-op break, bounded by `_WF_WOOD_CAP_K` when capped at `_SELF_PRICED_ROUNDS`). `_OFF` and coil-absent arms are byte-identical. No payload key, entity attribute, or test-facing signature changes.

## Alternatives lost on code

- **Keep `_co_optimize` on descended coil arms (`1c412a80` / `3cc8656440`):** fails D9 (`cpu_ratio 986.34 > 802.15`) and `module_excess_loc` (`21611 > 21597`).
- **Always call `space_of` in `_self_priced_rounds` even when `built.schedule == dhw`:** adds a redundant L-BFGS-B solve on every steady-state coil cycle (`owner-2026-10-30-away.json`).
- **Inline `arm == _OFF or entry_wood is None` in `_optimize_with_dhw`:** lifts `_optimize_with_dhw` CC 14 -> 16, breaching `functions_cc_over_15 25`.
- **Split `_published_walk`'s `if arm != _OFF or wood is None:` guard or factor `_hot_water_pinned`:** breaks `GUARD_OFF.255b914a` and `CMP_BOUND.674746fd` ledger pins.
- **Return 4-tuple from `_avoid_priced_switches`:** breaks `tests/features.py:98794`, `:99266` and `tests/features_plan.py:6643`.
- **Production residual cap / weaken T3 or P1 / pin NPY dispatch in CI:** refused by `BLOCKED.md` `6d20f7c8` and `1c34794d`.

## Zero-raise `structure.py` LOC and CC payments (`optimizer.py`)

Verified on spike at `94b29e2557` (`optimizer.py` `6861 -> 6853`, -8 LOC net; zero deleted comments/docstrings; zero touched `tests/mutation_ledger` `"old"` lines; all diff lines `<= 120` chars):
- Carry `3cc8656440` payments (0 ledger pins): drop orphaned `_MULTI_START_SOLVES` comment (`:1397`, -11L); drop 2 dead locals in `_optimize_space_only` (`:5701-5702`, -2L); inline single-use `_space_breach_due` (`:756`, `:5124`, -21L net).
- Compact multi-line argument wrapping (0 AST/comment/pin impact): `_build_space_power_caps` (`:5069-5071`, -2L); `_tighten_buffer_caps` (`:5351-5362`: move 4-line `# The refusal check...` comment verbatim above `simulate_trajectory` and compact kwargs to 2 lines, -5L); `_repair_throttled_buffer_caps` (`:5409-5421`: wrap `_tighten_buffer_caps` and `_cap_tighten_starts` to 2 lines each, -8L); `_replay_end_state` (`:6632-6644`: single-line ternary kwargs, -9L).
- Measured spike metrics: `module_excess_loc 21584 <= 21592 (-8)`, `class_excess_loc 16728 <= 16755 (-27)`, `functions_cc_over_15 25 <= 25`, `comment_ratchet: OK (2261 <= 2262)`, `archscore --diff 94b29e2557`: `dS +0.0000 NULL`, `arch_score_head.py`: `18/18`. Fixer runs `python3 tests/structure.py --record` (no `--allow-regression`, no budget raise).

## Sibling sites, class checks, and D12 matrix

All `_dhw_coil_wood_forecast(` callers (`optimizer.py:483`, `:2211`, `:4278`, `:5960`): `:483` gains `wood_temps` override for descended coil arms; `:2211` (`_OFF`) unchanged; `:4278` (`_co_optimize`) skipped on descended coil arms; `:5960` (entry) unchanged, never shipped by a descended coil arm. Class checks (`bugclasses.json`): P2 closed (both arm kinds self-price); `N-solve-recompute` verified under D9; `N-swallowed-failure` at `:516` logs DEBUG and preserves loop A's self-priced result.

| D12 cell (`enumerate.py d12-cells`) | Behaviour after | Verification |
|---|---|---|
| no DHW / DHW without coil / combi (`thermal_model.py:320-325`) | byte-identical (`_coopt_due` True, `wood is None`) | `features_model.py`, `env_drift.py` |
| coil, `_OFF` arm | byte-identical (`_coopt_due` True, loop unchanged) | off-arm byte-identity row + T1-T3, T5-T7 |
| coil, stale/missing top wood probe (`T6`) | `entry_wood is None`: byte-identical | `T6` (bottom probe present & absent) |
| coil, descended (`natural`, no buffer, forced pins, clamped+stops) | `_self_priced_descent` (`loop A` -> candidate at `W_A` -> `loop B` if moved) | `c316bd76`+`efdd62c4` rows + T1-T3, P1 |
| zones, mixing valve, cooling | unchanged through bounds/objective | `features_model.py` (185/185) & `replay.py` |

## Evidence plan and spike verification (both `NPY` dispatches: plain and `BLOCKED.md` `6d20f7c8` `NPY_DISABLE_CPU_FEATURES`, plus `AVX2 FMA3` off)

- **Spike checks run at `94b29e2557`:**
  - After the final edit (`objective(..., None, avail)` fallback in `_self_priced_descent`): `tests/structure.py` (`module_excess_loc 21584 <= 21592`, `class_excess_loc 16728 <= 16755`, `functions_cc_over_15 25 <= 25`, 0 violations), `tests/comment_ratchet.py` (`OK`, `2261 <= 2262`), `tests/guard_pins.py` (`602/602`), `tests/features_plan.py` `T1` no-buffer / `T2` / `T3` (`part1b` `3/3` plain) and `efdd62c4` `_crd5`, `_crd6`, `_cr_wt_seen` (`part3b` `4/4` plain).
  - Prior to that 2-line fallback fix (identical whenever `score is not None` or loop B is not adopted): `tests/features_model.py` (`185/185` under `plain`, `dis512`, `noavx2`), `tests/features_plan.py` `T1`-`T3`, `T5`-`T7`, `_cr_scopes`, `_cr_stable`, `_cr_stub_loop`, `_cr_gate`, `efdd62c4` `_crd` (`4/4`), `_crd5`, `_crd6`, `_cr_wt_seen` across `plain`, `dis512`, and `noavx2`; `tests/arch_score_head.py` (`18/18`); `tools/audit/archscore/score.py --diff 94b29e2557` (`dS +0.0000 NULL`); and `tests/replay.py --one tests/replay/owner-2026-10-30-away.json`: `cpu_ratio 514.6527` (budget `802.1454`, base `609.5964`), `peak_kib 2900.4` (`<= 3740.0`), `loop_cpu_ratio 0.1969` (`<= 0.2275`), `cost_offenders []`, all 8 replay invariant counts `0`.
- **Mutation targets:** `_coopt_due` returns `True` unconditionally -> D9 `away` CPU / `solve_space` count spikes; `_published_walk` (`:2205`) ships incoming `plan` on descended coil arm -> `T3` and `P1` red with AVX512 off; `_self_priced_rounds` returns `None` on non-convergence -> `_crd5` fails; `np.array_equal(built.schedule, dhw)` removed -> redundant `solve_space` on steady-state cycles; `ban` dropped from Loop B or candidate `wood_temps` dropped -> `_crd` (`clamped, priced stops`) / `_crd6` fail; `objective` called without `avail` when `score is None` -> `kept` scored on `moved`'s `_space_avail`.
- **Goldens:** `wood_coil` moves (`predicted_cost 39.843435 -> 39.203342`, `dhw_heating_cost 8.406382 -> 7.791237`, `compressor_starts 8 -> 7`), already permitted by `# may-drift: wood_coil` (`tests/golden/claimed_drift.txt:98`); the other 4 `SENSITIVE` fixtures (`wood_two_tank`, `wood_two_tank_smart_write`, `valve_storage_smart_write`, `valve_upper_direct_slab`) are byte-identical (`SAME`). Fixer runs `env_drift.py --all origin/main` and claims any additional descended-coil mover in `tests/golden/claimed_drift.txt` (never re-recording).
- **Fixer steps required on code head:**
  1. Apply `optimizer.py` shape + LOC payments above, plus `efdd62c4` `tests/features_plan.py` descended-arm rows, off-arm byte-identity row, and a row verifying `_self_priced_descent`'s `objective(*plan[:2], None, avail)` fallback when `kept.score is None` matches `solve_space` score on that plan (also `const-8` natural row if desired). Update `docs/how-it-works.md:117-126` (each sentence `<= 40` words per `comment_ratchet.py` C5) to state that refined coil plans start from their entry solve and self-price the same way without withdrawal.
  2. Verify full `tests/features_plan.py` and `tests/features_model.py` (plain + `dis512` `NPY_DISABLE_CPU_FEATURES`), `tests/guard_pins.py`, `tests/doc_claims.py`, `tests/comment_ratchet.py`, `tests/structure.py --record`, `tools/audit/archscore/score.py --diff origin/main`, `tests/replay.py --one tests/replay/owner-2026-10-30-away.json` + `tests/stress.py`, `env_drift.py --all origin/main`, `tests/mutation_table.py --pin-killed`, and scoped `prepr.sh` (`GATE_SCOPE=auto`).

## Hot files, serial position, carries

Hot files: `custom_components/heatpump_optimizer/optimizer.py`, `tests/features_plan.py`, `tests/structure_budgets.json` (downward `--record` only), `docs/how-it-works.md`, and `tests/golden/claimed_drift.txt` if `--all` moves an un-listed coil golden (`tests/features.py`, `tests/features_model.py`, `tests/plants.py`, `tests/mutation_ledger/` stay untouched). Serial position: first; `R11-COLD-RANK-BOUND-REMEASURE` (`_off_breaches_hot_water`) takes `after: R11-ZERO-POWER-BUILDS-T3`. Carries closed: `avoid-signature-test-sites`, `loopB-no-recompare`, `p1-pair-loopB`, `switch-comparator`, `combi-row-unreachable`, `R11-NIGHTLY-COLD-RANK` zero-power-builds; `R11-COLD-RANK-BOUND-REMEASURE` re-measures after merge.
