# D9-s3 M2 cells

Enumerator: `python3 tools/audit/check_scopes.py --repo . --ref HEAD --seat D9-s3` (universe=129). Counts from harnesses/cov.py (logs/cov.json) and harnesses/loopfuncs.py (logs/loopfiles.json).

Classes: {"lane-unmetered-calls": 65, "unexecuted": 41, "stress": 8, "both": 13, "lane-metered": 1, "js": 1}

| cell | stress solve calls (calls_population, 20 scen.) | cycle-lane loop-side calls (5 labels x 5 cycles) | gate channels that can see a cost change |
|---|---|---|---|
| `custom_components/heatpump_optimizer/__init__.py` | 0 | 1 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/accuracy.py` | 0 | 765 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/approach.py` | 0 | 25 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/arbiter_record.py` | 0 | 390 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/assistant.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/assistant_flow.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/away.py` | 0 | 425 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/batchmath.py` | 423066 | 0 | stress counts/kernel/calls/CPU |
| `custom_components/heatpump_optimizer/battery.py` | 0 | 2745 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/binary_sensor.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/boost.py` | 0 | 2075 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/button.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/circulation.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/climate.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/comfort_band.py` | 0 | 725 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/comfort_floor.py` | 40 | 0 | stress counts/kernel/calls/CPU |
| `custom_components/heatpump_optimizer/comfort_learning.py` | 0 | 50 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/config_flow.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/const.py` | 1900 | 21655 | stress counts/kernel/calls/CPU (solve part); cycle lane payload/retained only (loop part, D9-k3-2) |
| `custom_components/heatpump_optimizer/coordinator.py` | 0 | 73404 | cycle lane: solves, payload_b, retained, yields, loop_calls |
| `custom_components/heatpump_optimizer/cop_law.py` | 389688 | 200 | stress counts/kernel/calls/CPU (solve part); cycle lane payload/retained only (loop part, D9-k3-2) |
| `custom_components/heatpump_optimizer/currency.py` | 0 | 75 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/curve_learning.py` | 0 | 25 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/datetime.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/debugger.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/defrost.py` | 0 | 2370 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/device_prefill.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/dhw_approach.py` | 0 | 40 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/dhw_charges.py` | 62009 | 0 | stress counts/kernel/calls/CPU |
| `custom_components/heatpump_optimizer/dhw_draws.py` | 0 | 200 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/dhw_learning.py` | 0 | 25 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/dhw_planner.py` | 455782 | 0 | stress counts/kernel/calls/CPU |
| `custom_components/heatpump_optimizer/dhw_schedule.py` | 37886 | 3625 | stress counts/kernel/calls/CPU (solve part); cycle lane payload/retained only (loop part, D9-k3-2) |
| `custom_components/heatpump_optimizer/dhw_start.py` | 300 | 0 | stress counts/kernel/calls/CPU |
| `custom_components/heatpump_optimizer/diagnosis.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/diagnostics.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/disinfection.py` | 0 | 225 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/draw_range.py` | 0 | 350 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/drift.py` | 944 | 19181 | stress counts/kernel/calls/CPU (solve part); cycle lane payload/retained only (loop part, D9-k3-2) |
| `custom_components/heatpump_optimizer/driving_grade.py` | 0 | 50 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/duty_ledger.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/duty_legs.py` | 4176 | 80 | stress counts/kernel/calls/CPU (solve part); cycle lane payload/retained only (loop part, D9-k3-2) |
| `custom_components/heatpump_optimizer/duty_switch.py` | 0 | 360 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/early_cutoff.py` | 0 | 275 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/entity.py` | 0 | 300 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/entry_config.py` | 0 | 16071 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/external_heat.py` | 0 | 450 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/fabric_learning.py` | 0 | 1366 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/fault_hold.py` | 0 | 200 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/fault_log.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/flow_anchor.py` | 0 | 5 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/flow_lift.py` | 0 | 75 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/flow_limit.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/flow_meter.py` | 0 | 250 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/freq_control.py` | 0 | 50 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/frontend.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/frost_hold.py` | 0 | 680 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/grid_fee.py` | 0 | 130 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/heat_curve.py` | 0 | 100 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/heat_energy.py` | 0 | 2165 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/heat_price.py` | 7531 | 275 | stress counts/kernel/calls/CPU (solve part); cycle lane payload/retained only (loop part, D9-k3-2) |
| `custom_components/heatpump_optimizer/hybrid_source.py` | 0 | 1000 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/inputs.py` | 0 | 13900 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/issues.py` | 0 | 294 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/learner_progress.py` | 0 | 350 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/learning_freeze.py` | 0 | 650 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/ledger.py` | 0 | 575 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/legionella.py` | 0 | 550 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/log_latch.py` | 0 | 285 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/manual_plan.py` | 1632 | 0 | stress counts/kernel/calls/CPU |
| `custom_components/heatpump_optimizer/mixing_valve.py` | 696418 | 155 | stress counts/kernel/calls/CPU (solve part); cycle lane payload/retained only (loop part, D9-k3-2) |
| `custom_components/heatpump_optimizer/modbus_prefill.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/name_match.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/narrative.py` | 0 | 330 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/notifier.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/number_restore.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/off_restore.py` | 0 | 50 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/open_meteo.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/optimizer.py` | 3451574 | 620 | stress counts/kernel/calls/CPU (solve part); cycle lane payload/retained only (loop part, D9-k3-2) |
| `custom_components/heatpump_optimizer/payload.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/plan_slots.py` | 0 | 5030 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/plan_step.py` | 0 | 2873 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/power_guard.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/prefill_offer.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/presets.py` | 76 | 0 | stress counts/kernel/calls/CPU |
| `custom_components/heatpump_optimizer/price_model.py` | 0 | 8045 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/price_tiles.py` | 0 | 75 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/process_plant.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/process_worker.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/pump_arbiter.py` | 0 | 2010 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/pump_mode.py` | 0 | 500 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/pump_schedule.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/pump_signals.py` | 0 | 475 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/pv.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/pv_forecast.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/quick_setup.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/quiet_windows.py` | 0 | 250 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/repairs.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/replay_doc.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/room_history.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/room_record.py` | 0 | 25 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/room_source.py` | 0 | 1075 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/rooms.py` | 0 | 664 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/running_signal.py` | 0 | 225 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/runs.py` | 169327 | 50 | stress counts/kernel/calls/CPU (solve part); cycle lane payload/retained only (loop part, D9-k3-2) |
| `custom_components/heatpump_optimizer/scenario_offer.py` | 0 | 50 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/scenario_savings.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/sensor.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/services.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/setpoint_check.py` | 0 | 275 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/settings_index.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/silent_mode.py` | 0 | 51 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/slab_keep.py` | 0 | 50 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/slab_seed.py` | 0 | 55 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/slot_drivers.py` | 31440 | 450 | stress counts/kernel/calls/CPU (solve part); cycle lane payload/retained only (loop part, D9-k3-2) |
| `custom_components/heatpump_optimizer/snapshots.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/solve_gate.py` | 0 | 275 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/store.py` | 0 | 474 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/supply_hold.py` | 0 | 575 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/switch.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/sysid.py` | 0 | 125 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/tariff.py` | 572703 | 152 | stress counts/kernel/calls/CPU (solve part); cycle lane payload/retained only (loop part, D9-k3-2) |
| `custom_components/heatpump_optimizer/thermal_model.py` | 25851422 | 23352 | stress counts/kernel/calls/CPU (solve part); cycle lane payload/retained only (loop part, D9-k3-2) |
| `custom_components/heatpump_optimizer/topology.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/valve_store.py` | 133191 | 0 | stress counts/kernel/calls/CPU |
| `custom_components/heatpump_optimizer/wear.py` | 0 | 100 | cycle lane payload_b/retained only; loop_calls blind (D9-k3-2) |
| `custom_components/heatpump_optimizer/whatif.py` | 0 | 0 | none: not executed by any judged stress solve or cycle-lane cycle |
| `custom_components/heatpump_optimizer/wood_fuel.py` | 156 | 725 | stress counts/kernel/calls/CPU (solve part); cycle lane payload/retained only (loop part, D9-k3-2) |
| `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` | 0 | 0 | none (no gate meters card render cost; card.mjs pins signature-gated renders) |
