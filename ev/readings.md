# Readings for the verdict on fff1dcd56570deaf42c52ea6e2a9a4f90e7c643d

main = 6502411cdb458605dea7a4404789603bb46815ff, proto = f5f6bfc9995b1e78ac5ec4860ec524bd6aa0ae22

```
== base.circ.log
DETAIL [(0.06, 'switch.circ', 'on'), (0.5, 'switch.circ', 'off')]
RESULT circ_left_off=1
== base.endless.log
== base.failed.log
DETAIL [] retry_s=0.02 armed=['pump_arbiter_supply'] tasks_at_failure=1
RESULT failed_retry_cannot_arm=0
RESULT failed_supply_not_armed=0
== base.ledger.log
RESULT s1_03_backfills_from_old_run=1
== base.load_save.log
DETAIL stored before 1 score after True
RESULT load_save_ledger_lost=0
== base.null.log
== base.offers.log
RESULT s1_05_offer_searches_alive=2 of 2
RESULT s1_06_refresh_active_after_shutdown=1
RESULT s1_74_listener_calls_released=1
== base.own_reload.log
RESULT own_reload_waits_on_itself=0
DETAIL armed ['pump_arbiter_row']
== base.past_bound.log
DETAIL [(0.06, 'switch.hp', 'on'), (6.01, 'switch.hp', 'off')] unload_s=0.14 armed=[]
RESULT past_bound_left_off=1
RESULT past_bound_cut_issued=1
== base.realloop.log
RESULT coord_alive_inst1=1
RESULT first_cycle_ok_inst1=1
RESULT coord_alive_inst2=1
RESULT first_cycle_ok_inst2=1
RESULT coord_alive_inst3=1
RESULT first_cycle_ok_inst3=1
RESULT coord_alive_inst4=0
RESULT first_cycle_ok_inst4=0
RESULT coord_alive_inst5=1
RESULT first_cycle_ok_inst5=1
RESULT coord_alive_inst6=1
RESULT first_cycle_ok_inst6=1
RESULT first_cycle_ok_inst7=1
RESULT fault_timer_fired=0
RESULT override_restored_boost=1
RESULT override_restored_away=1
RESULT override_after_setup3_away=1
RESULT override_after_setup3_boost=1
RESULT started_after_unload_offer_tasks=0
RESULT override_after_failed_setup_away=1
RESULT override_resolved_away=1
RESULT override_resolved_boost=1
RESULT race_supply_armed_before=0
RESULT race_switch_calls=2
RESULT race_switch_left_off=1
RESULT race_supply_armed_after=0
RESULT race_cut_issued=1
RESULT race_handback_undone_entities=1
RESULT stop_fault_record_closed=1
RESULT stop_listeners_live=0
RESULT store_writes_total=98
RESULT store_writes_after_own_unload=1
RESULT store_writes_unattributed=4
RESULT spawns_total=113
RESULT spawns_after_release=0
RESULT escaped=0
RESULT error_logs=0
RESULT warning_logs=22
== base.reload.log
DETAIL [(0.06, 'switch.hp', 'on'), (0.51, 'switch.hp', 'off')] unload_s=0.13 armed=['pump_arbiter_row']
RESULT reload_left_off=1
RESULT reload_cut_issued=1
== base.replay.log
RESULT restore_race_room_record_loads_in_flight=2 count
RESULT restore_race_room_record_rows_overwritten=1 count
RESULT restore_race_room_record_t0_missing=1 count
RESULT restore_race_room_record_serial_loads=1 count
RESULT restore_race_room_record_serial_t0_missing=0 count
RESULT off_restore_concurrent_loads=1 count
RESULT adopt_refit_waits_for_read=1 flag
RESULT future_clamp_stores_tested=15 count
RESULT future_clamp_default_lead0_hits=14 count
RESULT period_rollover_room_history_missing=0 count
RESULT period_rollover_room_history_2330_power_ok=1 flag
RESULT registry_leak_live_after_gc=0 count
RESULT registry_leak_log_latch_delta=0 count
RESULT registry_leak_room_and_joint_delta=0 count
RESULT retention_charge_offset_samples=96 count
RESULT retention_coupling_share_samples=96 count
RESULT retention_room_history_rows=672 count
== base.restore.log
DETAIL duty_switch_has_async_load=False
RESULT async_load_sites=31 count
RESULT probes_run=3 count
RESULT races_detected=1 count
RESULT race_scenario_offer=1 count
RESULT race_quarantining_store=0 count
RESULT race_room_record=0 count
== base.rv_dis_exec.log
DETAIL controlling True
DETAIL owned ['switch.boost'] refresh is _refresh_task True at 1.26
DETAIL unloaded at 1.27
DETAIL [(1.27, 'switch.boost', 'off'), (1.66, 'switch.boost', 'on')]
RESULT disinfection_left_on=1
== base.rv_dis_loop.log
DETAIL controlling True
DETAIL owned ['switch.boost'] refresh is _refresh_task True at 1.26
DETAIL unloaded at 1.27
DETAIL [(1.27, 'switch.boost', 'off')]
RESULT disinfection_left_on=0
== base.rv_dis_null.log
DETAIL controlling True
DETAIL owned ['switch.boost'] refresh is _refresh_task False at 2.66
DETAIL unloaded at 2.68
DETAIL [(1.66, 'switch.boost', 'on'), (2.68, 'switch.boost', 'off')]
RESULT disinfection_left_on=0
== base.rv_failed_slow.log
DETAIL retry begins at 0.05
DETAIL retry done at 0.09 old write running True
RESULT failed_slow_old_run_arms=1
DETAIL [(0.2, 'switch.hp', 'on'), (2.74, 'switch.hp', 'on')]
RESULT failed_slow_old_off_lands_over_new_on=0
== base.save_held.log
DETAIL [(0.01, 'switch.hp', 'on'), (0.06, 'switch.hp', 'off')] unload_s=0.09 armed=[]
RESULT save_held_left_off=1
RESULT save_held_cut_issued=1
== base.seams.log
DETAIL [('boost', True), ('fault_log', True), ('arbiter', True)]
RESULT seams_acting_after_unload=3 of 3
== base.steady.log
DETAIL escaped ProcessWorkerTimeout
DETAIL escaped RuntimeError
RESULT s3_76_escaped=2 of 2
RESULT s3_76_null_failed=0  # None
== base.stubborn.log
DETAIL [(0.06, 'switch.hp', 'on'), (0.51, 'switch.hp', 'off')] unload_s=0.14 armed=[]
RESULT stubborn_left_off=1
RESULT stubborn_cut_issued=1
== base.sync_switch.log
DETAIL [(0.06, 'switch.hp', 'on'), (0.51, 'switch.hp', 'off')] unload_s=0.14 armed=[]
RESULT sync_switch_left_off=1
RESULT sync_switch_cut_issued=1
== base.unit.log
RESULT s1_73_repeated_warnings=3 of 3
RESULT s1_73_own_latches_not_rewarned=0
RESULT s2_03_latches_left=200
RESULT s2_02_causes_kept=1000
RESULT s3_04_reruns_while_stopping=1
RESULT s3_71_send_stuck=1  # [] worker reaped=False
RESULT s3_71_null_job_lost=0
== m_abandon.endless.log
DETAIL shutdown_s=6.00
WARNED ['1 task(s) did not end within 5 s of the unload: endless.<locals>.wedge']
DETAIL unload_s=6.01 setup_s=5.03 deferred=['pump_arbiter_row'] armed=[] old_task_arm=[False]
RESULT endless_setup_blocked=0
RESULT endless_row_still_deferred=0
RESULT endless_old_run_arms=0
== m_abandon.failed.log
DETAIL [(846.99, 'switch.hp', 'off')] retry_s=0.02 armed=['pump_arbiter_supply'] tasks_at_failure=0
RESULT failed_retry_cannot_arm=0
RESULT failed_supply_not_armed=0
== m_abandon.sync_switch.log
DETAIL [(0.51, 'switch.hp', 'off'), (0.52, 'switch.hp', 'on')] unload_s=0.60 armed=[]
RESULT sync_switch_left_off=0
RESULT sync_switch_cut_issued=1
== m_barrier.circ.log
DETAIL [(0.5, 'switch.circ', 'off'), (0.51, 'switch.circ', 'on')]
RESULT circ_left_off=0
== m_barrier.realloop.log
RESULT coord_alive_inst1=0
RESULT first_cycle_ok_inst1=1
RESULT coord_alive_inst2=0
RESULT first_cycle_ok_inst2=1
RESULT coord_alive_inst3=0
RESULT first_cycle_ok_inst3=1
RESULT coord_alive_inst4=0
RESULT first_cycle_ok_inst4=0
RESULT coord_alive_inst5=0
RESULT first_cycle_ok_inst5=1
RESULT coord_alive_inst6=0
RESULT first_cycle_ok_inst6=1
RESULT first_cycle_ok_inst7=1
RESULT fault_timer_fired=0
RESULT override_restored_boost=1
RESULT override_restored_away=1
RESULT override_after_setup3_away=1
RESULT override_after_setup3_boost=1
RESULT started_after_unload_offer_tasks=0
RESULT override_after_failed_setup_away=1
RESULT override_resolved_away=1
RESULT override_resolved_boost=1
RESULT race_supply_armed_before=0
RESULT race_switch_calls=2
RESULT race_switch_left_off=0
RESULT race_supply_armed_after=0
RESULT race_cut_issued=1
RESULT race_handback_undone_entities=0
RESULT stop_fault_record_closed=1
RESULT stop_listeners_live=0
RESULT store_writes_total=97
RESULT store_writes_after_own_unload=1
RESULT store_writes_unattributed=3
RESULT spawns_total=99
RESULT spawns_after_release=0
RESULT escaped=0
RESULT error_logs=0
RESULT warning_logs=23
== m_barrier.save_held.log
DETAIL [(0.06, 'switch.hp', 'off'), (0.07, 'switch.hp', 'on')] unload_s=0.15 armed=[]
RESULT save_held_left_off=0
RESULT save_held_cut_issued=1
== m_barrier.sync_switch.log
DETAIL [(0.51, 'switch.hp', 'off'), (0.52, 'switch.hp', 'on')] unload_s=0.60 armed=[]
RESULT sync_switch_left_off=0
RESULT sync_switch_cut_issued=1
== m_circ.circ.log
DETAIL [(0.06, 'switch.circ', 'on'), (0.5, 'switch.circ', 'off')]
RESULT circ_left_off=1
== m_landed.circ.log
DETAIL [(0.5, 'switch.circ', 'off'), (0.51, 'switch.circ', 'on')]
RESULT circ_left_off=0
== m_landed.endless.log
DETAIL shutdown_s=6.01
WARNED ['1 task(s) did not end within 5 s of the unload: endless.<locals>.wedge']
DETAIL unload_s=6.01 setup_s=5.03 deferred=['pump_arbiter_row'] armed=[] old_task_arm=[False]
RESULT endless_setup_blocked=0
RESULT endless_row_still_deferred=0
RESULT endless_old_run_arms=0
== m_landed.load_save.log
DETAIL stored before 1 score after True
RESULT load_save_ledger_lost=0
== m_landed.reload.log
DETAIL [(0.06, 'switch.hp', 'on'), (0.51, 'switch.hp', 'off')] unload_s=0.13 armed=['pump_arbiter_row']
RESULT reload_left_off=1
RESULT reload_cut_issued=1
== m_landed.seams.log
DETAIL [('boost', False), ('fault_log', False)]
RESULT seams_acting_after_unload=0 of 3
== m_landed.sync_switch.log
DETAIL [(0.06, 'switch.hp', 'on'), (0.51, 'switch.hp', 'off')] unload_s=0.14 armed=[]
RESULT sync_switch_left_off=1
RESULT sync_switch_cut_issued=1
== m_reget.load_save.log
DETAIL stored before 1 score after True
RESULT load_save_ledger_lost=0
== m_reget.seams.log
DETAIL [('boost', True), ('fault_log', True)]
RESULT seams_acting_after_unload=2 of 3
== proto.cf_past.log
DETAIL [(0.06, 'switch.hp', 'on'), (6.01, 'switch.hp', 'off')] unload_s=0.14 armed=[]
RESULT past_bound_left_off=1
RESULT past_bound_cut_issued=1
== proto.cf_stub.log
DETAIL [(0.51, 'switch.hp', 'off'), (0.52, 'switch.hp', 'on')] unload_s=0.60 armed=[]
RESULT stubborn_left_off=0
RESULT stubborn_cut_issued=1
== proto.cf_sync.log
DETAIL [(0.06, 'switch.hp', 'on'), (0.51, 'switch.hp', 'off')] unload_s=0.14 armed=[]
RESULT sync_switch_left_off=1
RESULT sync_switch_cut_issued=1
== proto.circ.log
DETAIL [(0.5, 'switch.circ', 'off'), (0.51, 'switch.circ', 'on')]
RESULT circ_left_off=0
== proto.endless.log
DETAIL shutdown_s=6.00
WARNED ['1 task(s) did not end within 5 s of the unload: endless.<locals>.wedge']
DETAIL unload_s=6.01 setup_s=5.03 deferred=['pump_arbiter_row'] armed=[] old_task_arm=[False]
RESULT endless_setup_blocked=0
RESULT endless_row_still_deferred=0
RESULT endless_old_run_arms=0
== proto.failed.log
DETAIL [(292.95, 'switch.hp', 'off')] retry_s=0.02 armed=['pump_arbiter_supply'] tasks_at_failure=0
RESULT failed_retry_cannot_arm=0
RESULT failed_supply_not_armed=0
== proto.ledger.log
RESULT s1_03_backfills_from_old_run=0
== proto.load_save.log
DETAIL stored before 1 score after True
RESULT load_save_ledger_lost=0
== proto.null.log
== proto.offers.log
RESULT s1_05_offer_searches_alive=0 of 2
RESULT s1_06_refresh_active_after_shutdown=0
RESULT s1_74_listener_calls_released=0
== proto.own_reload.log
RESULT own_reload_waits_on_itself=1
DETAIL armed ['pump_arbiter_row', 'pump_arbiter_space', 'pump_arbiter_supply']
== proto.past_bound.log
DETAIL [(6.01, 'switch.hp', 'off'), (6.02, 'switch.hp', 'on')] unload_s=6.10 armed=[]
RESULT past_bound_left_off=0
RESULT past_bound_cut_issued=1
== proto.realloop.log
RESULT coord_alive_inst1=0
RESULT first_cycle_ok_inst1=1
RESULT coord_alive_inst2=0
RESULT first_cycle_ok_inst2=1
RESULT coord_alive_inst3=0
RESULT first_cycle_ok_inst3=1
RESULT coord_alive_inst4=0
RESULT first_cycle_ok_inst4=0
RESULT coord_alive_inst5=0
RESULT first_cycle_ok_inst5=1
RESULT coord_alive_inst6=0
RESULT first_cycle_ok_inst6=1
RESULT first_cycle_ok_inst7=1
RESULT fault_timer_fired=0
RESULT override_restored_boost=1
RESULT override_restored_away=1
RESULT override_after_setup3_away=1
RESULT override_after_setup3_boost=1
RESULT started_after_unload_offer_tasks=0
RESULT override_after_failed_setup_away=1
RESULT override_resolved_away=1
RESULT override_resolved_boost=1
RESULT race_supply_armed_before=0
RESULT race_switch_calls=2
RESULT race_switch_left_off=0
RESULT race_supply_armed_after=0
RESULT race_cut_issued=1
RESULT race_handback_undone_entities=0
RESULT stop_fault_record_closed=1
RESULT stop_listeners_live=0
RESULT store_writes_total=97
RESULT store_writes_after_own_unload=1
RESULT store_writes_unattributed=2
RESULT spawns_total=99
RESULT spawns_after_release=0
RESULT escaped=0
RESULT error_logs=0
RESULT warning_logs=23
== proto.reload.log
DETAIL [(0.51, 'switch.hp', 'off'), (0.52, 'switch.hp', 'on')] unload_s=0.59 armed=['pump_arbiter_row']
RESULT reload_left_off=0
RESULT reload_cut_issued=1
== proto.replay.log
RESULT restore_race_room_record_loads_in_flight=2 count
RESULT restore_race_room_record_rows_overwritten=0 count
RESULT restore_race_room_record_t0_missing=0 count
RESULT restore_race_room_record_serial_loads=1 count
RESULT restore_race_room_record_serial_t0_missing=0 count
RESULT off_restore_concurrent_loads=1 count
RESULT adopt_refit_waits_for_read=1 flag
RESULT future_clamp_stores_tested=15 count
RESULT future_clamp_default_lead0_hits=14 count
RESULT period_rollover_room_history_missing=0 count
RESULT period_rollover_room_history_2330_power_ok=1 flag
RESULT registry_leak_live_after_gc=0 count
RESULT registry_leak_log_latch_delta=0 count
RESULT registry_leak_room_and_joint_delta=0 count
RESULT retention_charge_offset_samples=96 count
RESULT retention_coupling_share_samples=96 count
RESULT retention_room_history_rows=672 count
== proto.restore.log
DETAIL duty_switch_has_async_load=False
RESULT async_load_sites=31 count
RESULT probes_run=3 count
RESULT races_detected=0 count
RESULT race_scenario_offer=0 count
RESULT race_quarantining_store=0 count
RESULT race_room_record=0 count
== proto.rv_dis_exec.log
DETAIL controlling True
DETAIL owned ['switch.boost'] refresh is _refresh_task True at 1.26
DETAIL unloaded at 1.28
DETAIL [(1.27, 'switch.boost', 'off'), (1.65, 'switch.boost', 'on')]
RESULT disinfection_left_on=1
== proto.rv_dis_fix.log
DETAIL controlling True
DETAIL owned ['switch.boost'] refresh is _refresh_task True at 1.41
DETAIL unloaded at 1.8
DETAIL [(1.79, 'switch.boost', 'on'), (1.8, 'switch.boost', 'off')]
RESULT disinfection_left_on=0
== proto.rv_dis_loop.log
DETAIL controlling True
DETAIL owned ['switch.boost'] refresh is _refresh_task True at 1.31
DETAIL unloaded at 1.33
DETAIL [(1.33, 'switch.boost', 'off')]
RESULT disinfection_left_on=0
== proto.rv_dis_null.log
DETAIL controlling True
DETAIL owned ['switch.boost'] refresh is _refresh_task False at 2.71
DETAIL unloaded at 2.73
DETAIL [(1.71, 'switch.boost', 'on'), (2.72, 'switch.boost', 'off')]
RESULT disinfection_left_on=0
== proto.rv_failed_slow.log
DETAIL retry begins at 8.0
DETAIL retry done at 8.02 old write running False
RESULT failed_slow_old_run_arms=0
DETAIL [(8.0, 'switch.hp', 'off'), (8.13, 'switch.hp', 'on'), (10.19, 'switch.hp', 'on')]
RESULT failed_slow_old_off_lands_over_new_on=0
== proto.save_held.log
DETAIL [(0.06, 'switch.hp', 'off'), (0.07, 'switch.hp', 'on')] unload_s=0.15 armed=[]
RESULT save_held_left_off=0
RESULT save_held_cut_issued=1
== proto.seams.log
DETAIL [('boost', False), ('fault_log', False)]
RESULT seams_acting_after_unload=0 of 3
== proto.steady.log
DETAIL {'error': 'late'}
DETAIL {'error': 'broken'}
RESULT s3_76_escaped=0 of 2
RESULT s3_76_null_failed=0  # None
== proto.stubborn.log
DETAIL [(0.51, 'switch.hp', 'off'), (0.52, 'switch.hp', 'on')] unload_s=0.60 armed=[]
RESULT stubborn_left_off=0
RESULT stubborn_cut_issued=1
== proto.sync_switch.log
DETAIL [(0.52, 'switch.hp', 'off'), (0.53, 'switch.hp', 'on')] unload_s=0.60 armed=[]
RESULT sync_switch_left_off=0
RESULT sync_switch_cut_issued=1
== proto.unit.log
RESULT s1_73_repeated_warnings=0 of 3
RESULT s1_73_own_latches_not_rewarned=0
RESULT s2_03_latches_left=0
RESULT s2_02_causes_kept=64
RESULT s3_04_reruns_while_stopping=0
RESULT s3_71_send_stuck=0  # ['ProcessWorkerTimeout'] worker reaped=True
RESULT s3_71_null_job_lost=0
structure proto:   class_excess_loc = 16345 (every class's span past 300, summed; the coordinator's 660 helper lines count in its span)
structure proto: RESULT class_excess_loc=16345 count
structure proto: RESULT module_excess_loc=21528 count
structure proto:   gain class_excess_loc 16345 (budget 16363, -18; not yet recorded -- see below)
```
