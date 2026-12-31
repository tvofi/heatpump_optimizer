# D16-s1-twin Complete Site Classification (`d16-writes`, 73 sites = 10 writes + 63 holds)

Baseline SHA: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
Enumerator: `python3 -I tools/audit/enumerate.py d16-writes --cells` (1022 lines = 73 sites x 14 states).

Independent scan check across `custom_components/heatpump_optimizer/*.py`:
- Total AST `.async_call` attributes: 11 (10 in `d16-writes` + `coordinator.py:4574` `"weather"."get_forecasts"`, excluded by `READ_ONLY_DOMAINS`).
- Total AST `log_held` calls: 63 (all 63 in `d16-writes`).
- No `log_held` import aliases, no `getattr(..., "async_call")`, no `call_service`, no `states.async_set`, no `services = ...` variable aliasing.
- Other outbound I/O checked: `notifier.py:316` (`bus.async_fire` notification event), `config_flow.py:438` & `price_model.py:1013` (`session.post` Tibber GraphQL read-only price query). None command an actuator.

## Write Sites (10)

| site | domain | classification | oracle / note |
|---|---|---|---|
| `assistant_flow.py:141 async_answer_from_ai_task` | `?` (`ai_task`) | non-actuator | Calls `ai_task.generate_data` (`return_response=True`) for setup suggestion; commands no pump entity (`READ_ONLY_DOMAINS` in `enumerate.py` omits `"ai_task"`). |
| `circulation.py:93 _send` | `homeassistant` | actuator write | `turn_on`/`turn_off` for space/DHW circulation pumps; guarded by `delivers_to` and `off_restore.async_arm`; returns `None` on `unavailable`/`unknown`. **Finding `D16-s1-79`** (`pump_schedule.space_pump_follows` turns on space pump on warm `dhw-only` step). |
| `coordinator.py:2488 _disinfection_switch` | `?` (`homeassistant`) | actuator write (callback ref) | Passes `hass.services.async_call` to `DisinfectionSwitch._service`; actually invoked at `disinfection.py:297` (`homeassistant.turn_on`/`turn_off`). Guarded by `_flag_now(...) is None`. |
| `coordinator.py:7755 HeatPumpOptimizerCoordinator._command_frequency` | `number` | actuator write | `number.set_value` for compressor frequency Hz (coroutine returned by lambda, awaited at `freq_control.py:390`); guarded by `delivers_to`, `step_bounds`, `on_entity_grid`, `MODE_OFF`/`_plan_let_go`/`fault_hold`. |
| `heat_curve.py:287 publish_ecl110_topics` | `mqtt` | actuator write | `mqtt.publish` to ECL110 `/set` topic with integer displace, `qos`, `retain`. |
| `heat_curve.py:310 publish_ecl110_topics` | `mqtt` | actuator write | `mqtt.publish` to ECL110 legacy JSON command topic. |
| `inputs.py:856 write_setpoint` | `?` (`climate`/`number`/`input_number`/`water_heater`) | actuator write (shared sink) | Shared set-point sink used by `pump_arbiter._write`, `heat_curve._send`, `coordinator._valve_write_problem`, `off_restore`. **Finding `D16-s1-75`** (crossed step bounds emit below `min`). |
| `pump_arbiter.py:1497 _write` | `?` (`select`/`input_select`/`switch`/`input_boolean`/`number`/`input_number`) | actuator write | Writes mode select, silent switch, GCHV night registers. **Findings `D16-s1-72`, `D16-s1-73`, `D16-s1-74`, `D16-s1-75`**. Also known open `D16-s1-02`, `D16-s1-03`. |
| `pump_arbiter.py:1899 _send_supply` | `?` (`switch`/`input_boolean`/`climate`) | actuator write | Routed via `on_off_service(entity_id, on)` from `switch_supply`. **Finding `D16-s1-71`** (missing `delivers_to` check; records unmade write in `duty_ledger`). |
| `pump_mode.py:384 write_mode` | `?` (`select`/`input_select`) | actuator write | Called by `supply_hold.return_heating`. **Finding `D16-s1-71`** (missing `delivers_to` check; returns `True` on `unavailable`; masked by caller). |

## Hold Sites (`log_held`, 63)

### Gates no actuator write (23)
| site | reason |
|---|---|
| `coordinator.py:1506 _await_off_loop` | gates no write: logs off-loop executor failure |
| `coordinator.py:1513 _await_off_loop` | gates no write: clears off-loop executor failure |
| `coordinator.py:1648 _await_optimize` | gates no write: logs process worker timeout |
| `coordinator.py:1669 _await_optimize` | gates no write: clears process worker timeout |
| `coordinator.py:4155 _solve_landed` | gates no write: clears solve failure latch |
| `coordinator.py:4678 _solar_location` | gates no write: logs malformed solar location |
| `coordinator.py:4694 _fetch_solar_forecast` | gates no write: logs missing solar coordinate |
| `coordinator.py:4743 _price_series` | gates no write: logs empty price series |
| `coordinator.py:4759 _price_series` | gates no write: logs uncovered price horizon |
| `coordinator.py:4801 _weather_series` | gates no write: logs missing weather forecast |
| `coordinator.py:548 _note_solve_failure` | gates no write: logs optimization failure |
| `inputs.py:1272 InputReader._age_gate` | gates no write: logs future-stamped sensor reading |
| `log_latch.py:124 async_call_held` | gates no write: generic async call error latch (learner/replay) |
| `log_latch.py:126 async_call_held` | gates no write: clears generic async call error latch |
| `price_model.py:1086 pull_prices` | gates no write: clears implausible price rows latch |
| `price_model.py:805 _keep_plausible_rows` | gates no write: logs implausible price rows |
| `pv_forecast.py:254 read_forecast` | gates no write: logs PV forecast issue |
| `store.py:301 save_held` | gates no write: logs store persist failure |
| `store.py:303 save_held` | gates no write: clears store persist failure |
| `store.py:401 QuarantiningStore.async_load` | gates no write: clears store load latch |
| `store.py:416 QuarantiningStore.async_load` | gates no write: logs unreadable store load |
| `store.py:475 QuarantiningStore._surface_version` | gates no write: logs store version reset |
| `store.py:509 QuarantiningStore.async_save` | gates no write: logs refused save of unreadable store |

(Exact count of `"gates no write"` rows above: 23.)

### Gates or records an actuator write / restore (40)
| site | role |
|---|---|
| `coordinator.py:5235 _command_valve_target` | logs flow valve target needing two-zone |
| `coordinator.py:5247 _command_valve_target` | logs valve write problem |
| `coordinator.py:7760 _command_frequency` | logs compressor frequency write error |
| `coordinator.py:7762 _command_frequency` | clears compressor frequency write error |
| `disinfection.py:232 DisinfectionSwitch.release` | clears disinfection write latch when observed off |
| `disinfection.py:242 DisinfectionSwitch.release` | clears disinfection write latch when moved to `lost` |
| `disinfection.py:303 DisinfectionSwitch._write` | logs disinfection switch write exception |
| `disinfection.py:308 DisinfectionSwitch._write` | logs disinfection switch failed read-back |
| `disinfection.py:315 DisinfectionSwitch._write` | clears disinfection switch write latch on read-back match |
| `heat_curve.py:300 publish_ecl110_topics` | logs ECL110 `/set` MQTT publish error |
| `heat_curve.py:303 publish_ecl110_topics` | clears ECL110 `/set` MQTT publish error |
| `heat_curve.py:323 publish_ecl110_topics` | logs ECL110 legacy MQTT publish error |
| `heat_curve.py:326 publish_ecl110_topics` | clears ECL110 legacy MQTT publish error |
| `heat_curve.py:451 write_displace` | logs invalid/unavailable offset entity (skips write) |
| `heat_curve.py:453 write_displace` | clears invalid/unavailable offset entity latch |
| `heat_curve.py:454 write_displace` | logs offset entity range saturation |
| `heat_curve.py:461 write_displace` | logs offset entity not held after rewrite |
| `heat_curve.py:469 write_displace` | logs offset entity 24 h write cap (refuses write) |
| `heat_curve.py:496 _send` | logs heat-curve entity write error |
| `heat_curve.py:498 _send` | clears heat-curve entity write error |
| `heat_curve.py:603 write_persistent` | logs invalid/unavailable persistent entity (skips write) |
| `heat_curve.py:630 write_persistent` | logs persistent entity range saturation |
| `heat_curve.py:646 _write_persistent_target` | clears persistent entity not-held latch (W1) |
| `heat_curve.py:653 _write_persistent_target` | logs persistent entity not-held latch (W3) |
| `off_restore.py:330 _armed_of` | logs unusable stored restore value |
| `off_restore.py:516 _captured` | logs unreadable baseline for off-restore |
| `off_restore.py:563 _land` | logs failed off-restore write |
| `off_restore.py:704 _restore_key` | logs failed release key |
| `off_restore.py:707 _restore_key` | clears failed release key |
| `off_restore.py:796 _run_before_stop` | logs failed before-stop hook |
| `off_restore.py:801 _run_before_stop` | logs before-stop hook timeout |
| `pump_arbiter.py:1501 _write` | logs failed arbiter slot write |
| `pump_arbiter.py:1503 _write` | clears failed arbiter slot write |
| `pump_arbiter.py:1913 switch_supply` | clears supply switch write error (BUG: runs on `unavailable`, `D16-s1-71`) |
| `pump_arbiter.py:1917 switch_supply` | logs supply switch write error |
| `pump_arbiter.py:521 _space_limit_c` | logs dropped space high limit |
| `pump_arbiter.py:537 _space_target` | clears misdeclared indoor-vs-flow latch |
| `pump_arbiter.py:547 _space_target` | logs misdeclared indoor-vs-flow entity (skips write) |
| `pump_mode.py:387 write_mode` | logs failed mode write |
| `pump_mode.py:389 write_mode` | clears failed mode write (BUG: runs on `unavailable`, `D16-s1-71`) |

Check sum: 10 writes + 23 non-write holds + 40 write-gating holds = 73 sites (x 14 states = 1022 cells).
