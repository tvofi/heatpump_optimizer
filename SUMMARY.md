STATUS: FINAL

# D1 slice 1 of 3 (seat s1: steps M1, M4) at 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674

Slice: scopes.json D1 seats [s1,s2,s3]; index 0 -> k=1 owns s1 = files ** x steps M1, M4.

| step | enumerator | universe | examined | not_reached |
|---|---|---|---|---|
| M1 | `python3 tools/audit/enumerate.py d1-lifecycle` | 59 | 59 | 0 |
| M4 | `python3 tools/audit/enumerate.py d1-solve-state` | 32 | 32 | 0 |

Findings: 3 (findings.jsonl; harnesses under harnesses/, run from the baseline tree root with PYTHONPATH=tests/hastub).

## Findings

Harness commands: `/home/user/wt` is a detached worktree of the baseline; `<ref r12pre/find/D1-k1>/harnesses/<sub-seat>/` is this ref's harness directory extracted anywhere. D1-k1-2 (coordinator leak via ArbiterState.wiring) was found independently by sub-seats m1a, m1c and as a lead by m1b; merged into one finding. Security/privacy (DX0) matters: 0.

- D1-k1-1 [high] M1 custom_components/heatpump_optimizer/pump_arbiter.py:switch_supply (with off_restore.async_arm/async_restore): The early cut-off's switch-off task (early_cutoff.py:345, an untracked hass task) arms the supply restore and then suspends in that arm's store save before sending turn_off; an unload (reload or disable) that starts inside that window runs off_restore's first restore pass, which writes the switch on
- D1-k1-2 [medium] M1 custom_components/heatpump_optimizer/pump_arbiter.py (release_supply / release); arbiter_record.ArbiterState.wiring: Every unloaded coordinator stays in memory for the life of the process. note_supply stores a SupplyWiring of the coordinator's bound methods (arbiter_inputs, _write_supply, _cut_action, a partial of _async_step_tail) on its ArbiterState (pump_arbiter.py:2128). That state is the value of arbiter_reco
- D1-k1-3 [medium] M4 custom_components/heatpump_optimizer/coordinator.py (async_simulate/_whatif_solve) with whatif.py:steady_pair: The what-if steady pair is solved as two executor jobs whose inputs _whatif_solve builds on the loop at two different times, each re-reading live coordinator state (the mold floor's indoor-humidity reading, plus confidence margins from _accuracy, _pump_signals blocks, _mode, the approach). The kept 

## Per-item coverage (examined items with no finding are non-findings)

| step part | item | state | result | evidence |
|---|---|---|---|---|
| m1a | `add_update_listener custom_components/heatpump_optimizer/__init__.py:376 async_setup_entry` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1a/lifecycle_m1a.py: reached=5 (one per setup); removed at every unload: live_after_unload=0; perturbation keep_update_listener moves it to live_after_unload=4 (the check is live). Reload driven through this listener (options save -> async_reload) mid-solve, new first cycle completed; global run: error_logs=0 loop_exceptions=0 task_exceptions=0 crashed=0 |
| m1a | `async_add_executor_job custom_components/heatpump_optimizer/coordinator.py:2001 async_register_worker_shutdown._stop` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1a/lifecycle_m1a.py: reached=1 by firing EVENT_HOMEASSISTANT_STOP then ha_stop (P6): _shutdown_process_pool ran on the real executor, future done, no exception; the stop listener (2004) is removed at every unload (other_live_after_unload=0); global run: error_logs=0 loop_exceptions=0 task_exceptions=0 crashed=0 |
| m1a | `async_add_executor_job custom_components/heatpump_optimizer/coordinator.py:2194 _await_process` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1a/lifecycle_m1a.py: reached=38; unload mid-solve (P3) and reload mid-solve (P2) cancel the refresh, the worker is killed and the executor future completes: live_after_unload=0, live_refs_after_teardown=0, task_exceptions=0, error_logs=0; global run: error_logs=0 loop_exceptions=0 task_exceptions=0 crashed=0 |
| m1a | `async_add_executor_job custom_components/heatpump_optimizer/coordinator.py:2223 _await_off_loop` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1a/lifecycle_m1a.py: reached=1 with _ensure_worker raising (P5, worker cannot start): executor fallback ran, future done before the teardown check, live_refs_after_teardown=0; global run: error_logs=0 loop_exceptions=0 task_exceptions=0 crashed=0 |
| m1a | `async_add_executor_job custom_components/heatpump_optimizer/coordinator.py:2405 _await_optimize` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1a/lifecycle_m1a.py: reached=1 (P5): in-process fallback solve was in flight at unload (fallback_solve_in_flight_at_unload=1); its future (optimizer, inputs) reaches no coordinator while running (refs_while_fallback_thread_runs=[]), completes; live_after_unload=0; global run: error_logs=0 loop_exceptions=0 task_exceptions=0 crashed=0 |
| m1a | `async_add_executor_job custom_components/heatpump_optimizer/debugger.py:906 DebugCollector._read` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1a/lifecycle_m1a.py: reached=3 (diagnostics download + finalize self-tests racing the P2 reload); futures done, no exception escapes (task_exceptions=0), live_after_unload=0; global run: error_logs=0 loop_exceptions=0 task_exceptions=0 crashed=0 |
| m1a | `async_add_executor_job custom_components/heatpump_optimizer/debugger.py:969 DebugCollector.async_bundle` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1a/lifecycle_m1a.py: reached=2 (diagnostics download with the debug collector on); fit_download future done, live_after_unload=0, task_exceptions=0; global run: error_logs=0 loop_exceptions=0 task_exceptions=0 crashed=0 |
| m1a | `async_add_executor_job custom_components/heatpump_optimizer/debugger.py:993 DebugCollector._async_history` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1a/lifecycle_m1a.py: reached=2 with a real-threaded recorder instance installed; history future done, live_after_unload=0; global run: error_logs=0 loop_exceptions=0 task_exceptions=0 crashed=0 |
| m1a | `async_add_executor_job custom_components/heatpump_optimizer/frontend.py:193 async_register_frontend` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1a/lifecycle_m1a.py: reached=2 (first setup of each hass); future done; registers nothing per entry, live_after_unload=0; global run: error_logs=0 loop_exceptions=0 task_exceptions=0 crashed=0 |
| m1a | `async_add_executor_job custom_components/heatpump_optimizer/scenario_offer.py:645 async_backfill_entry` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1a/lifecycle_m1a.py: reached=1 after seeding a stored ledger month the analytical backfill cannot settle and a real-threaded recorder (needs the Store load to suspend once, as upstream's does; installed by realloop.install_store_suspension); future done, live_after_unload=0; global run: error_logs=0 loop_exceptions=0 task_exceptions=0 crashed=0 |
| m1a | `async_call_later custom_components/heatpump_optimizer/fault_log.py:281 _request_save` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1a/lifecycle_m1a.py: reached=2 (fault entity on/off/on inside SAVE_MIN_S); timer cancelled by _release at unload: live_after_unload=0, registered_after_unload=0; global run: error_logs=0 loop_exceptions=0 task_exceptions=0 crashed=0 |
| m1a | `async_call_later custom_components/heatpump_optimizer/off_restore.py:433 async_unload` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1a/lifecycle_m1a.py: reached=2 (seeded armed pump_arbiter_row, unload not final): timer holds the let-go runtime by contract (by_contract_live_after_unload=1, the final P7 unload, UNLOAD_GRACE_S=300 s); P3 with grace shortened to 1 s fired async_expire and released it; next setup's _end_grace cancels it; no leftover beyond the contract; global run: error_logs=0 loop_exceptions=0 task_exceptions=0 crashed=0 |
| m1a | `async_call_later custom_components/heatpump_optimizer/running_signal.py:193 _arm_timer` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1a/lifecycle_m1a.py: reached=6 (power entity 0 -> 2.5 kW pending edge); detach cancels it at unload: live_after_unload=0; perturbation no_release_registrations moves it to live_after_unload=3; global run: error_logs=0 loop_exceptions=0 task_exceptions=0 crashed=0 |
| m1a | `async_create_background_task custom_components/heatpump_optimizer/__init__.py:384 async_setup_entry` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1a/lifecycle_m1a.py: reached=5; first-solve background task cancelled at unload or done; live_after_unload=0, first_cycles_completed=5 of 5 including after reload/unload/setup-again/restart; global run: error_logs=0 loop_exceptions=0 task_exceptions=0 crashed=0 |
| m1a | `async_create_background_task custom_components/heatpump_optimizer/away.py:261 _watch._changed` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1a/lifecycle_m1a.py: reached=1 (presence home -> not_home); task done; listener (263) removed at unload; live_after_unload=0; global run: error_logs=0 loop_exceptions=0 task_exceptions=0 crashed=0 |
| m1a | `async_create_background_task custom_components/heatpump_optimizer/coordinator.py:3700 HeatPumpOptimizerCoordinator.__init__` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1a/lifecycle_m1a.py: reached=1 (indoor sensor unavailable at setup, then reports): InputReturnWatch background refresh ran; released at unload, live_after_unload=0; global run: error_logs=0 loop_exceptions=0 task_exceptions=0 crashed=0 |
| m1a | `async_create_background_task custom_components/heatpump_optimizer/coordinator.py:6044 HeatPumpOptimizerCoordinator._async_update_data` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1a/lifecycle_m1a.py: reached=1 (request landing while the refresh is reading, before its solve: trailing_request_landed=True); trailing refresh ran; not re-spawned by a released entry (registered_after_unload=0); global run: error_logs=0 loop_exceptions=0 task_exceptions=0 crashed=0 |
| m1a | `async_create_background_task custom_components/heatpump_optimizer/debugger.py:1017 async_setup_debugger` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1a/lifecycle_m1a.py: reached=2 (debug collector saves); entry background tasks done/cancelled at unload; live_after_unload=0; global run: error_logs=0 loop_exceptions=0 task_exceptions=0 crashed=0 |
| m1a | `async_create_background_task custom_components/heatpump_optimizer/entity.py:419 off_the_action` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1a/lifecycle_m1a.py: reached=2 (ResetComfortWeightButton press through the real button platform); task done; live_after_unload=0; global run: error_logs=0 loop_exceptions=0 task_exceptions=0 crashed=0 |
| m1a | `async_create_background_task custom_components/heatpump_optimizer/notifier.py:340 async_setup_notifier` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1a/lifecycle_m1a.py: reached=2 (notifier baseline save); done; listener removed at unload; live_after_unload=0; global run: error_logs=0 loop_exceptions=0 task_exceptions=0 crashed=0 |
| m1b | `async_create_background_task custom_components/heatpump_optimizer/scenario_offer.py:676 schedule_backfill` | examined | held | cd /home/user/wt && PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1b/realloop.py: registered=12 live_after_unload=0 refs_torn_coordinator=0; escaped=0 error_logs=0; first_cycle_ok=1 (inst1,2,3,5,6,7); backfill entry background task, cancelled at unload (see NOTES lead 3: it starts a full update during setup) |
| m1b | `async_create_task custom_components/heatpump_optimizer/boost.py:1049 _schedule_persist` | examined | held | cd /home/user/wt && PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1b/realloop.py: registered=1 live_after_unload=0 refs_torn_coordinator=0; escaped=0 error_logs=0; first_cycle_ok=1 (inst1,2,3,5,6,7); persist task after a boost-mode leave/overlay change |
| m1b | `async_create_task custom_components/heatpump_optimizer/coordinator.py:3731 HeatPumpOptimizerCoordinator._spawn` | examined | held | cd /home/user/wt && PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1b/realloop.py: registered=97 live_after_unload=0 refs_torn_coordinator=0; escaped=0 error_logs=0; first_cycle_ok=1 (inst1,2,3,5,6,7); spawns_after_release=0, store_writes_after_own_unload=0; async_shutdown awaits them |
| m1b | `async_create_task custom_components/heatpump_optimizer/early_cutoff.py:345 on_room_event` | examined | D1-k1-1 | cd /home/user/wt && PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1b/realloop.py: registered=2 live_after_unload=0 refs_torn_coordinator=0; escaped=0 error_logs=0; first_cycle_ok=1 (inst1,2,3,5,6,7); no leak/escape, but the task's off write lands after the unload's restore pass: finding (race_switch_left_off=1, null 0, perturbed 0) |
| m1b | `async_create_task custom_components/heatpump_optimizer/fault_log.py:273 _request_save` | examined | held | cd /home/user/wt && PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1b/realloop.py: registered=1 live_after_unload=0 refs_torn_coordinator=0; escaped=0 error_logs=0; first_cycle_ok=1 (inst1,2,3,5,6,7); immediate fault-record save |
| m1b | `async_create_task custom_components/heatpump_optimizer/fault_log.py:279 _request_save._due` | examined | held | cd /home/user/wt && PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1b/realloop.py: registered=1 live_after_unload=0 refs_torn_coordinator=0; escaped=0 error_logs=0; first_cycle_ok=1 (inst1,2,3,5,6,7); deferred save fired by the harness (fault_timer_fired=1); a second armed timer cancelled across the reload |
| m1b | `async_create_task custom_components/heatpump_optimizer/fault_log.py:323 async_setup._ended` | examined | held | cd /home/user/wt && PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1b/realloop.py: registered=1 live_after_unload=0 refs_torn_coordinator=0; escaped=0 error_logs=0; first_cycle_ok=1 (inst1,2,3,5,6,7); reached via a setup failing after fault_log.async_setup (HA 2026.12 runs on_unload only); next setup awaits rec.ending; coord_alive_inst4=0 |
| m1b | `async_create_task custom_components/heatpump_optimizer/pump_arbiter.py:2323 _listen._changed` | examined | held | cd /home/user/wt && PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1b/realloop.py: registered=1 live_after_unload=0 refs_torn_coordinator=0; escaped=0 error_logs=0; first_cycle_ok=1 (inst1,2,3,5,6,7); pump entity change fired -> apply task; a pump-entity change racing a disable (RL_RACE_KIND=arbiter) gave race_handback_undone_entities=0 |
| m1b | `async_create_task custom_components/heatpump_optimizer/scenario_offer.py:318 schedule_offer_discovery` | examined | held | cd /home/user/wt && PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1b/realloop.py: registered=3 live_after_unload=0 refs_torn_coordinator=0; escaped=0 error_logs=0; first_cycle_ok=1 (inst1,2,3,5,6,7); is_running True arm |
| m1b | `async_create_task custom_components/heatpump_optimizer/scenario_offer.py:329 schedule_offer_discovery._on_started` | examined | held | cd /home/user/wt && PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1b/realloop.py: registered=1 live_after_unload=0 refs_torn_coordinator=0; escaped=0 error_logs=0; first_cycle_ok=1 (inst1,2,3,5,6,7); STARTED fired after a not-running setup; STARTED after an unload-before-start spawns none (started_after_unload_offer_tasks=0) |
| m1b | `async_listen_once custom_components/heatpump_optimizer/coordinator.py:2004 async_register_worker_shutdown` | examined | held | cd /home/user/wt && PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1b/realloop.py: registered=6 live_after_unload=0 refs_torn_coordinator=0; escaped=0 error_logs=0; first_cycle_ok=1 (inst1,2,3,5,6,7); STOP fired with an entry loaded (phase 7): no escape, stop_listeners_live=0 |
| m1b | `async_listen_once custom_components/heatpump_optimizer/fault_log.py:317 async_setup` | examined | held | cd /home/user/wt && PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1b/realloop.py: registered=12 live_after_unload=0 refs_torn_coordinator=0; escaped=0 error_logs=0; first_cycle_ok=1 (inst1,2,3,5,6,7); STOP once-listener removed at unload; control (drop its async_on_unload) moves live 0->6 under RL_SKIP_STOP=1; STOP closes the record (stop_fault_record_closed=1) |
| m1b | `async_listen_once custom_components/heatpump_optimizer/scenario_offer.py:341 schedule_offer_discovery` | examined | held | cd /home/user/wt && PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1b/realloop.py: registered=2 live_after_unload=0 refs_torn_coordinator=0; escaped=0 error_logs=0; first_cycle_ok=1 (inst1,2,3,5,6,7); STARTED once-listener fired once; removed by _cancel_started on an unload before start |
| m1b | `async_on_unload custom_components/heatpump_optimizer/__init__.py:376 async_setup_entry` | examined | held | cd /home/user/wt && PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1b/realloop.py: registered=10 live_after_unload=0 refs_torn_coordinator=0; escaped=0 error_logs=0; first_cycle_ok=1 (inst1,2,3,5,6,7); options update listener removed at every unload |
| m1b | `async_on_unload custom_components/heatpump_optimizer/coordinator.py:2003 async_register_worker_shutdown` | examined | held | cd /home/user/wt && PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1b/realloop.py: registered=6 live_after_unload=0 refs_torn_coordinator=0; escaped=0 error_logs=0; first_cycle_ok=1 (inst1,2,3,5,6,7); worker-shutdown STOP listener's remover ran at every unload |
| m1b | `async_on_unload custom_components/heatpump_optimizer/debugger.py:1024 async_setup_debugger` | examined | held | cd /home/user/wt && PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1b/realloop.py: registered=5 live_after_unload=0 refs_torn_coordinator=0; escaped=0 error_logs=0; first_cycle_ok=1 (inst1,2,3,5,6,7); coordinator listener removed (debug collection on in phases 1-5) |
| m1b | `async_on_unload custom_components/heatpump_optimizer/debugger.py:1032 async_setup_debugger` | examined | held | cd /home/user/wt && PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1b/realloop.py: registered=10 live_after_unload=0 refs_torn_coordinator=0; escaped=0 error_logs=0; first_cycle_ok=1 (inst1,2,3,5,6,7); minute interval cancelled; control (drop its async_on_unload) moves live 0->5, refs 0->5, coord_alive 0->1 (with RL_ISOLATE_SUPPLY=1) |
| m1b | `async_on_unload custom_components/heatpump_optimizer/fault_log.py:317 async_setup` | examined | held | cd /home/user/wt && PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1b/realloop.py: registered=12 live_after_unload=0 refs_torn_coordinator=0; escaped=0 error_logs=0; first_cycle_ok=1 (inst1,2,3,5,6,7); STOP once-listener removed at unload; control (drop its async_on_unload) moves live 0->6 under RL_SKIP_STOP=1; STOP closes the record (stop_fault_record_closed=1) |
| m1b | `async_on_unload custom_components/heatpump_optimizer/fault_log.py:325 async_setup` | examined | held | cd /home/user/wt && PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1b/realloop.py: registered=6 live_after_unload=0 refs_torn_coordinator=0; escaped=0 error_logs=0; first_cycle_ok=1 (inst1,2,3,5,6,7); _ended runs at every unload/failed setup (task only when the record was not yet closed: failed setup) |
| m1b | `async_on_unload custom_components/heatpump_optimizer/notifier.py:352 async_setup_notifier` | examined | held | cd /home/user/wt && PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1b/realloop.py: registered=6 live_after_unload=0 refs_torn_coordinator=0; escaped=0 error_logs=0; first_cycle_ok=1 (inst1,2,3,5,6,7); coordinator listener removed at every unload |
| m1c | `async_on_unload custom_components/heatpump_optimizer/scenario_offer.py:342 schedule_offer_discovery` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1c/m1_lifecycle.py: gen1/gen2 set up while HA is starting register one STARTED listener (started_listeners_gen1=1), and _cancel_started removes it at unload: started_listeners_after_unload2=0, bus_listeners_ref_gen*=0 |
| m1c | `async_track_cycle custom_components/heatpump_optimizer/legionella.py:205 LegionellaGuard.__init__` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1c/m1_lifecycle.py: the follower's async_track_cycle runs on each generation's first cycle (legionella_track_cycle_calls=3), never on a released guard (legionella_track_cycle_after_release=0); also 0 under --race-at platforms/debugger/restore/flush/fault/shutdown, where the old cycle finishes during the unload (refresh2_outcome=done) |
| m1c | `async_track_state_change_event custom_components/heatpump_optimizer/away.py:263 _watch` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1c/m1_lifecycle.py: 6 registrations (2 per gen), leaked_regs_gen1/2/3=0, live_regs_unloaded_gen2/3 has no away line; sensitivity: RL_KNOCKOUT=away.py:263 -> leaked_regs=2 per gen |
| m1c | `async_track_state_change_event custom_components/heatpump_optimizer/coordinator.py:631 _track_states` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1c/m1_lifecycle.py: InputReturnWatch armed on an unavailable dhw sensor (3 regs); leaked_regs=0, nothing live while unloaded; RL_KNOCKOUT=coordinator.py:631 -> leaked_regs=1 per gen |
| m1c | `async_track_state_change_event custom_components/heatpump_optimizer/coordinator.py:8479 HeatPumpOptimizerCoordinator._async_setup_defrost_watch` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1c/m1_lifecycle.py: 3 regs, leaked 0; --perturb no_release_registrations -> leaked_regs=2 per gen (8479+8516); RL_KNOCKOUT -> 1 per gen |
| m1c | `async_track_state_change_event custom_components/heatpump_optimizer/coordinator.py:8516 HeatPumpOptimizerCoordinator._async_setup_peak_guard` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1c/m1_lifecycle.py: 3 regs, leaked 0; --perturb no_release_registrations -> leaked_regs=2 per gen; RL_KNOCKOUT -> 1 per gen |
| m1c | `async_track_state_change_event custom_components/heatpump_optimizer/early_cutoff.py:192 arm` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1c/m1_lifecycle.py: 3 regs, leaked 0, live_regs_unloaded_gen2/3 has no early_cutoff line, on_unload_left=0 (arm's late on_unload never strands on the entry, including under --race); RL_KNOCKOUT=early_cutoff.py:192 -> live_regs_unloaded_gen2=3/gen3=3 (its action no longer reaches the coordinator once detach clears held.wiring) |
| m1c | `async_track_state_change_event custom_components/heatpump_optimizer/fault_log.py:312 async_setup` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1c/m1_lifecycle.py: 3 regs, none live while unloaded; the record holds no coordinator; RL_KNOCKOUT -> live_regs_unloaded 3/3 |
| m1c | `async_track_state_change_event custom_components/heatpump_optimizer/pump_arbiter.py:2331 _listen` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1c/m1_lifecycle.py: 3 regs, leaked 0; --perturb no_arbiter_release -> leaked_regs=3 per gen; RL_KNOCKOUT -> 1 per gen. (The listener is released; the same ArbiterState keeps the coordinator alive through .wiring, which is the finding) |
| m1c | `async_track_state_change_event custom_components/heatpump_optimizer/running_signal.py:111 attach` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1c/m1_lifecycle.py: 3 regs, none live while unloaded; detach clears reader/subscribers so _SIGNALS does not retain the coordinator (gone from the ALIVE-via paths once the wiring fix is applied); RL_KNOCKOUT -> live_regs_unloaded 3/3 |
| m1c | `async_track_time_interval custom_components/heatpump_optimizer/debugger.py:1032 async_setup_debugger` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1c/m1_lifecycle.py (debug_collect_enabled on): 3 interval regs, leaked 0, _COLLECTORS popped at unload; RL_KNOCKOUT -> leaked_regs=1 per gen |
| m1c | `async_track_time_interval custom_components/heatpump_optimizer/pump_arbiter.py:2133 note_supply` | examined | D1-k1-2 | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1c/m1_lifecycle.py: the step-tick interval is cancelled (leaked_regs=0; --perturb no_arbiter_release -> 3 per gen), but note_supply's held.wiring is never dropped: alive_at_end_gen1/2/3=1/1/1, and 0/0/0 with --perturb clear_wiring. m1_wiring_leak.py --config minimal: alive_after_reloads=5 -> 0 |
| m1c | `async_track_time_interval custom_components/heatpump_optimizer/pump_arbiter.py:2325 _listen` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1c/m1_lifecycle.py: 3 regs, leaked 0; --perturb no_arbiter_release -> 3 per gen; RL_KNOCKOUT -> 1 per gen |
| m1c | `entry async_migrate_entry` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1c/m1_lifecycle.py: entry v6.1 migrated to 7.2 before setup (migrate_ok=1), escaped=0 |
| m1c | `entry async_remove_entry` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1c/m1_lifecycle.py: after the final unload, remove leaves no handover (handover_left=0), no live registration (live_regs_unloaded_gen3=0), and the off-restore grace timer is cancelled; escaped=0 |
| m1c | `entry async_setup` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1c/m1_lifecycle.py: run once via ha_setup_component; three setups of the entry raise nothing (setup1_ok=setup3_ok=1, escaped=0) |
| m1c | `entry async_setup_entry` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1c/m1_lifecycle.py: three generations, each first full cycle completes on the real loop (first_cycle_gen1/2/3=1); the away override stored on gen1 is on gen2 after restore and solved (override_carried=1) and on gen3 (override_after_unload_setup=1); escaped=0. A first refresh failing (ConfigEntryNotReady) then retried: PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1c/m1_notready.py -> notready_alive=0, notready_live_regs=0, notready_on_unload_left=0, retry_first_cycle=1, escaped=0. Not driven: a plain exception after the first refresh (see NOTES gaps) |
| m1c | `entry async_unload_entry` | examined | D1-k1-2 | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1c/m1_lifecycle.py: unload while the solve is held in the executor cancels the refresh (refresh2_outcome=cancelled), leaves no task, timer, bus listener, executor future or stranded on_unload callback reaching the coordinator (all 0, also under 6 --race-at points), no service call after it (service_calls_after_unload2=0); but the coordinator is never collected (alive_at_end=1) through pump_arbiter's ArbiterState.wiring (the finding). The only live registration while unloaded is off_restore.py:433's 300 s grace timer, by design (live_regs_unloaded_gen2=1, gen3=0 after remove) |
| m1c | `entry async_update_options` | examined | held | PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1c/m1_lifecycle.py: a changed options save reloads exactly once (reloaded=1) while the old instance's solve is held in the executor; the new instance's first cycle completes (first_cycle_gen2=1); the old refresh ends cancelled, escaped=0 |
| m4 | `_solve_hubs self._accuracy` | examined | held | writers: rebind 4058 (init)/8158 (storage load, before first solve), in-place record()/restart_evidence (9312); enters as _solve_band(draw) -> fresh band fields; race writer _accuracy.record x60+restart_evidence mid-solve: torn_fields=0. read on the loop: _solve_record/_solve_hubs are sync defs (coordinator.py:6193/6117) called at 6311 (async_run_optimization) and 10914 (async_simulate) before the executor await (6337/10928); the job carries only (optimize_in_process, optimizer, record.inputs). alias_scan.py over 7 scenarios incl. max-features: RESULT shared_mutable=7, every hit job.forecast.pv_surplus==coord._pv_surplus (not this attr; only rebound at 7241). race_solve.py (real loop+ThreadPoolExecutor, paused at pickle.dumps P1 and in-process solve P2, 12 loop writers): RESULT torn_fields=0 plan_mismatch=0 payload_errors=0 solve_exceptions=0; alias perturbation torn_fields=2 |
| m4 | `_solve_hubs self._away_state` | examined | held | writers: rebinds only (9588/9617/9621/9639, frozen-dataclass replace); read via away_mode.solve_bands -> floats; race writers async_set_away + rebind mid-solve: torn_fields=0. read on the loop: _solve_record/_solve_hubs are sync defs (coordinator.py:6193/6117) called at 6311 (async_run_optimization) and 10914 (async_simulate) before the executor await (6337/10928); the job carries only (optimize_in_process, optimizer, record.inputs). alias_scan.py over 7 scenarios incl. max-features: RESULT shared_mutable=7, every hit job.forecast.pv_surplus==coord._pv_surplus (not this attr; only rebound at 7241). race_solve.py (real loop+ThreadPoolExecutor, paused at pickle.dumps P1 and in-process solve P2, 12 loop writers): RESULT torn_fields=0 plan_mismatch=0 payload_errors=0 solve_exceptions=0; alias perturbation torn_fields=2 |
| m4 | `_solve_hubs self._baseline_house_load` | examined | held | method, never rebound (grep: 0 assignments); returns fresh np.zeros/np.full each call (9508); reads _measured_*_power rebound by input read; race writer rebinds+loop call 8746 path: torn_fields=0 (perturbed to a cached buffer: torn_fields=2). read on the loop: _solve_record/_solve_hubs are sync defs (coordinator.py:6193/6117) called at 6311 (async_run_optimization) and 10914 (async_simulate) before the executor await (6337/10928); the job carries only (optimize_in_process, optimizer, record.inputs). alias_scan.py over 7 scenarios incl. max-features: RESULT shared_mutable=7, every hit job.forecast.pv_surplus==coord._pv_surplus (not this attr; only rebound at 7241). race_solve.py (real loop+ThreadPoolExecutor, paused at pickle.dumps P1 and in-process solve P2, 12 loop writers): RESULT torn_fields=0 plan_mismatch=0 payload_errors=0 solve_exceptions=0; alias perturbation torn_fields=2 |
| m4 | `_solve_hubs self._capacity_tariff` | examined | held | method, never rebound; builds a new CapacityTariff per call (8414) from config; values copied into the fresh config by _tariff_fields; alias_scan shows no shared peak_* field. read on the loop: _solve_record/_solve_hubs are sync defs (coordinator.py:6193/6117) called at 6311 (async_run_optimization) and 10914 (async_simulate) before the executor await (6337/10928); the job carries only (optimize_in_process, optimizer, record.inputs). alias_scan.py over 7 scenarios incl. max-features: RESULT shared_mutable=7, every hit job.forecast.pv_surplus==coord._pv_surplus (not this attr; only rebound at 7241). race_solve.py (real loop+ThreadPoolExecutor, paused at pickle.dumps P1 and in-process solve P2, 12 loop writers): RESULT torn_fields=0 plan_mismatch=0 payload_errors=0 solve_exceptions=0; alias perturbation torn_fields=2 |
| m4 | `_solve_hubs self._comfort_weight` | examined | held | method, never rebound; returns a float from _comfort_learner (10647); scalar copied into config. read on the loop: _solve_record/_solve_hubs are sync defs (coordinator.py:6193/6117) called at 6311 (async_run_optimization) and 10914 (async_simulate) before the executor await (6337/10928); the job carries only (optimize_in_process, optimizer, record.inputs). alias_scan.py over 7 scenarios incl. max-features: RESULT shared_mutable=7, every hit job.forecast.pv_surplus==coord._pv_surplus (not this attr; only rebound at 7241). race_solve.py (real loop+ThreadPoolExecutor, paused at pickle.dumps P1 and in-process solve P2, 12 loop writers): RESULT torn_fields=0 plan_mismatch=0 payload_errors=0 solve_exceptions=0; alias perturbation torn_fields=2 |
| m4 | `_solve_hubs self._dhw_plan_fields` | examined | held | method, never rebound; pattern_for returns hourly_profile.copy() or a new normalised list (dhw_learning.py:585-590); table/ceiling fresh; alias_scan coord_dhw/max: 0 hits on params.dhw_*. read on the loop: _solve_record/_solve_hubs are sync defs (coordinator.py:6193/6117) called at 6311 (async_run_optimization) and 10914 (async_simulate) before the executor await (6337/10928); the job carries only (optimize_in_process, optimizer, record.inputs). alias_scan.py over 7 scenarios incl. max-features: RESULT shared_mutable=7, every hit job.forecast.pv_surplus==coord._pv_surplus (not this attr; only rebound at 7241). race_solve.py (real loop+ThreadPoolExecutor, paused at pickle.dumps P1 and in-process solve P2, 12 loop writers): RESULT torn_fields=0 plan_mismatch=0 payload_errors=0 solve_exceptions=0; alias perturbation torn_fields=2 |
| m4 | `_solve_hubs self._effective_cycling_cost` | examined | held | method, never rebound; returns a float (10178). read on the loop: _solve_record/_solve_hubs are sync defs (coordinator.py:6193/6117) called at 6311 (async_run_optimization) and 10914 (async_simulate) before the executor await (6337/10928); the job carries only (optimize_in_process, optimizer, record.inputs). alias_scan.py over 7 scenarios incl. max-features: RESULT shared_mutable=7, every hit job.forecast.pv_surplus==coord._pv_surplus (not this attr; only rebound at 7241). race_solve.py (real loop+ThreadPoolExecutor, paused at pickle.dumps P1 and in-process solve P2, 12 loop writers): RESULT torn_fields=0 plan_mismatch=0 payload_errors=0 solve_exceptions=0; alias perturbation torn_fields=2 |
| m4 | `_solve_hubs self._external_heat` | examined | held | bound once at 4049 (init), mutated in place by the input read; solve reads .suppressing/ignore_effective -> bool; race writer _async_read_inputs mid-solve: torn_fields=0. read on the loop: _solve_record/_solve_hubs are sync defs (coordinator.py:6193/6117) called at 6311 (async_run_optimization) and 10914 (async_simulate) before the executor await (6337/10928); the job carries only (optimize_in_process, optimizer, record.inputs). alias_scan.py over 7 scenarios incl. max-features: RESULT shared_mutable=7, every hit job.forecast.pv_surplus==coord._pv_surplus (not this attr; only rebound at 7241). race_solve.py (real loop+ThreadPoolExecutor, paused at pickle.dumps P1 and in-process solve P2, 12 loop writers): RESULT torn_fields=0 plan_mismatch=0 payload_errors=0 solve_exceptions=0; alias perturbation torn_fields=2 |
| m4 | `_solve_hubs self._external_heat_active` | examined | held | writer: rebind to a bool at 5264 (input read); read once into state.external_heat_active (bool); race writer flips it mid-solve: torn_fields=0. read on the loop: _solve_record/_solve_hubs are sync defs (coordinator.py:6193/6117) called at 6311 (async_run_optimization) and 10914 (async_simulate) before the executor await (6337/10928); the job carries only (optimize_in_process, optimizer, record.inputs). alias_scan.py over 7 scenarios incl. max-features: RESULT shared_mutable=7, every hit job.forecast.pv_surplus==coord._pv_surplus (not this attr; only rebound at 7241). race_solve.py (real loop+ThreadPoolExecutor, paused at pickle.dumps P1 and in-process solve P2, 12 loop writers): RESULT torn_fields=0 plan_mismatch=0 payload_errors=0 solve_exceptions=0; alias perturbation torn_fields=2 |
| m4 | `_solve_hubs self._floor_widening` | examined | held | method, never rebound; returns a new tuple of floats from _mode/_vent_cusum.tripped (6183-6191). read on the loop: _solve_record/_solve_hubs are sync defs (coordinator.py:6193/6117) called at 6311 (async_run_optimization) and 10914 (async_simulate) before the executor await (6337/10928); the job carries only (optimize_in_process, optimizer, record.inputs). alias_scan.py over 7 scenarios incl. max-features: RESULT shared_mutable=7, every hit job.forecast.pv_surplus==coord._pv_surplus (not this attr; only rebound at 7241). race_solve.py (real loop+ThreadPoolExecutor, paused at pickle.dumps P1 and in-process solve P2, 12 loop writers): RESULT torn_fields=0 plan_mismatch=0 payload_errors=0 solve_exceptions=0; alias perturbation torn_fields=2 |
| m4 | `_solve_hubs self._model_corrections` | examined | held | method, never rebound; float(...) of _solar_aperture, list(...) copy of _internal_gains_profile, scalars (4356-4385); alias_scan max (all *_enabled flags): 0 hits on params fields. read on the loop: _solve_record/_solve_hubs are sync defs (coordinator.py:6193/6117) called at 6311 (async_run_optimization) and 10914 (async_simulate) before the executor await (6337/10928); the job carries only (optimize_in_process, optimizer, record.inputs). alias_scan.py over 7 scenarios incl. max-features: RESULT shared_mutable=7, every hit job.forecast.pv_surplus==coord._pv_surplus (not this attr; only rebound at 7241). race_solve.py (real loop+ThreadPoolExecutor, paused at pickle.dumps P1 and in-process solve P2, 12 loop writers): RESULT torn_fields=0 plan_mismatch=0 payload_errors=0 solve_exceptions=0; alias perturbation torn_fields=2 |
| m4 | `_solve_hubs self._outage_dhw_hold` | examined | held | method, never rebound; returns bool from _outage_recovery_until (8788). read on the loop: _solve_record/_solve_hubs are sync defs (coordinator.py:6193/6117) called at 6311 (async_run_optimization) and 10914 (async_simulate) before the executor await (6337/10928); the job carries only (optimize_in_process, optimizer, record.inputs). alias_scan.py over 7 scenarios incl. max-features: RESULT shared_mutable=7, every hit job.forecast.pv_surplus==coord._pv_surplus (not this attr; only rebound at 7241). race_solve.py (real loop+ThreadPoolExecutor, paused at pickle.dumps P1 and in-process solve P2, 12 loop writers): RESULT torn_fields=0 plan_mismatch=0 payload_errors=0 solve_exceptions=0; alias perturbation torn_fields=2 |
| m4 | `_solve_hubs self._outage_recovery_active` | examined | held | method, never rebound; returns bool (8782-8786). read on the loop: _solve_record/_solve_hubs are sync defs (coordinator.py:6193/6117) called at 6311 (async_run_optimization) and 10914 (async_simulate) before the executor await (6337/10928); the job carries only (optimize_in_process, optimizer, record.inputs). alias_scan.py over 7 scenarios incl. max-features: RESULT shared_mutable=7, every hit job.forecast.pv_surplus==coord._pv_surplus (not this attr; only rebound at 7241). race_solve.py (real loop+ThreadPoolExecutor, paused at pickle.dumps P1 and in-process solve P2, 12 loop writers): RESULT torn_fields=0 plan_mismatch=0 payload_errors=0 solve_exceptions=0; alias perturbation torn_fields=2 |
| m4 | `_solve_hubs self._peak_guard` | examined | held | bound once at 4018, mutated in place by power_guard.update on the loop; read once as .suppressing -> bool into state; race writer _async_read_inputs mid-solve: torn_fields=0. read on the loop: _solve_record/_solve_hubs are sync defs (coordinator.py:6193/6117) called at 6311 (async_run_optimization) and 10914 (async_simulate) before the executor await (6337/10928); the job carries only (optimize_in_process, optimizer, record.inputs). alias_scan.py over 7 scenarios incl. max-features: RESULT shared_mutable=7, every hit job.forecast.pv_surplus==coord._pv_surplus (not this attr; only rebound at 7241). race_solve.py (real loop+ThreadPoolExecutor, paused at pickle.dumps P1 and in-process solve P2, 12 loop writers): RESULT torn_fields=0 plan_mismatch=0 payload_errors=0 solve_exceptions=0; alias perturbation torn_fields=2 |
| m4 | `_solve_hubs self._peak_tracker` | examined | held | rebind 4015/8163 (init/load), in-place observe() on the loop; read once as threshold_kw(tariff) -> float; race writer _async_read_inputs mid-solve: torn_fields=0. read on the loop: _solve_record/_solve_hubs are sync defs (coordinator.py:6193/6117) called at 6311 (async_run_optimization) and 10914 (async_simulate) before the executor await (6337/10928); the job carries only (optimize_in_process, optimizer, record.inputs). alias_scan.py over 7 scenarios incl. max-features: RESULT shared_mutable=7, every hit job.forecast.pv_surplus==coord._pv_surplus (not this attr; only rebound at 7241). race_solve.py (real loop+ThreadPoolExecutor, paused at pickle.dumps P1 and in-process solve P2, 12 loop writers): RESULT torn_fields=0 plan_mismatch=0 payload_errors=0 solve_exceptions=0; alias perturbation torn_fields=2 |
| m4 | `_solve_hubs self._pv_export_price` | examined | held | method, never rebound; returns a float (9528). read on the loop: _solve_record/_solve_hubs are sync defs (coordinator.py:6193/6117) called at 6311 (async_run_optimization) and 10914 (async_simulate) before the executor await (6337/10928); the job carries only (optimize_in_process, optimizer, record.inputs). alias_scan.py over 7 scenarios incl. max-features: RESULT shared_mutable=7, every hit job.forecast.pv_surplus==coord._pv_surplus (not this attr; only rebound at 7241). race_solve.py (real loop+ThreadPoolExecutor, paused at pickle.dumps P1 and in-process solve P2, 12 loop writers): RESULT torn_fields=0 plan_mismatch=0 payload_errors=0 solve_exceptions=0; alias perturbation torn_fields=2 |
| m4 | `_solve_hubs self.hass` | examined | held | HA object never rebound; holiday_dates() and _live_sensor_fields read states on the loop into scalars/tuples; race writer hass.states.set mid-solve: torn_fields=0. read on the loop: _solve_record/_solve_hubs are sync defs (coordinator.py:6193/6117) called at 6311 (async_run_optimization) and 10914 (async_simulate) before the executor await (6337/10928); the job carries only (optimize_in_process, optimizer, record.inputs). alias_scan.py over 7 scenarios incl. max-features: RESULT shared_mutable=7, every hit job.forecast.pv_surplus==coord._pv_surplus (not this attr; only rebound at 7241). race_solve.py (real loop+ThreadPoolExecutor, paused at pickle.dumps P1 and in-process solve P2, 12 loop writers): RESULT torn_fields=0 plan_mismatch=0 payload_errors=0 solve_exceptions=0; alias perturbation torn_fields=2 |
| m4 | `_solve_record self._accuracy` | examined | held | as the _solve_hubs row; also solve_approach builds fresh np arrays from deques (approach.py:200-211, draw_range.py:1224); race writer record x60 mid-solve: torn_fields=0. read on the loop: _solve_record/_solve_hubs are sync defs (coordinator.py:6193/6117) called at 6311 (async_run_optimization) and 10914 (async_simulate) before the executor await (6337/10928); the job carries only (optimize_in_process, optimizer, record.inputs). alias_scan.py over 7 scenarios incl. max-features: RESULT shared_mutable=7, every hit job.forecast.pv_surplus==coord._pv_surplus (not this attr; only rebound at 7241). race_solve.py (real loop+ThreadPoolExecutor, paused at pickle.dumps P1 and in-process solve P2, 12 loop writers): RESULT torn_fields=0 plan_mismatch=0 payload_errors=0 solve_exceptions=0; alias perturbation torn_fields=2 |
| m4 | `_solve_record self._away_state` | examined | held | rebinds only (frozen replace); read into floor_drop_c float and rooms.gate bool; race writers mid-solve: torn_fields=0. read on the loop: _solve_record/_solve_hubs are sync defs (coordinator.py:6193/6117) called at 6311 (async_run_optimization) and 10914 (async_simulate) before the executor await (6337/10928); the job carries only (optimize_in_process, optimizer, record.inputs). alias_scan.py over 7 scenarios incl. max-features: RESULT shared_mutable=7, every hit job.forecast.pv_surplus==coord._pv_surplus (not this attr; only rebound at 7241). race_solve.py (real loop+ThreadPoolExecutor, paused at pickle.dumps P1 and in-process solve P2, 12 loop writers): RESULT torn_fields=0 plan_mismatch=0 payload_errors=0 solve_exceptions=0; alias perturbation torn_fields=2 |
| m4 | `_solve_record self._baseline_house_load` | examined | held | as the _solve_hubs row; fuse caps = np.clip(... ) fresh array (6212); max scenario fuse_guard on: power_caps_extra not aliased (alias_scan max: 1 hit, pv_surplus only). read on the loop: _solve_record/_solve_hubs are sync defs (coordinator.py:6193/6117) called at 6311 (async_run_optimization) and 10914 (async_simulate) before the executor await (6337/10928); the job carries only (optimize_in_process, optimizer, record.inputs). alias_scan.py over 7 scenarios incl. max-features: RESULT shared_mutable=7, every hit job.forecast.pv_surplus==coord._pv_surplus (not this attr; only rebound at 7241). race_solve.py (real loop+ThreadPoolExecutor, paused at pickle.dumps P1 and in-process solve P2, 12 loop writers): RESULT torn_fields=0 plan_mismatch=0 payload_errors=0 solve_exceptions=0; alias perturbation torn_fields=2 |
| m4 | `_solve_record self._capacity_caps` | examined | held | method, never rebound; np.full fresh caps (9095), _capacity_envelope read on the loop; race writer _capacity_envelope.update mid-solve: torn_fields=0. read on the loop: _solve_record/_solve_hubs are sync defs (coordinator.py:6193/6117) called at 6311 (async_run_optimization) and 10914 (async_simulate) before the executor await (6337/10928); the job carries only (optimize_in_process, optimizer, record.inputs). alias_scan.py over 7 scenarios incl. max-features: RESULT shared_mutable=7, every hit job.forecast.pv_surplus==coord._pv_surplus (not this attr; only rebound at 7241). race_solve.py (real loop+ThreadPoolExecutor, paused at pickle.dumps P1 and in-process solve P2, 12 loop writers): RESULT torn_fields=0 plan_mismatch=0 payload_errors=0 solve_exceptions=0; alias perturbation torn_fields=2 |
| m4 | `_solve_record self._confidence_margins` | examined | held | method, never rebound; np.array fresh (8881-8903). Scheduled solve held; same read on the what-if path is part of the steady-pair finding's mechanism (not separately driven). read on the loop: _solve_record/_solve_hubs are sync defs (coordinator.py:6193/6117) called at 6311 (async_run_optimization) and 10914 (async_simulate) before the executor await (6337/10928); the job carries only (optimize_in_process, optimizer, record.inputs). alias_scan.py over 7 scenarios incl. max-features: RESULT shared_mutable=7, every hit job.forecast.pv_surplus==coord._pv_surplus (not this attr; only rebound at 7241). race_solve.py (real loop+ThreadPoolExecutor, paused at pickle.dumps P1 and in-process solve P2, 12 loop writers): RESULT torn_fields=0 plan_mismatch=0 payload_errors=0 solve_exceptions=0; alias perturbation torn_fields=2 |
| m4 | `_solve_record self._current_action` | examined | held | one writer adopt_action rebind (4204); read once into duty_switch.solve_fields running flag; race writer adopt_action mid-solve: torn_fields=0. read on the loop: _solve_record/_solve_hubs are sync defs (coordinator.py:6193/6117) called at 6311 (async_run_optimization) and 10914 (async_simulate) before the executor await (6337/10928); the job carries only (optimize_in_process, optimizer, record.inputs). alias_scan.py over 7 scenarios incl. max-features: RESULT shared_mutable=7, every hit job.forecast.pv_surplus==coord._pv_surplus (not this attr; only rebound at 7241). race_solve.py (real loop+ThreadPoolExecutor, paused at pickle.dumps P1 and in-process solve P2, 12 loop writers): RESULT torn_fields=0 plan_mismatch=0 payload_errors=0 solve_exceptions=0; alias perturbation torn_fields=2 |
| m4 | `_solve_record self._external_heat_forecast` | examined | held | method, never rebound; np.asarray of a new list (external_heat.py:470-493). read on the loop: _solve_record/_solve_hubs are sync defs (coordinator.py:6193/6117) called at 6311 (async_run_optimization) and 10914 (async_simulate) before the executor await (6337/10928); the job carries only (optimize_in_process, optimizer, record.inputs). alias_scan.py over 7 scenarios incl. max-features: RESULT shared_mutable=7, every hit job.forecast.pv_surplus==coord._pv_surplus (not this attr; only rebound at 7241). race_solve.py (real loop+ThreadPoolExecutor, paused at pickle.dumps P1 and in-process solve P2, 12 loop writers): RESULT torn_fields=0 plan_mismatch=0 payload_errors=0 solve_exceptions=0; alias perturbation torn_fields=2 |
| m4 | `_solve_record self._fuse_kw` | examined | held | method, never rebound; float from effective_config (8633). read on the loop: _solve_record/_solve_hubs are sync defs (coordinator.py:6193/6117) called at 6311 (async_run_optimization) and 10914 (async_simulate) before the executor await (6337/10928); the job carries only (optimize_in_process, optimizer, record.inputs). alias_scan.py over 7 scenarios incl. max-features: RESULT shared_mutable=7, every hit job.forecast.pv_surplus==coord._pv_surplus (not this attr; only rebound at 7241). race_solve.py (real loop+ThreadPoolExecutor, paused at pickle.dumps P1 and in-process solve P2, 12 loop writers): RESULT torn_fields=0 plan_mismatch=0 payload_errors=0 solve_exceptions=0; alias perturbation torn_fields=2 |
| m4 | `_solve_record self._manual_pins` | examined | held | method, never rebound; np.array copies of channel_pins (8317-8320); writes _manual_override=None on the loop itself (8311); race writer clears _manual_override mid-solve: torn_fields=0. read on the loop: _solve_record/_solve_hubs are sync defs (coordinator.py:6193/6117) called at 6311 (async_run_optimization) and 10914 (async_simulate) before the executor await (6337/10928); the job carries only (optimize_in_process, optimizer, record.inputs). alias_scan.py over 7 scenarios incl. max-features: RESULT shared_mutable=7, every hit job.forecast.pv_surplus==coord._pv_surplus (not this attr; only rebound at 7241). race_solve.py (real loop+ThreadPoolExecutor, paused at pickle.dumps P1 and in-process solve P2, 12 loop writers): RESULT torn_fields=0 plan_mismatch=0 payload_errors=0 solve_exceptions=0; alias perturbation torn_fields=2 |
| m4 | `_solve_record self._mode` | examined | held | writers: rebind str 6424 (async_set_mode), 8166 (load); read once into bools; race writer async_set_mode mid-solve: torn_fields=0 (post-await supersede handled by solve_gate.mode_superseded, 6346). read on the loop: _solve_record/_solve_hubs are sync defs (coordinator.py:6193/6117) called at 6311 (async_run_optimization) and 10914 (async_simulate) before the executor await (6337/10928); the job carries only (optimize_in_process, optimizer, record.inputs). alias_scan.py over 7 scenarios incl. max-features: RESULT shared_mutable=7, every hit job.forecast.pv_surplus==coord._pv_surplus (not this attr; only rebound at 7241). race_solve.py (real loop+ThreadPoolExecutor, paused at pickle.dumps P1 and in-process solve P2, 12 loop writers): RESULT torn_fields=0 plan_mismatch=0 payload_errors=0 solve_exceptions=0; alias perturbation torn_fields=2 |
| m4 | `_solve_record self._mold_floor_series` | examined | D1-k1-3 | method, never rebound; np.array fresh (8923-8950). Scheduled solve held; on the what-if path its live hass read is the steady-pair finding. Scheduled-solve executor boundary held (read on the loop: _solve_record/_solve_hubs are sync defs (coordinator.py:6193/6117) called at 6311 (async_run_optimization) and 10914 (async_simulate) before the executor await (6337/10928); the job carries only (optimize_in_process, optimizer, record.inputs). alias_scan.py over 7 scenarios incl. max-features: RESULT shared_mutable=7, every hit job.forecast.pv_surplus==coord._pv_surplus (not this attr; only rebound at 7241). race_solve.py (real loop+ThreadPoolExecutor, paused at pickle.dumps P1 and in-process solve P2, 12 loop writers): RESULT torn_fields=0 plan_mismatch=0 payload_errors=0 solve_exceptions=0; alias perturbation torn_fields=2); finding is on the what-if steady pair: race_steady_pair.py identity delta 41.67 vs 0.0 |
| m4 | `_solve_record self._pump_signals` | examined | held | one writer: rebind at 6664 (input read) to a new reading; read into bools/duty values on the loop; race writer _async_read_inputs mid-solve: torn_fields=0. read on the loop: _solve_record/_solve_hubs are sync defs (coordinator.py:6193/6117) called at 6311 (async_run_optimization) and 10914 (async_simulate) before the executor await (6337/10928); the job carries only (optimize_in_process, optimizer, record.inputs). alias_scan.py over 7 scenarios incl. max-features: RESULT shared_mutable=7, every hit job.forecast.pv_surplus==coord._pv_surplus (not this attr; only rebound at 7241). race_solve.py (real loop+ThreadPoolExecutor, paused at pickle.dumps P1 and in-process solve P2, 12 loop writers): RESULT torn_fields=0 plan_mismatch=0 payload_errors=0 solve_exceptions=0; alias perturbation torn_fields=2 |
| m4 | `_solve_record self._solve_hubs` | examined | held | method, never rebound; deep-copies the three hubs then replace() with fresh values (6150-6180); alias_scan: 0 hits in optimizer.config/params/state. read on the loop: _solve_record/_solve_hubs are sync defs (coordinator.py:6193/6117) called at 6311 (async_run_optimization) and 10914 (async_simulate) before the executor await (6337/10928); the job carries only (optimize_in_process, optimizer, record.inputs). alias_scan.py over 7 scenarios incl. max-features: RESULT shared_mutable=7, every hit job.forecast.pv_surplus==coord._pv_surplus (not this attr; only rebound at 7241). race_solve.py (real loop+ThreadPoolExecutor, paused at pickle.dumps P1 and in-process solve P2, 12 loop writers): RESULT torn_fields=0 plan_mismatch=0 payload_errors=0 solve_exceptions=0; alias perturbation torn_fields=2 |
| m4 | `_solve_record self._vent_cusum` | examined | held | bound once 3747, mutated in place on the loop; read as .tripped -> bool; race writer _async_read_inputs mid-solve: torn_fields=0. read on the loop: _solve_record/_solve_hubs are sync defs (coordinator.py:6193/6117) called at 6311 (async_run_optimization) and 10914 (async_simulate) before the executor await (6337/10928); the job carries only (optimize_in_process, optimizer, record.inputs). alias_scan.py over 7 scenarios incl. max-features: RESULT shared_mutable=7, every hit job.forecast.pv_surplus==coord._pv_surplus (not this attr; only rebound at 7241). race_solve.py (real loop+ThreadPoolExecutor, paused at pickle.dumps P1 and in-process solve P2, 12 loop writers): RESULT torn_fields=0 plan_mismatch=0 payload_errors=0 solve_exceptions=0; alias perturbation torn_fields=2 |
| m4 | `_solve_record self.hass` | examined | D1-k1-3 | never rebound; entry_reader/quiet_windows/room_source read states on the loop into fresh arrays; race writer hass.states.set mid-solve: torn_fields=0. On the what-if path the live re-read between the pair's halves is the steady-pair finding. Scheduled-solve executor boundary held (read on the loop: _solve_record/_solve_hubs are sync defs (coordinator.py:6193/6117) called at 6311 (async_run_optimization) and 10914 (async_simulate) before the executor await (6337/10928); the job carries only (optimize_in_process, optimizer, record.inputs). alias_scan.py over 7 scenarios incl. max-features: RESULT shared_mutable=7, every hit job.forecast.pv_surplus==coord._pv_surplus (not this attr; only rebound at 7241). race_solve.py (real loop+ThreadPoolExecutor, paused at pickle.dumps P1 and in-process solve P2, 12 loop writers): RESULT torn_fields=0 plan_mismatch=0 payload_errors=0 solve_exceptions=0; alias perturbation torn_fields=2); finding is on the what-if steady pair: race_steady_pair.py identity delta 41.67 vs 0.0 |

## Coverage gaps

- none

## Sub-seat notes: m1a

# D1 M1, slice m1a (census lines 1-20 of `enumerate.py d1-lifecycle`)

Baseline 20d2f3a9e5. Perturbations ran in a private worktree at `m1a/tree`
(on-disk edit reverted, `git status --porcelain` empty) or in memory. The
baseline tree `/home/user/wt` was only read; its status is clean.

## Method

`realloop.py` subclasses `tests/harness.py:FakeHass` (`RealLoopHass`):
- `async_add_executor_job` / `async_add_import_executor_job` go through
  `loop.run_in_executor` on a real `ThreadPoolExecutor(4)`.
- `async_create_task` / `async_create_background_task` create real eager
  `asyncio.Task`s. `async_run_hass_job` is modelled so the stub Debouncer runs
  its job as a task.
- `homeassistant.helpers.event.async_call_later`, `async_track_time_interval`
  and `async_track_state_change_event` are swapped before the integration is
  imported. They run on `loop.call_later` and fire on `hass.set_state`. Each one
  records its cancellation.
- `hass.bus` fires `async_listen_once` and `async_listen` listeners. The entry's
  update listener is recorded and can be removed. `async_update_entry` fires it,
  and `async_reload` unloads and then sets up (`ConfigEntries.async_reload`).
  Platform forwarding runs each platform's real `async_setup_entry`.
- A real-threaded recorder instance is installed, so the recorder
  `async_add_executor_job` sites run as well.
- The stub `Store.async_load` and `async_save` yield to the loop once, as
  upstream's executor I/O does. Without that yield, an eager `_spawn(load())`
  finishes inside `__init__` before `register_backfill_runtime` runs, and
  `scenario_offer.py:645` can never be reached. That order is a stub artefact.

Each registration becomes a `Rec` that holds its production call site (the
first frame under `custom_components/heatpump_optimizer`). It also holds its
entry generation: a ContextVar set in the task context of each
`async_setup_entry` and `async_unload_entry`. Tasks, timers and listeners
inherit it.

`lifecycle_m1a.py` runs these phases:
- **P1:** setup, then the first refresh. Then events that reach every
  event-driven item: input return, presence change, compressor edge, fault
  toggles, a button press, a diagnostics download, a trailing request, and the
  debug finalize self-tests.
- **P2:** reload mid-solve, through the options update listener.
- **P3:** unload mid-solve, with the off-restore grace shortened so the hand-back
  fires.
- **P4:** setup again.
- **P5:** worker unavailable (`_ensure_worker` raises), which drives both
  executor fallbacks. Then unload mid-fallback-solve.
- **P6:** setup, then an away override is set. `EVENT_HOMEASSISTANT_STOP` fires,
  then `ha_stop`.
- **P7:** a fresh hass on the same stores. The override is restored, the clock
  is frozen past its return time, and a refresh resolves it (persisted as
  `active: False`). Then unload.

After each teardown, the checks are:
- the records of the unloaded generation that are still live;
- records made by that generation after its unload;
- live records whose `gc.get_referents` graph reaches the torn-down coordinator
  (module globals, hass and entry are not traversed);
- whether each torn-down coordinator is collected once the entry is set up
  again, with holder paths from integration module globals, hass, the entry,
  `asyncio.all_tasks()` and `loop._scheduled`/`_ready`;
- errors: ERROR logs, the loop exception handler, recorded tasks that ended in
  an exception;
- whether the next first cycle completes.

Sensitivity of the check (the perturbations are in the harness):
- `keep_update_listener` gives `item_live_after_unload=4`.
- `no_release_registrations` gives `item_live_after_unload=3` (from the
  `running_signal.py:193` timer) and `other_live_after_unload=4`.
- `drop_wiring` gives `coordinators_not_collected=0 of 3`.

## Harnesses

- `lifecycle_m1a.py`, the per-item lifecycle census. `PYTHONPATH=tests/hastub
  python3 <abs>/lifecycle_m1a.py`, `M1A_PERTURB=` one of `drop_wiring`,
  `keep_update_listener`, `no_release_registrations`, `no_cancel_refresh`,
  `no_cancel_bg`. The final baseline log is `final_baseline.log`.
- `reload_leak_m1a.py [N]`, the finding's number: live coordinators after N
  reloads. `M1A_LEAK_PERTURB=drop_wiring`.
- `realloop.py` is a library, not run alone.

## Result

- 20 of 20 items examined, 0 not reached.
- All 20 held at their own site: nothing live after unload, nothing registered
  after unload, no exception escaped, every next first cycle completed. The one
  by-contract leftover is the `off_restore.py:433` grace timer, which holds the
  let-go runtime for `UNLOAD_GRACE_S` until the next setup cancels it.
- 1 finding, through the global gc check: `pump_arbiter.release_supply` leaves
  `ArbiterState.wiring`, which pins every released coordinator through the
  weak-keyed `arbiter_record.STATES`, giving N+1 live coordinators after N
  reloads. Its registration line is census line 55
  (`pump_arbiter.py:2133 note_supply`), outside lines 1-20; the harness for
  lines 1-20 surfaced it, so it is reported here. The judge may merge it with
  another slice's report of the same mechanism.

## Gaps

- The stub update coordinator has no interval scheduler, so the base class's
  scheduled-refresh timer and its cancel at shutdown are not exercised.
- Only one config was driven: the price entity, indoor/outdoor, power, away
  presence, fault flag, debug collect, scenario savings, and a seeded armed
  pump row. These were not configured: a heat-pump switch (early cut-off,
  supply half), ECL110 MQTT, defrost and peak-guard entities, DHW, two-zone and
  hybrid. Other WeakKeyDictionary values (`number_restore._NUMBER_OWNERS`,
  `heat_curve._STATES`, `duty_switch._RECORDS`, `hybrid_source`, `room_source`
  and others) were therefore not driven to the state where they hold
  callables. The property in the finding names the grep that enumerates them.
- The store stays in memory. Real Store delayed writes (`async_delay_save`) are
  not modelled.
- Wall time is provisional (load1 about 1.2-2.1). No timing number is used.
- The `traceback_logs_any_level=5` lines are all the DEBUG "Could not resolve
  integration version" from the stub's `async_get_integration` returning None,
  a stub artefact.

## Leads (outside my cells)

- lead: D1 M1 seat covering census lines 21-59 /
  `custom_components/heatpump_optimizer/*.py` / every module-level
  `WeakKeyDictionary` value type / drive each with its feature configured
  (heat-pump switch, DHW, ECL110, mixing valve) through `reload_leak_m1a.py`'s
  loop, and check the live-coordinator count stays 1 (the property of this
  finding).
- lead: D9 / `coordinator.py:_await_optimize` in-process fallback / an unload
  during a fallback solve cannot cancel the executor thread. It runs to
  completion after the entry is gone, holding the GIL for up to one solve
  (30-70 s on a Pi, by the code's own comment). It held no coordinator
  reference here (`refs_while_fallback_thread_runs=[]`); this is a CPU cost,
  not measured.


## Sub-seat notes: m1b

# D1 M1, slice m1b: `enumerate.py d1-lifecycle` lines 21-40

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 (/home/user/wt, left clean). Perturbations ran in the
private worktree `m1b/tree` and were reverted there (`git status --porcelain` empty).
Load during the runs: load1 about 1.5 on 4 cores. Every number below is a count, so contention does not change it.

## Method

`realloop.py` is one self-contained harness:
`cd /home/user/wt && PYTHONPATH=tests/hastub python3 <m1b>/realloop.py [--quiet]`, about 25 s.

- `RealLoopHass(FakeHass)`:
  - `async_add_executor_job` runs on a 4-thread `ThreadPoolExecutor`. Jobs named `_run_in_process` /
    `optimize_in_process` can be parked on a gate, which holds a real solve mid-flight. The solve runs in
    the real process worker.
  - `async_create_task` / `async_create_background_task` start real eager `asyncio.Task`s.
  - `FakeEntry.async_create_background_task` routes into those tasks and cancels them at unload.
- Event helpers are patched on the stub module before the integration is imported:
  - `async_track_time_interval` and `async_call_later` arm real `loop.call_later` timers.
  - `async_track_state_change_event` records the subscription; `hass.fire_state` dispatches to it.
  - `bus.async_listen_once`, `bus.async_listen` and `bus.async_fire` really dispatch.
  - `entry.add_update_listener` is real.
  - Each registration records its site (the first `custom_components` frame), its liveness and its
    cancellation. The harness drops its own reference to a callable once that callable is cancelled or spent.
- `Store.async_load` / `async_save` suspend before delegating, as a real Store's executor I/O does.
  `RL_STORE_SYNC=1` restores the stub's semantics.
- The sequence is in the harness header. In short: a setup before HA started, STARTED, then the first full
  cycle. Then fault, room and pump events, and a stored boost + away override. Then a reload with a solve
  parked, and the new instance's first cycle, with the override restored. Then an unload with a solve
  parked, a setup before start, an unload, and STARTED. Then a setup that fails after its listeners are
  armed (HA 2026.12 runs only on_unload, checked in `/opt/hpo/venv-ha/.../config_entries.py`), and a setup
  again. Then the clock +7 h, where the override resolves, and an unload. Phase 6: the early cut-off
  racing a disable. Phase 7: HA stop with an entry loaded.
- After the run the harness:
  - calls `gc.collect()` and checks a weakref for each torn-down coordinator, with a referrer chain;
  - counts, per enumerator site, the registrations still live and those whose callable or coroutine
    reaches a torn-down coordinator (bounded `gc.get_referents` walk);
  - counts escaped exceptions (task done-callbacks, the loop handler) and ERROR records;
  - counts store saves made by an instance after its own unload, and `_spawn` calls after release.
- Controls showing the instrument is not blind (production edits in the tree, reverted):
  - Dropping `async_on_unload` at debugger.py:1032 moves that item from live=0 refs=0 to live=5 refs=5,
    and coord_alive from 0 to 1.
  - Dropping it at fault_log.py:317 moves live from 0 to 6 (`RL_SKIP_STOP=1`).

## Results

- **20 / 20 items examined.** Every site registered at least once.
- After every unload, no item has a live registration or one that reaches the torn-down coordinator.
- escaped=0, error_logs=0, spawns_after_release=0, store_writes_after_own_unload=0.
- The first full cycle completes for each new instance (inst1, 2, 3, 5, 6, 7).
- The stored override:
  - restored across the reload: override_restored_boost=1, override_restored_away=1;
  - kept after a failed setup: override_after_failed_setup_away=1;
  - resolved once its end passed: override_resolved_away=1, override_resolved_boost=1.
- **One finding (F1, early_cutoff.py:345):**
  - What happens: the cut-off's switch-off task arms `SUPPLY`, then suspends in the arm's store save. The
    unload's first restore pass writes the switch on and disarms it, and then the turn_off lands. The pump
    is left off with nothing armed.
  - Readings: baseline race_switch_left_off=1; perturbed (re-arm after send) 0; null (no cut) 0;
    RL_SAVE_DELAY=0 gives 0.
  - It reproduces at a save latency of 1, 10 and 50 ms, and on a reload as well as a disable.
  - The window opens only on the first off write after each setup. Only that write takes the arm-save
    path: SUPPLY then stays armed until a restore.
  - Severity was set to high, not critical, because of that narrow window. On a disable the consequence
    is the pump left off with no retry.

## Gaps

- Platform forwarding is the fake's no-op, so no entity is created. Entity-level listeners
  (CoordinatorEntity) are not exercised.
- The DataUpdateCoordinator interval scheduler is absent from the stub, so cycles are driven by hand.
  Interval timers armed by the integration (`TRACE_EVERY`, `_TICK`) are real but were not waited out; the
  harness fires only the fault_log deferred timer by hand.
- `recorder` is not in `hass.config.components`. The scenario backfill (676) took its analytical path, not
  the recorder executor fetch.
- Phase 6 models a switch answering after 50 ms and a store write taking 10 ms. The race needs a store
  write longer than the unload's path from its start to restore pass 1 (platform unload is modelled as 3
  loop yields).
- `RealBus` does not log HA's "Unable to remove unknown job listener" on a remove after a once-listener
  fired. Under real HA no unload follows a STOP, so that path was not driven.

## Leads (outside this slice; no finding filed)

1. Lead: the M1 seat holding enumerator line 52 (`pump_arbiter.py:2133 note_supply`); `pump_arbiter.release_supply`
   and `arbiter_record.ArbiterState.wiring`.
   - What happens: `note_supply` stores a `SupplyWiring` (bound `coord.arbiter_inputs`,
     `coord._write_supply`, ...) in `STATES[coord]`, a WeakKeyDictionary keyed by the coordinator.
     `release_supply` cancels the tick but never clears `held.wiring`, so the value keeps its own key alive.
     Every unloaded coordinator is retained for the life of the process, one per reload or options save.
   - Readings: baseline coord_alive_inst1,2,3,5,6=1. With `held.wiring = None` added in `release_supply`
     (one line, run in the tree), all are 0.
   - Referrer chain: `bound arbiter_inputs <- SupplyWiring <- ArbiterState.__dict__ <- WeakKeyDictionary <- module`.
   - Same harness, read `coord_alive_inst*`.
2. Lead: the seat holding line 12 (`off_restore.py:433 async_unload`).
   - The grace record `_Held.grace` holds `entry.runtime_data`, the torn-down coordinator, until the
     300 s grace timer fires or the next setup ends it.
   - With lead 1 isolated (`RL_ISOLATE_SUPPLY=1`), this is the only retention left
     (coord_alive_inst5=1, chain `tuple <- _Held <- WeakKeyDictionary[entry]`).
   - This is by design and bounded. Check that the grace expiry drops it.
3. Lead: the D1 step 4 seat (executor boundary / solve state); `scenario_offer.async_backfill_entry`
   (`on_refresh` at :624), with `coordinator.HeatPumpOptimizerCoordinator._async_first_refresh_light`.
   - What happens: with `scenario_savings_enabled`, the ledger load's backfill calls `on_refresh`, which is
     `coord._spawn(async_request_refresh())`, while `async_setup_entry`'s light first refresh is still in
     flight. A full `_async_update_data`, with its solve and actuation, then runs concurrently with the
     light one. That happens before `entry.runtime_data` is assigned and before `off_restore.async_setup`
     runs.
   - Probe: `m1b/probe_setup_refresh.py` prints `refresh_requests_before_first_data= 1`, from
     `schedule_backfill -> async_backfill_entry:624 -> scenario_offer:704 lambda -> coordinator:3731 _spawn`.
   - Not measured: torn state, or a write that runs before `_retakes(entry)` can see the runtime.
4. Lead: the D16 seat. The same arm-then-write shape as F1 exists at every
   `grep -n 'off_restore.async_arm(' custom_components/heatpump_optimizer/*.py` seam: circulation.py:61,
   heat_curve.py:416/594, pump_arbiter.py:1750/1776, coordinator.py:7584/10587. Only pump_arbiter.py:2013,
   reached from early_cutoff.py:345, was driven. A pump-entity change racing a disable
   (`RL_RACE_KIND=arbiter`) produced no write.

## Files

- `realloop.py`: the harness.
- `probe_setup_refresh.py`: the lead 3 probe.
- `baseline.txt`: the full baseline output.
- `findings.jsonl`, `coverage.tsv`: findings and coverage.
- `items.txt`: the slice.


## Sub-seat notes: m1c

# D1 M1, slice m1c (enumerate.py d1-lifecycle lines 41-59): notes

Baseline 20d2f3a9 (read-only tree /home/user/wt). Every harness runs from the tree root:
`cd /home/user/wt && PYTHONPATH=tests/hastub python3 <ref r12pre/find/D1-k1>/harnesses/m1c/<harness>`.

## Method

`rl.py` (shared scaffolding, not a harness) subclasses `tests/harness.py:FakeHass` as `RealHass`:
- `async_add_executor_job` runs on a ThreadPoolExecutor(4) from the real running asyncio loop.
- `async_create_task`, `async_create_background_task` and `async_run_hass_job` make real eager tasks.
- `hass.loop` is set, so the Debouncer's cooldown timers are real `call_later` handles.
- `RealConfigEntries.async_reload` really unloads and then sets up, under a per-entry lock (upstream's setup lock).

It also replaces `homeassistant.helpers.event`'s trackers *before* the integration is imported:
- every `async_track_state_change_event`, `async_track_time_interval` and `async_call_later` registration is recorded with its production call site;
- unsubscribing marks the record and drops its action;
- `async_call_later` schedules a real `loop.call_later`;
- interval trackers are fired on demand (`fire_intervals`), because their cadence is longer than a run;
- `set_state` dispatches state events to the live listeners.

Store save and load get a real executor hop of 5 ms, as upstream's `Store` writes in the executor. Without it every unload flush would complete synchronously.

Leak checks after each unload:
- live registrations whose action reaches the torn-down coordinator, by a bounded gc-referent search that does not cross module globals, hass, the entry or the live coordinator;
- every registration still live while the entry is unloaded;
- `asyncio.all_tasks`, `loop._scheduled` handles, `hass.bus` listeners, callbacks stranded on `entry._on_unload` and pending executor futures;
- finally, whether a weakref to the coordinator survives `gc.collect()`. When it does, a reverse `gc.get_referrers` search prints the module-global path that holds it.

## Harnesses

| file | what it drives | baseline |
|---|---|---|
| `m1_lifecycle.py` | The whole chain: migrate (6.1 to 7.2), async_setup, setup1 while HA is starting, first refresh and first cycle, trackers fired, away override stored. An options save (async_update_options) then reloads while gen1's solve is held in the executor. Gen2's first cycle runs and the override is checked after restore. Gen2 is unloaded with its solve held; an event after the unload; setup3, its first cycle, unload, async_remove_entry. Flags: `--perturb NAME`, `--race` / `--race-at platforms\|debugger\|restore\|flush\|fault\|shutdown` (the solve's reply lands when the unload reaches that step, with ticks and events fired at that instant), `RL_KNOCKOUT=<site>` (instrument sensitivity) | run_baseline.txt |
| `m1_wiring_leak.py` | N reloads; counts the coordinators that survive gc. `--config full\|minimal\|minimal_off`, `--perturb clear_wiring` | wiring_leak_runs.txt |
| `m1_notready.py` | A first refresh failing (ConfigEntryNotReady), then the retry | all held |

Output files:
- run_baseline.txt, run_clear_wiring.txt and run_race.txt are the recorded runs of m1_lifecycle.py.
- knockout_runs.txt holds the per-site sensitivity runs.

## Instrument controls (the harness can see each kind of leak)
- `--perturb no_release_registrations` (the unsubscribe loop in `_release_registrations` removed): leaked_regs=2 per generation (coordinator.py:8479 and :8516).
- `--perturb no_arbiter_release`: leaked_regs=3 per generation (pump_arbiter.py:2133, 2325, 2331).
- `RL_KNOCKOUT=<site>`: each of the 11 tracker sites shows up, either as leaked_regs at least 1 per generation or, for early_cutoff:192, fault_log:312 and running_signal:111, as live_regs_unloaded=3. Those three actions no longer reach the coordinator after their own detach, so a stranded listener there would be live but would not retain the coordinator.

## Findings

Harness commands: `/home/user/wt` is a detached worktree of the baseline; `<ref r12pre/find/D1-k1>/harnesses/<sub-seat>/` is this ref's harness directory extracted anywhere. D1-k1-2 (coordinator leak via ArbiterState.wiring) was found independently by sub-seats m1a, m1c and as a lead by m1b; merged into one finding. Security/privacy (DX0) matters: 0.
One, in findings.jsonl:

**What leaks.** pump_arbiter's ArbiterState.wiring (set by note_supply) is never dropped. It sits in a WeakKeyDictionary keyed by the coordinator and holds the coordinator's bound methods, so every unloaded coordinator stays alive for the life of the process.

**Measurements.**
- Baseline: alive_after_reloads=5 of 5.
- With the one-line fix: 0.
- Null control (plan never actuates): 0.
- About 440 KiB (minimal: 1769 KiB over reloads 2 to 5) to 500 KiB (full: 2013 KiB) of traced Python memory per reload of a fresh coordinator. This is a provisional memory number; a coordinator that has run for days holds more.

## Non-findings (held; per-item evidence in coverage.tsv)

**Under reload or unload mid-solve, including six race points:**
- no task, timer, bus listener, executor future or stranded on_unload callback references a torn-down coordinator;
- no exception escapes (escaped=0);
- the in-flight refresh is cancelled, or finishes without actuating after release (legionella_track_cycle_after_release=0, service_calls_after_unload2=0);
- each new generation's first cycle completes;
- the away override survives both the reload and the unload/setup.

**The off_restore grace.** off_restore.py:433's grace timer and `_Held.grace` keep the unloaded runtime for up to UNLOAD_GRACE_S=300 s, or until the next setup ends the grace. This is by design (owner ruling "B", #3529). With the wiring fix, gen2 is collected after gen3's setup (alive_at_end_gen2=0).

## Gaps
- Platform forwarding is a no-op (FakeConfigEntries). Entities' coordinator listeners are not exercised; that is not one of my lines.
- A setup that raises a plain exception after the first refresh (upstream: SETUP_ERROR) is not driven. ConfigEntryNotReady is driven.
- Interval trackers are fired by hand at chosen instants (after setup, mid-solve, mid-unload, after unload), never on their real cadence.
- The solve runs in the real process worker. "Mid-solve" is produced by holding the executor job in a wrapper around `coordinator._run_in_process`: either before the job reaches the worker (then the unload's cancel drops it), or after its reply (--race).
- Wall-clock and memory numbers are provisional. All verdict metrics are counts.

## Leads outside my cells
- lead: D1 (store/registry seat) / custom_components/heatpump_optimizer/*.py / every module-level `WeakKeyDictionary` keyed by the coordinator or the entry / whether its value can hold a strong reference back to its own key. In this run only pump_arbiter._STATES retained one, but configurations not driven here (hybrid source, whatif, room_source, price_tiles, number_restore owners) were not measured. Enumerate with `grep -n 'WeakKeyDictionary\[' custom_components/heatpump_optimizer/*.py` and measure with m1_lifecycle.py's ALIVE-via lines.
- lead: D16 / custom_components/heatpump_optimizer/__init__.py:async_unload_entry / the in-flight cycle / under `--race-at platforms|debugger|restore` the old instance's cycle runs on to completion during the unload (refresh2_outcome=done) before async_shutdown sets `_entry_released`, so its writes can land between the first off_restore pass and the second. I did not count the writes; that belongs to D16.


## Sub-seat notes: m4

# D1 M4 (executor boundary): sub-finder s1 notes

## Method
1. Traced the two callers. `_solve_record` (coordinator.py:6193) and `_solve_hubs` (6117) are both sync defs. Their callers are
   `async_run_optimization` (6311, then `_warm_seeded(record.optimizer())` at 6334 and `await _await_optimize` at 6337) and
   `async_simulate` (10914, then `_whatif_solve` and `_await_optimize` at 10928). So every one of the 32 attributes is read on
   the event loop, synchronously, before the executor job is submitted. No loop writer can interleave with those reads.
   The executor receives only `(optimize_in_process, optimizer, inputs)`. On the process route it pickles them on the executor
   thread (`_run_in_process`, 2121). On the #511 fallback route it solves them in-process on an executor thread.
2. So the only way a loop writer could reach the in-flight job is aliasing: a mutable object inside the job that the
   coordinator also holds and some writer mutates in place.
   - `alias_scan.py` walks the job's object graph and intersects it with the coordinator's attribute graph plus every package
     module's globals (per-coordinator registries such as `duty_switch._RECORDS` and `rooms._LIFTS`).
   - It covers 7 scenarios: the 6 golden coord_* scenarios plus `max`. `max` has every `*_ENABLED` flag on, a manual override,
     a humidity sensor, house power, a capacity envelope, economy mode and a duty_switch record.
   - Result: `RESULT shared_mutable=7`. Every hit is `inputs.forecast.pv_surplus is coord._pv_surplus`. That attribute is not
     one of the 32. It is only ever rebound (coordinator.py:7241), never mutated in place, and the optimizer and dhw_planner
     never write it in place (grep for `surplus[...] =` / augmented assignment: none). Non-finding.
3. `race_solve.py` uses a real asyncio loop and a real ThreadPoolExecutor, and reproduces lines 6311-6337 verbatim.
   - It pauses the executor thread with a threading.Event at P1 (`pickle.dumps` inside `_run_in_process`) and at P2 (start of
     the in-process `optimize_in_process`).
   - While paused, the loop runs 12 writers: hass.states.set; `_async_read_inputs` (rebinds `_pump_signals`,
     `_external_heat_active` and the measured powers, and feeds `_external_heat`/`_peak_guard`/`_peak_tracker`/`_vent_cusum`
     in place); `async_set_mode`; `async_set_away`; an `_away_state` rebind; `_manual_override` clear; `adopt_action`;
     `_accuracy.record` x60 plus `restart_evidence`; measured-power rebinds; `_baseline_house_load(1)` (the 8746 read);
     `_capacity_envelope.update`; and an `_external_heat_active` flip.
   - After the writers it compares the job's bytes with the pre-writer bytes, checks the plan against a control solve of the
     pre-writer job, and builds `_build_data_dict()` mid-solve.
   - Baseline: `torn_fields=0 plan_mismatch=0 payload_errors=0 solve_exceptions=0 writer_errors=0`.
   - The harness moves. Under `--alias-perturb` (`_baseline_house_load` refills a coordinator-held buffer):
     `torn_fields=2` (optimizer.config.baseline_load_kw at P1 and P2).
   - Under `--brute` (every mutable container near the coordinator is mutated in place, which is no production writer):
     only pv_surplus changes, `fields_changed_at_hook=2`, `plan_mismatch=2`. This is the positive control for the alias scan.
     The payload error seen in an early brute run was the brute writer's own artefact (it planted a str in a dict).
     The production writers alone leave the payload clean.
4. The same attributes are re-read by `_whatif_solve` between the steady pair's awaits. `race_steady_pair.py` drives
   `async_simulate(steady=True)` with an identity override. Result: one finding, recorded in findings.jsonl.

## Harnesses (run from /home/user/wt with PYTHONPATH=tests/hastub)
- alias_scan.py [scenario...]: RESULT shared_mutable=7 (all pv_surplus)
- race_solve.py [--alias-perturb|--brute]: RESULT torn_fields=0 (perturbed: 2)
- race_steady_pair.py [--sequential] [--no-writer] [--perturb] [--rh=N]: the finding
  - baseline: identity_monthly_steady_cost_delta=41.67
  - null control: -0.0
  - perturbed: -0.0
  - --sequential: 41.67; with the one-line key edit in a private worktree: -0.0

## Finding severity rationale
The steady pair finding is graded medium, not high, for three reasons:
- It needs an opt-in input that `_whatif_solve` reads live. Driven here: the mold guard with an indoor-humidity entity.
  By code reading only, not driven: confidence margins, a pump-mode entity (space/dhw blocked), quiet windows (`_mode`) and
  draw-approach evidence.
- The wrong value is a what-if estimate, not the live plan.
- Re-asking after the quarter-hour, or after the state changes, clears it.

## Gaps
- The process-worker child was never spawned. The harness stops at the parent's `pickle.dumps` (P1), which is the last point
  where the parent's objects are read. After that the child holds a private copy, so there is nothing left to tear.
- The alias scan covers the scheduled-solve job only. The what-if jobs (`_whatif_solve` / `scratch_copies`) were not
  alias-scanned. `scratch_copies` deep-copies config and params (whatif.py:114-118).
- The steady pair was driven with the mold floor only.

## Leads outside these cells
- lead: D1 M4 / coordinator.py `async_simulate` 10928-10942 / `days = schedule_days(... _scratch({}) ...)`.
  The thermostat reference solve is also built after the first await, so it re-reads live state against `simulated`.
  Same mechanism as the finding, schedule-change asks only. Not driven.
- lead: D1 M4 / coordinator.py `async_simulate` with `base=record` (fuse advisor 8707 and price tile).
  The background callers' live side takes `base.inputs.state`, but its limits come from the same live `_whatif_solve` reads.
  So a pair priced "against the record" mixes the record's state with later floors. Not driven.

