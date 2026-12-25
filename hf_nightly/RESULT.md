# hotfix 1111 nightly r1, head 631e2c4d, main 638ef80f
head=631e2c4d452d2c3500db743e45a32d53ae6a71c3
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
apt libturbojpeg0 rc=100
pip scipy threadpoolctl rc=0
nightly_ha rc=1 seconds=1
## real FAIL lines (controls a<N>/hb excluded)
  FAIL run:driver_reported  [0 result markers in the container's output]
--- inside the container ---
  FAIL run:exit_status  [checks never ran: ['a10:no_credential', 'a10:no_precise_location', 'a11:invalid', 'a11:no_entry', 'a11:run_failed', 'a12:migrates', 'a13:currency', 'a16:debug_capped', 'a16:debug_inline', 'a3:device_class_state_class', 'a3:finite', 'a3:no_constructor_defaults', 'a3:orjson', 'a3:roster', 'a4:bridged', 'a4:buttons', 'a4:ended_refused', 'a4:failed', 'a4:no_stale', 'a4:recovered', 'a4:unavailable', 'a5:byte_unchanged', 'a5:pages_ok', 'a5:service_bounds', 'a5:service_examples', 'a6:list', 'a6:loaded', 'a6:number', 'a6:string', 'a8:already_configured', 'a8:deregister', 'a8:register_once', 'a9:no_growth', 'a9:reload_loaded', 'a9:roster_unchanged', 'contract:probes_agree', 'contract:real_provider', 'contract:stub_provider', 'entities:coordinator_healthy', 'entities:none_unavailable_by_coordinator', 'entities:registered', 'entry:loaded', 'ha:core_running', 'ha:home_assistant_is_real', 'hb:changed_save', 'hb:menu_saves', 'hb:positive_control', 'hb:untouched_exit', 'plan:current_action_published', 'plan:last_optimization_published', 'plan:no_solve_repair', 'plan:optimization_result', 'plan:setpoints_non_empty', 'shape:inherited_pythonpath_cannot_mask', 'shape:no_tests_sibling', 'shape:package_at_config_path']]
  ok   log:no_module_not_found  [0 line(s)]
  ok   log:no_worker_exit  [0 line(s)]
  ok   log:no_deprecated_member  [0 line(s)]
  FAIL log:blocking_positive_control  [lane regex saw nothing inside the probe window; cannot tell no-blocking-call from cannot-see (#588)]
  FAIL run:all_checks_ran  [11 of 67 ran; missing: ['a10:no_credential', 'a10:no_precise_location', 'a11:invalid', 'a11:no_entry', 'a11:run_failed', 'a12:migrates', 'a13:currency', 'a16:debug_capped', 'a16:debug_inline', 'a3:device_class_state_class', 'a3:finite', 'a3:no_constructor_defaults', 'a3:orjson', 'a3:roster', 'a4:bridged', 'a4:buttons', 'a4:ended_refused', 'a4:failed', 'a4:no_stale', 'a4:recovered', 'a4:unavailable', 'a5:byte_unchanged', 'a5:pages_ok', 'a5:service_bounds', 'a5:service_examples', 'a6:list', 'a6:loaded', 'a6:number', 'a6:string', 'a8:already_configured', 'a8:deregister', 'a8:register_once', 'a9:no_growth', 'a9:reload_loaded', 'a9:roster_unchanged', 'contract:probes_agree', 'contract:real_provider', 'contract:stub_provider', 'entities:coordinator_healthy', 'entities:none_unavailable_by_coordinator', 'entities:registered', 'entry:loaded', 'ha:core_running', 'ha:home_assistant_is_real', 'hb:changed_save', 'hb:menu_saves', 'hb:positive_control', 'hb:untouched_exit', 'plan:current_action_published', 'plan:last_optimization_published', 'plan:no_solve_repair', 'plan:optimization_result', 'plan:setpoints_non_empty', 'shape:inherited_pythonpath_cannot_mask', 'shape:no_tests_sibling', 'shape:package_at_config_path']; undeclared: []]

--- container output ---
## log summary (last 2 lines)

FAILED: 4 of 11 checks: ['run:driver_reported', 'run:exit_status', 'log:blocking_positive_control', 'run:all_checks_ran']
VERDICT: FAIL
