# Audit Round 12 Finder Handoff — `D14-s3`

- Seat: `r12-find-d14-s3` (`D14-s3`, axis `nightly-replay`, steps `M1+M2+M3+M4+M5`)
- Baseline: `3b7bae2f984dbdc4b29666e326816db30af4c2ce`
- Delta anchor: `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674` (`W`: 496 paths = 467 changed + 29 closure-pulled)
- Source path: `dev/audit/rounds/round12/D14/s3/`
- Findings: **4** (`2 high`, `2 medium`, `0 critical`, `0 low`), all owning files in `W`:
  - `D14-s3-01` (`P10`, `high`): `flow_lift.coupling_sample` runs `ThermalModel.simulate_step` on the event loop (`joined_loop_calls=2` vs `separate=0`, `patch-off=0`).
  - `D14-s3-02` (`N-restore-race`, `medium`): `room_record.async_note_cycle` loads without a lock (`loads_in_flight=2`, `rows_overwritten=1`, `t0_missing=1` vs `serial=0`).
  - `D14-s3-03` (`N-event-misattribution`, `high`): `external_heat.account_provenance` wipes `pump_origin_kwh` on one missing `pump_heat_kw` cycle (`8.99 -> 0.00 kWh`, `fire_share +1.0`, `free_heat_kw 0.0 -> 2.4 kW` vs `prov-hold=0.0`).
  - `D14-s3-04` (`N-order-coupling`, `medium`): `flow_lift.advance_coupling` skipped on no-pending cycles spans two intervals (`dt_h=0.50`, `d_wood=2.00 vs 8.00 K/h`, `4.0x` underestimate vs `advance-every-cycle=1.0x`).
- Non-findings: **13** (including `P8` `0/14` with `plant_bad=14/14`, existing `tests/replay.py --kernel-checks` `6/6 ok`, `room_record` report off-loop, `off_restore` lock, `async_adopt_heat_loss_refit` read wait, real-store `N-future-clamp`, `room_history` `N-period-rollover`, `N-registry-leak`, `N-unbounded-retention`, `N-unordered-tiebreak`, `N-unreleased-hold`, `fabric_learning` joint OLS transition, barriered `n_leaf_imports_solver`/`n_step_grid`, and `outside the round-12 delta` items).
- Harnesses: **6** (`d14_ledger_census.py`, `p10_replay_coupling.py`, `p8_currency_replay.py`, `r12_state_races_replay.py`, `r12_replay_extra_classes.py`, `r12_coupling_anchor_order.py`).
- Coverage: `D14.M1` `87/87`, `D14.M2` `11/36`, `D14.M3` `11/36`, `D14.M4` `4/36`, `D14.M5` `4/4`; redispatched `C1`–`C62` all answered.
- Leads: **1** (`D14-s1`, `custom_components/heatpump_optimizer/duty_switch.py:652`, outside `W`).
- Checks: `REPORT.json` and `findings/*.json` validated against `dev/audit/config/finding.schema.json`.
