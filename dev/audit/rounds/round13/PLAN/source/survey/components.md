# Component view at HEAD 080843615d9 (read-only; drawn from the code, not from an earlier view)

Measured with one `ast` parse: 160 Python modules, 107,800 lines; 0 import cycles (function-scope imports counted, `TYPE_CHECKING` not); 108 modules import nothing of Home Assistant. The card is one JS file, 24,129 lines, outside the import graph.
Largest: coordinator 8,210, optimizer 6,218, config_flow 4,054, thermal_model 3,689, sensor 3,081, sysid 2,859, pump_arbiter 2,344, const 2,136, dhw_planner 2,073.
Hub: class `HeatPumpOptimizerCoordinator` is coordinator.py:2701-8138, 99 attributes assigned on `self`, 122 module functions beside it (1,803 lines). It imports 96 of the 160 modules; 9 import it at run time (6 platforms, services, diagnostics, config_flow lazily).
Most imported: const 120, drift 67, payload 51, thermal_model 50, entry_config 46, inputs 32.

## 1. Owning seams (18; every module once, checked by script)
"Calls" = run-time imports into that seam, counted as module pairs, settings left out; the three to six largest.

| # | seam (lines) | modules | the one concern | public calls most used from outside | calls |
|---|---|---|---|---|---|
| 1 | settings (4,989) | const payload entry_config drift plan_step currency batchmath schema_lib | the words, units, time and parsed settings all others share | `EntryConfig.from_mapping`, `finite_float`, `utc_elapsed_seconds`, `plan_step_start`, payload TypedDicts | physics 2 (wrong way) |
| 2 | physics (8,986) | thermal_model zone_physics zone_groups valve_store mixing_valve emitters presets cop_law flow_lift | how house, stores and pump move one step | `ThermalParameters.from_config`, `ThermalModel.simulate_step`, `probe_install`, `power_for_heat_kw`, `is_throttling` | money 1, readings 1, hot-water 1 (all wrong way) |
| 3 | money (7,321) | price_model grid_fee tariff ledger heat_price wood_fuel pv pv_forecast scenario_savings scenario_offer | what a kWh costs and what was saved | `price_feed`, `CapacityTariff`, `MonthlyLedger`, `heat_prices`, `wood_furnace_on` | physics 4, services 4, readings 3, hot-water 2 |
| 4 | readings (6,895) | inputs pump_signals pump_mode running_signal cycle_draw heat_energy flow_meter rooms room_source open_meteo external_heat | what a sensor says now, its age and its trust | `InputReader.read`, `read_setpoint`, `write_setpoint_c`, `capability`, `RoomReading` | physics 7, services 2, solver 1, setup 1, pump-duty 1 |
| 5 | hot water (6,895) | dhw_planner dhw_charges dhw_start dhw_schedule dhw_draws dhw_learning legionella legionella_notices running_cycle disinfection setpoint_check | when the tank is charged, for use and for hygiene | `DhwPlanner`, `parse_windows`, `windows_in_force`, `LegionellaGuard`, `DhwProfileLearner` | physics 8, services 6, overrides 4, readings 4, pump-duty 3 |
| 6 | solver (8,531) | optimizer zone_solver comfort_floor duty_legs runs lockstep fd_gradient | the cheapest plan inside given limits | `HeatPumpOptimizer.optimize`, `SolveInputs`, `SolveLimits`, `zone_configs`, `solve_floor` | physics 8, money 5, plan-form 4, hot-water 3 |
| 7 | solve run (2,580) | solve_pipeline solve_record solve_gate work worker_pipe process_worker whatif price_tiles fuse_advisor tank_memory | when a solve runs, on which inputs, within which budget | `SolvePipeline.run_solve`, `gate_for`, `SolveRecord`, `whatif.scratch_copies`, `TankMemory` | physics 5, money 2, solver 2 |
| 8 | plan form (2,093) | published_plan plan_slots plan_rows plan_breach slot_drivers narrative diagnosis driving_grade battery | what one finished plan says to a person | `solved_payload`, `plan_slots`, `horizon_of`, `breach_of` | physics 7, money 2, solver 2 |
| 9 | house learning (8,980) | thermal_learning fabric_learning emitter_learning zone_learning curve_learning comfort_learning learning_freeze learner_progress slab_seed slab_keep sysid room_history room_record snapshots | house figures from measured intervals, and when not to learn | `ThermalLearning`, `learning_freeze` facts and verdict, `SystemIdentification`, `SnapshotRing` | physics 24, readings 11, pump-behaviour 4, services 4 |
| 10 | pump behaviour (5,483) | draw_range approach accuracy duty_switch dhw_approach defrost wear | how this pump really draws, starts, switches and defrosts | `DrawRange`, `SolveBand`, `AccuracyTracker`, `duty_switch.record_for`, `DefrostWindow` | physics 4, readings 4, solver 3 |
| 11 | pump duty (4,989) | pump_arbiter arbiter_record pump_slots duty_ledger flow_anchor flow_limit supply_hold early_cutoff frost_hold fault_hold power_guard freq_control | which duty the pump serves now, and every write to the pump | `pump_arbiter.state_for`, `fault_hold.held`, `early_cutoff.arm`, `freq_control.resolve_reading` | readings 10, services 7, overrides 6, solver 4, aux 3 |
| 12 | other writes and giving back (2,851) | off_restore number_restore heat_curve circulation pump_schedule hybrid_source | everything written that is not the pump's duty, and its return at off or unload | `off_restore.async_cycle`, `.guarded`, `heat_curve.commanded`, `circulation.command`, `hybrid_source.flags_of` | readings 8, physics 5, services 4, pump-duty 3, money 3 |
| 13 | overrides (3,535) | boost away manual_plan quiet_windows silent_mode | what the user asks for a limited time | `boost.held_for`, `set_channel`, `AwayState`, `ManualOverride.channel_pins`, `compose_with_silent` | physics 4, hot-water 4, readings 3, services 3 |
| 14 | install services (1,954) | store store_schema issues log_latch entry_tasks | keep, notify, log and end work for one entry | `QuarantiningStore`, `save_held`, `admitted`, `set_issue`/`clear_issue`, `log_held`, `EntryTasks` | learners 4, money 3, solve-run 3, pump-duty 2 (schema domains) |
| 15 | evidence (3,236) | debugger replay_doc issued_forecasts fault_log diagnostics | what the install can show about its past | `collector_for`, `listener_for`, `redacted` | pump-duty 6, services 4, pump-behaviour 3 |
| 16 | setup (12,308) | config_flow zone_flow zone_answers quick_setup assistant assistant_flow settings_index setup_page setup_slots setup_check setup_history topology process_plant device_prefill modbus_prefill name_match prefill_offer comfort_band | getting the settings right, and the picture of the plant | `option_range`, `describe_setup`, `comfort_band.violations`, `night_mode_write_ids` | physics 28, readings 12, money 9, aux 4 |
| 17 | surface (7,496) | entity sensor binary_sensor switch button climate datetime services frontend notifier repairs | the forms Home Assistant shows and calls | none should be called from below | setup 9, hub 7, overrides 7, physics 7, money 6 |
| 18 | hub (8,678) | coordinator `__init__` | one cycle's order: read, learn, solve, act, publish | `async_simulate`, `async_run_optimization`, `arbiter_inputs`, `data`, `effective_config`, `thermal_params` | 16 of the other 17 |

## 2. Calls that go the wrong way
No hub private is written from another module by name, and the only foreign hub write is `integration_version` (`__init__.py:312`, also coordinator.py:2895). The reach is indirect:

- **Shadow hub.** 43 `WeakKeyDictionary` registries in 33 modules hold state per coordinator or entry outside the hub (rooms.py:121/147/250, boost.py:469/471/478/921/922, circulation.py:57/79/80, hybrid_source.py:113/130, duty_switch.py:542, arbiter_record.py:245, early_cutoff.py:152 ...). The 99-attribute count cannot see them, and no one place shows what a reset or an unload must clear. Some are justified caches (dhw_charges.py:282, fd_gradient.py:18).
- **Hub private read:** diagnostics.py:444 `c._learned.emitter_diagnostics()`. The receiver is named `c`, and the ratchet row stays 0 (D7-s1-04, verified: 37 private reaches in 10 modules not priced).
- **Hub state changed by functions beside the class** in coordinator.py, same module but outside its methods: `coord._last_interval_record` :926, `_last_diagnosis` :1783, `_ctx` :1817/:1825, `_thermal_params` and `_thermal_model.params` :1986-1987, snow and frequency fields :2667-2681.
- **Settings reach up into physics:** entry_config.py:24 -> mixing_valve, :28 -> zone_groups (only for parsing).
- **Physics reaches up:** thermal_model.py:127 -> room_source (`configured`), :128 -> wood_fuel (`wood_furnace_on`), :135 -> dhw_schedule. Two of the three are yes/no questions to settings.
- **Readings reach up:** inputs.py:91 -> rooms (`RoomReading`, `usable_c`) and rooms.py:34 -> zone_solver (`zone_configs`): each reader of a sensor loads solver arithmetic. Also running_signal.py:47 -> freq_control, flow_meter.py:32 -> process_plant (setup), open_meteo.py:60 -> replay_doc.
- **Solver makes the published form:** optimizer.py:58 slot_drivers, :71 plan_slots, :72 published_plan, :155 plan_breach.
- **Live rule kept in the what-if:** coordinator.py:6498 calls `whatif.mold_floors_for` for the live plan's mold floor.
- **Hygiene and overrides reach the pump writer and the surface:** legionella.py:28 -> boost, fault_hold; legionella_notices.py:26 -> pump_arbiter; boost.py:55 -> entity (`has_hot_water`, a fact about the installation that lives in the entity base).
- **Pump duty asks setup:** pump_arbiter.py:208, pump_slots.py:18 (and quiet_windows.py:87) -> modbus_prefill (`package_prefix`, `night_mode_write_ids`).
- **Private names across modules:** `_pin_is_free` dhw_planner.py:52, optimizer.py:79 (7 uses); `_DhwPlanContext` dhw_charges.py:36 (type only), `optimizer._Horizon` zone_solver.py:36 (type only); planner methods `_ctx_temps`, `_ctx_clamp`, `_dhw_extend_temps`, `_dhw_cop_profile` at dhw_charges.py:290/446/488/497/571 and heat_price.py:125; `_compute_baseline_power`, `_solve_objectives`, `_baseline_dhw_economics` at whatif.py:210-212; `ledger._month` at scenario_savings.py:142/301; `optimizer._prev_shipped_plan` WRITTEN at solve_pipeline.py:119 and read by `getattr` at optimizer.py:4686.
- **Step results left on the model object:** zone_physics.py:942-1023 and valve_store.py:686-706 write `model._step_*`; hybrid_source.py:320-321 and flow_lift.py:241 read them back. A hidden return value: flow_lift must copy the model to read one safely.
- **Re-export as an address:** accuracy.py:64 re-exports `drift.utc_elapsed_seconds`, and five modules take it from there (away.py:35, dhw_learning.py:32, legionella.py:29, thermal_learning.py:27, coordinator.py:227).

## 3. Facts with two owners
Card line numbers in the study are about 20-30 lines old; those below are HEAD. "CP" = tests/features_surface.py `_CP_*` (b5e500ff45a, #5063), which compares the card's sliders, typed fallbacks and attribute names with Python. It landed after the study, so several rows are closed.

| id | owner should be | how the other side reads it today | disagree at HEAD? |
|---|---|---|---|
| next-sensor | topology: one ranking, one answer | three rules published side by side: `rank_sensor_gaps` topology.py:1375 (money), `rank_sensor_advisor` :1627 (model spread), `feedback_gaps` thermal_model.py:1631 (fixed order) | **yes**. Empty setup with hot water: the money rule's first is the hot-water sensor (only term above 0, sensor.py:2939), `feedback_gaps` starts at `power`; the spread rule's first was not run and cannot name either as priced |
| day-comfort-max | const.py:1502 (26) | card :18162 `max="26"`, :16433 clamp 16..26; compared by CP; services.yaml by entities.py `_SS_`/features_surface `_OR_` | **no longer**: 26, 26, 26. The list is out of date |
| wood-price-min | wood_fuel: a price must be above 0 | form min 1 (services.yaml:438), schema 0 (services.py:180), settings page 0; entities.py:13397 pins only that the form's minimum is usable | **yes**, 1 against 0, but 0 means "no price", so harmless. The real gap is the top: form 10,000, schema 10,000 x currency scale (D6-s2-08 verified low, D17-s3-73 weakened) |
| quiet-step | config_flow.py:1921 (0.05) | card :18450 `step="0.01"`; CP's `_CP_FINER` declares it on purpose (#3783: a stored 0.62 must show) | differs on purpose, 0.01 against 0.05; same for day comfort (0.1/0.5) and hot water (0.1/1). Close as decided |
| zone-names-and-traces | the plan's publisher (published_plan, with topology's groups) | card :6251 rows and :6268 `zone_forecast`; no Python file writes it; CP `_CP_UNPUBLISHED` names R13-NZONE-FULL-MODEL | **reader without writer**; the test fails once it is published, so the exemption cannot linger |
| nine-solver-defaults | const `DEFAULT_*` | literals again in optimizer.py:2646-2674; `from_mapping` (:2774) overwrites them in production, so only tests see them; I found no comparing test | no: all nine equal by a script |
| card-fallback-hours-and-comfort | const | card :18221-18222 (7, 22), :18349 (21), :7013 (45); compared by CP | no; closed |
| hot-water-min-35 | config_flow.py:1769 | card :7012 `DHW_MIN_FLOOR`; services.yaml:205; compared by CP and `_OR_` | no; closed |
| step-counts-as-running | thermal_model.py:1314 (0.05 kW) | card :8201 `RUNNING_KW`; no comparing test found; Python literals of the same value and sense at accuracy.py:391/:682, freq_control.py:215 | no |
| boost-hours | const.py:1223 (8 h) | card :14230-14231 (8, 480 min), services.yaml max 480; tests/boost_duration.py:143 holds the Python bound to the literal 480, not the form or the card | no |
| manual-plan-window | const.py:1836 (20 h) | published as `manual_plan_window_hours`; card fallback :6997 compared by CP; service text by entities.py:13462 | no; closed |
| modes-and-channels | const.py:1865, boost.py:138-140 | services.yaml lists typed again; manual_plan.py:50-51 types the channel names again; no comparing test found | no: 5 modes, dhw/space/all |
| room-limit-32 | rooms.py:41 | strings.json:521, :2400, :1799 type "32"; config_flow_steps.py:1987 tests the limit, not the text; zone_groups.py:34 has its own 32 | no |
| solar-gain-range | const.py:1315-1316 (0.3, 2.0) | strings.json:2050, :2289; no comparing test found | no |
| open-window-relief | const.py:1469 (1), :1858 (15) | strings.json:83 and :2032 pinned in doc_claims.py:5526-5531; the same words at :1032 and :2284 are not in that list | no |
| retry-five-minutes | pump_arbiter.py:271 | doc_claims.py:5504, :5942 and entities.py:13470 compare page text, docs and notice | no; closed |
| whatif-limits-vs-solve-record | one builder in solve_record, used by both | coordinator `_solve_record` :4041-4093 against `_whatif_solve` :8105-8138, two hand-written `SolveInputs` | **yes**, see below |
| raised-floor-reason | comfort_floor.raised_by (:69) | carried as `FloorRaise` -> `WhyNowFloor.configured_c`/`raised_by` -> card :14750 and `whynow.raised_*` | **no longer**: #5066 (PR #5077) is at HEAD. What is left: the cap rule is written twice, `_mold_floor_series` (coordinator.py:6476) and `mold_cap_c` (whatif.py, `WhatIfSnapshot`) |

**What-if against the live solve, in detail.** The live plan gets these and the what-if does not: manual pins (:4053, :4079), the main-fuse ceiling (:4057), the learned capacity ceiling (:4059), the free-heat forecast and the wood price (:4076), heat from room-side sources (:4071), economy's and the open window's wider floor (`_whatif_banded` :1714 passes only an away setback, documented as intended), `away_floor_drop_c` (:4091). The background callers (price tiles, fuse advisor) take config and parameters from `base`, but their limits still come from `_whatif_solve`, so the first five are missing there too. Effect by reading, not run: with a manual plan in force the answer's `cost_delta` is the asked change plus the cost of lifting the pins, and a question that changes nothing need not answer 0. I found no register row that says this by searching the symbols; it needs a measured case before it is called a defect. It matters for owner:what-if-page, which multiplies the callers.

**Further pairs not in the list**
1. Days in a month: card :15004 uses 30 and sensor.py:2934/:2939 uses 30.0, while price_tiles.py:89 uses 30.4. **Disagree**, 1.3 %, on figures shown beside each other in the advisor. Owner: price_tiles (publish the monthly figure; the card stops multiplying).
2. Plan too old: coordinator.py:674-675 (3 intervals, 90 min) and card :14139-14140 (3, 90) plus the default interval 30 (:14141). Equal; its comment says "mirrored"; no comparing test found. Better published: the hub already has `plan_stale_limit_minutes`.
3. Debug collection of 7 days: debugger.py:88 and card :15799. Equal, no test found.
4. Water counts as moving at 0.02 kg/s: flow_meter.py:41 and emitters.py:714 ("matches" in a comment); the card draws from 0.01 (:18943, a drawing threshold). Equal in Python.
5. Price service address: price_model.py:682 and config_flow.py:417. Equal; the token check can test another address than the fetch uses.
6. `ThermalParameters.buffer_cooling_rate` 0.0 (thermal_model.py:507) against const 6.0: not a pair, 0 means "derive"; agreed with the study.
7. Channel names `"space"`/`"dhw"`: boost.py:138-139, manual_plan.py:50-51, heat_energy.py:43-44. Equal.
8. Peak tariff fallback for an absent price: `45.0` at sensor.py (`_gaps`) and topology.py:1380; the sensor also turns an explicit 0 into 45 (D8-s3-73, D8-s1-73).

## 4. Best move per seam
| seam | move | deletes | risk |
|---|---|---|---|
| settings | let `entry_config` hold "is there a furnace / a room source / a throttling valve" itself; move `has_hot_water` here | both upward edges at :24/:28, two of physics' three, boost -> entity | low; many readers, no behaviour |
| physics | return the step's side results as one record instead of `model._step_*` | about 10 attribute writes across modules, the defensive model copy in flow_lift | medium-high: the hot loop, both step paths, speed limits. Only together with the n-zone work |
| money | one `price service` address; one month length, published | pairs 1 and 5 | low; the advisor's shown money moves 1.3 % |
| readings | move `RoomReading`/`usable_c` into inputs and the room lift (HeldLift, `floor_limits`) next to comfort_floor | inputs -> rooms -> zone_solver | low-medium: rooms' three registries must move with their owner |
| hot water | make the planner's four walk helpers a small public walk object that dhw_charges and heat_price take | 19 private reaches into DhwPlanner (count from D7-s1-04) | medium: hot path; golden plans must stay equal |
| solver | `optimize` returns the raw result; the solve run calls plan form | four upward imports, part of 6,218 lines | medium: the worker then ships more, or the form is built on the loop. Measure first; otherwise leave |
| solve run | **one `solve_record.build(reads, changes)` for the live solve and the what-if**, the differences above stated as named choices | the second `SolveInputs` spelling, most of `_capture_whatif`, the double cap rule, `mold_floors_for`'s odd home | medium: what-if answers change on purpose, so each difference is decided first. Before the what-if page |
| plan form | none of its own: small, pure, one reader each; it gains from the solver move | - | - |
| house learning | none big: the recent splits hold. Let only `learning_freeze` say "may learn", and give R13-SENSOR-PLACEMENT's judgement that owner | avoids a second judge | low |
| pump behaviour | import `utc_elapsed_seconds` from drift; drop the re-export | accuracy.py:64 and five misleading imports | none; text only |
| pump duty | move `package_prefix`/`night_mode_write_ids` out of modbus_prefill into pump_slots' side | two edges into setup, one from quiet_windows | low |
| other writes | none: one owner per written thing already (ADR-004). Moving hybrid_source's forecast half to money is cosmetic | - | - |
| overrides | make `_pin_is_free` public, use one channel vocabulary (boost's from manual_plan's) | 2 private imports, pair 7 | none |
| install services | let each learner register its own stored domain instead of store_schema importing 13 owners | the widest downward fan of a low layer | medium: the closed list is also the safety check on loads. Not worth it unless a new learner forgets its domain |
| evidence | publish `emitter_diagnostics` by a hub view | diagnostics.py:444's private read | none |
| setup | one `next sensor` answer in topology: one list, each row with its reason (money, spread or feedback), the card draws the first | `feedback_gaps` in physics, two of three orders, one of two card lists | medium: entity values and texts change for users |
| surface | none in Python. For the card: read published values where it still types a copy (`RUNNING_KW`, stale rule, boost maximum, 7 days); extend CP to named constants | pairs 2 and 3, two list rows | low; each published attribute costs state size, so the test is the cheaper half |
| hub | move the process worker (coordinator.py:1274-1671, `_ensure_worker` to `_await_optimize`, its locks and fallback notice) into a module beside worker_pipe; then `async_simulate` with the solve-run move | about 400 lines and 7 module globals, then about 200 more | low-medium: pickling by qualified name, test patches by module path, shutdown order |

Order that pays: solve-run builder first (a product difference, and the what-if page stands on it); then settings facts and readings, cheap and opening the layers; then the hub's worker; physics only inside the n-zone plan. For the 43 registries I would not move state back into the hub: one per-install registry that reset and unload walk would do, if a missed clear is ever measured.

## Not read, not run
- No test, solver or production function was run; every "equal" is by reading or an `ast` comparison of literals. "No comparing test found" means a name search of tests/, not a proof.
- Read in part only: optimizer, thermal_model, config_flow, sensor, sysid, pump_arbiter, dhw_planner, the card. For most modules: the module docstring, class list and imports, so their one-concern lines lean on their own docstrings.
- Import counts do not see duck-typed calls on the hub (`coordinator.x`), callbacks or `getattr`; calls between seams are therefore a lower bound.
- Not opened: archscore, tests/structure.py's own tables, other seats' files, translations other than strings.json, docs/architecture.md.
- Register rows opened: D7-s1-04, D6-s2-08, D17-s3-73, D14-s3-73 (refuted, not used), D9-s1-74 (refuted, not used). D8-s1-73 and D8-s3-73 seen by claim line only.
