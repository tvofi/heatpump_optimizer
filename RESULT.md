share: tests/arch_score.py,tests/block_duty.py,tests/cycle_lane.py,tests/edge.py,tests/features_actuation.py,tests/features_surface.py,tests/ha_contract.py,tests/md_tables.mjs,tests/solar_alignment.py,tests/validate.py
flow_lift.py:198 CMP_BOUND ALIVE
flow_lift.py:198 CMP_BOUND ALIVE
flow_lift.py:233 CMP_BOUND ALIVE
flow_lift.py:274 CLAMP_DROP ALIVE
flow_lift.py:286 CMP_BOUND ALIVE
flow_lift.py:286 CMP_BOUND ALIVE
flow_lift.py:427 CMP_BOUND ALIVE
flow_lift.py:428 CMP_BOUND ALIVE
flow_lift.py:430 CMP_BOUND ALIVE
flow_lift.py:430 CMP_BOUND ALIVE
flow_lift.py:443 CMP_BOUND ALIVE
process_plant.py:296 GUARD_OFF KILLED-BY tests/features_surface.py
services.py:1160 BOOLOP KILLED-BY tests/features_surface.py
services.py:1160 GUARD_OFF KILLED-BY tests/features_surface.py
thermal_model.py:2616 GUARD_OFF ALIVE
thermal_model.py:2694 GUARD_OFF ALIVE
thermal_model.py:2720 CLAMP_DROP ALIVE
thermal_model.py:2720 CLAMP_DROP ALIVE
thermal_model.py:3400 BOOLOP ALIVE
thermal_model.py:3658 CMP_BOUND ALIVE
thermal_model.py:3660 CLAMP_DROP ALIVE
valve_store.py:38 CONST ALIVE
valve_store.py:46 CMP_BOUND ALIVE
valve_store.py:55 CONST ALIVE
valve_store.py:70 CMP_BOUND ALIVE
valve_store.py:75 BOOLOP ALIVE
valve_store.py:75 GUARD_OFF ALIVE
valve_store.py:77 CLAMP_DROP ALIVE
valve_store.py:77 CLAMP_DROP ALIVE
valve_store.py:77 CLAMP_DROP ALIVE
valve_store.py:120 GUARD_OFF ALIVE
valve_store.py:136 CMP_BOUND ALIVE
valve_store.py:136 GUARD_OFF ALIVE
valve_store.py:138 CLAMP_DROP ALIVE
command: python3 cand_run.py (wraps tests/mutation_table.py main(): new_unpinned filtered to the 34 presurv candidates; gate_ref as scope changed, so ratchet base and golden ref are merge-base 346ae68de9) --pin-killed --scope full --base 346ae68de9e2cdf7ddaffe199717bb5b7afb1b34 --scripts tests/arch_score.py,tests/block_duty.py,tests/cycle_lane.py,tests/edge.py,tests/features_actuation.py,tests/features_surface.py,tests/ha_contract.py,tests/md_tables.mjs,tests/solar_alignment.py,tests/validate.py --jobs 4 --budget-minutes 75, on a worktree at adbeeb061ceb2db1fbfc780d649f61faa5699d24, OPENBLAS_CORETYPE Haswell, 4 cores; pins not committed. Drivers in play 7 (arch_score, ha_contract, md_tables reach none of these files); null control flow_lift.py:52 NULL_COMMENT survived every driver; REACH SKIP 134 driver runs on lines the driver's traced baseline never executed; result 3 killed, 31 alive, 0 not started. Wall time 918 s (15.3 min).
