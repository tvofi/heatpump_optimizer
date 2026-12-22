# Round 12 Intake Re-verification: `R12V-D16-1`

- **Baseline:** `3b7bae2f984dbdc4b29666e326816db30af4c2ce` (clean detached worktree, no production/test edits)
- **Harness sources:** `r12pre/find/D16-k1` (`578e62a398`), `r12pre/find/D16-k2` (`6145088dca`), `r12pre/find/D16-k3` (`e7b03f1a96`)
- **Counts:** `STILL_OPEN=15`, `FIXED=0`, `HARNESS_BROKEN=0`

| Issue | Sev | Finding IDs | Status | Key Measurement (baseline) | Perturbation / Null Control |
|---|---|---|---|---|---|
| #4398 | high | D16-k1-1,D16-k3-1 | STILL_OPEN | `update_fail_stale_baseline_miss=2`, `update_fail_stale_switch_writes=0`, `price_raise_stale_baseline_miss=2`; `price_failed_cycle_handbacks=0`, `update_failed_cycle_handbacks=0` (ref `=1`) | `fix_update_handback` -> `0,1,0`; m5a perturb -> `1,1`; nulls: `solve_fail_stale_baseline_miss=0`, fresh `=0` |
| #4399 | medium | D16-k1-3,D16-k3-4 | STILL_OPEN | `displaced_after_letgo=12`; `heatcurve_unrestored=3` (`number.offset`, `mqtt:ecl110/displace/set`, `mqtt:ecl110/command`) | `stale_register` -> `0`; m6 perturb -> `0`; null unload -> `0`, fresh -> `0` |
| #4400 | high | D16-k3-2 | STILL_OPEN | `unavailable_letgo_lost=3`; `unavailable_unload_freq_after_off=45 Hz` (baseline 70), `armed_after_unload=0` | letgo perturb -> `0` (null `0`); unload perturb -> `70 Hz`, `armed=3` (null `70 Hz`) |
| #4401 | medium | D16-k1-2,D16-k2-9 | STILL_OPEN | `both_flow_k2_house_selected=0`, `both_indoor_k2_house_selected=0`, `both_isolated_whole_dhw_indices=44/96`; `heat_to_both_dhw_s=0 s` | `--split-tol` -> `1,1,0`; `--k=1` -> `1,1`; `tolerance` -> `600 s` (idle null `600 s`) |
| #4402 | medium | D16-k2-1 | STILL_OPEN | `a_mean_kw_steps_3_9=3.81 kW` vs `a_booked_kw=2.5 kW`, `a_steps_outside_0.25kW=8` | `nofeedback` -> `4.0 kW`; `downk` -> `3.542 kW`; `rate` -> `3.595 kW` |
| #4403 | medium | D16-k2-2 | STILL_OPEN | `a_starts=5 runs` (plan 1), `a_stop_gap_k=-4.6 K`, `a_mean_kw_steps_3_9=2.317 kW` | `nofeedback` -> `1 run`, `None K`; null `--ki 0.2` -> `1 run`, `None K` |
| #4404 | medium | D16-k2-3 | STILL_OPEN | `b_dhw_mean_kw_step1=0.0 kW`, `b_dhw_kwh_step1=0.0 kWh` (plan `0.5`), `b_dhw_starts=0 runs` | `dhw_raise` -> `1.867 kW`, `1 run`; null `--tank 40` -> `1.867 kW`, `1 run` |
| #4405 | medium | D16-k2-8 | STILL_OPEN | `freq_power_bias_pct=+6.30 pct`, `freq_steps_over_plan=15/16`, `freq_power_bias_loo_pct=+5.61 pct` | perturb -> `-0.44 pct`, `0/16`; null -> `-0.75 pct`, `0/8` |
| #4406 | medium | D16-k2-4 | STILL_OPEN | `stale_minutes_number.offset=45`, `stale_minutes_mqtt_ecl110_displace_set=45` | `--perturb2` -> `15, 15`; `--null` -> `0, 0` |
| #4407 | medium | D16-k3-3 | STILL_OPEN | `offset_writes_after_latch=0` (`0 K`, target 2), `persistent_writes_after_latch=0`, `persistent_writes_after_restart=0` (`22 degC`, target 24) | `--perturb` -> `1` (`2 K`), `1` (`24 degC`); null target change -> `1` |
| #4408 | medium | D16-k2-11 | STILL_OPEN | `modbus_run_s=600 s`, `modbus_tank_asked_s=325 s`, `modbus_held_mode_writes=0` | `no-min-run` -> `275 s`, `0 s`; null tuya -> `0 s` |
| #4409 | low | D16-k2-5,D16-k2-6 | STILL_OPEN | `stale_minutes_number.valve=15`, `stale_minutes_number.freq=15`; `freq_stale_minutes=11`, `freq_lands_minute=-1` | retry `--perturb` -> `1, 1` (null `0, 0`); resolve `--perturb` -> `2 min`, `21.0` (null `0 min`, `22.0`) |
| #4410 | low | D16-k2-7 | STILL_OPEN | `late_wrong_step_writes=2`, `late_freq_step1_lands_minute=16.17` | `--perturb` -> `0`, `15.17`; `null_late` -> `0` |
| #4411 | low | D16-k2-10 | STILL_OPEN | `modbus_tick_tank_asked_s=60 s`, `modbus_cycle_tank_asked_s=25 s`, `tuya_after_partial_stale_indoor_s=60 s` | `lead-row` -> all `0 s`; null `tuya_tick_tank_asked_s=0 s` |
| #4412 | low | D16-k3-5 | STILL_OPEN | `disinfection_off_writes=2` (`expected_once=1`) | `--perturb` -> `1`; `--null` -> `0` |

All 15 harness invocations exited `0`. Perturbation and null controls behaved as expected across all rows; `prework/r12/*` branches were not treated as baseline readings.

Note on harness ref mapping: `c_values.py`, `b_stale_displace.py`, and `a_values.py` were extracted from `r12pre/find/D16-k1`; `m3_*.py` and `m4_*.py` from `r12pre/find/D16-k2`; `m5a/failed_cycle_no_handback.py`, `m5b/w3_latch.py`, and `m6/restore_matrix.py` from `r12pre/find/D16-k3`.
