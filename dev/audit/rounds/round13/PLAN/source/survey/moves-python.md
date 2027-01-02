# Architecture moves, Python side: measured

Base: main 080843615d9. Its score vector equals the finders' baseline 9b111749abb except `coord_footprint` 2070 (was 2068) and the gate-only
`reflective_writes` 15 (was 13): main rose two since the finders read it, so the plan must quote 15 as its "may not rise" value.
Each move is one local commit on the build host (the build host, nothing pushed), scored alone against its parent with the scorer's own
`measure` and `report` functions, one vector per commit instead of two per `--diff`. Every step reads IMPROVES with no gate-only rise.
Patches: `work/prototypes/py-1..8-*.patch`; they apply in number order, not one by one on main.

**Not verified: behaviour.** No test, solver or type check ran (mypy is not on the box). What was checked: every package module imports under the
Home Assistant stub, and a static pass finds no undefined name in the touched files. "Same floats" below is by reading, not by a run.

## 1. Moves

| # | slug | owner | metric, old to new | dS (measured) | files | size | risk |
|---|---|---|---|---|---|---|---|
| 1 | pin-rule | `manual_plan` | private_cross_module 2 to 0 | +1.5850 | 3 | S | low |
| 2 | one-step-drive | `zone_physics` | duplication_copies 3 to 1 | +8.9278 | 1 | S | medium: hot path |
| 3 | node-balance | `valve_store` | duplication_copies 1 to 0 | +8.9278 | 2 | S | medium: physics, same operation order kept |
| 4 | outcome-records | `optimizer`, `topology`, `emitter_learning` | params_over_10 6 to 3 | +0.8074 | 4 | M | low in production |
| 5 | step-input | `zone_physics.StepInput`, `DhwWalk` | params_over_10 3 to 0 | +2.0000 | 12 | L | medium: about 250 test call sites |
| 6 | setpoint-findings | `issues` writes, `setpoint_check` judges | layer_violations 1 to 0; coord_footprint 2070 to 2069 | +1.0007 | 3 | S | low |
| 7 | event-detectors | new `event_watch` | multiassigned 70 to 59; coord_footprint 2069 to 2031 | +0.2696 | 3 | M | medium: up to 215 test mentions of the old attributes |
| 8 | literal-owners | each rule's own module | literal_clone_copies 97 to 30 | +1.6605 | 10 | M | low |
| | all eight | | | +25.1788 | | | |

Order matters for 2 and 3, and for 4 and 5: the last step to zero pays most. Move 3 alone from 3 copies is 3 to 2, +3.7054.

What changes, and what is deleted:

1. **pin-rule.** Seven reads in two modules ask the private name, most of them by hand (`not _pin_is_free(pin) and pin < 0.5`). The owner now answers
   `pinned_on(pin)` and `pinned_off(pin)`. Deleted: `_pin_is_free` and the threshold 0.5 outside `manual_plan`. NaN compares false in both, so free stays free.
   D7-s4-04's own patch is a rename to `pin_is_free`; that is known-open game 59 and is refused here. Same dS, different move: say so in the body.
2. **one-step-drive.** The three step functions each unpack the same preparation, apply the same "metered heat has no ceiling" rule and rebuild the state
   the same way. One `_UnvalvedDrive` is taken before the one-zone branch, `_direct_q_list` owns the ceiling rule, `_state_after` owns the way back.
   Deleted: the dead `held_limits` of `_step_valved_fast`, computed on every valved step and never read (D7-s3-75), and its `limits` parameter.
3. **node-balance.** `slab_series`, `slab_at_rest` and `node_draw` own a circuit's conductance through a slab, a slab's rest temperature and the summing
   per node. Deleted: the loop in `sysid._held_groups` and its twin in `_nzone_top_equilibrium`, four spellings of the series formula.
   `_nzone_steady` keeps its own slab line on purpose: folding it changes the order of addition and so the last bit.
4. **outcome-records.** `_HotWater` replaces the untyped `**plan.reported` bag; `GapTerms` replaces the sensor's TypedDict plus ten keywords and makes
   the defaults 45, 60 and 3 live once; `make_sample` is deleted, its one production caller builds the `Sample`. The tests' own factory (26 calls) moves to `tests/`.
5. **step-input.** `simulate_step(state, step, dt_hours)` takes the record it already built inside; the coupled walk takes the existing `DhwWalk`;
   `FabricInterval.conditions` builds the replay's step once, where `thermal_learning` and `coordinator` each built the same positional tuple.
   Deleted: the dead `house` parameter and the three call sites that prepare one for nothing (D7-s3-08).
6. **setpoint-findings.** The checks return `Finding`s and never touch the issue registry; `issues.sync_findings` raises or clears them. `ConfigNotices`
   moves to `issues`, beside the functions it wraps. `evaluate` takes values, not the coordinator. One change: a registry error now costs one notice, not the rest.
   D7-s4-74 shows that typing `hass` would clear the count with no decoupling; that is refused.
7. **event-detectors.** `RoofSnow`, `ImmersionWatch` and `FeedOutage` (one each for price and weather) hold what 11 coordinator attributes held, with their
   stored form and restore rule. The first draft left `pump_signals.record_immersion` writing the list from outside and read shared_inplace_writes 0 to 2
   (-8.63, refused); the writer is now the watch's own method and the helper is deleted. A new file must be classified in the closures.
8. **literal-owners.** The finder's `pB.patch` (audit commit a5ecd8ca498), ported to this base without its `zone_physics` part, whose two "copies" are numpy
   slices and not declarations (D7-s4-72). One name per selector, role, bin count, store domain and refusal.

| # | travels with | fitness function that would catch gaming |
|---|---|---|
| 1 | D7-s4-04; R12-SIMPLIFY-P08, P09 (same files) | no comparison of a pin with 0.5 outside `manual_plan` |
| 2 | D7-s4-01, D7-s3-75, D2-s1-01; lands before D9-s1-02 and R12-ONE-ENGINE-CPU | `direct_limits` called from one place in the step; step time not up on the Pi-class harness |
| 3 | D7-s4-01, D12-s2-04 (same circuits) | `k_slab / (ua + k_slab)` spelled only in `valve_store`; held and top states bit-equal to base over the plant matrix |
| 4 | D7-s4-03; R12-SIMPLIFY-P09 | no `**` of a mapping into a package function; no record with an `Any` field added for it |
| 5 | D7-s3-08, D7-s2-01 (wind and rain become one field away), D14-s1-72 | no parameter a function never reads; `StepInput(` built by callers, no second wrapper keeping the old signature |
| 6 | D7-s4-74, D12-s2-78 (same function), D10-s2-71, D10-s2-01 | `setpoint_check` imports neither `homeassistant` nor `issues`, and names no `hass: HomeAssistant` |
| 7 | none needs it; nearest D15-s2-72, D10-s1-02 (reauth) | no assignment to a detector's field from outside `event_watch` |
| 8 | D7-s4-02, D4-s2-76; before R12-NZONE-CONFIG-FLOW and R13-ASSISTANT-REMOVAL | the options form's rendered schema is equal before and after |

Tests that must move with them: `PARAMS_OVER_10_LEFT` in `tests/arch_score_head.py` loses all six rows (4, 5); `_HA_REACHED_THROUGH_GLUE` in
`tests/doc_claims.py` empties (6); `tests/features.py` reads `replay_step`'s source text (5); mutation-ledger anchors quoting `_pin_is_free` (1).

### Estimated, not prototyped

| slug | change | attributes | dS (estimate) | note |
|---|---|---|---|---|
| cycle-readings | one frozen record of a cycle's readings, published once | 8 to 1 | +0.18 | L: 113 production lines; the update reads some values before others exist, so design first |
| pump-mode-memory | last good mode, its time and its notice in `pump_signals` | 3 to 0 | +0.08 | S |
| outage-window | the two recovery instants into `event_watch` | 2 to 0 | +0.06 | S |
| unload-handles | three unsubscribe handles into the entry's unload list | 3 to 0 | +0.09 | S; order of release must hold |
| all four | multiassigned 59 to 44 | -15 | +0.415 | |

## 2. Refused

- `mode = _view("_mode")` or a method in place of the property: reach 2 to 0, +1.585, no decoupling (D7-s4-71). Both readers need the live mode; the payload's copy lags a solve.
- Renaming `_pin_is_free` public; typing `hass` in `setpoint_check`; a `**more` bag for a long signature.
- Turning `self._x = X.from_dict(stored)` into an in-place `restore` for the ledger, accuracy, peak tracker, snapshot ring, comfort learner and defrost objects.
  It would drop about ten counted attributes, and replacing a loaded object whole is the clearer code.
- Dropping the start value in `_init_*` so that only one writer is left: the attribute would not exist before its first write.
- Folding the 11 literal classes left (section 3): false readings of the instrument, or equal by value only.
- Splitting `coord_footprint` by wrapping: functions that take the coordinator are charged wherever they stand, and nothing real was found beyond moves 6 and 7.

## 3. Instances

**duplication_copies, 3 in 2 classes.** `sysid._held_groups` with `valve_store._nzone_top_equilibrium` (move 3); `_step_unvalved_1z`, `_step_unvalved_fast` and
`_step_valved_fast` in `zone_physics` (move 2).

**coordinator_private_reach, 2, both through the `mode` property.** `entity.live_mode:493`, `solve_gate.async_optimize_now:523`. Direct private reads: none. Refused.

**private_cross_module, 2.** `dhw_planner` and `optimizer` to `manual_plan._pin_is_free` (move 1).

**layer_violations, 1.** `setpoint_check` (layer 0) reaches Home Assistant through `issues` (move 6).

**params_over_10, 6.** `emitter_learning.make_sample` 18, `thermal_model.simulate_step` 18, `topology.rank_sensor_gaps` 14, `optimizer._build_result` 12,
`thermal_learning.replay_step` 11, `thermal_model.simulate_trajectory_with_dhw` 11 (moves 4, 5).

**coordinator_multiassigned_attrs, 70.** Number of writers after the name where it is over 2.
- Move 7 (11): _immersion_active, _immersion_over_count, _immersion_clear_count, _immersion_events, _snow_accum_cm 3, _snow_accum_last 3, _last_heavy_snow 3,
  _tibber_outage_cycles 3, _tibber_reauth_started 3, _weather_outage_cycles 3, _weather_stale_since 3.
- Estimated moves (16): _measured_power, _measured_house_power, _measured_energy, _floor_return_temp, _solar_radiation, _dhw_temperature, _input_health, _learner_freezes;
  _pump_mode_last_good, _pump_mode_last_good_at, _pump_mode_expired_notice; _outage_recovery_until, _outage_dhw_until; _unsub_defrost 3, _unsub_ecl110_state 3, _unsub_peak_guard 3.
- Start value plus one loader, kept (refused above): _accuracy, _dhw_accuracy, _comfort_learner 3, _defrost 3, _ledger, _month_reports 3, _operation_score 3, _peak_tracker,
  _snapshot_ring, _snapshots_loaded, _energy_totals_since 3, _score_day 4, _freq_fallback 3.
- Start value plus one cycle writer, nothing gained by moving: _external_heat_active, _external_probe_stale_warned, _freq_last_write, _grid_fee_cache, _guard_last_fold,
  _last_diagnosis, _last_interval_record, _open_meteo, _pending_prediction, _price_known_steps, _prices, _pump_signals, _pv_summary, _pv_surplus, _rollback_done_for_alarm,
  _solar_radiation_forecast, _weather_forecast, _reload_handover, _skip_solve_once, currency, integration_version.
- Real shared state; a move needs its own design: _away_state 5, _manual_override 5, _mode 3, _entry_released 3, _refresh_task 3,
  _ecl110_current_displace 3, _ecl110_last_payload, _ecl110_displace_min, _ecl110_displace_max.

**literal_clone_copies, 97 in 36 classes; 30 in 11 left.** Line numbers at the base; "gone" is move 8.
- config_flow, gone: text selector 7; comfort day, comfort night, day start, day end 3 each; compressor Hz 2; valve outlet 2; emitter 2; confirm field 2 (with `setup_page`).
- config_flow, left: 0 to 1 by 0.05 slider 3 (1859, 1861, 1912); 10 to 55 °C 2 (1770, 1950); 0 to 30 °C 2 (1796, 1886). Equal by value, different quantities.
- sysid, gone: fit failed 3; too few intervals, gains bounds, parameter bounds, too few samples, implausible signs 2 each. Left: infinite pair 2 (165, 381).
- name_match, gone: temperature sensor 4, temperature number 3. const, gone: Fahrenheit 3. defrost, gone: humidity bins 3, temperature bins 3.
- store_schema, gone: emitter totals 3, pair counts 2. Left: 0.3 to 3.0 ratio 2 (147, 314), two constants of equal value.
- narrative totals 2, debugger elapsed 2, dhw_schedule weekdays 2: gone.
- Left, one line each: thermal_model cache fields 6 (a dataclass idiom); accuracy with sysid `np.asarray` 5 (a false count, D7-s4-72); `__init__` with store clock span 2;
  coordinator with dhw_learning date stamp 2; emitter_learning empty matrix 2; zone_physics slices 2.

## 4. The sum without duplication_copies

| metric | dS | basis |
|---|---|---|
| params_over_10 6 to 0 | 2.8074 | measured |
| literal_clone_copies 97 to 30 | 1.6605 | measured |
| private_cross_module 2 to 0 | 1.5850 | measured |
| layer_violations 1 to 0 | 1.0000 | measured |
| coordinator_multiassigned_attrs 70 to 59 | 0.2429 | measured |
| coord_footprint 2070 to 2031 | 0.0274 | measured |
| **measured** | **7.3232** | |
| coordinator_multiassigned_attrs 59 to 44 | 0.415 | estimated |
| **measured and estimated** | **7.74** | |

**The honest Python ceiling without duplication_copies is about 7.7. The plan needs 13.3, so 5.6 is missing from this side.** The card's clone metric is the only
other scored metric above zero, and 38 to 0 is worth 5.29 in all, so even a perfect card falls short: 13.03 against 13.3.

With duplication_copies the whole set measures +25.18 and passes +22.2, but that metric supplies 71 percent of it. The two rules together, 22.2 in all and at most 40
percent from one metric, cannot be met by moves I would call honest. Under the 40 percent rule duplication_copies may supply at most two thirds of the rest: 4.9 of
7.32, so only one of its three copies could be counted (+3.71), for 11.0 in all. The architect has three choices, and the first is my recommendation:

1. Build all eight, report +25.18 as measured with duplication_copies named as 71 percent, and take the exception to the owner.
2. Keep both rules and lower the round's target to what they allow, about 11 plus the card's share.
3. Fill the gap with the refused moves. Reach by respelling is the largest (+1.585), and it still does not close 5.6.

How far to trust the numbers: dS is a count of shapes. Move 1 is the weakest for its price (a seven-line rule for +1.59). Moves 2 and 5 carry the most real value:
a dead computation on every valved step, a dead parameter, and one record in place of three spellings. Move 7 is the best design change and is paid the least.
