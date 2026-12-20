share: tests/arch_score_head.py,tests/boost_drift_replay.py,tests/debug_collect.py,tests/entities.py,tests/features_cycle.py,tests/finite_boundary.py,tests/harness_headers.py,tests/open_meteo.py,tests/stress.py,tests/wood_advisor.py
flow_lift.py:274 CLAMP_DROP NOT-RUN
flow_lift.py:286 CMP_BOUND NOT-RUN
flow_lift.py:286 CMP_BOUND NOT-RUN
flow_lift.py:427 CMP_BOUND NOT-RUN
flow_lift.py:428 CMP_BOUND NOT-RUN
flow_lift.py:430 CMP_BOUND NOT-RUN
flow_lift.py:430 CMP_BOUND NOT-RUN
flow_lift.py:443 CMP_BOUND NOT-RUN
process_plant.py:296 GUARD_OFF NOT-RUN
services.py:1160 BOOLOP NOT-RUN
services.py:1160 GUARD_OFF NOT-RUN
thermal_model.py:2616 GUARD_OFF NOT-RUN
thermal_model.py:2694 GUARD_OFF NOT-RUN
thermal_model.py:2720 CLAMP_DROP NOT-RUN
thermal_model.py:2720 CLAMP_DROP NOT-RUN
thermal_model.py:3400 BOOLOP NOT-RUN
thermal_model.py:3658 CMP_BOUND NOT-RUN
thermal_model.py:3660 CLAMP_DROP NOT-RUN
valve_store.py:38 CONST NOT-RUN
valve_store.py:46 CMP_BOUND NOT-RUN
valve_store.py:55 CONST NOT-RUN
valve_store.py:70 CMP_BOUND NOT-RUN
valve_store.py:75 BOOLOP NOT-RUN
valve_store.py:75 GUARD_OFF NOT-RUN
valve_store.py:77 CLAMP_DROP NOT-RUN
valve_store.py:77 CLAMP_DROP NOT-RUN
valve_store.py:77 CLAMP_DROP NOT-RUN
valve_store.py:120 GUARD_OFF NOT-RUN
valve_store.py:136 CMP_BOUND NOT-RUN
valve_store.py:136 GUARD_OFF NOT-RUN
valve_store.py:138 CLAMP_DROP NOT-RUN
flow_lift.py:198 CMP_BOUND ALIVE
flow_lift.py:198 CMP_BOUND ALIVE
flow_lift.py:233 CMP_BOUND ALIVE
note: ALIVE rows survived every shared driver of the share that reaches the file; tests/stress.py's exclusive tail was cut by the budget (TAIL CUT), so stress.py is not proven to let them live. open_meteo.py's closure reaches none of the 5 files.
run 2: same wrapper on the 31 NOT-RUN sites, --scripts <share less stress.py,harness_headers.py> --budget-minutes 32: the planner started none (31 not started for --budget-minutes), wall 27s. Nothing pinned, nothing committed.
cmd: CANDS=cands.txt python3 run_q2.py (tests/mutation_table.py main with new_unpinned filtered to the 34 candidates) --pin-killed --scope changed --base 346ae68de9 --scripts <share> --jobs 4 --budget-minutes 75 on a worktree at adbeeb06; wall 2433s; REFUSED -- 31 not started, 3 tail-cut (run 1 of 2)
