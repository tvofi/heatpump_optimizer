# ciproxy-muts-m6-solve-frame-161aeadf

head=161aeadf7ce5f0a3d7fcedcfa6d4fe70f1da3dac
base=8846b9404fddc30afd8907abf46436edc0d83bc1 (already an ancestor of head, no merge)
merged-tree=ad703e60f219abf70b48786c93b19e00ac40f1fb
main=88b4b39842505cf7c2b084d1c38ee3a5de9623ee
python=3.14.7 numpy=2.5.5 (no venv-ci directory on the box; system python3, PYTHONPATH=tests/hastub)

## Planned commands

1. `python3 tests/mutation_table.py --base 8846b9404fddc30afd8907abf46436edc0d83bc1 --max 0`: rc=1, 7 s. Log: muts.log. Output: MUTATION TABLE REFUSED -- 1440 unpinned site(s) against max_unpinned_sites=779.
2. `python3 tests/mutation_table.py --list <KIND>` for CLAMP_DROP GUARD_OFF RAISE_DEL RETURN_DEL BOOLOP CONST CMP_BOUND: each rc=0, 26 s for the seven together. Log: unpinned-list.log.
3. Diff intersection (git diff -U0 base HEAD, *.py) against the UNPINNED sites: computed inline, see below.

## Counts

- Unpinned production sites the diff adds or edits: **0**
- Total unpinned sites at head: **1440** in 87 files; cap max_unpinned_sites = **779**; over the cap by 661.
- The diff touches 30 files (627 insertions, 275 deletions).

## Open unpinned sites by file (count)

- custom_components/heatpump_optimizer/optimizer.py: 133
- custom_components/heatpump_optimizer/zone_solver.py: 85
- custom_components/heatpump_optimizer/coordinator.py: 61
- custom_components/heatpump_optimizer/zone_learning.py: 58
- custom_components/heatpump_optimizer/valve_store.py: 54
- custom_components/heatpump_optimizer/thermal_model.py: 53
- custom_components/heatpump_optimizer/sysid.py: 45
- custom_components/heatpump_optimizer/dhw_planner.py: 44
- custom_components/heatpump_optimizer/dhw_charges.py: 42
- custom_components/heatpump_optimizer/fabric_learning.py: 40
- custom_components/heatpump_optimizer/external_heat.py: 39
- custom_components/heatpump_optimizer/ledger.py: 39
- custom_components/heatpump_optimizer/room_source.py: 39
- custom_components/heatpump_optimizer/scenario_savings.py: 34
- custom_components/heatpump_optimizer/away.py: 33
- custom_components/heatpump_optimizer/tariff.py: 31
- custom_components/heatpump_optimizer/dhw_schedule.py: 30
- custom_components/heatpump_optimizer/dhw_learning.py: 26
- custom_components/heatpump_optimizer/open_meteo.py: 26
- custom_components/heatpump_optimizer/freq_control.py: 24
- custom_components/heatpump_optimizer/wood_fuel.py: 23
- custom_components/heatpump_optimizer/zone_groups.py: 23
- custom_components/heatpump_optimizer/lockstep.py: 22
- custom_components/heatpump_optimizer/zone_physics.py: 21
- custom_components/heatpump_optimizer/config_flow.py: 21
- custom_components/heatpump_optimizer/accuracy.py: 19
- custom_components/heatpump_optimizer/slot_drivers.py: 17
- custom_components/heatpump_optimizer/inputs.py: 17
- custom_components/heatpump_optimizer/comfort_learning.py: 15
- custom_components/heatpump_optimizer/duty_switch.py: 14
- custom_components/heatpump_optimizer/pv.py: 14
- custom_components/heatpump_optimizer/plan_slots.py: 13
- custom_components/heatpump_optimizer/price_model.py: 13
- custom_components/heatpump_optimizer/quick_setup.py: 13
- custom_components/heatpump_optimizer/rooms.py: 11
- custom_components/heatpump_optimizer/published_plan.py: 11
- custom_components/heatpump_optimizer/pump_arbiter.py: 10
- custom_components/heatpump_optimizer/quiet_windows.py: 10
- custom_components/heatpump_optimizer/pump_schedule.py: 9
- custom_components/heatpump_optimizer/const.py: 9
- custom_components/heatpump_optimizer/duty_legs.py: 9
- custom_components/heatpump_optimizer/off_restore.py: 9
- custom_components/heatpump_optimizer/scenario_offer.py: 9
- custom_components/heatpump_optimizer/defrost.py: 8
- custom_components/heatpump_optimizer/heat_price.py: 8
- custom_components/heatpump_optimizer/disinfection.py: 8
- custom_components/heatpump_optimizer/flow_lift.py: 8
- custom_components/heatpump_optimizer/presets.py: 8
- custom_components/heatpump_optimizer/process_plant.py: 8
- custom_components/heatpump_optimizer/grid_fee.py: 7
- custom_components/heatpump_optimizer/learner_progress.py: 7
- custom_components/heatpump_optimizer/batchmath.py: 6
- custom_components/heatpump_optimizer/arbiter_record.py: 6
- custom_components/heatpump_optimizer/plan_rows.py: 6
- custom_components/heatpump_optimizer/topology.py: 6
- custom_components/heatpump_optimizer/power_guard.py: 5
- custom_components/heatpump_optimizer/narrative.py: 5
- custom_components/heatpump_optimizer/sensor.py: 5
- custom_components/heatpump_optimizer/mixing_valve.py: 4
- custom_components/heatpump_optimizer/fd_gradient.py: 4
- custom_components/heatpump_optimizer/pump_signals.py: 4
- custom_components/heatpump_optimizer/store.py: 4
- custom_components/heatpump_optimizer/curve_learning.py: 4
- custom_components/heatpump_optimizer/comfort_floor.py: 3
- custom_components/heatpump_optimizer/early_cutoff.py: 3
- custom_components/heatpump_optimizer/legionella.py: 3
- custom_components/heatpump_optimizer/slab_seed.py: 3
- custom_components/heatpump_optimizer/wear.py: 3
- custom_components/heatpump_optimizer/comfort_band.py: 3
- custom_components/heatpump_optimizer/drift.py: 3
- custom_components/heatpump_optimizer/entry_config.py: 3
- custom_components/heatpump_optimizer/repairs.py: 3
- custom_components/heatpump_optimizer/modbus_prefill.py: 3
- custom_components/heatpump_optimizer/boost.py: 2
- custom_components/heatpump_optimizer/__init__.py: 2
- custom_components/heatpump_optimizer/payload.py: 2
- custom_components/heatpump_optimizer/room_history.py: 2
- custom_components/heatpump_optimizer/room_record.py: 2
- custom_components/heatpump_optimizer/log_latch.py: 2
- custom_components/heatpump_optimizer/dhw_draws.py: 2
- custom_components/heatpump_optimizer/diagnosis.py: 1
- custom_components/heatpump_optimizer/notifier.py: 1
- custom_components/heatpump_optimizer/currency.py: 1
- custom_components/heatpump_optimizer/flow_meter.py: 1
- custom_components/heatpump_optimizer/price_tiles.py: 1
- custom_components/heatpump_optimizer/running_signal.py: 1
- custom_components/heatpump_optimizer/settings_index.py: 1

Every open site, with its file and line, is in unpinned-list.log beside this file.

## Verdict

VERDICT: FAIL

Reason: MUTATION TABLE REFUSED -- 1440 unpinned site(s) against max_unpinned_sites=779 (rc=1). The sites the diff adds or edits are all pinned (0 open).
