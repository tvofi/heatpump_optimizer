Closes #4360, Closes #4500, Closes #4554, Closes #4558, Closes #4564, Closes #4666, Closes #4667, Closes #4668, Closes #4699, Closes #4717, Closes #4752.
Refs #3767 (`dev/programme/rosters/wave-r11-groups.json` lists #3767 in `issues` with `fixes: []`, so `preflight.sh` / `pr-contract.yml` refuses a closing keyword for it; close after merge or with `wave-r12-groups.json`).

Fixes the Round 12 Wave 1 `R12-SEAM-learners-sysid` group against `origin/main` `80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2` (merge of `origin/main` into PR #4812 Round 2 head `ec1b3c414a08d8210c8459d05c950a89c9a7c1f1`, prior base `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`, prior head `1bd45d322ca992a7b2f95e619bf98a77c66bb04d`; `tests/guard_pins.py` conflict with `#4795` resolved keeping both `#4795` `R11-HOTFIX-nightly-2survivors` and `#4717` `R12-SEAM-learners-sysid` checks):

- `#4360`: `room_history._correlations` returns `np.empty((0, 0))` when `calls` is empty; `HeatPumpOptimizerCoordinator.async_run_optimization` moves `self.async_update_listeners()` inside `try:` so a listener exception frees the solve gate. Prework `prework/r12/4360` (`8dba5820d564fc8bfb885584b340e9cf2ba3ec04`) matched the empty-matrix fix and its checks were integrated and adapted for `async_refresh_report`.
- `#4500`: `log_latch.async_call_held` wraps off-loop replays in `_hybrid_replayed` and `_replay_interval` so failures emit WARNING via `log_held` on start/change, DEBUG while held, and INFO on recovery.
- `#4554`: `async_adopt_heat_loss_refit` awaits `store.async_wait_for_read()` across `_restored_stores(coord)` before reading or applying the refit payload, matching `async_restore_learned_snapshot`; `_apply_learner_payloads` also resets joint `(dT, z)` moments so stale moments do not survive refit adoption or snapshot restore. Round 2 adds an assertion in `tests/features.py` verifying `reset_joint_gains_moments` removes only the targeted owner from `_JOINT_MOMENTS`.
- `#4558`: `room_record.async_refresh_report` and `room_record.async_note_and_refresh` run `identifiability_report` off the event loop via `_await_off_loop`; `room_record.report_of` reads the cache only.
- `#4564`: `_told_path_error` and `_slab_ua_told_halfwidth` add told COP scaling on unmeasured samples only (`measured=False`; heat-metered samples remain invariant) and outdoor reading offset. Because an unmetered night cannot separate a multiplicative COP bias from UA, `COP_PRIOR_LOG_SD = 0.010` (~2% at 95%) is the widest value preserving 6 of 8 older derived presets in `_r9p5_live`, paired with `OUTDOOR_BIAS_PRIOR_SD_K = 0.15` (~0.3 K at 95%).
- `#4666`: `_slab_drift_bias_halfwidth` runs a 4-parameter `[log UA, log C_r, G, d]` check seeded at the converged 3-parameter solution and adds `|d log UA|` to `ua_noise_halfwidth` when the Bartlett AR(1)-adjusted variance-reduction F-statistic `F * (1 - rho) / (1 + rho)` (`rho = clip(ac1(err4), 0.0, 0.99)`) exceeds `_PROFILE_CHI2_95` (`3.8414588`). Round 2 removes the ad-hoc `SLAB_DRIFT_F_THRESHOLD = 49.0` constant (which dropped drift halfwidth under 0.002-0.005 C white noise: `sysid_bias.py` `s_true=0.8 cap=1.4 drift=-0.005 C/h seed=1` had `F=21.83`, `bias=+11.10%` admitted at `hw=0.0898`). Smooth 5-min vs 1-min discretization residuals on the older derived presets exhibit `rho` = `0.79..0.87` (`f_eff <= 3.44`), keeping 6 of 8 presets live in `_r9p5_live`, while sensor drift under white noise has `rho ~ 0` (`f_eff = 21.65` on the breaching cell). In `tests/guard_pins.py`, the D2-s3-10 `READING_NOISE_WEIGHT` pin on `white_seed=17` (whose `-0.042 C` initial reading spike also trips the AR(1)-adjusted drift check with `+17.3%` UA bias) patches `_slab_drift_bias_halfwidth` to `0.0` so the reading-noise attenuation term stays isolated.
- `#4667`, `#4668`: `fabric_learning` adds frame-invariant joint `(dT, z)` OLS (`z = r * C / dt - ua_cur * dT + g_cur`, `JOINT_GAINS_DECAY = 0.9995`, `JOINT_GAINS_MIN_SAMPLES = 192.0`, `JOINT_GAINS_MIN_DT_VAR = 4.0`) via `fold_joint_heat_loss_and_gains` and `fold_house_heat_loss_step`. Direct `fold_internal_gains` and `_fold_internal_gains` remain unchanged for `#53`/`#2223` pins, and `internal_gains_learning_enabled=False` is unchanged. `_void_heat_loss_learners` and `_apply_learner_payloads` call `reset_joint_gains_moments`.
- `#4699`: `sysid._held_equilibrium` returns `(ThermalState, q_hold)` from the declared plant balance, and `_declared_night_halfwidth` uses `max(q_hold, 0.0)` instead of a 1-step `_valve_drive` probe. Obsolete ledger anchor `tests/mutation_ledger/killed_by/sysid.py/_declared_night_halfwidth.CMP_BOUND.950dc213.json` (pinning the deleted `abs(r1 - r0) > 1e-12` branch) is removed.
- `#4717`: `tests/guard_pins.py` pins `observed_cop <= 0.1` refusal (0.0 x10, NaN, 0.075, boundary 0.1) and acceptance (0.11, 3.0) with scale and health-watch assertions.
- `#3767`, `#4752` (P5 class roll-ups): P5 is not listed in `dev/audit/config/class_ratchet.json` and has no enumerator in `tools/audit/classes/ratchet.py`. Per ADR-R12-029, closed on member fixes (`#4564`, `#4666`, `#4699`) and the told-parameter sweep across `HousePlant` and `SystemIdentification.step`.

## Head

`d92e4f110e6e0d98fd101496329ed59a9f035ed9` (merge of `origin/main` `80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2` into Round 2 `#4666` repair head `ec1b3c414a08d8210c8459d05c950a89c9a7c1f1`, prior base `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`, `2026-12-21T22:28Z`; `tests/guard_pins.py` conflict with `#4795` resolved keeping both `#4795` and `#4717` checks)

## Architecture score

`Architecture score: dS +0.0006 IMPROVES` (`coord_footprint 2520 -> 2519 +0.0006`; admissible, zero rises) via `tools/audit/archscore/score.py --diff 80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2` (on `d92e4f110e6e0d98fd101496329ed59a9f035ed9`).

Structure budgets lowered and recorded in `tests/structure_budgets.json` via `python3 tests/structure.py --record`:
- `class_excess_loc`: `16437 -> 16394` (`-43`)
- `max_class_loc`: `7443 -> 7436` (`-7`)
- `module_excess_loc`: `21584 -> 21543` (`-41`)
- `seam_cut_total`: `416 <= 416`; `duplication_copies`: `3 <= 3`; `import_cycle_modules`: `0 <= 0`; `unloaded_package_imports`: `0 <= 0`.

## Mutation proof

Round 2 (`ec1b3c414a08d8210c8459d05c950a89c9a7c1f1`) via `tools/audit/seat/mutant_run.py --copy-tree`:
- `SURVIVED NULL`
- `KILLED 4666_drift_ignored` (`return 0.0` in `sysid._slab_drift_bias_halfwidth`)
- `KILLED 4666_old_f49_threshold` (`f_eff <= 49.0` replacing `f_eff <= _PROFILE_CHI2_95` in `sysid._slab_drift_bias_halfwidth`)
- `KILLED 4666_ar1_disabled` (`rho = 0.0` in `sysid._slab_drift_bias_halfwidth`, killed by `R9-P5` derived preset liveness dropping below 6 of 8)
- `KILLED 4554_reset_joint_noop` (`return None` replacing `_JOINT_MOMENTS.pop(owner, None)` in `fabric_learning.reset_joint_gains_moments`)

Round 1 (unchanged code from `2741276bde57a65981642fe975bf3ece5e24f7c4`, every spec reported `SURVIVED NULL`):
- `KILLED 4500_replay_silent` (drop `log_held(owner, key, True, msg, err)` in `log_latch.async_call_held`)
- `KILLED 4554_refit_no_wait` (drop `await store.async_wait_for_read()` in `coordinator.async_adopt_heat_loss_refit`)
- `KILLED 4667_joint_sign_flip` (invert `z` signs in `fabric_learning.fold_joint_heat_loss_and_gains`)
- `KILLED 4668_joint_short_memory` (`JOINT_GAINS_DECAY = 0.5`)
- `KILLED 4699_held_eq_zero` (`q_hold = 0.0` in `sysid._held_equilibrium`)
- `KILLED 4360_empty_corr_raise` (drop `if not calls: return np.empty((0, 0))` in `room_history._correlations`)
- `KILLED 4558_report_of_sync` (recompute `identifiability_report(rec.history)` synchronously in `room_record.report_of`)
- `KILLED 4699_declared_hold_zero` (`hold = 0.0` in `sysid._declared_night_halfwidth`)
- `KILLED 4717_cop_obs_guard_off` (`if False:` replacing `if not np.isfinite(observed_cop) or observed_cop <= 0.1:` in `coordinator._fold_cop_evidence`)
- `KILLED 4564_cop_unpriced` (`powers` instead of `np.where(measured, powers, powers * cop_scale)`)
- `KILLED 4360_listener_outside_try` (move `self.async_update_listeners()` back above `try:`)

## Null control

Round 2 `#4666` failing-test-first reproduction on prior head `1bd45d322ca992a7b2f95e619bf98a77c66bb04d`:
- `s_true=0.8 cap=1.4 drift=-0.005 C/h + 0.002 C white noise (seed 1094)`: `completed=True admit=True hw=0.0898 bar=0.0953 noise_hw=0.0053` (failed assertion before fix; after fix: `completed=True admit=False hw=0.1515 bar=0.0953 noise_hw=0.0671`).
- `mutant_run.py` reported `SURVIVED NULL` on `ec1b3c414a08d8210c8459d05c950a89c9a7c1f1` before running the 4 Round 2 mutants.
- Noise-free `sysid_bias.py` control on `ec1b3c414a08d8210c8459d05c950a89c9a7c1f1`: `RESULT control_noisefree_bias=-0.0000 pct`; clean `_slab_drift_bias_halfwidth` reads `0.0000`.

All 10 findings reproduced on base `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` before editing:
- `#4360`: `matrix_run.py` reported `state_raises=2`, `attrs_raise=2`, `measurement_non_numeric=2`.
- `#4500`: `replay_silent.py` reported `visible=0`, `debug_records=12`, `skipped=6`, `null_control_skipped=0`, `null_control_visible=0`.
- `#4554`: `N-restore-race/detect.py --repo .` reported `seams=82 instances=16`; `probe_refit.py` reported `scale_after=1.0`.
- `#4558`: `P10/detect.py --repo .` reported `seams=38 instances=2` (`room_history.py:275`, `:278`).
- `#4564`: `p5_told_cop.py` reported `--cop-ratio 0.9`: `adopted=4`, `adopted_outside_bar=4`; `--cop-ratio 1.0` null: `adopted=4`, `adopted_outside_bar=0`; `--outdoor-bias 2.5`: `adopted=4`, `adopted_outside_bar=4`.
- `#4666`: issue baseline recorded 200 admitted, 95 outside own interval, 56 outside bar on `sysid_bias.py`.
- `#4667`: `gains_attribution.py` reported `genuine_swing10_day10 -0.508 kW / -10.56 pct`, `day90 -0.547 kW / -9.13 pct`, `null_swing10_day90 +0.004 / -0.17 pct`.
- `#4668`: `gains_clamp_noise.py` reported `white_0.05C_gains_on +0.142 kW / +1.06 pct`, `quantised_0.1C_gains_on +0.436 kW / +6.84 pct`, `*_gains_off +0.000 kW`.
- `#4699`: `m2_plant.py --cells null --truth-substeps 3` reported `presets_with_zero_predictor_hold=3 of 3`, `armed_then_refused=1 cells (typical_slab_cs1_ks1)`.
- `#4717`: `coordinator_5444_GUARD_OFF.py` reported `orig.refusal='observed_cop'`, `cop_scale_after_10=1.000000`, `health_calls=0`; `mutant.refusal=None`, `cop_scale_after_10=0.737424`, `health_calls=10`.

## Figures

Measured on `d92e4f110e6e0d98fd101496329ed59a9f035ed9` (merged with `origin/main` `80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2`, `2026-12-21T22:28Z`):
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`class_excess_loc=16394`, `max_class_loc=7436`, `module_excess_loc=21543`, `seam_cut_total=416`, `duplication_copies=3`, `import_cycle_modules=0`, `unloaded_package_imports=0`)
- `python3 tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok`
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 614 GUARD PIN CHECKS PASSED` (includes `#4795` `0ce0b9e4` and `ea16c6a8` plus all 6 `#4717` checks)
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`
- `python3 tools/audit/archscore/score.py --diff 80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2`: `Architecture score: dS +0.0006 IMPROVES` (`coord_footprint 2520 -> 2519  +0.0006`)
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 80bd02f88e8a` (46 unpinned lines, unchanged vs R2)
- `tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED -- 38 script(s) run, 6 scoped out.` (18 changed files)
- `#4564` / `#4666` assertions from `tests/features.py` (direct import of `heatpump_optimizer.sysid` and `heatpump_optimizer.thermal_model`):
  - `PASS #4564 unmeasured=0.026585 metered=0.019227`
  - `PASS #4666 +0.015 drift admit=False noise_hw=0.1495 clean=0.0000`
  - `PASS #4666 r2 -0.005 drift + 0.002 noise admit=False hw=0.1515 noise_hw=0.0671`

Measured on parent Round 2 head `ec1b3c414a08d8210c8459d05c950a89c9a7c1f1` (production diff identical across `origin/main...HEAD`):
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`class_excess_loc=16394`, `max_class_loc=7436`, `module_excess_loc=21543`, `seam_cut_total=416`, `duplication_copies=3`, `import_cycle_modules=0`, `unloaded_package_imports=0`)
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 612 GUARD PIN CHECKS PASSED`
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`
- `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py`: `ALL 138 FINITE BOUNDARY CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 tests/typing_ruler.py`: `ALL 9 typing-ruler checks PASSED`, `ALL 12 typing-ruler source checks PASSED` (0 mypy errors)
- `python3 tests/class_ratchet.py`: `RESULT classes=14 controls_run=11 void=2 failed=0`
- `python3 tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `Architecture score: dS +0.0006 IMPROVES` (`coord_footprint 2520 -> 2519`)
- `#4666` full `sysid_bias.py` (`$EXPORT/harnesses/dev/audit/rounds/round12/D2/k3/m5est/sysid_bias.py` from `origin/r12pre/find/D2-k3`, sha1 `ca4cf3e8c35c1c647c648e21a736af67951055d0`):
  - `RESULT control_noisefree_bias=-0.0000 pct`
  - `RESULT total_white_fits=360 count`, `admitted=62`, `outside_own_interval=0`, `outside_bar=0` (worst admitted bias `+2.85pct`, worst weighted err `0.59pct`)
  - `RESULT total_quantised_0.1C_fits=180 count`, `admitted=0`, `outside_own_interval=0`, `outside_bar=0`
  - `RESULT total_drifting_fits=480 count`, `admitted=22`, `outside_own_interval=0`, `outside_bar=0` (`-0.005`: 12 admitted, worst `+6.51pct`; `+0.005`: 10 admitted, worst `-5.17pct`; `+-0.010..+-0.020`: 0 admitted; worst weighted err `0.91pct`)
  - `onestate_white_+0.005`, `onestate_quantised_0.1C_+0.010`, `onestate_drifting_+0.010`: `admitted=0`, `outside_own_interval=0`, `outside_bar=0`
- `#4666` independent `ThermalParameters()` drift + white noise sweep (8 drifts x 3 sigmas `{0.0, 0.002, 0.005}` x 10 seeds = 240 fits): `admitted=8 miss=0 over_bar=0`
- `#4666` 50-seed stress (200 fits): `s=0.8 c=1.4 d=-0.005 s=0.002`: `admitted=1 outside_own=0 outside_bar=0`; `s=1.0 c=1.0 d=+0.010 s=0.005`: `admitted=2 outside_own=0 outside_bar=0`; `s=1.0 c=1.0 d=-0.005 s=0.005`: `admitted=13 outside_own=0 outside_bar=0`; `s=1.0 c=1.4 d=+0.005 s=0.002`: `admitted=4 outside_own=0 outside_bar=0`
- `#4666` regression spot checks: `s_true=0.8 cap=1.4 -0.005 C/h + 0.002 C` `admit=False hw=0.1515 noise_hw=0.0671`; noise-free `+0.015 C/h` `admit=False noise_hw=0.1571 clean=0.0000`
- `R9-P5` 8 older derived presets (1-min truth, 15-min samples): `6 of 8` adopt, all 6 within bar (`timber_crawlspace|pre_1960`, `timber_crawlspace|1960_1980`, `timber_slab|pre_1960`, `concrete_slab|pre_1960`, `masonry|pre_1960`, `masonry|1960_1980`; `timber_slab|1960_1980` and `concrete_slab|1960_1980` refused pre-fit). Discretization note: on noise-free `masonry|1960_1980` with 1-min truth vs 5-min rollout and `-0.005 C/h` drift, the 5-min Euler truncation drift (`+0.00256 C/h`, `ac1=0.87`) cancels half the sensor ramp (`d4=-0.00244 C/h`, `f_eff=2.44 <= 3.8415`, `bias=+12.5%`); closing that residual requires tightening `SYSID_ROLLOUT_STEP_HOURS` (outside this repair's `#1672` CPU trade).
- `#4500` `replay_silent.py` (from `origin/r12pre/find/D1-k3`, sha1 `8efa2d21044bfa573a6eba0e017be24fd3016ed2`): `RESULT visible=0 count`, `debug_records=6`, `skipped=6`, `null_control_skipped=0`, `null_control_visible=0` (WARNINGs emitted on `heatpump_optimizer.log_latch`).
- `#4554` N-restore-race detector (`$EXPORT/harnesses/N-restore-race/detect.py` from `origin/r12pre/find/D14-k1`, sha1 `7df5116d7b41b709cac024a0bc7dc6373d02152f`): `RESULT seams=82 instances=6`; `reset_joint_gains_moments` removes only the targeted owner from `_JOINT_MOMENTS`.
- `#4558` P10 detector (`$EXPORT/harnesses/P10/detect.py` from `origin/r12pre/find/D14-k1`, sha1 `39f7bd0fdbc25be58bdfbce60988eab213a0a285`): `RESULT seams=38 instances=0`.
- `#4564` unmeasured vs heat-metered check: `hw_unm=8.284064 > hw_met=8.245729 > 0.0`.
- `#4667` `gains_attribution.py` (sha1 `9d1807f27a578c3276c680b4c2d8845e95b4d8f7`): `genuine_swing10_day10 -0.023 kW / -0.28 pct`, `day30 +0.005 / +0.09`, `day60 +0.004 / +0.09`, `day90 +0.005 / +0.09`; `null_swing10_day90 +0.006 / +0.11`; `genuine_swing0_day10 +0.015 / +0.38`, `day90 +0.003 / +0.05`.
- `#4668` `gains_clamp_noise.py` (sha1 `bfc4363e8ce4b4a2bf6f661071c896dfd80a5620`): `none_gains_on +0.006 kW / +0.12 pct`, `white_0.02C_gains_on +0.017 / +0.30`, `white_0.05C_gains_on +0.070 / +1.20` (`at_clamp=0`), `quantised_0.1C_gains_on +0.017 / +0.31` (`at_clamp=0`); all `*_gains_off` `+0.000 kW`.
- `#4699` `_held_equilibrium`: `q_hold=3.300000` (exact `0.20 * 18.0 - 0.30`).
- `#4717` `coordinator_5430_GUARD_OFF.py` adapted to line 5442: `orig.refusal='observed_cop'`, `cop_scale_after_10=1.000000`, `health_calls=0`; `mutant.refusal=None`, `cop_scale_after_10=0.737424`, `health_calls=10`; `null.refusal='observed_cop'`.

## Red checks

- `tests/features.py` full standalone file is left to CI (`tests/closure.py select --diff 80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2`: `MODE: SCOPED -- 38 script(s) run, 6 scoped out`). The Round 2 `#4666`, `R9-P5`, and `#4554` assertions added/touched in `tests/features.py` were verified directly against production symbols and via `mutant_run.py`.
- `tests / mutation` at `d92e4f110e6e`: red by construction on the 46 bullet line(s) (49 individual mutant sites counting `*2` multiplicities on `fabric_learning.py:317`, `sysid.py:1169`, and `sysid.py:1170`) under `## Unpinned sites`; `mutation-autofix` pins killed sites after the push.

## Unpinned sites

46 bullet lines (49 individual mutant sites counting `*2` multiplicities) reported by `tools/pr/ci_predict.py --base origin/main` against `80bd02f88e8a`:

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
- `custom_components/heatpump_optimizer/sysid.py:1155 CMP_BOUND: if not np.isfinite(cost3) or cost3 <= 0.0:`
- `custom_components/heatpump_optimizer/sysid.py:1155 GUARD_OFF: if not np.isfinite(cost3) or cost3 <= 0.0:`
- `custom_components/heatpump_optimizer/sysid.py:1161 GUARD_OFF: if not bool(np.all(np.isfinite(x4))):`
- `custom_components/heatpump_optimizer/sysid.py:1165 CMP_BOUND: if not np.isfinite(cost4) or cost3 <= cost4:`
- `custom_components/heatpump_optimizer/sysid.py:1165 GUARD_OFF: if not np.isfinite(cost4) or cost3 <= cost4:`
- `custom_components/heatpump_optimizer/sysid.py:1169 BOOLOP: rho = float(np.clip(float(e4c[:-1] @ e4c[1:]) / den, 0.0, 0.`
- `custom_components/heatpump_optimizer/sysid.py:1169 CLAMP_DROP: rho = float(np.clip(float(e4c[:-1] @ e4c[1:]) / den, 0.0, 0.`
- `custom_components/heatpump_optimizer/sysid.py:1169 CMP_BOUND*2: rho = float(np.clip(float(e4c[:-1] @ e4c[1:]) / den, 0.0, 0.`
- `custom_components/heatpump_optimizer/sysid.py:1170 CLAMP_DROP*2: f_eff = (cost3 - cost4) / max(cost4 / max(int(dts.size) - 4,`
- `custom_components/heatpump_optimizer/sysid.py:1171 CMP_BOUND: return 0.0 if f_eff <= _PROFILE_CHI2_95 else abs(float(x4[0]`
- `custom_components/heatpump_optimizer/sysid.py:1171 RETURN_DEL: return 0.0 if f_eff <= _PROFILE_CHI2_95 else abs(float(x4[0]`
- `custom_components/heatpump_optimizer/sysid.py:1244 CLAMP_DROP: hold = max(q_hold, 0.0)`

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
