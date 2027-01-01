# Views

Generated from PLAN.json. Drawn from the code at main `080843615d9`: 160 Python modules, 107,800 lines, no import cycle, and one card file of 24,129 lines.

## Components: 18 seams, each module once

| seam | owns | modules |
|---|---|---|
| settings | the words, units, time and parsed settings all others share | const payload entry_config drift plan_step currency batchmath schema_lib |
| physics | how house, stores and pump move one step | thermal_model zone_physics zone_groups valve_store mixing_valve emitters presets cop_law flow_lift |
| money | what a kWh costs and what was saved | price_model grid_fee tariff ledger heat_price wood_fuel pv pv_forecast scenario_savings scenario_offer |
| readings | what a sensor says now, its age and its trust | inputs pump_signals pump_mode running_signal cycle_draw heat_energy flow_meter rooms room_source open_meteo external_heat |
| hot water | when the tank is charged, for use and for hygiene | dhw_planner dhw_charges dhw_start dhw_schedule dhw_draws dhw_learning legionella legionella_notices running_cycle disinfection setpoint_check |
| solver | the cheapest plan inside given limits | optimizer zone_solver comfort_floor duty_legs runs lockstep fd_gradient |
| solve run | when a solve runs, on which inputs, within which budget | solve_pipeline solve_record solve_gate work worker_pipe process_worker whatif price_tiles fuse_advisor tank_memory |
| plan form | what one finished plan says to a person | published_plan plan_slots plan_rows plan_breach slot_drivers narrative diagnosis driving_grade battery |
| house learning | house figures from measured intervals, and when not to learn | thermal_learning fabric_learning emitter_learning zone_learning curve_learning comfort_learning learning_freeze learner_progress slab_seed slab_keep sysid room_history room_record snapshots |
| pump behaviour | how this pump really draws, starts, switches and defrosts | draw_range approach accuracy duty_switch dhw_approach defrost wear |
| pump duty | which duty the pump serves now, and every write to the pump | pump_arbiter arbiter_record pump_slots duty_ledger flow_anchor flow_limit supply_hold early_cutoff frost_hold fault_hold power_guard freq_control |
| other writes | everything written that is not the pump's duty, and its return | off_restore number_restore heat_curve circulation pump_schedule hybrid_source |
| overrides | what the user asks for a limited time | boost away manual_plan quiet_windows silent_mode |
| install services | keep, notify, log and end work for one entry | store store_schema issues log_latch entry_tasks |
| evidence | what the install can show about its past | debugger replay_doc issued_forecasts fault_log diagnostics |
| setup | getting the settings right, and the picture of the plant | config_flow zone_flow zone_answers quick_setup assistant assistant_flow settings_index setup_page setup_slots setup_check setup_history topology process_plant device_prefill modbus_prefill name_match prefill_offer comfort_band |
| surface | the forms Home Assistant shows and calls, and the card | entity sensor binary_sensor switch button climate datetime services frontend notifier repairs www/heatpump-optimizer-card.js |
| hub | one cycle's order: read, learn, solve, act, publish | coordinator __init__ |

## Calls that go the wrong way

Imports between seams were counted in the code; calls through an untyped object are not seen, so the list is a lower bound.

| call | who ends it |
|---|---|
| settings ask physics for parsing (entry_config reads mixing_valve, zone_groups) | R13-HUB-SPLIT |
| physics asks readings, money and hot water (thermal_model reads room_source, wood_fuel, dhw_schedule); two of three are yes/no questions to settings | R13-HUB-SPLIT, R13-STEP-INPUT |
| readings load solver arithmetic (inputs reads rooms, rooms reads zone_solver) | R13-HUB-SPLIT |
| step results left on the model object (`model._step_*`), written by two modules, read by two | R13-STEP-INPUT |
| the live rule for the mold floor kept in the what-if module | R13-SOLVE-INPUTS, R13-CAPS-AND-FLOORS |
| a check writes to the notice registry (setpoint_check) | R13-SEAM-NOTICES |
| solver compares a private pin of the manual plan | R13-SEAM-PINS |
| detector fields written by the coordinator from several places | R13-SEAM-FEEDS |
| diagnostics reads a private learner | R13-SEAM-LEARN-EVIDENCE |
| overrides read a fact about the installation from the entity base (boost reads has_hot_water) | R13-SEAM-STEP-PASS |
| pump duty asks setup for a name prefix (modbus_prefill) | left: low value, taken when the file is open |
| solver builds the published form of the plan | left for round 14: the worker would ship more, measure first |
| 43 per-install dictionaries beside the hub, in 33 modules | left for round 14: one registry, when a missed clear is measured |

## Quality scenarios

| id | quality | scenario | sensitive to | trades against |
|---|---|---|---|---|
| S1 | price optimality | A day of 96 quarters with three cheap valleys, in a house with a layered store: no candidate the solver never offered costs over 1 % more. | start lists, continuation width | CPU on a Pi 4 |
| S2 | price optimality | The same house and day priced in EUR and in SEK gives the same plan. | comfort weights in money | every house without SEK changes plan once |
| S3 | robustness | Home Assistant stops in the middle of a block, in a house whose pump hangs on a timed switch: within the order's expiry the pump heats again without a person. Houses without such a switch are told that they are not covered. | relay timers, hold ledger | short-cycle limits |
| S4 | robustness | A command is lost: the entity reads the wanted value within the device's own grace, or a person is told; nothing writes more often than its daily budget. | grace per device | EEPROM wear, relays switched by hand |
| S5 | robustness | The weather feed dies for two days: no invented temperature enters a plan, and a notice names the stand-in. | order of stand-ins | held forecast against a live reading |
| S6 | mathematical sanity | Any house of the setup matrix, at rest, gives the same steady state from the plan, the valve solver and the experiment, to the last bit. | order of addition | golden fixtures |
| S7 | mathematical sanity | A sensor could have seen the interval and did not: no learner moves, whatever the plan said. Where no such sensor exists, the plan's word counts as the weakest evidence. | attribution of one meter to two duties | slower learning with slow counters |
| S8 | generality | Two floors behind a valve with two kinds of emitter, no switch, hot water off: the house gets a plan and only writes it can carry. | facts derived from entities in several places | one more record to keep true |
| S9 | generality | A house that uses none of the new features gives a byte-identical plan, payload, store and list of service calls. | every feature group | none |
| S10 | operation | At every write site and plan state the value written is the value the plan computed for that quarter, and each refusal has a release that needs no person. | one pass, one door | one larger module |
| S11 | efficiency | A two-zone house with a small tank behind a valve solves within 60 s on a Pi 4 (197 s today). | sub-steps of the valved walk, number of descents | a coarser step moves the plan of exactly that house |
| S12 | user experience | Someone turns the thermostat on the card from 21 to 23 until tonight: the room moves towards it, the answer says when and what it costs, and it ends by itself after a restart too. A call from an automation that gives no end stays in force, as today. | floor against weight | cost; slow slabs |
| S13 | user experience | Every surface names the same next sensor for the same house. | four rankings today | money and comfort in one order |
| S14 | user experience | A stale input never reads `all is well`, and a healthy year gives no cold alarm. | urgency table | missed against false alarms |
| S15 | maintainability | A new number, write, notice or learner is added: a check refuses it if it goes past its owner. | one door per kind | gate seconds |
| S16 | process | A check is emptied, or its process killed: the pull request goes red. | exit status, tally line | a tally in every self-test |
| S17 | robustness | A room's valve has no thermostat and does not open by itself. Home Assistant is stopped or restarted on purpose, or the integration is removed: the valve is opened first. After a crash, a dead battery or a dead link it stays where it was, and the person accepted that in plain words beforehand. | how long a valve may stay shut | battery and comfort against the room that goes cold |
| S18 | efficiency | Someone lets go of a slider on the what-if page: new figures within 10 s on a Pi 4 in every kind of house as the aim, and a clear `calculating` for as long as it takes. | the valved walk, background solves | a quick plan misses the full one by 2.8 % or less in nine cases of ten |

## Facts that stand in two places

One owner each, and a test that compares the other side or a reader that takes the published value.

| fact | owner | disagrees today | how it stays one | group |
|---|---|---|---|---|
| step-counts-as-running | const.py (0.05 kW), read by thermal_model, accuracy and freq_control | no | the card reads the published heat_pump_on instead of a level of its own | R13-CARD-HELPERS |
| boost-hours | wishes.py with const.py's 8 h | no | the card reads the published limit; the service form is compared by test | R13-TIMED-WISH |
| whatif-limits-vs-solve-record | solve_record.py, one builder | yes: pins, fuse, capacity, free heat and room sources are missing in the what-if | both call it; an ask that changes nothing answers 0 | R13-SOLVE-INPUTS |
| raised-floor-reason | comfort_floor.raised_by | no longer since #5077; the cap rule still stands twice | R13-CAPS-AND-FLOORS deletes the second cap rule | R13-CAPS-AND-FLOORS |
| day-comfort-max | const.py through the settings table | no longer: 26 everywhere since #5063 | tests/features_surface.py, the card comparison | R13-SETTINGS-TABLE |
| wood-price-min | wood_fuel: a price must be above 0 | yes, 1 against 0, and the upper end by currency | the form's bounds are tested against the service schema | R13-SETTINGS-TABLE |
| quiet-step | const.py through the settings table | on purpose: the card shows a stored 0.62 | tests/features_surface.py, its declared finer steps | R13-SETTINGS-TABLE |
| hot-water-min-35 | the settings table | no | tests/features_surface.py, the card comparison | R13-SETTINGS-TABLE |
| card-fallback-hours-and-comfort | const.py | no | tests/features_surface.py, the card comparison | R13-SETTINGS-TABLE |
| next-sensor | input_rank.py (new), one function | yes: three rankings and a typed word | first setup, last page, overview, card and entity read it; test over the setup matrix | R13-INPUT-RANKING |
| zone-names-and-traces | published_plan, from topology's groups | a reader without a writer | R13-NZONE-PUBLISH writes them; the exemption in the card comparison then fails and goes | R13-NZONE-PUBLISH |
| nine-solver-defaults | const.py | no | OptimizationConfig's defaults import them | R13-ONE-FACT-ONE-OWNER |
| manual-plan-window | const.py, published as manual_plan_window_hours | no | tests/features_surface.py and tests/entities.py | R13-ONE-FACT-ONE-OWNER |
| modes-and-channels | const.py for modes, manual_plan.py for channels | no | new rows in tests/features_surface.py against services.yaml | R13-ONE-FACT-ONE-OWNER |
| room-limit-32 | rooms.py | no | a placeholder in the three texts | R13-ONE-FACT-ONE-OWNER |
| solar-gain-range | const.py | no | a placeholder in the two texts | R13-ONE-FACT-ONE-OWNER |
| open-window-relief | const.py | no | tests/doc_claims.py, with the two missing strings added | R13-ONE-FACT-ONE-OWNER |
| retry-five-minutes | pump_arbiter.py | no | tests/doc_claims.py and tests/entities.py | R13-ONE-FACT-ONE-OWNER |

## The best move left in each seam

| seam | best move | made in | left, and why |
|---|---|---|---|
| settings | entry_config answers yes/no questions about the installation; one table of settings as data | R13-HUB-SPLIT, R13-SETTINGS-TABLE | none: const is large because it is the one owner |
| physics | one step drive, one steady house, one input record and one result record of a step | R13-SEAM-STEP-KERNEL, R13-STEP-INPUT | none: the steady house's own slab line stays, folding it changes the last bit |
| money | one Tibber client, one month length, one price for stored heat | R13-SEAM-FEEDS, R13-HONEST-SAVING, R13-SEAM-OBJECTIVE | none found |
| readings | one slot table and one number door; RoomReading below the solver | R13-SEAM-READINGS, R13-NUMBER-DOOR, R13-HUB-SPLIT | none found |
| hot water | the planner's four walk helpers become a public walk object (19 private reaches) | R13-HOT-WATER-STEP, where the files are open | none: made here if the golden plans stay equal, dropped otherwise |
| solver | one objective row, one solve record, smoothing as a record | R13-SEAM-SOLVE-RECORD, R13-SEAM-OBJECTIVE | optimize returning the raw result: the worker would ship more; not before it is measured. Round 14 |
| solve run | one builder of limits for plan and what-if | R13-SOLVE-INPUTS | none found |
| plan form | none of its own: small and pure | - | none of its own: it gains from the solver's move, if that is made |
| house learning | one declaration per learner, one judge of a room reading, one fit | R13-SEAM-LEARN-EVIDENCE, R13-SENSOR-PLACEMENT, R13-SYSID-ONE-FIT | none found |
| pump behaviour | one running threshold; time taken from drift, not through accuracy | R13-LEARNER-LAWS | none found |
| pump duty | one door, one pass, the power loop in its own module | R13-SEAM-WRITE-DOOR, R13-SEAM-STEP-PASS, R13-SEAM-POWER-LOOP | none: splitting pump_arbiter further deletes nothing, refused |
| other writes | one hold ledger in place of eight tables | R13-SEAM-HOLD-LEDGER, read by room control and R13-NZONE-BARE-VALVES | none found |
| overrides | one timed wish; a pin that answers for itself | R13-TIMED-WISH, R13-SEAM-PINS, R13-PAUSE | the manual plan's own expiry moves to the wish in round 14: it survives a restart today |
| install services | a store that asks for its document; notices that end | R13-SEAM-LIFECYCLE, R13-SEAM-NOTICES | none: learners registering their own store domain would lose the safety check the closed list is, refused |
| evidence | one loader of a home's download | R13-REPLAY-HOME | none found |
| setup | one answer to the next sensor; the old assistant deleted | R13-INPUT-RANKING, R13-ASSISTANT-REMOVAL | none found |
| surface | one gate per entity; card helpers before the card | R13-SEAM-ENTITIES, R13-CARD-HELPERS | the card's source in parts, texts first (38 % of its bytes): moves every line under fifteen open groups. First move of round 14 |
| hub | feeds, process worker and last saves leave the coordinator | R13-SEAM-FEEDS, R13-SEAM-LIFECYCLE, R13-HUB-SPLIT | one writer for the context, and one registry for 43 per-install dictionaries: round 14, when a missed clear is measured |
