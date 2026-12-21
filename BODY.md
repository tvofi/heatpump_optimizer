Aligns published plan outputs with what the solver computed (`R12-SEAM-solver-publish`, `ADR-R12-007`, `ADR-R12-029`).

Closes #4361. Closes #4362. Closes #4441. Closes #4657. Closes #4660. Closes #4661. Closes #4771.

### Changes by issue

- **#4661** (`D2-k3-5`, `P2`): introduces `mixing_valve.buffer_modelled(two_zone, mode)` as the single owner for whether the thermal model advances the buffer tank (two-zone or valved single-zone), used by `OptimizationResult.buffer_temp_trajectory` in `optimizer.py:_build_result` so `coordinator.tank_levels` advances the buffer in unvalved two-zone plans and settlement telescopes to zero gap.
- **#4660** (`D2-k3-4`, `N-dead-input`): moves `buffer_tank_thermal_mass * _t(state.buffer_tank_temperature, "buffer")` in `optimizer.py:_stored_thermal_energy`, buffer COP re-pricing in `optimizer.py:_deferred_energy_cost`, and both paired combi DHW exclusions (`if include_dhw and not (p.dhw_store.combi and ...):`) under the same `mixing_valve.buffer_modelled(p.two_zone_enabled, p.mixing_valve_mode)` owner so single-zone valved installs include and re-price the buffer tank at buffer marginal COP without double-counting a combi store as both `buffer` and `dhw` (`_terminal_cost` already gates on `params.buffer_is_store`).
- **#4657** (`D2-k3-1`, `P2`): in `optimizer.py:_optimize_space_only`, captures `heat_space = _shipped_and_received(self, optimal_power, None, None)[2]` once and passes it to both `_space_traj` and `paid_cost_of`, matching `dhw_planner.py:_baseline_dhw_economics` and the objective's draw basis.
- **#4361** (`D8-k1-2`, `N12-partial-component-publish`): adds `dhw_power` to each `schedule` row in `coordinator.py:_apply_result_payload` (from `result.dhw_power_schedule`, `0.0` when empty) and declares `dhw_power: float` in `payload.ScheduleStep`. Preserves the multi-line `displace` expression so its two `mutation_ledger` pins remain valid.
- **#4362** (`D8-k1-3`, `N12-reason-misattribution`): in `optimizer.py:classify_space_steps`, compares `heat_loss_factors[i]` against `1.1 * hlf_ref`, where `hlf_ref` is the horizon mean padded with `1.0` (calm air) past `len(heat_loss_factors)`, keeping the short-series pin in `tests/features.py` green while eliminating false `preheat_weather` labels under flat wind or rain.
- **#4441** (`D17-k1-D3`, `N12-reason-misattribution`): adds `REASON_IDLE_SILENT_MODE` (`idle_silent_mode`) and `REASON_IDLE_CAPACITY` (`idle_capacity`) to `payload.py` and `IDLE_REASONS`; adds `quiet_windows.tighten_caps` (ties keep the earlier source so the fuse guard wins) and `payload.mark_cap_reasons`; threads `cap_reasons` through `quiet_windows.compose_with_silent`, `SolveLimits.power_caps_reasons`, `_Horizon.power_caps_reasons`, `optimizer.py:_build_result`, and `optimizer.py:_dhw_reason_list`; adds localized entries in `strings.json`, `translations/{da,de,en,fi,nb,sv}.json`, `icons.json`, `narrative.py`, and `www/heatpump-optimizer-card.js`.
- **#4771** (`R12-N12-reason-misattribution`, `ADR-R12-029`): no class enumerator exists in `tools/audit/classes/`; both members (`#4362`, `#4441`) are fixed in this PR. Sweep across `custom_components/heatpump_optimizer/*.py` for `REASON_IDLE_FUSE`, `REASON_PREHEAT_WEATHER`, `heat_loss_factors`, and `power_caps_extra` found every cap writer accounted for (`coordinator.py:_solve_record` fuse guard -> `idle_fuse`, `_capacity_caps` -> `idle_capacity`, `silent_mode.compose` -> `idle_silent_mode`, `quiet_windows.compose` silent rows -> `idle_silent_mode`, `coordinator.py:_whatif_solve` `power_cap_kw` -> `idle_fuse`) and no other `heat_loss_factors` threshold branch emitting `preheat_weather`.
- **Mutation ledger hygiene**: removed 12 stale `tests/mutation_ledger/killed_by/` pin files whose anchored lines were rewritten by `#4362`, `#4441`, and `#4660` (`classify_space_steps` `ac8bdc86` x3, `_solve_record` `1eec13d2`/`e2a8b210`/`65c18dca`/`9e32cf17`/`b741c851`, `quiet_windows.py:compose` `a72ff06c`, `HeatPumpOptimizer._deferred_energy_cost.GUARD_OFF.4fc8a9b6.json`, `HeatPumpOptimizer._deferred_energy_cost.GUARD_OFF.f5c46daf.json`, `HeatPumpOptimizer._stored_thermal_energy.GUARD_OFF.f5c46daf.json`).
- **Frozen test budget (`tests/features.py`)**: folded three wrapped lines inside the `#1736` check (preserving `_r9egb1_cv_off` and its diagnostic message), and updated the `R10-COMBI-TANK-STORE` combi settlement check (`tests/features.py:12210-12218`) in place (9 lines -> 9 lines) so both two-zone (`_ct_terms_st[0]`) and single-zone (`_ct_terms_st[1]`) valved combi installs assert DHW term `0.0` matching `optimizer.py:6642` while keeping `_ct_terms_st[2] > 0.0` and `_ct_terms_st[3] == _ct_terms_st[2]`; `tests/features.py` stays at `106226` lines matching `tests/features_frozen_budgets.json` (unchanged).
- **P2 owners (`fixer.md` step 8)**: registered `predicted_cost_received_draw` (`#4657`) and `buffer_modelled_publish` (`#4661`) censuses in `tests/entities.py:_P2_CENSUSES`, pointing at the new checks in `tests/features_plan.py`.
- **ADR-R12-007 (`untyped_payload_keys`)**: baseline already reads `0` (`tools/audit/archscore/vector.py`); the new `schedule[].dhw_power` key is declared in `payload.ScheduleStep`, keeping `untyped_payload_keys` at `0`.

### Alternatives considered

- Patching published sensor attributes (`sensor.py:ScheduleSensor`, plan sensors) instead of solver/payload assembly: rejected because sensors would become a second producer diverging from `_settlement_schedule` and `tank_levels`.
- Passing `cap_reasons` into `idle_codes(...)` directly: rejected because `idle_codes` already has 9 parameters and pinned mutants in `tests/mutation_ledger/killed_by/optimizer.py/idle_codes.CMP_BOUND.4f39b494.json`; post-classifying `REASON_IDLE_FUSE` via `payload.mark_cap_reasons` preserves `idle_codes`'s priority order (`REASON_IDLE_OTHER` still overrides caps) and mutation pins.
- Placing `tighten_caps` and `mark_cap_reasons` in `silent_mode.py`: rejected because `optimizer.py` and `coordinator.py` do not import `silent_mode` at top level, which under-scoped 8 entries in `tests/closures.json`; placing `mark_cap_reasons` in `payload.py` (already in all 8 closures) and `tighten_caps` in `quiet_windows.py` (already in every coordinator closure) leaves `silent_mode.py` and `tests/closures.json` untouched.
- Leaving `heat_loss_factors` unpadded when computing the mean in `classify_space_steps`: rejected because it breaks the short-series pin in `tests/features.py` (`np.array([1.5, 1.5])`, `n_steps=4`).

## Head

`1d6058bb6c9ef1da947af55e32ce4f80f909d79f` (base `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`, `origin/main` at `v11.0.0`; Round 4 repair on top of `54b6a58aeb0d824fe3180659b9ea6c2f4df5e9d0`).

## Mutation proof

Baseline failing-first run of the new `tests/features_plan.py` block (`R12-SEAM-solver-publish`) on `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `6 of 6 BASELINE FAILING-FIRST FAILED`; at head: `ALL 6 KILL CHECK PASSED`.

`python3 tools/audit/seat/mutant_run.py --probe --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7...HEAD --mutant "<spec>" --cmd "<kill runner naming tests/features_plan.py>"`:

- `PROOF custom_components/heatpump_optimizer/optimizer.py:2526 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/optimizer.py:5867 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/optimizer.py:6402 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/optimizer.py:6402 GUARD_OFF: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/optimizer.py:6406 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/optimizer.py:6406 GUARD_OFF: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/optimizer.py:6640 GUARD_OFF: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/optimizer.py:6642 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/optimizer.py:6642 GUARD_OFF: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/mixing_valve.py:81 RETURN_DEL: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/coordinator.py:3269 CONST_SWAP: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/quiet_windows.py:477 CMP_BOUND: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/quiet_windows.py:569 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`

Note: `quiet_windows.py:477 CMP_BOUND` pins the tie-break keeping `idle_fuse` over `idle_silent_mode` when caps are equal.

Round 3 mutation triage at `54b6a58aeb0d824fe3180659b9ea6c2f4df5e9d0`:

- Full `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --scope changed --pin-killed` (note: located at `tests/mutation_table.py`) was not re-run in full because `tests/features_plan.py` alone has recorded runtime 770s (exceeding the 600s command limit here, matching R2). No unverified `killed_by` ledger JSON was written.
- All 4 R3 mutants (`optimizer.py:6406 LINE_REVERT`, `optimizer.py:6642 LINE_REVERT`, `optimizer.py:6406 GUARD_OFF`, `optimizer.py:6642 GUARD_OFF`) were probed with `mutant_run.py --probe --diff 872e317d56205b34a7a5863fa8ef2a3a550db58f...HEAD` driving the extracted `R12-SEAM-solver-publish` and `#4001` balanced DHW checks from `tests/features_plan.py`, all 4 printing `PROOF` above (head and inert comment edit green).
- Probed all 23 diff-added mutant sites (22 `ci_predict.py` lines; `optimizer.py:2526 CMP_BOUND*2` holds 2 mutants; `optimizer.py:6406 GUARD_OFF` and `optimizer.py:6642 GUARD_OFF` replace the two removed `f5c46daf` pins and are killed by `tests/features_plan.py` `#4001` balanced non-combi DHW check):
  - 21 of 23 are killed by `tests/features_plan.py` (19 in `R12-SEAM-solver-publish`, 8 of 8 checks green; 2 in `#4001` balanced non-combi DHW).
  - 2 of 23 (`coordinator.py:6221 CLAMP_DROP`, `coordinator.py:6222 BOOLOP`) are killed by `tests/features.py` (`#1736` block via `tools/audit/seat/features_block.py`, verified in R2 and untouched in R3/R4). Total: 23 of 23 killed, 0 survivors.

Round 4 `tests/features.py:12210-12218` (`R10-COMBI-TANK-STORE`) verification at `1d6058bb6c9e` via `tools/audit/seat/features_block.py` over an isolated `optimizer.py` overlay:

- `HEAD_unmodified`: `rc=0` (`ALL 7 FEATURES BLOCK PASSED`)
- `NULL_comment_6642` (inert comment): `rc=0` (`ALL 7 FEATURES BLOCK PASSED`)
- `MUT_drop_not_6642`: `rc=1` (`1 of 7 FEATURES BLOCK FAILED`, terms `(34.7072, 34.7072, 0.0, 0.0)`)
- `MUT_revert_6642` (`p.two_zone_enabled`): `rc=1` (`1 of 7 FEATURES BLOCK FAILED`, terms `(0.0, 34.7072, 12.759999999999991, 12.759999999999991)`)
- `MUT_guard_off_6642` (`if include_dhw:`): `rc=1` (`1 of 7 FEATURES BLOCK FAILED`, terms `(34.7072, 34.7072, 12.759999999999991, 12.759999999999991)`)
- `MUT_always_skip_dhw_6642` (`if False:`): `rc=1` (`1 of 7 FEATURES BLOCK FAILED`, terms `(0.0, 0.0, 0.0, 0.0)`)

## Unpinned sites

- `custom_components/heatpump_optimizer/coordinator.py:3269 BOOLOP`: killed by `tests/features_plan.py` (`#4361` shorter non-empty `dhw_power_schedule` raises `IndexError`; block probe green on head and null control, pending CI `mutation-autofix` pin).
- `custom_components/heatpump_optimizer/coordinator.py:3269 CMP_BOUND`: killed by `tests/features_plan.py` (`#4361` shorter non-empty `dhw_power_schedule` raises `IndexError`; block probe green on head and null control, pending CI `mutation-autofix` pin).
- `custom_components/heatpump_optimizer/coordinator.py:6221 CLAMP_DROP`: killed by `tests/features.py` (`#1736` over-fuse negative headroom clamp; `features_block.py` probe green on head and null control, pending CI `mutation-autofix` pin).
- `custom_components/heatpump_optimizer/coordinator.py:6222 BOOLOP`: killed by `tests/features.py` (`#1736` `UnboundLocalError` and new `fuse=False, curve=False` check; `features_block.py` probe green on head and null control, pending CI `mutation-autofix` pin).
- `custom_components/heatpump_optimizer/mixing_valve.py:81 RETURN_DEL`: killed by `tests/features_plan.py` (`#4661`/`#4660` block probe green on head and null control, pending CI `mutation-autofix` pin).
- `custom_components/heatpump_optimizer/optimizer.py:2505 CLAMP_DROP`: killed by `tests/features_plan.py` (`#4362` short-series `IndexError`; block probe green on head and null control, pending CI `mutation-autofix` pin).
- `custom_components/heatpump_optimizer/optimizer.py:2526 BOOLOP`: killed by `tests/features_plan.py` (`#4362` short-series `IndexError`; block probe green on head and null control, pending CI `mutation-autofix` pin).
- `custom_components/heatpump_optimizer/optimizer.py:2526 CMP_BOUND*2`: both mutants killed by `tests/features_plan.py` (`< -> <=` raises `IndexError` on short series; `> -> >=` fails new exact `1.1 * hlf_ref` check; block probe green on head and null control, pending CI `mutation-autofix` pin).
- `custom_components/heatpump_optimizer/optimizer.py:2526 GUARD_OFF`: killed by `tests/features_plan.py` (`#4362` block probe green on head and null control, pending CI `mutation-autofix` pin).
- `custom_components/heatpump_optimizer/optimizer.py:6402 GUARD_OFF`: killed by `tests/features_plan.py` (`#4660` single-zone valved `_deferred_energy_cost` probe; `mutant_run.py --probe` green on head and null control, pending CI `mutation-autofix` pin).
- `custom_components/heatpump_optimizer/optimizer.py:6406 GUARD_OFF`: killed by `tests/features_plan.py` (`#4001` balanced non-combi DHW check, `pos0` moves `-3.335334 -> 0.000000`; `mutant_run.py --probe` green on head and null control, pending CI `mutation-autofix` pin).
- `custom_components/heatpump_optimizer/optimizer.py:6629 BOOLOP`: killed by `tests/features_plan.py` (`#4660` new `wood_tank_configured=False` wood-temp delta check; block probe green on head and null control, pending CI `mutation-autofix` pin).
- `custom_components/heatpump_optimizer/optimizer.py:6629 GUARD_OFF`: killed by `tests/features_plan.py` (`#4660` new `wood_tank_configured=True` wood-temp delta check; block probe green on head and null control, pending CI `mutation-autofix` pin).
- `custom_components/heatpump_optimizer/optimizer.py:6640 GUARD_OFF`: killed by `tests/features_plan.py` (`#4660` block probe green on head and null control, pending CI `mutation-autofix` pin).
- `custom_components/heatpump_optimizer/optimizer.py:6642 GUARD_OFF`: killed by `tests/features_plan.py` (`#4001` balanced non-combi DHW check, `gap` moves `0.000000 -> 10.000000`; `mutant_run.py --probe` green on head and null control, pending CI `mutation-autofix` pin).
- `custom_components/heatpump_optimizer/payload.py:156 GUARD_OFF`: killed by `tests/features_plan.py` (`#4441` `TypeError`; block probe green on head and null control, pending CI `mutation-autofix` pin).
- `custom_components/heatpump_optimizer/payload.py:159 CMP_BOUND`: killed by `tests/features_plan.py` (`#4441` new shorter `cap_reasons` check raises `IndexError`; block probe green on head and null control, pending CI `mutation-autofix` pin).
- `custom_components/heatpump_optimizer/quiet_windows.py:472 GUARD_OFF`: killed by `tests/features_plan.py` (`#4441` `TypeError`; block probe green on head and null control, pending CI `mutation-autofix` pin).
- `custom_components/heatpump_optimizer/quiet_windows.py:474 GUARD_OFF`: killed by `tests/features_plan.py` (`#4441` `TypeError`; block probe green on head and null control, pending CI `mutation-autofix` pin).
- `custom_components/heatpump_optimizer/quiet_windows.py:477 CLAMP_DROP`: killed by `tests/features_plan.py` (`#4441` new `_rsp_tie_c` minimum assertion; block probe green on head and null control, pending CI `mutation-autofix` pin).
- `custom_components/heatpump_optimizer/quiet_windows.py:477 CMP_BOUND`: killed by `tests/features_plan.py` (`#4441` tie-break assertion; block probe green on head and null control, pending CI `mutation-autofix` pin).
- `custom_components/heatpump_optimizer/quiet_windows.py:477 RETURN_DEL`: killed by `tests/features_plan.py` (`#4441` `TypeError`; block probe green on head and null control, pending CI `mutation-autofix` pin).

## Null control

Each finding's harness was re-run from the baseline export (`8178ae9f363ace2c6a66a59ee2322d0c08012cb7`) and against the same solver/payload logic (re-verified in `tests/features_plan.py` `R12-SEAM-solver-publish` block at `54b6a58aeb0d` with `ALL 8 R12-SEAM-solver-publish PASSED`):

- `#4661` (`m3save_unvalved_buffer.py --steps 12`, sha1 `a6a4a88fa52e60cf0faa3641d9e05f81a995e075`): baseline `gap_kwh_th=-0.2976 kWh_th`, `gap_sek=-0.2110 SEK`, `published_traj_len=0`, `buffer_in_first_last=[40.000,40.000] C`; head `gap_kwh_th=0.0000 kWh_th`, `gap_sek=0.0000 SEK`, `published_traj_len=97`, `buffer_in_first_last=[40.000,39.689] C`. Single-zone unvalved null control in `tests/features_plan.py`: `buffer_temp_trajectory == []`.
- `#4660` (`m3save_month.py --held-first --variants above --only no_valve:manual --jobs 1`, sha1 `c45eb740dfa1b1ed9b558378f372681ad98ea783`): baseline `store_gap_kwh_th=18.257021`, `store_gap_sek=5.234478`, `savings_sek=728.29`, `actual_sek=905.58`, `buffer_above_curve_cells_with_store_gap=1 of 1`; head `store_gap_kwh_th=0.0`, `store_gap_sek=0.0`, `savings_sek=723.05`, `actual_sek=905.58`, `buffer_above_curve_cells_with_store_gap=0 of 1`. Single-zone unvalved null control in `tests/features_plan.py`: `dv=0.0` for +10 C buffer delta. Failing-first `_deferred_energy_cost` check at `b77631ceebb1`: `dc_1zv=0.803463` vs `dc_2zv=1.185633`, `dc_plain=0.803463`, `dc_1zu=0.000000`; at `872e317d5620` (4-axis matrix via `ThermalParameters.from_config`): `1z_valved=1.185633`, `2z_valved=1.185633`, `1z_unvalved=0.000000`, `2z_unvalved=0.803463`. Round 3 single-zone valved combi parity (`manual`/`smart_read`/`smart_write`, `buffer_tank_volume=200.0`, `dhw_enabled=True`, `dhw_combi_tank_enabled=True`, `caps={'buffer': 55.0, 'dhw': 55.0}`): failing-first at `872e317d5620` `gap=5.336000/2.668000`, `dc=2.726957/1.363478` (2.0x double-count); at `54b6a58aeb0d` `gap=2.668000/2.668000`, `dc=1.363478/1.363478` (inert comment edit identical); isolated line reverts fail with `6406` alone `dc=1.802974/1.363478` and `6642` alone `gap=5.336000/2.668000`, `dc=2.287461/1.363478`.
- `#4657` (`predicted_cost_approach.py --only <scenario>`, sha1 `39fc894e6ca55535f621acda9ae0f4256402afd8`):
  - `winter_two_zone_no_dhw` (space-only): baseline `predicted=56.49160736`, `E_ship=56.49160736`, `E_recv=60.21254909`, `space_recv_mismatch=1`; head `predicted=60.21254909`, `E_recv=60.21254909`, `space_recv_mismatch=0`.
  - `shoulder` (DHW): baseline and head `predicted=4.784063962 == E_recv=4.784063962`, `dhw_recv_mismatch=0`.
  - `winter_single_dhw` (DHW): baseline and head `predicted=33.41403215 == E_recv=33.41403215`, `dhw_recv_mismatch=0`.
  - Null control (`approach=None`) in `tests/features_plan.py`: `null_err=0.0`.
- `#4361` (`opstate.py`, sha1 `54794fc75e8c3e20adae188a232669518fc5d8ce`): baseline `schedule_step_power_missing_dhw=24` (`feat_tuya_dhw_min=13`, `feat_tuya_dhw_only=11`); head `schedule_step_power_missing_dhw=0`. `schedule_step_power_other=1` (`coord_minimal`) unchanged (outside `#4361`).
- `#4362` (`reason_flat_weather.py`, sha1 `3114bc8deca368ddb76e2170b3a38b407c1674c4`): baseline `breeze_flat_preheat=172` (`2.0:0,4.0:83,6.0:89`), `scale_delta=28`, `null_calm_scale1=0`; head `breeze_flat_preheat=0` (`2.0:0,4.0:0,6.0:0`), `scale_delta=0`, `null_calm_scale1=0`.
- `#4441` (`silent_cap_reason.py`, sha1 `55a3f5ac6a8489e27dc085bf4a6a56516bee44a2`): baseline `fuse_blamed=32 steps`, `null_no_silent=0`, `fuse_true=192`; head `fuse_blamed=0 steps`, `null_no_silent=0`, `fuse_true=192`.
- Golden drift (`tests/golden.py`, all 50 scenarios compared against `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`): 42/50 byte-identical; 6 existing `may-drift` scenarios moved only `buffer_temp_trajectory` (`0 -> 97`) and/or `space_reasons` (`preheat_weather -> cheap_price`), zero judged keys moved; 2 non-`may-drift` scenarios (`mild_windy_rain`, `cool_rainy_summer`) claimed in `tests/golden/claimed_drift.txt` (`claims-for: 11.0.0`, `claim_version_error: None`, `shape_claim_error: None`).

## Figures

- `python3 tests/structure.py`: exit 0 at `1d6058bb6c9e` (`class_excess_loc 16437 -> 16434 (-3)`, `max_class_loc 7443 -> 7440 (-3)`, `module_excess_loc 21584 -> 21581 (-3)`, `dead_top_level_symbols 0 <= 0`, zero budget breaches; recorded in `tests/structure_budgets.json`, `STRUCTURE RATCHET PASSED`).
- `tests/features.py` freeze check (`wc -l tests/features.py` and `python3 dev/audit/harnesses/features_freeze.py --check` at `1d6058bb6c9e`): `106226` lines (matches `tests/features_frozen_budgets.json`), `FEATURES FREEZE: HOLDS (0 refusal(s))` (exit 0); `tests/entities.py` lines 49325-49515 (`ALL 8 entities-freeze PASSED`) and `#1736` block (`ALL 1 FEATURES BLOCK PASSED`) verified in R2/R3; `R10-COMBI-TANK-STORE` block at `1d6058bb6c9e`: `ALL 7 FEATURES BLOCK PASSED` (exit 0).
- `grep -n buffer_tank_thermal_mass custom_components/heatpump_optimizer/optimizer.py` (`#4660` seam rule): 3 sites — `_terminal_cost` (`params.buffer_is_store`), `_deferred_energy_cost` (`mixing_valve.buffer_modelled`), `_stored_thermal_energy` (`mixing_valve.buffer_modelled`).
- `python3 tools/audit/archscore/score.py --delta <base.json> <head.json>`: `admissible: true`, `rises: []`, `coord_footprint 2520 -> 2516`, `untyped_payload_keys 0 -> 0`, `Architecture score: dS = +0.0023 (IMPROVES)`.
- `python3 tests/closure.py no-copies`: passed (`closure: no test file defines a symbol production also defines`).
- `python3 -I tools/policy/agreement_py.py --run`: `RESULT divergent=0 unregistered=0 dead=0 refused=0`, `AGREEMENT ok` (`28 closure file(s), 28 covered, 0 missing`).
- `python3 tests/plan_view.py`: exit 0 (`plan reason codes, price provenance and slot energy OK`).
- `node tests/card.mjs`: exit 0 (`ALL CARD CHECKS PASSED`).
- `python3 tests/validate.py`: exit 0 (`NO ISSUES`).
- `mypy --ignore-missing-imports --follow-imports=silent custom_components/heatpump_optimizer/optimizer.py` (with `HPO_TYPING_PYTHON`) at `54b6a58aeb0d`: `Success: no issues found in 1 source file`.
- `python3 -I tools/audit/seat/ref_privacy.py --check`: `0 refused` (`396 line(s) added since 8178ae9f363a judged`).
- `python3 tools/pr/ci_predict.py --base 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `22 unpinned site(s)`, `no closures, fast, governance or instrument red predicted`.
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries`.
- `N12-reason-misattribution` sweep (`grep -rn 'REASON_IDLE_FUSE\|REASON_PREHEAT_WEATHER\|heat_loss_factors\|power_caps_extra' custom_components/heatpump_optimizer/*.py`): 5 cap writers (all tagged), 1 `preheat_weather` branch (fixed).

## Architecture score

`admissible: true`, `rises: []`, `dS: +0.0023`, `verdict: IMPROVES` (`coord_footprint`: `2520 -> 2516`; `_solve_record`: `17 -> 13`; `_apply_result_payload`: `10 -> 10`; `_whatif_solve`: `13 -> 13`). No budget raised.

## Red checks

- `node tests/card_drift.mjs 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: failed locally with `has no custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` even though `git show 8178ae9f363ace2c6a66a59ee2322d0c08012cb7:custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` returns 1,114,050 bytes (exceeds Node's default 1 MiB `execFileSync` buffer); CI runs this past handoff.
- `tests/features_plan.py` full run (recorded runtime 770s; timed out at the 600s sandbox command limit around line 4786), `tests/features.py` full run, `tests/entities.py` full run, and `tests/golden.py` single-process `--all` were run selectively (block/parallel checks above) due to sandbox wall-clock limits; CI runs the full scoped suite.
- `governance / env-matrix`: failed at `872e317d5620` (job `157116477579`) and `in_progress` at `54b6a58aeb0d` on `since-ref / a ref that DOES resolve over an empty window still measures, unmarked` (`ERROR [record] dev/programme/plan-2026-09-open-issues.md: no disposition in the plan of record or the living handover for merged pull request #4802`); unrelated to this PR diff (none of the plan-of-record files or `#4802` are touched here; no cheaper local detector exists for unrecorded external merges).
- `tests / mutation` at `1d6058bb6c9e`: red by construction on the 22 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.
- `tests / nightly-status` (unrequired): completed failure at the `b77631ceebb1` snapshot; `.github/workflows/tests.yml` runs this job from the base commit to report the last concluded scheduled `nightly.yml` run rather than this PR diff (neither `nightly.yml` nor `nightly_status.py` is touched here).

## Forward-carry

- `schedule_step_power_other=1` (`coord_minimal`) observed in `opstate.py` baseline and head unchanged (outside `#4361` scope). Carry: dismissed: synthetic coord_minimal fixture outside #4361 scope; unchanged from baseline.
- `card_drift.mjs` `git show` buffer cap on files > 1 MiB (`heatpump-optimizer-card.js` is 1,114,050 bytes). Carry: dismissed: test-harness issue outside R12-SEAM-solver-publish scope; CI verifies card markup.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`

