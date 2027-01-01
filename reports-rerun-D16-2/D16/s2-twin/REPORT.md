# Audit Round 13 — D16 Seat `D16-s2-twin` Report

- **Dimension**: `D16` (Actuator write)
- **Scope**: `D16-s2` (`[{"files":["**"],"steps":["M3","M4"]}]`; deep focus `D16.M3`, `D16.M4`)
- **Baseline SHA**: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Exposure**: `none` (no earlier finding directory, issue, PR, or paired twin directory read)
- **Machine**: `Linux 6.18.65 x86_64 4-core container` (thread-pinned `=1`, shared host)
- **Command prefix**: `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3`

## Oracle Discipline

All harnesses index `OptimizationResult.timestamps`, `power_schedule`, `dhw_power_schedule`, `optimal_setpoints`, and `duty_floor_kw` directly; no oracle calls `desired`, `step_duty`, `_step_kw`, or `plan_step_index`. Supply-switch and state checks assert against the observed `services.async_call` payloads and entity states. Note: `InputReader._utcnow` is patched alongside `dt_util.now` / `dt_util.utcnow` so synthetic test clocks do not appear stale.

## Findings

### D16-s2-71 (high, `D16.M4`, `N-step-grid`) — Power-feedback downward clamp stalls on >=0.5 C steps

- **Files**: `custom_components/heatpump_optimizer/pump_arbiter.py` (lines 303, 900–902, 944–949)
- **Claim**: On a space set-point entity with `step >= 0.5 C` (default `1.0 C`), `pump_arbiter._feedback_running` clamps the downward target at `ceil_step(level - 0.3 C)`, pinning the pump above its planned partial draw (mean `+0.960 kW` on `step=1.0 C`, 7/10 phases stalled at `3.20 kW` vs `2.00 kW` planned).
- **Mechanism**: `_feedback_bounds` computes `lo = level - FEEDBACK_DOWN_K` (`0.3 K`), and `_feedback_running` passes `lo=rec.w_c` into `_bounded`, which rounds `lo_c` UP onto the entity grid via `SetpointGrid.on_step`. When `ceil_step(level - 0.3) >= level`, the loop cannot step downward and even commands warmer water (`30.5 C` on `step=0.5 C`, `31.0 C` on `step=1.0 C` at `w=30.4 C`), pinning draw at `p_max=3.20 kW` while `wanted * sent <= 0` zeroes `rec.ask_k` and suppresses `_learn_offset`.
- **Harness**: `dev/audit/rounds/round13/D16/s2-twin/h_f1_feedback_step.py`
- **Measured (baseline)**:
  - `step=0.1 C` (control): 0/10 stalled, mean error `0.080 kW` (`final=2.08 kW`)
  - `step=0.5 C`: 4/10 stalled (`30.0, 30.4, 30.5, 30.9`), mean error `0.600 kW`, LOO `0.533 kW`
  - `step=1.0 C`: 7/10 stalled (`30.0, 30.4..30.9`), min `0.400 kW`, max `1.200 kW`, mean error `0.960 kW`, LOO `0.933 kW`
  - Flow-target spot check (`w=30.0, step=1.0`): `3.20 kW` baseline, `3.20 kW` perturbed
- **Perturbation** (`lo=None` passed to `_bounded` inside `_feedback_running`): `step=1.0 C` stalled cells drop `7 -> 2`, mean error drops `0.960 -> 0.164 kW`.
- **Proposed fix scope**: Stop rounding `lo=rec.w_c` up onto `>= level` when `_feedback_running` requests lower draw, while retaining entity min and heating-floor bounds.

### D16-s2-72 (high, `D16.M4`, `P2`) — `dhw-only` above start hysteresis still switches supply ON

- **Files**: `custom_components/heatpump_optimizer/pump_arbiter.py` (lines 1824–1846, 1942, 2001, 2071), `custom_components/heatpump_optimizer/thermal_model.py` (lines 1492–1500)
- **Claim**: On a `dhw-only` step where tank temperature is at or above `target - hysteresis` (`45.0 C` vs `50.0 - 5.0`), `_effective` sets `run_open=False` and serves `idle`, yet `coordinator._apply_action` leaves or switches `switch.hp_power` ON in 5/5 tested cells (turning `off + Heating` ON in `Heating` mode at `35.0 C`).
- **Mechanism**: Two coupled omissions disagree with `_effective`: (a) `cycle_supply`, `step_supply`, and `_supply_half` never call `_effective`; (b) `_effective` zeroes `dhw_power_schedule` but leaves `plan.heat_pump_on_schedule[i]=True`, which `plan_step_runs` treats as authoritative.
- **Harness**: `dev/audit/rounds/round13/D16/s2-twin/h_f2_dhw_supply_mismatch.py`
- **Measured (baseline)**: `wrong_supply_on_base=5 count` (`off+Heating tank=47.0`, `off+Heating tank=45.0`, `on+Heating flow tank=47.0`, `on+Heating indoor tank=47.0`, `on+Heat+DHW(single-only) tank=47.0`). Controls (`tank=44.5 < 45.0`, `hyst=None`) stay ON in `DHW (Hot Water)` mode (`ctrl_below_start_dhw_on=1`, `ctrl_hyst_none_dhw_on=1`).
- **Perturbation**:
  - Half A only (`step_supply` calls `_effective`): `pert_a_only_sw_on=1 count`
  - Half B only (`_effective` clears `heat_pump_on_schedule[i]`): `pert_b_only_sw_on=1 count`
  - Combined AB: `wrong_supply_on_pert_ab=0 count`
  - Without `heat_pump_on_schedule`: `no_on_sched_base_on=1 -> no_on_sched_pert_a_on=0`
- **Proposed fix scope**: Route `step_supply`/`cycle_supply` through `_effective` and clear `heat_pump_on_schedule[i]` alongside `dhw_power_schedule[i]` when `_effective` closes a DHW run (preserving space runs).

### D16-s2-73 (high, `D16.M3`, `N-record-before-send`) — `_supply_half` records `held.supply` before write lands, suppressing retry

- **Files**: `custom_components/heatpump_optimizer/pump_arbiter.py` (lines 1904–1918, 2071–2086), `custom_components/heatpump_optimizer/supply_hold.py` (lines 103–122), `custom_components/heatpump_optimizer/early_cutoff.py` (lines 213–231)
- **Claim**: After either a transient `switch.turn_on` exception (44/44 ticks stuck OFF across 3 `partial` steps) or an `early_cutoff.allow_on` refusal after `MIN_OFF` expires (22/22 ticks stuck OFF across 2 `partial` steps), `_supply_half` never retries because `held.supply` was overwritten before `wiring.write(on)` confirmed success.
- **Mechanism**: `_supply_half` assigns `held.supply = (step, on)` prior to `await wiring.write(on)` and retries only when `held.supply_held or held.cooling_asked` is `True`. Neither `switch_supply`'s caught exception nor `supply_hold.hold_supply`'s `held.end_hold(now)` on `allow_on` refusal restores `held.supply` or sets `supply_held=True`.
- **Harness**: `dev/audit/rounds/round13/D16/s2-twin/h_f3_supply_half_no_retry.py`
- **Measured (baseline)**: `transient_stuck_off_ticks=44 count`, `allow_on_stuck_off_ticks=22 count`, `total_stuck_off_ticks=66 count`.
- **Perturbation** (rollback `held.supply` and set `supply_held=True` when switch does not match `on` after `wiring.write`): `transient_pert_stuck_off_ticks=0 count`, `allow_on_pert_stuck_off_ticks=0 count`.
- **Proposed fix scope**: Commit `held.supply` only after `wiring.write` confirms the target state, or mark `supply_held=True` on write error / `allow_on` refusal.

### D16-s2-74 (medium, `D16.M3`, `N-stale-step-actuation`) — `pump_arbiter.apply` reads stale `action["dhw_reason"]` across step boundary

- **Files**: `custom_components/heatpump_optimizer/pump_arbiter.py` (lines 1078–1080, 2044–2066, 2244–2246)
- **Claim**: When `pump_arbiter.apply` fires at a step boundary before `supply_tick` recuts `hub.action`, `_disinfection_step` reads the prior step's `dhw_reason` and writes the wrong DHW target by `+/-10.0 K` (`60.0 C` on `legionella -> partial`, `50.0 C` on `partial -> legionella`), persisting past `supply_tick` because `supply_tick` does not re-run `apply`.
- **Mechanism**: `_listen._tick` and `supply_tick` run on independent 1-minute timers. `_disinfection_step` reads `inp.action["dhw_reason"]` from the cached action dict instead of the plan step covering `now`, and `supply_tick` calls `wiring.recut()` without re-entering `apply`.
- **Harness**: `dev/audit/rounds/round13/D16/s2-twin/h_f4_stale_action_race.py`
- **Measured (baseline)**: `exit_apply_first_dhw_c=60.0 degC`, `exit_after_supply_tick_dhw_c=60.0 degC`, `exit_err_c=10.0 K`; `enter_apply_first_dhw_c=50.0 degC`, `enter_after_supply_tick_dhw_c=50.0 degC`, `enter_err_c=-10.0 K`.
- **Perturbation** (`supply_tick` recut before `apply`): `exit_pert_err_c=0.0 K`, `enter_pert_err_c=0.0 K`.
- **Proposed fix scope**: Derive `_disinfection_step` from the plan step covering `now` (or stamp `action` with its step start and reject stale actions), or trigger `apply` after `wiring.recut()`.

### D16-s2-75 (high, `D16.M4`, `N-record-before-send`) — Feedback loop commits `sent_c`/`ask_k` and drifts `offset_k` while entity is unavailable

- **Files**: `custom_components/heatpump_optimizer/pump_arbiter.py` (lines 895–906, 930–942, 1488–1505)
- **Claim**: Across a 15-minute outage where `number.space_sp` is `unavailable` (zero writes sent), `pump_arbiter._feedback_running` commits `sent_c` and `ask_k` before `_write` checks `delivers_to()`, drifting `held.offset_k` to `+0.8400 K` (`+0.9000 K` after recovery) and jumping the first recovery setpoint `+1.0 K` above `partial`'s initial target (`36.5` vs `35.5 C`).
- **Mechanism**: `_feedback_running` updates `rec.w_c`, sets `rec.ask_k`, and calls `_note_sent(held, rec, out, base)` before `_write` checks `delivers_to(state)` or issues the service call. Subsequent ticks run `_learn_offset`, blaming the pump for ignoring unsent commands and shifting `held.offset_k` identically to the available control (`0.8400 K`).
- **Harness**: `dev/audit/rounds/round13/D16/s2-twin/h_f5_feedback_unavail_drift.py`
- **Measured (baseline)**: `writes_during_unavail=0 count`, `offset_drift_unavail_k=0.8400 K`, `recovery_sp_c=36.5 degC`, `recovery_sp_jump_k=1.0000 K`. Positive control (`ctrl_avail`): `writes_during=3`, `offset_k=0.8400 K`.
- **Perturbation** (skip `_note_sent` and zero `rec.ask_k` when `number.space_sp` is unavailable/unknown): `pert_offset_drift_unavail_k=0.0000 K`, `pert_recovery_sp_c=35.5 degC`, `pert_recovery_sp_jump_k=0.0000 K`.
- **Proposed fix scope**: Commit `rec.sent_c` and `rec.ask_k` (via `_note_sent`) only after `_write` confirms the `space_setpoint` service call succeeded; clear pending `ask_k` when skipped or failed.

### D16-s2-76 (high, `D16.M3`, `P11`) — `switch_supply` and `pump_mode.write_mode` omit `delivers_to()` on unavailable entities

- **Files**: `custom_components/heatpump_optimizer/pump_arbiter.py` (lines 1904–1918), `custom_components/heatpump_optimizer/pump_mode.py` (lines 377–390)
- **Claim**: When `switch.hp_power` or `select.hp_mode` is `unavailable` (with `options` retained on `select`), `pump_arbiter.switch_supply` and `pump_mode.write_mode` still call `hass.services.async_call` (`2/2` sites), clear their failure latches, return `True` from `write_mode`, and record the dropped supply call in `duty_ledger` (`held.writes`).
- **Mechanism**: Unlike `pump_arbiter._write` (line 1488), `coordinator._command_frequency` (line 7735), `coordinator._command_valve_target` (line 5242), `off_restore._land` (line 557), and `disinfection._write` (line 290), neither `switch_supply` nor `pump_mode.write_mode` checks `delivers_to(hass.states.get(entity_id))` before calling `async_call` and marking success.
- **Harness**: `dev/audit/rounds/round13/D16/s2-twin/h_f6_unavail_writes.py`
- **Measured (baseline)**: `unavail_writes_made=2 count` (`unavail_sw_calls=1`, `unavail_pm_calls=1`), `unavail_pm_returned_true=1 count`, `unavail_supply_ledger_entries=1 count`. Available positive control: `ctrl_avail_writes_made=2 count`.
- **Perturbation** (guard both with `delivers_to(hass.states.get(entity_id))`): `pert_unavail_writes_made=0 count`, `pm_ret=False`, `supply_ledger_entries=0`.
- **Proposed fix scope**: Guard `pump_arbiter.switch_supply` and `pump_mode.write_mode` with `delivers_to(hass.states.get(entity_id))` before sending, clearing latches, disarming, returning `True`, or calling `duty_ledger.note_write`.

## Non-Findings and Known-Open Items

| Item | Harness | Observed Value |
|---|---|---|
| Cell `3478` clean vs `P1` shifted late | `h_m3_m4_extra.py` | Clean `('off', 'on', 'off')`, P1 `('off', 'off', 'on')` |
| Cell `3530` mode before supply (`tuya`, `gchv`) | `h_m3_m4_extra.py` | Both passed |
| Cell `3512` min-run held to 10m and space gated at 2m | `h_m3_m4_extra.py` | Passed (`on, on, off, 25.0`) |
| `both` step DHW before space (`min_dhw=0.0` and `10.0`) | `h_m3_m4_extra.py` | Both passed |
| `assistant_flow`, `pump_mode.write_mode`, `ecl110 still()`, `disinfection` readback | `h_m3_m4_extra.py` | `checks_passed=11 / checks_total=11` |
| `FEEDBACK_START_HOLD` ignored in `_feedback_running` (3m start programme) | `h_f1_feedback_step.py` | `offset_k=-0.036 K` / `-0.004 K`; converges (`2.00`/`2.08 kW`) |
| `_lead_mode` ignores failed mode write (documented at `pump_arbiter.py:1803-1804`) | `m3_timing_order.py` | `perturb=False: sw=on mode='DHW (Hot Water)'`, `perturb=True: sw=off` |
| Lead rollover at `10:14:59` before idle step `10:15` | `m3_timing_order.py` | `lead_rollover_on_in_idle=0 count` |
| Open-loop vs feedback, offset `+/-1.0 K`, stopped hysteresis `2.0 K` | `m4_effect_pump.py` | `open_loop_step01_kw=3.200 kW`, `fb_step01_final_kw=2.080 kW`, `fb_start_prog_final_kw=1.960 kW` |
| Known open `D16-s1-03` still reproduces | `h_m3_m4_extra.py` | `INFO known_open_D16-s1-03 space_sp=21 (band top=30, action setpoint=21)` |
| Known open `D16-s1-04` still reproduces | `h_m3_m4_extra.py` | `INFO known_open_D16-s1-04 sw=off (stale plan on idle step)` |
| Known open `D16-s1-02` (did not reproduce at `9b111749`) | `h_m3_m4_extra.py` | `INFO known_open_D16-s1-02 dhw_sp=25 (tank=20, hyst=5)` (`pump_arbiter.py:1704` applies `min(DHW_GATE_C, tank + hysteresis)`) |
| Group A 63 cells (`boost-partial` flow `55 C`, `disinfection` `60 C` + credit gate, real `v11.3.5` store upgrade preserving `30.0 C` baseline, `observe`/`off` single restore to `30.0 C`, `idle` no mode) | `h_group_a_states.py` | `examined_cells=63`, `checks_passed=11 / checks_total=11` |
| `pump_duty_mode` `observe`/`off` still switching `heat_pump_switch_entity` matches `strings.json`; Group B+C 588 cells (all 8 outside write sites + 34 actuator hold sites × 14 states; `assistant_flow` 0 actuator writes) | `h_group_bc_writers_holds.py` | `examined_cells=588`, `not_hit_cells=0`, `checks_passed=33 / checks_total=33` |
| Group D 280 cells (all 20 remaining non-write `log_held` sites × 14 states; 0 actuator service calls) | `h_group_d_nonwrite_holds.py` | `examined_cells=280`, `not_hit_cells=0`, `checks_passed=16 / checks_total=16` |

### Additional Observations (not filed as findings)

- **`duty_switch._kept_leg` (`duty_switch.py:786-789`)**: measures `age_min` as elapsed wall-clock time since `rec.leg[1]`, not compressor run time (`INFO min_leg_across_off mode_at_11m='Heating' (only 2m ran before 9m off)`). This matches `_kept_leg`'s own docstring, though `duty_legs.py:178-186` cuts planned runs at idle steps.
- **`_async_drive_pumps` (`coordinator.py:5213`)**: does not check `self._in_step()` before calling `circulation.command` (`INFO circulation_in_step_after_rollover in_step=False`), unlike `_command_frequency`, `_command_valve_target`, and `async_publish_current_action`.
- **`HeatPumpOptimizerCoordinator._freq_last_write` (`coordinator.py:7746-7751`)**: compares `dt_util.now()` wall-clock timestamps via `utc_elapsed_seconds(now, self._freq_last_write) < FREQ_WRITE_MIN_INTERVAL_S`, so a backward wall-clock jump holds frequency writes until the clock catches back up.

## Coverage and `d16-writes` Classification (1022 / 1022 = 100%)

- **Enumerator**: `python3 -I tools/audit/enumerate.py d16-writes --cells` → **1022 lines** (73 sites: 10 `write`, 63 `hold`, × 14 states).
- **Tool limit (named once)**: `product_reads.py operation` cannot witness writers outside `pump_arbiter.apply` or the states `boost-partial`, `disinfection`, and `upgrade`, and skips `unavailable` writes via `delivers_to`.
- **Exact disjoint partition closing all 1022 cells** (pairwise overlap = `0`, missing = `0`, extra = `0`; prior `operation.tsv` cells were NOT re-run):
  1. `operation.tsv` (`product_reads.py operation`, prior commit `030d3d1b`): **91 cells** (`moved=15`, `reached=76`, exit `0`).
  2. `h_group_a_states.py` (exact complement for those 11 sites, including real `v11.3.5` store upgrade via `git archive` + `Store._DISK`/`_VERSIONS`): **63 cells** (`11/11` checks passed, exit `0`).
  3. `h_group_bc_writers_holds.py` (all 8 outside write sites + 34 actuator-related hold sites × 14 states): **588 cells** (`not_hit_cells=0`, `33/33` checks passed, exit `0`).
  4. `h_group_d_nonwrite_holds.py` (all 20 remaining non-write hold sites × 14 states, verifying `"gates no write"` with `0` actuator service calls): **280 cells** (`not_hit_cells=0`, `16/16` checks passed, exit `0`).
  - **Total**: `91 + 63 + 588 + 280 = 1022 / 1022` (`not_reached: []`, `unfinished: []` in both `D16.M3` and `D16.M4`).
- **Redispatched**: `C1` (`D16.M3`): `examined`; `C2` (`D16.M4`): `examined`.

### All 73 Enumerator Sites (all 14/14 states each)

- **Write sites (10)**:
  - Inside `apply` (2): `inputs.py:856` (`8` `operation.tsv` + `6` Group A), `pump_arbiter.py:1497` (`7` `operation.tsv` + `7` Group A).
  - Outside `apply` / non-actuator (8 × 14 in Group B+C): `assistant_flow.py:141` (AI task call, 0 actuator writes), `circulation.py:93` (`_send`), `coordinator.py:2488` (`_disinfection_switch` callback ref), `coordinator.py:7755` (`_command_frequency`), `heat_curve.py:287,310` (`publish_ecl110_topics`), `pump_arbiter.py:1899` (`_send_supply`), `pump_mode.py:384` (`write_mode`).
- **Actuator-related hold sites (40)**:
  - Inside `apply` (6): `off_restore.py:516` (`8` + `6`), `pump_arbiter.py:521,537,547,1501,1503` (`8` + `6` each).
  - Outside `apply` (34 × 14 in Group B+C): `coordinator.py:5235,5247`, `coordinator.py:7760,7762`, `disinfection.py:232,242,303,308,315`, `heat_curve.py:300,303,323,326,451,453,454,461,469,496,498,603,630,646,653`, `off_restore.py:330,563,704,707,796,801`, `pump_arbiter.py:1913,1917`, `pump_mode.py:387,389`.
- **Non-write hold sites — "gates no write" (23)**:
  - Partially in `operation.tsv` + closed in Group A (3): `inputs.py:1272` (`10` + `4`), `store.py:303` (`9` + `5`), `store.py:401` (`9` + `5`).
  - Driven × 14 in Group D (20): `coordinator.py:548,1506,1513,1648,1669,4155,4678,4694,4743,4759,4801`, `log_latch.py:124,126`, `price_model.py:805,1086`, `pv_forecast.py:254`, `store.py:301,416,475,509`.

## Harnesses

- `dev/audit/rounds/round13/D16/s2-twin/h_f1_feedback_step.py`
- `dev/audit/rounds/round13/D16/s2-twin/h_f2_dhw_supply_mismatch.py`
- `dev/audit/rounds/round13/D16/s2-twin/h_f3_supply_half_no_retry.py`
- `dev/audit/rounds/round13/D16/s2-twin/h_f4_stale_action_race.py`
- `dev/audit/rounds/round13/D16/s2-twin/h_f5_feedback_unavail_drift.py`
- `dev/audit/rounds/round13/D16/s2-twin/h_f6_unavail_writes.py`
- `dev/audit/rounds/round13/D16/s2-twin/h_group_a_states.py`
- `dev/audit/rounds/round13/D16/s2-twin/h_group_bc_writers_holds.py`
- `dev/audit/rounds/round13/D16/s2-twin/h_group_d_nonwrite_holds.py`
- `dev/audit/rounds/round13/D16/s2-twin/h_m3_m4_extra.py`
- `dev/audit/rounds/round13/D16/s2-twin/h_operation_ledger.py`
- `dev/audit/rounds/round13/D16/s2-twin/m3_timing_order.py`
- `dev/audit/rounds/round13/D16/s2-twin/m4_effect_pump.py`
- `dev/audit/rounds/round13/D16/s2-twin/operation.tsv`

## Relevant Scripts Not Run

- `tests/run.sh`, `tests/features_actuation.py`, `tests/features_cycle.py`, `tests/entities.py`, `tests/replay.py`, `tests/stress.py`, `tests/ha_contract.py` (unscoped / outside seat scope)
- `tools/audit/operation_runner.py` (symbol-keyed ledger runner; line-keyed `d16-writes --cells` used via `product_reads.py operation` + continuation harnesses)
- `tools/audit/product_reads.py operation` was not re-run in this continuation (91 prior cells preserved verbatim from `030d3d1b` without re-execution)
- Prior finding/extra harnesses `h_f1_feedback_step.py`, `h_f2_dhw_supply_mismatch.py`, `h_f3_supply_half_no_retry.py`, `h_f4_stale_action_race.py`, `h_m3_m4_extra.py`, `h_operation_ledger.py`, `m3_timing_order.py`, `m4_effect_pump.py` were not re-run (already measured in `030d3d1b`)
