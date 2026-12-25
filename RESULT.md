head=9a52198ad6fd68dbfe49eabdbe04ffbf050d1048
main=771c3df73733c612609bb6238f1ded5aebdfcc47
python=Python 3.14.2
homeassistant=2026.12.3
venv_create rc=2 seconds=0
ha_install rc=0 seconds=12
manifest_reqs rc=0 seconds=1
pycares_pin rc=0 seconds=0
nightly_ha_local_stable rc=1 seconds=116

446:  FAIL log:no_integration_traceback  [7 traceback(s) naming heatpump_optimizer; first:
689:FAILED: 1 of 67 checks: ['log:no_integration_traceback']

--- tail of stable.log (last 200 lines) ---
  ..   hb:menu_saves| Thread 12538
  ..   hb:menu_saves|     _worker (<home>/.local/share/uv/python/cpython-3.14.2-linux-x86_64-gnu/lib/python3.14/concurrent/futures/thread.py:116)
  ..   hb:menu_saves|     Thread.run (<home>/.local/share/uv/python/cpython-3.14.2-linux-x86_64-gnu/lib/python3.14/threading.py:1024)
  ..   hb:menu_saves| Thread 12537
  ..   hb:menu_saves|     _worker (<home>/.local/share/uv/python/cpython-3.14.2-linux-x86_64-gnu/lib/python3.14/concurrent/futures/thread.py:116)
  ..   hb:menu_saves|     Thread.run (<home>/.local/share/uv/python/cpython-3.14.2-linux-x86_64-gnu/lib/python3.14/threading.py:1024)
  ..   hb:menu_saves| Thread 12536
  ..   hb:menu_saves| stall >= 252 ms; loop thread:
  ..   hb:menu_saves|   File "/opt/hpo/nightly_ha.py", line 3854, in <module>
  ..   hb:menu_saves|   File "/opt/hpo/nightly_ha.py", line 3850, in main
  ..   hb:menu_saves|   File "/opt/hpo/nightly_ha.py", line 3237, in _run_inside
  ..   hb:menu_saves|   File "<home>/.local/share/uv/python/cpython-3.14.2-linux-x86_64-gnu/lib/python3.14/asyncio/runners.py", line 204, in run
  ..   hb:menu_saves|   File "<home>/.local/share/uv/python/cpython-3.14.2-linux-x86_64-gnu/lib/python3.14/asyncio/runners.py", line 127, in run
  ..   hb:menu_saves|   File "<home>/.local/share/uv/python/cpython-3.14.2-linux-x86_64-gnu/lib/python3.14/asyncio/base_events.py", line 706, in run_until_complete
  ..   hb:menu_saves|   File "<home>/.local/share/uv/python/cpython-3.14.2-linux-x86_64-gnu/lib/python3.14/asyncio/base_events.py", line 677, in run_forever
  ..   hb:menu_saves|   File "<home>/.local/share/uv/python/cpython-3.14.2-linux-x86_64-gnu/lib/python3.14/asyncio/base_events.py", line 2046, in _run_once
  ..   hb:menu_saves|   File "<home>/.local/share/uv/python/cpython-3.14.2-linux-x86_64-gnu/lib/python3.14/asyncio/events.py", line 94, in _run
  ..   hb:menu_saves|   File "/config/custom_components/heatpump_optimizer/__init__.py", line 407, in async_update_options
  ..   hb:menu_saves|   File "<home>/hpo-ha-3142/lib/python3.14/site-packages/homeassistant/config_entries.py", line 2711, in async_reload
  ..   hb:menu_saves|   File "<home>/hpo-ha-3142/lib/python3.14/site-packages/homeassistant/config_entries.py", line 2609, in async_setup
  ..   hb:menu_saves|   File "<home>/hpo-ha-3142/lib/python3.14/site-packages/homeassistant/config_entries.py", line 751, in async_setup
  ..   hb:menu_saves|   File "<home>/hpo-ha-3142/lib/python3.14/site-packages/homeassistant/config_entries.py", line 1017, in __async_setup_with_context
  ..   hb:menu_saves|   File "/config/custom_components/heatpump_optimizer/__init__.py", line 351, in async_setup_entry
  ..   hb:menu_saves|   File "<home>/hpo-ha-3142/lib/python3.14/site-packages/homeassistant/config_entries.py", line 3025, in async_forward_entry_setups
  ..   hb:menu_saves|   File "<home>/hpo-ha-3142/lib/python3.14/site-packages/homeassistant/config_entries.py", line 3040, in _async_forward_entry_setups_locked
  ..   hb:menu_saves|   File "<home>/hpo-ha-3142/lib/python3.14/site-packages/homeassistant/config_entries.py", line 3042, in <genexpr>
  ..   hb:menu_saves|   File "<home>/hpo-ha-3142/lib/python3.14/site-packages/homeassistant/util/async_.py", line 43, in create_eager_task
  ..   hb:menu_saves|   File "<home>/hpo-ha-3142/lib/python3.14/site-packages/homeassistant/config_entries.py", line 3081, in _async_forward_entry_setup
  ..   hb:menu_saves|   File "<home>/hpo-ha-3142/lib/python3.14/site-packages/homeassistant/config_entries.py", line 751, in async_setup
  ..   hb:menu_saves|   File "<home>/hpo-ha-3142/lib/python3.14/site-packages/homeassistant/config_entries.py", line 1017, in __async_setup_with_context
  ..   hb:menu_saves|   File "<home>/hpo-ha-3142/lib/python3.14/site-packages/homeassistant/components/sensor/__init__.py", line 105, in async_setup_entry
  ..   hb:menu_saves|   File "<home>/hpo-ha-3142/lib/python3.14/site-packages/homeassistant/helpers/entity_component.py", line 195, in async_setup_entry
  ..   hb:menu_saves|   File "<home>/hpo-ha-3142/lib/python3.14/site-packages/homeassistant/helpers/entity_platform.py", line 466, in async_setup_entry
  ..   hb:menu_saves|   File "<home>/hpo-ha-3142/lib/python3.14/site-packages/homeassistant/helpers/entity_platform.py", line 496, in _async_setup_platform
  ..   hb:menu_saves|   File "<home>/hpo-ha-3142/lib/python3.14/site-packages/homeassistant/util/async_.py", line 43, in create_eager_task
  ..   hb:menu_saves|   File "/config/custom_components/heatpump_optimizer/sensor.py", line 285, in async_setup_entry
  ..   hb:menu_saves|   File "<home>/hpo-ha-3142/lib/python3.14/site-packages/homeassistant/helpers/entity_platform.py", line 624, in _async_schedule_add_entities_for_entry
  ..   hb:menu_saves|   File "<home>/hpo-ha-3142/lib/python3.14/site-packages/homeassistant/config_entries.py", line 1548, in async_create_task
  ..   hb:menu_saves|   File "<home>/hpo-ha-3142/lib/python3.14/site-packages/homeassistant/core.py", line 894, in async_create_task_internal
  ..   hb:menu_saves|   File "<home>/hpo-ha-3142/lib/python3.14/site-packages/homeassistant/util/async_.py", line 43, in create_eager_task
  ..   hb:menu_saves|   File "<home>/hpo-ha-3142/lib/python3.14/site-packages/homeassistant/helpers/entity_platform.py", line 777, in async_add_entities
  ..   hb:menu_saves|   File "<home>/hpo-ha-3142/lib/python3.14/site-packages/homeassistant/helpers/entity_platform.py", line 726, in _async_add_entities
  ..   hb:menu_saves|   File "<home>/hpo-ha-3142/lib/python3.14/site-packages/homeassistant/helpers/entity_platform.py", line 923, in _async_add_entity
  ..   hb:menu_saves|   File "<home>/hpo-ha-3142/lib/python3.14/site-packages/homeassistant/helpers/entity_platform.py", line 1079, in _async_add_entity_impl
  ..   hb:menu_saves|   File "<home>/hpo-ha-3142/lib/python3.14/site-packages/homeassistant/helpers/entity_platform.py", line 849, in _async_get_entity_device
  ..   hb:menu_saves|   File "/config/custom_components/heatpump_optimizer/entity.py", line 398, in device_info
  ..   hb:menu_saves|   File "/config/custom_components/heatpump_optimizer/coordinator.py", line 4010, in device_info
  ..   hb:menu_saves|   File "<home>/hpo-ha-3142/lib/python3.14/site-packages/homeassistant/helpers/device_registry.py", line 277, in keys
  ..   hb:menu_saves|   File "<home>/hpo-ha-3142/lib/python3.14/site-packages/homeassistant/helpers/device_registry.py", line 160, in _report_deprecated_mapping_use
  ..   hb:menu_saves|   File "<home>/hpo-ha-3142/lib/python3.14/site-packages/homeassistant/helpers/frame.py", line 195, in report_usage
  ..   hb:menu_saves|   File "<home>/hpo-ha-3142/lib/python3.14/site-packages/homeassistant/helpers/frame.py", line 132, in get_integration_frame
  ..   hb:menu_saves| sampler rc=0:
  ..   hb:menu_saves| Thread 12615
  ..   hb:menu_saves|     _PollLikeSelector.select (<home>/.local/share/uv/python/cpython-3.14.2-linux-x86_64-gnu/lib/python3.14/selectors.py:398)
  ..   hb:menu_saves|     Popen._communicate (<home>/.local/share/uv/python/cpython-3.14.2-linux-x86_64-gnu/lib/python3.14/subprocess.py:2152)
  ..   hb:menu_saves|     Popen.communicate (<home>/.local/share/uv/python/cpython-3.14.2-linux-x86_64-gnu/lib/python3.14/subprocess.py:1220)
  ..   hb:menu_saves|     run (<home>/.local/share/uv/python/cpython-3.14.2-linux-x86_64-gnu/lib/python3.14/subprocess.py:556)
  ..   hb:menu_saves|     LoopHeartbeat.dump (/opt/hpo/nightly_ha.py:2206)
  ..   hb:menu_saves|     LoopHeartbeat._watch (/opt/hpo/nightly_ha.py:2191)
  ..   hb:menu_saves| Thread 12559
  ..   hb:menu_saves| Thread 12560
  ..   hb:menu_saves|     _ChannelShutdownManager._run_safe_shutdown_loop (<home>/hpo-ha-3142/lib/python3.14/site-packages/pycares/__init__.py:445)
  ..   hb:menu_saves| Thread 12545
  ..   hb:menu_saves|     _worker (<home>/.local/share/uv/python/cpython-3.14.2-linux-x86_64-gnu/lib/python3.14/concurrent/futures/thread.py:116)
  ..   hb:menu_saves|     Thread.run (<home>/.local/share/uv/python/cpython-3.14.2-linux-x86_64-gnu/lib/python3.14/threading.py:1024)
  ..   hb:menu_saves| Thread 12544
  ..   hb:menu_saves|     _worker (<home>/.local/share/uv/python/cpython-3.14.2-linux-x86_64-gnu/lib/python3.14/concurrent/futures/thread.py:116)
  ..   hb:menu_saves|     Thread.run (<home>/.local/share/uv/python/cpython-3.14.2-linux-x86_64-gnu/lib/python3.14/threading.py:1024)
  ..   hb:menu_saves| Thread 12543
  ..   hb:menu_saves|     _worker (<home>/.local/share/uv/python/cpython-3.14.2-linux-x86_64-gnu/lib/python3.14/concurrent/futures/thread.py:116)
  ..   hb:menu_saves|     Thread.run (<home>/.local/share/uv/python/cpython-3.14.2-linux-x86_64-gnu/lib/python3.14/threading.py:1024)
  ..   hb:menu_saves| Thread 12542
  ..   hb:menu_saves|     _worker (<home>/.local/share/uv/python/cpython-3.14.2-linux-x86_64-gnu/lib/python3.14/concurrent/futures/thread.py:116)
  ..   hb:menu_saves|     Thread.run (<home>/.local/share/uv/python/cpython-3.14.2-linux-x86_64-gnu/lib/python3.14/threading.py:1024)
  ..   hb:menu_saves| Thread 12540
  ..   hb:menu_saves|     _worker (<home>/.local/share/uv/python/cpython-3.14.2-linux-x86_64-gnu/lib/python3.14/concurrent/futures/thread.py:116)
  ..   hb:menu_saves|     Thread.run (<home>/.local/share/uv/python/cpython-3.14.2-linux-x86_64-gnu/lib/python3.14/threading.py:1024)
  ..   hb:menu_saves| Thread 12539
  ..   hb:menu_saves|     _worker (<home>/.local/share/uv/python/cpython-3.14.2-linux-x86_64-gnu/lib/python3.14/concurrent/futures/thread.py:116)
  ..   hb:menu_saves|     Thread.run (<home>/.local/share/uv/python/cpython-3.14.2-linux-x86_64-gnu/lib/python3.14/threading.py:1024)
  ..   hb:menu_saves| Thread 12538
  ..   hb:menu_saves|     _worker (<home>/.local/share/uv/python/cpython-3.14.2-linux-x86_64-gnu/lib/python3.14/concurrent/futures/thread.py:116)
  ..   hb:menu_saves|     Thread.run (<home>/.local/share/uv/python/cpython-3.14.2-linux-x86_64-gnu/lib/python3.14/threading.py:1024)
  ..   hb:menu_saves| Thread 12537
  ..   hb:menu_saves|     _worker (<home>/.local/share/uv/python/cpython-3.14.2-linux-x86_64-gnu/lib/python3.14/concurrent/futures/thread.py:116)
  ..   hb:menu_saves|     Thread.run (<home>/.local/share/uv/python/cpython-3.14.2-linux-x86_64-gnu/lib/python3.14/threading.py:1024)
  ..   hb:menu_saves| Thread 12536
  ok   hb:menu_saves  [max gap 504.7 ms over 3083 tick(s), bound 1000 ms; 3 dump(s); reloaded=True (want True)]
<<<nightly-ha-json>>>{"shape:package_at_config_path": [true, "/config/custom_components/heatpump_optimizer is not an integration"], "shape:no_tests_sibling": [true, "a tests/ sibling puts _worker_env on the branch no install takes"], "shape:inherited_pythonpath_cannot_mask": [true, "inherited PYTHONPATH already resolves custom_components: []"], "contract:real_provider": [true, "exit 0; features filter naming ai_task is refused exactly where the module cannot be imported\n\nprobes written to /tmp/ha-contract-40p_l7hl/real.json\n\nALL 80 contracts PASSED\n\n=== #590 NumberSelector / advanced convention ===\n  ok   walker refuses a NumberSelector built outside _number\n  ok   walker accepts _number and _widen_to_fit\n  ok   walker refuses _number that omits mode\n  ok   walker refuses description={advanced: True}\n\nALL 4 convention checks PASSED\nError fetching contract data: source refused\nError fetching contract data: down\nAuthentication failed while fetching contract data: token refused"], "contract:stub_provider": [true, "exit 0; ator.REQUEST_REFRESH_DEFAULT_COOLDOWN\n       holder     homeassistant.util.dt.freeze\n\nprobes written to /tmp/ha-contract-40p_l7hl/stub.json\n\nALL 129 contracts PASSED\n\n=== #590 NumberSelector / advanced convention ===\n  ok   walker refuses a NumberSelector built outside _number\n  ok   walker accepts _number and _widen_to_fit\n  ok   walker refuses _number that omits mode\n  ok   walker refuses description={advanced: True}\n\nALL 4 convention checks PASSED\nError fetching contract data: source refused\nError fetching contract data: down\nAuthentication failed while fetching contract data: token refused"], "contract:probes_agree": [true, "exit 0; ity component. nightly_ha.py reaches it through the real package to resolve an entity object; no lane here needs one.\n       homeassistant.util.loop: Home Assistant's blocking-call detector. It fires TWICE on this integration at every setup and shutdown, and both warnings tell the user to file a bug here (#525) -- invisible to every lane in tests/, found only by the first green run of the real-Home-Assistant lane. Covered by nightly_ha.py's log:no_new_blocking_call, which pins the two known offenders and fails on a third.\n       real provider reported 21 probes\n\nALL 22 probe comparisons PASSED"], "ha:home_assistant_is_real": [true, "bootstrap returned None"], "ha:core_running": [true, "core state is RUNNING"], "entry:loaded": [true, "entry state is ConfigEntryState.LOADED (reason: None)"], "a6:loaded": [true, "entry loaded after corrupt stores"], "a6:list": [true, "corrupt payload dropped"], "a6:string": [true, "corrupt payload dropped"], "a6:number": [true, "corrupt payload dropped"], "a12:migrates": [true, "after=7 expected=7"], "a13:currency": [true, "coordinator='EUR' instance='EUR'"], "entities:registered": [true, "55 enabled entities across ['binary_sensor', 'button', 'climate', 'datetime', 'sensor', 'switch']"], "entities:coordinator_healthy": [true, "last_update_success is False: every entity is unavailable at once"], "entities:none_unavailable_by_coordinator": [true, "0 unavailable without gating themselves: []"], "a3:roster": [true, "84 registered, 84 in the committed collect() roster; missing=[]; extra=[]"], "a3:orjson": [true, "0 failed HA json_bytes"], "a3:finite": [true, "0 non-finite"], "a3:device_class_state_class": [true, "0 forbidden pair(s)"], "a10:no_credential": [true, "no demanded token in payload"], "a10:no_precise_location": [true, "0 coordinate(s) beyond 2 dp"], "a16:debug_inline": [true, "the download 8063642B against the 8388608B cap; 63357 row(s) inline"], "a16:debug_capped": [true, "bundle 9338688B against the 8388608B cap; the download 37954B"], "plan:optimization_result": [true, "no solve completed; solve_failures=0"], "plan:last_optimization_published": [true, "the payload's last_optimization is the repair notice's em-dash"], "plan:current_action_published": [true, "current_action={'power': 0.0, 'setpoint': 19.0, 'mode': 'off', 'price': 1.2, 'power_normalized': 0.0, 'heat_pump_on': False, 'displace_value': -3.3, 'space_reason': 'idle_dearer', 'dhw_reason': None, 'why_now': {'t': '2026-12-25T06:45:00+01:00', 'drivers': [{'code': 'price_rank', 'direction': 'idle', 'weight': -57.9}, {'code': 'forecast', 'direction': 'idle', 'weight': -30.4}, {'code': 'comfort_floor', 'direction': 'idle', 'weight': -11.7}, {'code': 'mold_guard', 'direction': 'neutral', 'weight': 0.0}, {'code': 'away', 'direction': 'neutral', 'weight': 0.0}]}, 'upper_setpoint': 19.0, 'lower_setpoint': 19.0, 'solar_gain_kw': 0.0, 'stored_kw_th': -3.0761081768573604, 'comfort_kw': -0.037727786865234335, 'steady_cop': 2.8000000000000003, 'baseline_kw': 1.0233088101380756, 'solar_reduction_factor': np.float64(1.0), 'wind_anticipation_factor': 1.02, 'pre_heat_urgency': np.float64(0.07)}"], "plan:setpoints_non_empty": [true, "96 setpoints in the plan"], "plan:no_solve_repair": [true, "solve-route repairs raised: []; everything raised: ['lower_floor_modelled']"], "a4:bridged": [true, "bridged: last_update_success=True, price_feed_stale raised, 52 entities available"], "a4:ended_refused": [true, "bridged: last_update_success=True, price_feed_stale raised, 52 entities available"], "a4:failed": [true, "last_update_success=False"], "a4:unavailable": [true, "55 unavailable"], "a4:buttons": [true, "6 button(s) unavailable"], "a4:no_stale": [true, "52 pre-break value(s) gone"], "a4:recovered": [true, "recovered 52 after last_update_success=True"], "a5:pages_ok": [true, "39 step(s) save-or-menu"], "a5:byte_unchanged": [true, "6102B identical"], "a5:service_examples": [true, "10 example(s) accepted"], "a5:service_bounds": [true, "98 bound(s) accepted"], "a9:reload_loaded": [true, "5 of 5 reload(s) loaded (need 5)"], "a9:roster_unchanged": [true, "84 id(s) unchanged"], "a9:no_growth": [true, "ceiling tasks=1 listeners=93 stop=57; max t/l/s=1/93/57"], "a11:invalid": [true, "service raised"], "a11:no_entry": [true, "service raised"], "a11:run_failed": [true, "service raised"], "a8:already_configured": [true, "duplicate setup aborted as 'already_configured'"], "a8:register_once": [true, "18 registered after two entries; catalog 18; extra=[]; missing=[]"], "a8:deregister": [true, "18 registered after unload; catalog 18; extra=[]; missing=[]"], "a3:no_constructor_defaults": [true, "0 constructor default(s) published as available"], "hb:positive_control": [true, "a 600 ms spin read as 600.5 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)"], "hb:untouched_exit": [true, "max gap 11.9 ms over 2614 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want False)"], "hb:changed_save": [true, "max gap 421.4 ms over 3517 tick(s), bound 1000 ms; 1 dump(s); reloaded=True (want True)"], "hb:menu_saves": [true, "max gap 504.7 ms over 3083 tick(s), bound 1000 ms; 3 dump(s); reloaded=True (want True)"]}

0001_dhw_profile: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:26.704+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_dhw_draws: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:26.704+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_dhw_legionella: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:26.704+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_thermal_learning: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:26.706+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_price_model: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:26.707+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_accuracy: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:26.707+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_energy: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:26.707+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_ledger: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:26.707+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_snapshots: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:26.707+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_manual_plan: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:26.707+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_duty_switch: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:26.708+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_away: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:26.710+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_boost: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:26.712+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_slab_state: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:26.713+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.learner_progress] No house heat loss sample this cycle: frozen (unavailable:indoor_temp_entity) (the open counter span is spoiled)
2026-12-25 06:58:26.724+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.coordinator] Fetched 72 price entries
2026-12-25 06:58:26.725+01:00 WARNING (MainThread) [custom_components.heatpump_optimizer.coordinator] Empty forecast returned for weather.ci_weather. Plans continue on the last forecast, marked stale.
2026-12-25 06:58:26.728+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.coordinator] First refresh completed without a solve; the real solve follows in the background
2026-12-25 06:58:26.732+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.coordinator] Finished fetching heatpump_optimizer data in 0.024 seconds (success: True)
2026-12-25 06:58:26.732+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_off_restore: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:26.737+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_notifier: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:26.742+01:00 INFO (MainThread) [custom_components.heatpump_optimizer.frontend] Registered Heat Pump Optimizer card resource: /heatpump_optimizer_static/heatpump-optimizer-card.js?v=11.0.9
2026-12-25 06:58:26.789+01:00 WARNING (MainThread) [homeassistant.helpers.frame] Detected that custom integration 'heatpump_optimizer' calls `DeviceInfo.keys()` or unpacks it; use `as_dict()` instead, which is deprecated as device infos are dataclasses at custom_components/heatpump_optimizer/coordinator.py, line 4010: return DeviceInfo(. This will stop working in Home Assistant 2027.12.0, please create a bug report at https://github.com/tvofi/heatpump_optimizer/issues
2026-12-25 06:58:27.214+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.learner_progress] No house heat loss sample this cycle: frozen (unavailable:indoor_temp_entity) (the open counter span is spoiled)
2026-12-25 06:58:27.234+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.coordinator] Fetched 72 price entries
2026-12-25 06:58:27.235+01:00 INFO (MainThread) [custom_components.heatpump_optimizer.coordinator] Weather forecast recovered after 1 failed cycle(s)
2026-12-25 06:58:27.235+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.coordinator] Fetched 48 weather forecast entries (full 24h+ trajectory: temp, wind, rain, solar)
2026-12-25 06:58:27.236+01:00 INFO (MainThread) [custom_components.heatpump_optimizer.coordinator] Running heat pump optimization (predictive MPC)
2026-12-25 06:58:27.242+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.coordinator] Forecast data: 96 steps (96 from published prices), wind range=0.8-0.8 m/s, precip range=0.0-0.0 mm/h, solar range=0-0 W/m²
2026-12-25 06:58:31.490+01:00 INFO (MainThread) [custom_components.heatpump_optimizer.coordinator] Optimization complete: savings=46.903215149808894%, cost=12.66, status=optimal, dhw_enabled=True, starts=6, peak=3.7 kW
2026-12-25 06:58:31.533+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.coordinator] Finished fetching heatpump_optimizer data in 4.320 seconds (success: True)
2026-12-25 06:58:31.539+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.coordinator] Debouncer lock is already acquired, waiting
2026-12-25 06:58:31.542+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.learner_progress] No house heat loss sample this cycle: no space interval (hot water, heater or power unread) (the open counter span is spoiled)
2026-12-25 06:58:32.881+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.coordinator] Fetched 72 price entries
2026-12-25 06:58:32.882+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.coordinator] Fetched 48 weather forecast entries (full 24h+ trajectory: temp, wind, rain, solar)
2026-12-25 06:58:32.900+01:00 INFO (MainThread) [custom_components.heatpump_optimizer.coordinator] Running heat pump optimization (predictive MPC)
2026-12-25 06:58:32.906+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.coordinator] Forecast data: 96 steps (96 from published prices), wind range=0.8-0.8 m/s, precip range=0.0-0.0 mm/h, solar range=0-0 W/m²
2026-12-25 06:58:36.059+01:00 INFO (MainThread) [custom_components.heatpump_optimizer.coordinator] Optimization complete: savings=43.86304657512551%, cost=14.20, status=optimal, dhw_enabled=True, starts=7, peak=3.9 kW
2026-12-25 06:58:36.084+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.coordinator] Finished fetching heatpump_optimizer data in 4.544 seconds (success: False)
2026-12-25 06:58:36.092+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_dhw_profile: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:36.092+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_dhw_draws: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:36.092+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_ledger: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:36.102+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_manual_plan: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:36.102+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_duty_switch: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:36.104+01:00 INFO (MainThread) [custom_components.heatpump_optimizer.coordinator] Loaded learned buffer_cooling_rate 0.396 (0 samples)
2026-12-25 06:58:36.104+01:00 INFO (MainThread) [custom_components.heatpump_optimizer.coordinator] Loaded learned house_heat_loss_scale 1.000 (0 samples)
2026-12-25 06:58:36.104+01:00 INFO (MainThread) [custom_components.heatpump_optimizer.coordinator] Loaded learned lower_floor_loss_ratio 1.000 (0 samples)
2026-12-25 06:58:36.104+01:00 INFO (MainThread) [custom_components.heatpump_optimizer.coordinator] Loaded learned cop_scale 1.000 (0 samples)
2026-12-25 06:58:36.106+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_boost: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:36.107+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.coordinator] First refresh republishes the pre-reload plan; the real solve follows in the background
2026-12-25 06:58:36.107+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.coordinator] Finished fetching heatpump_optimizer data in 0.014 seconds (success: True)
2026-12-25 06:58:36.531+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.learner_progress] No house heat loss sample this cycle: no space interval (hot water, heater or power unread) (the open counter span is spoiled)
2026-12-25 06:58:36.540+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.coordinator] Fetched 72 price entries
2026-12-25 06:58:36.541+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.coordinator] Fetched 48 weather forecast entries (full 24h+ trajectory: temp, wind, rain, solar)
2026-12-25 06:58:36.542+01:00 INFO (MainThread) [custom_components.heatpump_optimizer.coordinator] Running heat pump optimization (predictive MPC)
2026-12-25 06:58:36.549+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.coordinator] Forecast data: 96 steps (96 from published prices), wind range=0.8-0.8 m/s, precip range=0.0-0.0 mm/h, solar range=0-0 W/m²
2026-12-25 06:58:40.186+01:00 INFO (MainThread) [custom_components.heatpump_optimizer.coordinator] Optimization complete: savings=44.09824276290985%, cost=14.55, status=optimal, dhw_enabled=True, starts=8, peak=3.9 kW
2026-12-25 06:58:40.232+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.coordinator] Finished fetching heatpump_optimizer data in 3.704 seconds (success: True)
2026-12-25 06:58:40.592+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer] Options saved without changes for 01JHPA9NGHTHACNTNR00000001; skipping reload
2026-12-25 06:58:40.595+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer] Options saved without changes for 01JHPA9NGHTHACNTNR00000001; skipping reload
2026-12-25 06:58:40.601+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_dhw_profile: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:40.601+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_dhw_draws: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:40.602+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_ledger: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:40.607+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_manual_plan: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:40.607+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_duty_switch: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:40.608+01:00 INFO (MainThread) [custom_components.heatpump_optimizer.coordinator] Loaded learned buffer_cooling_rate 0.396 (0 samples)
2026-12-25 06:58:40.608+01:00 INFO (MainThread) [custom_components.heatpump_optimizer.coordinator] Loaded learned house_heat_loss_scale 1.000 (0 samples)
2026-12-25 06:58:40.608+01:00 INFO (MainThread) [custom_components.heatpump_optimizer.coordinator] Loaded learned lower_floor_loss_ratio 1.000 (0 samples)
2026-12-25 06:58:40.608+01:00 INFO (MainThread) [custom_components.heatpump_optimizer.coordinator] Loaded learned cop_scale 1.000 (0 samples)
2026-12-25 06:58:40.610+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_boost: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:40.613+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.coordinator] First refresh republishes the pre-reload plan; the real solve follows in the background
2026-12-25 06:58:40.613+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.coordinator] Finished fetching heatpump_optimizer data in 0.010 seconds (success: True)
2026-12-25 06:58:41.122+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.learner_progress] No house heat loss sample this cycle: no space interval (hot water, heater or power unread) (the open counter span is spoiled)
2026-12-25 06:58:41.128+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.coordinator] Finished fetching heatpump_optimizer data in 0.009 seconds (success: False)
2026-12-25 06:58:41.134+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_dhw_profile: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:41.134+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_dhw_draws: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:41.135+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_ledger: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:41.137+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_manual_plan: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:41.137+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_duty_switch: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:41.139+01:00 INFO (MainThread) [custom_components.heatpump_optimizer.coordinator] Loaded learned buffer_cooling_rate 0.396 (0 samples)
2026-12-25 06:58:41.140+01:00 INFO (MainThread) [custom_components.heatpump_optimizer.coordinator] Loaded learned house_heat_loss_scale 1.000 (0 samples)
2026-12-25 06:58:41.140+01:00 INFO (MainThread) [custom_components.heatpump_optimizer.coordinator] Loaded learned lower_floor_loss_ratio 1.000 (0 samples)
2026-12-25 06:58:41.140+01:00 INFO (MainThread) [custom_components.heatpump_optimizer.coordinator] Loaded learned cop_scale 1.000 (0 samples)
2026-12-25 06:58:41.146+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_boost: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:41.146+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.coordinator] First refresh republishes the pre-reload plan; the real solve follows in the background
2026-12-25 06:58:41.146+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.coordinator] Finished fetching heatpump_optimizer data in 0.011 seconds (success: True)
2026-12-25 06:58:41.602+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.learner_progress] No house heat loss sample this cycle: no space interval (hot water, heater or power unread) (the open counter span is spoiled)
2026-12-25 06:58:41.608+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.coordinator] Finished fetching heatpump_optimizer data in 0.010 seconds (success: False)
2026-12-25 06:58:41.615+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_dhw_profile: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:41.615+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_dhw_draws: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:41.616+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_ledger: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:41.618+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_manual_plan: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:41.618+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_duty_switch: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:41.620+01:00 INFO (MainThread) [custom_components.heatpump_optimizer.coordinator] Loaded learned buffer_cooling_rate 0.396 (0 samples)
2026-12-25 06:58:41.620+01:00 INFO (MainThread) [custom_components.heatpump_optimizer.coordinator] Loaded learned house_heat_loss_scale 1.000 (0 samples)
2026-12-25 06:58:41.620+01:00 INFO (MainThread) [custom_components.heatpump_optimizer.coordinator] Loaded learned lower_floor_loss_ratio 1.000 (0 samples)
2026-12-25 06:58:41.620+01:00 INFO (MainThread) [custom_components.heatpump_optimizer.coordinator] Loaded learned cop_scale 1.000 (0 samples)
2026-12-25 06:58:41.630+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.store] heatpump_optimizer_01JHPA9NGHTHACNTNR00000001_boost: 1 stored field(s) off their declared domain: ['']
2026-12-25 06:58:41.630+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.coordinator] First refresh republishes the pre-reload plan; the real solve follows in the background
2026-12-25 06:58:41.630+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.coordinator] Finished fetching heatpump_optimizer data in 0.014 seconds (success: True)
2026-12-25 06:58:42.067+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.learner_progress] No house heat loss sample this cycle: no space interval (hot water, heater or power unread) (the open counter span is spoiled)
2026-12-25 06:58:42.076+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.coordinator] Fetched 72 price entries
2026-12-25 06:58:42.076+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.coordinator] Fetched 48 weather forecast entries (full 24h+ trajectory: temp, wind, rain, solar)
2026-12-25 06:58:42.077+01:00 INFO (MainThread) [custom_components.heatpump_optimizer.coordinator] Running heat pump optimization (predictive MPC)
2026-12-25 06:58:42.084+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.coordinator] Forecast data: 96 steps (96 from published prices), wind range=0.8-0.8 m/s, precip range=0.0-0.0 mm/h, solar range=0-0 W/m²
2026-12-25 06:58:45.291+01:00 INFO (MainThread) [custom_components.heatpump_optimizer.coordinator] Optimization complete: savings=43.89704252816075%, cost=14.38, status=optimal, dhw_enabled=True, starts=6, peak=4.0 kW
2026-12-25 06:58:45.312+01:00 DEBUG (MainThread) [custom_components.heatpump_optimizer.coordinator] Finished fetching heatpump_optimizer data in 3.248 seconds (success: True)


FAILED: 1 of 67 checks: ['log:no_integration_traceback']

VERDICT: FAIL
