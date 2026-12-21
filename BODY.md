Closes #4360, Closes #4500, Closes #4554, Closes #4558, Closes #4564, Closes #4666, Closes #4667, Closes #4668, Closes #4699, Closes #4717, Closes #4752.
Refs #3767 (`dev/programme/rosters/wave-r11-groups.json` lists #3767 in `issues` with `fixes: []`, so `preflight.sh` / `pr-contract.yml` refuses a closing keyword for it; close after merge or with `wave-r12-groups.json`).

Fixes the Round 12 Wave 1 `R12-SEAM-learners-sysid` group from base `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`:

- `#4360`: `room_history._correlations` returns `np.empty((0, 0))` when `calls` is empty; `HeatPumpOptimizerCoordinator.async_run_optimization` moves `self.async_update_listeners()` inside `try:` so a listener exception frees the solve gate. Prework `prework/r12/4360` (`8dba5820d564fc8bfb885584b340e9cf2ba3ec04`) matched the empty-matrix fix and its checks were integrated and adapted for `async_refresh_report`.
- `#4500`: `log_latch.async_call_held` wraps off-loop replays in `_hybrid_replayed` and `_replay_interval` so failures emit WARNING via `log_held` on start/change, DEBUG while held, and INFO on recovery.
- `#4554`: `async_adopt_heat_loss_refit` awaits `store.async_wait_for_read()` across `_restored_stores(coord)` before reading or applying the refit payload, matching `async_restore_learned_snapshot`; `_apply_learner_payloads` also resets joint `(dT, z)` moments so stale moments do not survive refit adoption or snapshot restore.
- `#4558`: `room_record.async_refresh_report` and `room_record.async_note_and_refresh` run `identifiability_report` off the event loop via `_await_off_loop`; `room_record.report_of` reads the cache only.
- `#4564`: `_told_path_error` and `_slab_ua_told_halfwidth` add told COP scaling on unmeasured samples only (`measured=False`; heat-metered samples remain invariant) and outdoor reading offset. Because an unmetered night cannot separate a multiplicative COP bias from UA, `COP_PRIOR_LOG_SD = 0.010` (~2% at 95%) is the widest value preserving 6 of 8 older derived presets in `_r9p5_live`, paired with `OUTDOOR_BIAS_PRIOR_SD_K = 0.15` (~0.3 K at 95%).
- `#4666`: `_slab_drift_bias_halfwidth` runs a 4-parameter `[log UA, log C_r, G, d]` check seeded at the converged 3-parameter solution and adds `|d log UA|` to `ua_noise_halfwidth` only when the variance-reduction F-statistic exceeds `SLAB_DRIFT_F_THRESHOLD = 49.0` (derived and stress presets without drift read F <= 41.0; linear ramps +-0.005..+-0.02 C/h read F = 61.7..1655.9). Fitting `d` directly inside `identify_slab` shifted UA bias from +0.56% to +6.34% (`concrete_slab 1960_1980`) and -1.23% to +6.37% (`masonry 1960_1980`) on continuous noise-free presets, so the F-gated bias term is used instead.
- `#4667`, `#4668`: `fabric_learning` adds frame-invariant joint `(dT, z)` OLS (`z = r * C / dt - ua_cur * dT + g_cur`, `JOINT_GAINS_DECAY = 0.9995`, `JOINT_GAINS_MIN_SAMPLES = 192.0`, `JOINT_GAINS_MIN_DT_VAR = 4.0`) via `fold_joint_heat_loss_and_gains` and `fold_house_heat_loss_step`. Direct `fold_internal_gains` and `_fold_internal_gains` remain unchanged for `#53`/`#2223` pins, and `internal_gains_learning_enabled=False` is unchanged. `_void_heat_loss_learners` and `_apply_learner_payloads` call `reset_joint_gains_moments`.
- `#4699`: `sysid._held_equilibrium` returns `(ThermalState, q_hold)` from the declared plant balance, and `_declared_night_halfwidth` uses `max(q_hold, 0.0)` instead of a 1-step `_valve_drive` probe. Obsolete ledger anchor `tests/mutation_ledger/killed_by/sysid.py/_declared_night_halfwidth.CMP_BOUND.950dc213.json` (pinning the deleted `abs(r1 - r0) > 1e-12` branch) is removed.
- `#4717`: `tests/guard_pins.py` pins `observed_cop <= 0.1` refusal (0.0 x10, NaN, 0.075, boundary 0.1) and acceptance (0.11, 3.0) with scale and health-watch assertions.
- `#3767`, `#4752` (P5 class roll-ups): P5 is not listed in `dev/audit/config/class_ratchet.json` and has no enumerator in `tools/audit/classes/ratchet.py`. Per ADR-R12-029, closed on member fixes (`#4564`, `#4666`, `#4699`) and the told-parameter sweep across `HousePlant` and `SystemIdentification.step`.

## Head

`1bd45d322ca992a7b2f95e619bf98a77c66bb04d` (adds removal of 8 stale mutation ledger anchors on top of `2741276bde57a65981642fe975bf3ece5e24f7c4`; production and test code identical)

## Architecture score

`Architecture score: dS +0.0006 IMPROVES` (`coord_footprint 2520 -> 2519 +0.0006`; admissible, zero rises) via `tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`.

Structure budgets lowered and recorded in `tests/structure_budgets.json` via `python3 tests/structure.py --record`:
- `class_excess_loc`: `16437 -> 16394` (`-43`)
- `max_class_loc`: `7443 -> 7436` (`-7`)
- `module_excess_loc`: `21584 -> 21543` (`-41`)
- `seam_cut_total`: `416 <= 416`; `duplication_copies`: `3 <= 3`; `import_cycle_modules`: `0 <= 0`; `unloaded_package_imports`: `0 <= 0`.

## Mutation proof

Run via `tools/audit/seat/mutant_run.py --spec ...` against commit `2741276bde57a65981642fe975bf3ece5e24f7c4` (every spec reported `SURVIVED NULL` before running mutants):

- `R12-SEAM-learners-sysid` (`tools/audit/seat/features_block.py` `R.section("R12-SEAM-learners-sysid")`):
  - `SURVIVED NULL`
  - `KILLED 4500_replay_silent` (drop `log_held(owner, key, True, msg, err)` in `log_latch.async_call_held`)
  - `KILLED 4554_refit_no_wait` (drop `await store.async_wait_for_read()` in `coordinator.async_adopt_heat_loss_refit`)
  - `KILLED 4667_joint_sign_flip` (invert `z` signs in `fabric_learning.fold_joint_heat_loss_and_gains`)
  - `KILLED 4668_joint_short_memory` (`JOINT_GAINS_DECAY = 0.5`)
  - `KILLED 4699_held_eq_zero` (`q_hold = 0.0` in `sysid._held_equilibrium`)
- `room_record` (`tools/audit/seat/features_block.py` `async def _rh_off_loop` .. `from heatpump_optimizer import rooms as _rh_rooms`):
  - `SURVIVED NULL`
  - `KILLED 4360_empty_corr_raise` (drop `if not calls: return np.empty((0, 0))` in `room_history._correlations`)
  - `KILLED 4558_report_of_sync` (recompute `identifiability_report(rec.history)` synchronously in `room_record.report_of`)
- `tests/guard_pins.py`:
  - `SURVIVED NULL`
  - `KILLED 4699_declared_hold_zero` (`hold = 0.0` in `sysid._declared_night_halfwidth`)
  - `KILLED 4717_cop_obs_guard_off` (`if False:` replacing `if not np.isfinite(observed_cop) or observed_cop <= 0.1:` in `coordinator._fold_cop_evidence`)
- P5 check (`_told_path_error` metered vs unmeasured + `_slab_drift_bias_halfwidth`):
  - `SURVIVED NULL`
  - `KILLED 4564_cop_unpriced` (`powers` instead of `np.where(measured, powers, powers * cop_scale)`)
  - `KILLED 4666_drift_ignored` (`return 0.0` in `sysid._slab_drift_bias_halfwidth`)
- Listener raise (`tools/audit/seat/features_block.py` `async def _sg_listener_raise` .. `_sg_view = `):
  - `SURVIVED NULL`
  - `KILLED 4360_listener_outside_try` (move `self.async_update_listeners()` back above `try:`)

## Null control

All 10 findings reproduced on base `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` before editing:
- `#4360`: `matrix_run.py` reported `state_raises=2`, `attrs_raise=2`, `measurement_non_numeric=2`.
- `#4500`: `replay_silent.py` reported `visible=0`, `debug_records=12`, `skipped=6`, `null_control_skipped=0`, `null_control_visible=0`.
- `#4554`: `N-restore-race/detect.py --repo .` reported `seams=82 instances=16`; `probe_refit.py` reported `scale_after=1.0`.
- `#4558`: `P10/detect.py --repo .` reported `seams=38 instances=2` (`room_history.py:275`, `:278`).
- `#4564`: `p5_told_cop.py` reported `--cop-ratio 0.9`: `adopted=4`, `adopted_outside_bar=4` (weights 0.601/0.136/0.714/0.483); `--cop-ratio 1.0` null: `adopted=4`, `adopted_outside_bar=0`; `--outdoor-bias 2.5`: `adopted=4`, `adopted_outside_bar=4`.
- `#4666`: issue baseline recorded 200 admitted, 95 outside own interval, 56 outside bar on `sysid_bias.py`.
- `#4667`: `gains_attribution.py` reported `genuine_swing10_day10 -0.508 kW / -10.56 pct`, `day90 -0.547 kW / -9.13 pct`, `null_swing10_day90 +0.004 / -0.17 pct`.
- `#4668`: `gains_clamp_noise.py` reported `white_0.05C_gains_on +0.142 kW / +1.06 pct`, `quantised_0.1C_gains_on +0.436 kW / +6.84 pct`, `*_gains_off +0.000 kW`.
- `#4699`: `m2_plant.py --cells null --truth-substeps 3` reported `presets_with_zero_predictor_hold=3 of 3`, `armed_then_refused=1 cells (typical_slab_cs1_ks1)`.
- `#4717`: `coordinator_5444_GUARD_OFF.py` reported `orig.refusal='observed_cop'`, `cop_scale_after_10=1.000000`, `health_calls=0`; `mutant.refusal=None`, `cop_scale_after_10=0.737424`, `health_calls=10`.

All 5 `mutant_run.py` specs reported `SURVIVED NULL` on `2741276bde57a65981642fe975bf3ece5e24f7c4`.

## Figures

- `python3 tests/guard_pins.py`: `ALL 612 GUARD PIN CHECKS PASSED`
- `python3 tests/structure.py`: all budgets pass; `class_excess_loc=16394`, `max_class_loc=7436`, `module_excess_loc=21543`, `seam_cut_total=416`, `duplication_copies=3`
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`
- `python3 tests/typing_ruler.py`: `ALL 9 typing-ruler checks PASSED`, `ALL 12 typing-ruler source checks PASSED` (0 mypy errors in `coordinator.py`, `sysid.py`, `fabric_learning.py`, `log_latch.py`, `room_history.py`, `room_record.py`)
- `python3 tests/finite_boundary.py`: `ALL 138 FINITE BOUNDARY CHECKS PASSED`
- `python3 tests/class_ratchet.py`: `RESULT classes=14 controls_run=11 void=2 failed=0`
- `python3 tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `Architecture score: dS +0.0006 IMPROVES` (`coord_footprint 2520 -> 2519`)
- `python3 tools/audit/seat/features_block.py` (`R12-SEAM-learners-sysid`): `ALL 5 FEATURES BLOCK PASSED`
- `python3 tools/audit/seat/features_block.py` (`room_record`): `ALL 41 FEATURES BLOCK PASSED`
- `python3 tools/audit/seat/features_block.py` (`#2223` block): `ALL 16 FEATURES BLOCK PASSED`
- `python3 tools/audit/seat/features_block.py` (`_sg_listener_raise`): `ALL 1 FEATURES BLOCK PASSED`
- `#4360` `matrix_run.py`: `RESULT state_raises=0`, `RESULT attrs_raise=0`, `RESULT measurement_non_numeric=0`
- `#4500` companion probe on root logger `heatpump_optimizer` (note: `log_held` emits on `heatpump_optimizer.log_latch`, whereas `replay_silent.py` attaches only to `heatpump_optimizer.coordinator`): `warns=1 debugs=2 infos=['Resolved: replay failed:House scale'] r=42`
- `#4554` N-restore-race detector (from `origin/r12pre/find/D14-k1`, run against the worktree): `RESULT seams=82 instances=6` (down from 16; remaining 6 are documented not-applicable seams). Note: `probe_refit.py` overwrites `store.async_load` directly, bypassing `QuarantiningStore.async_load` (which initializes `self._reading`); the `tests/features.py` regression patches `Store.async_load` through the real `QuarantiningStore.async_load` and keeps `1.37`.
- `#4558` P10 detector (from `origin/r12pre/find/D14-k1`, run against the worktree): `RESULT seams=38 instances=0`
- `#4564` `p5_told_cop.py`: `--cop-ratio 0.9` `adopted=3`, `adopted_outside_bar=3` (weights lowered from 0.601/0.714/0.483 to 0.039/0.622/0.428; `typical_slab` single-zone refused pre-step); `--cop-ratio 1.0` null `adopted=3`, `adopted_outside_bar=0`; `--outdoor-bias 2.5` `adopted=3`, `adopted_outside_bar=3` (weights lowered to 0.501/0.590/0.373). Presets sweep at `COP_PRIOR_LOG_SD=0.010, OUTDOOR_BIAS_PRIOR_SD_K=0.15` adopts 6 of 8 derived presets (`timber_slab|pre_1960` at `hw=0.09345 <= 0.09531`).
- `#4666` targeted sweep (3 plants x 3 seeds = 9 nights per row): `none admitted=9/9 out_bar=0 out_own=0`; `white_0.02 admitted=3/9 out_bar=0 out_own=0`; `quant_0.1 admitted=3/9 out_bar=0 out_own=0`; `drift_+0.005 admitted=0/9`; `drift_+0.010 admitted=0/9`; `drift_-0.010 admitted=3/9 out_bar=0 out_own=0`; `drift_+0.015 admitted=0/9`; `drift_+0.020 admitted=0/9`.
- `#4667` `gains_attribution.py`: `genuine_swing10_day10 -0.023 kW / -0.28 pct`, `day30 +0.005 / +0.09`, `day60 +0.004 / +0.09`, `day90 +0.005 / +0.09`; `null_swing10_day90 +0.006 / +0.11`; `genuine_swing0_day10 +0.015 / +0.38`, `day90 +0.003 / +0.05`.
- `#4668` `gains_clamp_noise.py`: `none_gains_on +0.006 kW / +0.12 pct`, `white_0.02C_gains_on +0.017 / +0.30`, `white_0.05C_gains_on +0.070 / +1.20` (`at_clamp=0`), `quantised_0.1C_gains_on +0.017 / +0.31` (`at_clamp=0`); all `*_gains_off` unchanged (`+0.000 kW`).
- `#4699` `m2_plant.py --cells null --truth-substeps 3`: `RESULT armed_then_refused=0 cells ()`, `RESULT typical_slab_cs1_ks1_prod_refused_prefit=1 admit=0` (note: `presets_with_zero_predictor_hold=3 of 3` is printed by the harness's own inline copy of the old 1-step probe, not production `_declared_night_halfwidth`).
- `#3767`, `#4752` P5 sweep (`HousePlant` + `SystemIdentification.step`): `['house_capacity', 'house_gains', 'house_slab_mass', 'house_slab_transfer', 'house_ua']` and `['cop', 'outdoor_temp']`; priced widths `SLAB_INTERCEPT_PRIOR_SD_KW=0.1`, `SLAB_PAIR_PRIOR_LOG_SD=0.1`, `COP_PRIOR_LOG_SD=0.01`, `OUTDOOR_BIAS_PRIOR_SD_K=0.15`, `SLAB_DRIFT_F_THRESHOLD=49.0`. Unpatched `SystemIdentification.step` matches `_r9p5_told == _R9P5_AXES == _R9P5_ROLES` identically.

## Red checks

- `tests/features.py` full standalone file exceeded the 10-minute command timeout on this host; targeted sections (`R12-SEAM-learners-sysid`, `room_record`, `#2223`, `_sg_listener_raise`) all pass via `tools/audit/seat/features_block.py`. Full `tests/features.py` and the remaining scoped scripts from `tests/closure.py select --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7` (`38` selected, `6` skipped) run in CI on the pushed branch.
- In `tools/audit/seat/features_block.py` starting at `def _z1524_run(` through `# -- R10-P5`, the prelude emitter captured line 39434 (`_SysIdModule.SystemIdentification.step = _943_spy`) without its `finally:` restoration at line 39439, which caused `inspect.signature` in `_r9p5_told` to read `(*a, **kw)` and skipped `R10-SOLVER` setup. Full unpatched signature check of `SystemIdentification.step` passes identically.
- `sysid_bias.py` (full multi-seed matrix) was not re-run end-to-end on this host due to runtime; replaced with the 3-plant x 3-seed sweep above covering `none`, `white_0.02`, `quant_0.1`, and `drift` from `-0.010` to `+0.020` C/h.
- `tests / mutation` at 1bd45d322ca9: red by construction on the 45 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Unpinned sites

45 sites reported by `ci_predict.py` against `8178ae9f363a` (new lines or lines moved from deleted stale anchors; targeted checks cover core behaviors via `mutant_run.py` above, remaining boundary guards queued for `mutation-autofix`):

- `custom_components/heatpump_optimizer/fabric_learning.py:265 CONST: JOINT_GAINS_DECAY = 0.9995`
- `custom_components/heatpump_optimizer/fabric_learning.py:268 CONST: JOINT_GAINS_MIN_SAMPLES = 192.0`
- `custom_components/heatpump_optimizer/fabric_learning.py:271 CONST: JOINT_GAINS_MIN_DT_VAR = 4.0`
- `custom_components/heatpump_optimizer/fabric_learning.py:288 RETURN_DEL: return _JOINT_MOMENTS.setdefault(owner, JointGainsMoments())`
- `custom_components/heatpump_optimizer/fabric_learning.py:314 CMP_BOUND: if previous_time is None or dt_h <= 1e-6 or not np.isfinite(`
- `custom_components/heatpump_optimizer/fabric_learning.py:314 GUARD_OFF: if previous_time is None or dt_h <= 1e-6 or not np.isfinite(`
- `custom_components/heatpump_optimizer/fabric_learning.py:317 CMP_BOUND*2: if base_u <= 1e-6 or capacity <= 1e-6:`
- `custom_components/heatpump_optimizer/fabric_learning.py:317 GUARD_OFF: if base_u <= 1e-6 or capacity <= 1e-6:`
- `custom_components/heatpump_optimizer/fabric_learning.py:323 GUARD_OFF: if not np.isfinite(z):`
- `custom_components/heatpump_optimizer/fabric_learning.py:331 CMP_BOUND: if moments.n < JOINT_GAINS_MIN_SAMPLES:`
- `custom_components/heatpump_optimizer/fabric_learning.py:331 GUARD_OFF: if moments.n < JOINT_GAINS_MIN_SAMPLES:`
- `custom_components/heatpump_optimizer/fabric_learning.py:335 CMP_BOUND: if var_x < JOINT_GAINS_MIN_DT_VAR:`
- `custom_components/heatpump_optimizer/fabric_learning.py:335 GUARD_OFF: if var_x < JOINT_GAINS_MIN_DT_VAR:`
- `custom_components/heatpump_optimizer/fabric_learning.py:340 BOOLOP: if not (np.isfinite(ua_hat) and np.isfinite(g_hat)):`
- `custom_components/heatpump_optimizer/fabric_learning.py:340 GUARD_OFF: if not (np.isfinite(ua_hat) and np.isfinite(g_hat)):`
- `custom_components/heatpump_optimizer/fabric_learning.py:342 CLAMP_DROP: target_scale = float(np.clip(ua_hat / base_u, HOUSE_HEAT_LOS`
- `custom_components/heatpump_optimizer/fabric_learning.py:344 CLAMP_DROP: g_hi = INTERNAL_GAINS_MAX_FACTOR * max(g0, 0.05)`
- `custom_components/heatpump_optimizer/fabric_learning.py:345 CLAMP_DROP: g_level = float(np.clip(g_hat, 0.0, g_hi))`
- `custom_components/heatpump_optimizer/fabric_learning.py:346 GUARD_OFF: if profile is None:`
- `custom_components/heatpump_optimizer/fabric_learning.py:350 CLAMP_DROP: new_profile = [float(np.clip(v + HOUSE_LOSS_ALPHA * shift, 0`
- `custom_components/heatpump_optimizer/fabric_learning.py:351 RETURN_DEL: return new_scale, new_profile`
- `custom_components/heatpump_optimizer/fabric_learning.py:375 RETURN_DEL: return None if step is None else (step[0], step[1], updated_`
- `custom_components/heatpump_optimizer/log_latch.py:88 RETURN_DEL: return None`
- `custom_components/heatpump_optimizer/log_latch.py:90 RETURN_DEL: return result`
- `custom_components/heatpump_optimizer/room_history.py:296 GUARD_OFF: if not calls:`
- `custom_components/heatpump_optimizer/room_record.py:93 GUARD_OFF: if rec.cached is None or rec.cached[0] != key:`
- `custom_components/heatpump_optimizer/room_record.py:101 BOOLOP: if (rec := _RECORDS.get(coord)) is not None and rec.loaded:`
- `custom_components/heatpump_optimizer/room_record.py:101 GUARD_OFF: if (rec := _RECORDS.get(coord)) is not None and rec.loaded:`
- `custom_components/heatpump_optimizer/room_record.py:124 RETURN_DEL: return rec.cached[1] if rec is not None and rec.loaded and r`
- `custom_components/heatpump_optimizer/sysid.py:215 GUARD_OFF: if not p.two_zone_enabled:`
- `custom_components/heatpump_optimizer/sysid.py:229 GUARD_OFF: if not is_throttling(p.mixing_valve_mode):`
- `custom_components/heatpump_optimizer/sysid.py:261 RETURN_DEL: return _held_equilibrium(model, observed, outdoor)[0]`
- `custom_components/heatpump_optimizer/sysid.py:596 CONST: COP_PRIOR_LOG_SD = 0.010`
- `custom_components/heatpump_optimizer/sysid.py:598 CONST: OUTDOOR_BIAS_PRIOR_SD_K = 0.15`
- `custom_components/heatpump_optimizer/sysid.py:600 CONST: SLAB_DRIFT_F_THRESHOLD = 49.0`
- `custom_components/heatpump_optimizer/sysid.py:1157 CMP_BOUND: if not np.isfinite(cost3) or cost3 <= 0.0:`
- `custom_components/heatpump_optimizer/sysid.py:1157 GUARD_OFF: if not np.isfinite(cost3) or cost3 <= 0.0:`
- `custom_components/heatpump_optimizer/sysid.py:1163 GUARD_OFF: if not bool(np.all(np.isfinite(x4))):`
- `custom_components/heatpump_optimizer/sysid.py:1167 CMP_BOUND: if not np.isfinite(cost4) or cost3 <= cost4:`
- `custom_components/heatpump_optimizer/sysid.py:1167 GUARD_OFF: if not np.isfinite(cost4) or cost3 <= cost4:`
- `custom_components/heatpump_optimizer/sysid.py:1169 CLAMP_DROP*2: if (cost3 - cost4) / max(cost4 / max(int(dts.size) - 4, 1), `
- `custom_components/heatpump_optimizer/sysid.py:1169 CMP_BOUND: if (cost3 - cost4) / max(cost4 / max(int(dts.size) - 4, 1), `
- `custom_components/heatpump_optimizer/sysid.py:1169 GUARD_OFF: if (cost3 - cost4) / max(cost4 / max(int(dts.size) - 4, 1), `
- `custom_components/heatpump_optimizer/sysid.py:1171 RETURN_DEL: return abs(float(x4[0]) - float(best_x[0]))`
- `custom_components/heatpump_optimizer/sysid.py:1244 CLAMP_DROP: hold = max(q_hold, 0.0)`

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
