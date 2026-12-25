head=2d960d090165f03f968d9f9980b2b1939ec28733
target=2d960d090165f03f968d9f9980b2b1939ec28733
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
merged-tree=082f4f37315683cf57bd33546a11150ebfe767ca
part=j
fold-ledger-check rc=0 seconds=1
wave-script-2-restore rc=0 seconds=1
wave-script-3-branching rc=0 seconds=0
wave-script-5-agreement-readers rc=0 seconds=24
wave-script-6-agreement-selftest rc=0 seconds=1
wave-script-7-bugclass rc=0 seconds=2
mutation rc=1 seconds=8
VERDICT: FAIL

## Inherited
inherited from main d46b45d3: ok   a class whose rca is in the tree, with a null barrier while a tests/ arm names it, is UNRECORDED-BARRIER

## FAIL in mutation (rc=1)
last 40 lines of mutation:
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_physics.py:112 RETURN_DEL: return new_air, (1.0 - ops.alpha) * slab + ops.alpha * new_air + ops.bet
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_physics.py:123 GUARD_OFF: if not mixing_valve.is_throttling(p.mixing_valve_mode):
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_physics.py:127 GUARD_OFF: if two_tank:
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_physics.py:129 CLAMP_DROP: tanks = max(tanks, ua / c_w)
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_physics.py:130 GUARD_OFF: if tanks_coupled(p):
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_physics.py:134 CLAMP_DROP: worst = max(tanks, float((ua * zones.emitter_share / zones.c_node).max()
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_physics.py:135 CLAMP_DROP: return max(1, math.ceil(worst * dt_hours / EULER_MONOTONE_MAX_RATIO))
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_physics.py:135 RETURN_DEL: return max(1, math.ceil(worst * dt_hours / EULER_MONOTONE_MAX_RATIO))
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_physics.py:177 CLAMP_DROP: series(weather.outdoor_temps), [max(0.0, kw) for kw in series(weather.ex
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_physics.py:216 GUARD_OFF: if limits is None:
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_physics.py:220 CLAMP_DROP*2: sure = min(ua, float((zones.c_node / np.maximum(zones.emitter_share * dt
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_physics.py:221 GUARD_OFF: if pump_kw.max() > sure * (ceiling - node.max()):
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_physics.py:227 RETURN_DEL: return _Flows(q, stood, wood, refused)
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_physics.py:246 GUARD_OFF: if modelled is None:
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_physics.py:252 CLAMP_DROP*2: held = np.minimum(wood_rate, np.maximum(0.0, WOOD_TANK_MAX_TEMP - modell
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_physics.py:273 GUARD_OFF: if room_heat_kw is None:
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_physics.py:276 GUARD_OFF: if room.shape[1] != len(zones.area_share):
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_physics.py:278 RETURN_DEL: return free + room, room
    |     ADDED UNPINNED custom_components/heatpump_optimizer/zone_physics.py:373 RETURN_DEL: return tuple(None if tracks[name] is None else tracks[name][0] for name 
    | MUTATION TABLE REFUSED -- 894 unpinned site(s) against 536 at the ratchet base dc1c212439389e7d4ab7e29e49026b847fb2b64c, 411 of them added by this diff. A new guard, clamp, removable return, doubled constant or comparison bound left the tree without a recorded disposition; record it under killed_by or survivor_triage and the count falls back. `python3 tests/mutation_table.py --pin-killed --base dc1c212439389e7d4ab7e29e49026b847fb2b64c` records every one a driver kills.
    |     custom_components/heatpump_optimizer/__init__.py:157 GUARD_OFF: if payload is None or stamped_at is None:
    |     custom_components/heatpump_optimizer/__init__.py:166 CMP_BOUND: if age_min > interval_minutes:
    |     custom_components/heatpump_optimizer/accuracy.py:124 GUARD_OFF: if not raw:
    |     custom_components/heatpump_optimizer/accuracy.py:161 CONST: LEAD_SIGMA_ALPHA = 0.05
    |     custom_components/heatpump_optimizer/accuracy.py:253 GUARD_OFF: if not np.isfinite(predicted_temp):
    |     custom_components/heatpump_optimizer/accuracy.py:276 GUARD_OFF: if not np.isfinite(actual_temp):
    |     custom_components/heatpump_optimizer/accuracy.py:284 GUARD_OFF: if not np.isfinite(predicted):
    |     custom_components/heatpump_optimizer/accuracy.py:290 CMP_BOUND: if age_h <= window:
    |     custom_components/heatpump_optimizer/accuracy.py:344 CMP_BOUND: or distance < best[0] - 1e-12
    |     custom_components/heatpump_optimizer/accuracy.py:345 CMP_BOUND: or (abs(distance - best[0]) <= 1e-12 and lead > best[2])
    |     custom_components/heatpump_optimizer/accuracy.py:345 CMP_BOUND: or (abs(distance - best[0]) <= 1e-12 and lead > best[2])
    |     custom_components/heatpump_optimizer/accuracy.py:386 CMP_BOUND: usable = pred > 0.05
    |     custom_components/heatpump_optimizer/accuracy.py:394 GUARD_OFF: if pred.size == 0:
    |     custom_components/heatpump_optimizer/accuracy.py:398 CMP_BOUND: if abs(total_act) < 1e-6:
    |     custom_components/heatpump_optimizer/accuracy.py:439 CMP_BOUND: if self.lead_counts.get(lead, 0) > 0
    |     custom_components/heatpump_optimizer/accuracy.py:651 CMP_BOUND: if sample.predicted_power_kw <= 0.05 or sample.actual_power_kw <= 0.05:
    |     custom_components/heatpump_optimizer/accuracy.py:651 CMP_BOUND: if sample.predicted_power_kw <= 0.05 or sample.actual_power_kw <= 0.05:
    |     custom_components/heatpump_optimizer/accuracy.py:801 CONST: PAIR_MAX_H = 2.0
    |     custom_components/heatpump_optimizer/accuracy.py:807 CMP_BOUND: return 0.05 <= elapsed_h <= longest_h
    |     custom_components/heatpump_optimizer/accuracy.py:807 CMP_BOUND: return 0.05 <= elapsed_h <= longest_h

## mutation table, as printed (run, not --self-test)
    ADDED UNPINNED custom_components/heatpump_optimizer/accuracy.py:801 CONST: PAIR_MAX_H = 2.0
    ADDED UNPINNED custom_components/heatpump_optimizer/accuracy.py:807 CMP_BOUND*2: return 0.05 <= elapsed_h <= longest_h
    ADDED UNPINNED custom_components/heatpump_optimizer/accuracy.py:807 RETURN_DEL: return 0.05 <= elapsed_h <= longest_h
    ADDED UNPINNED custom_components/heatpump_optimizer/away.py:466 CLAMP_DROP: dhw = {**{n: min(v, floor) for n, v in floors.items()},
    ADDED UNPINNED custom_components/heatpump_optimizer/boost.py:132 CLAMP_DROP: return max(floor, SPACE_SETTLE_TAIL + _SETTLE_TAU * math.log(boosted / _
    ADDED UNPINNED custom_components/heatpump_optimizer/boost.py:132 RETURN_DEL: return max(floor, SPACE_SETTLE_TAIL + _SETTLE_TAU * math.log(boosted / _
    ADDED UNPINNED custom_components/heatpump_optimizer/config_flow.py:785 CMP_BOUND: if value == declared or low is None or grain is None or grain <= 0:
    ADDED UNPINNED custom_components/heatpump_optimizer/config_flow.py:785 GUARD_OFF: if value == declared or low is None or grain is None or grain <= 0:
    ADDED UNPINNED custom_components/heatpump_optimizer/config_flow.py:2605 GUARD_OFF: if (mixed := isinstance(stored, bool) != isinstance(posted, bool)) or st
    ADDED UNPINNED custom_components/heatpump_optimizer/config_flow.py:3388 BOOLOP: return await flow._page(step_id, user_input, placeholders=placeholders a
    ADDED UNPINNED custom_components/heatpump_optimizer/config_flow.py:3876 RETURN_DEL: return {**current, ADOPTED_KEY: adopted_currency(self._entry)}
    ADDED UNPINNED custom_components/heatpump_optimizer/const.py:1621 BOOLOP: return value if isinstance(value, (int, float)) and not isinstance(value
    ADDED UNPINNED custom_components/heatpump_optimizer/const.py:1621 RETURN_DEL: return value if isinstance(value, (int, float)) and not isinstance(value
    ADDED UNPINNED custom_components/heatpump_optimizer/coordinator.py:892 CMP_BOUND: if gap_minutes <= limit_min:
    ADDED UNPINNED custom_components/heatpump_optimizer/coordinator.py:892 GUARD_OFF: if gap_minutes <= limit_min:
    ADDED UNPINNED custom_components/heatpump_optimizer/coordinator.py:1097 CMP_BOUND: if not pending or "when" not in pending or opening is None or opening_at
    ADDED UNPINNED custom_components/heatpump_optimizer/coordinator.py:1097 GUARD_OFF: if not pending or "when" not in pending or opening is None or opening_at
    ADDED UNPINNED custom_components/heatpump_optimizer/coordinator.py:1181 CMP_BOUND*2: if kw is not None and prior_at is not None and 0.0 < dt_h <= _longest_h(
    ADDED UNPINNED custom_components/heatpump_optimizer/coordinator.py:1269 GUARD_OFF: if not zones:
    ADDED UNPINNED custom_components/heatpump_optimizer/coordinator.py:1276 GUARD_OFF: if frozen:
    ADDED UNPINNED custom_components/heatpump_optimizer/coordinator.py:1278 RETURN_DEL: return clean
    ADDED UNPINNED custom_components/heatpump_optimizer/coordinator.py:1280 GUARD_OFF: if interval is None or not fold or not (open_ := zone_learning.measurabl
    ADDED UNPINNED custom_components/heatpump_optimizer/coordinator.py:1282 GUARD_OFF: if (predicted := await _replay_fabric(coord, interval, heat_kw, "Lower f
    ADDED UNPINNED custom_components/heatpump_optimizer/coordinator.py:1289 GUARD_OFF: if split.samples % 10 == 0:
    ADDED UNPINNED custom_components/heatpump_optimizer/coordinator.py:1291 RETURN_DEL: return clean
    ADDED UNPINNED custom_components/heatpump_optimizer/coordinator.py:1296 GUARD_OFF: if math.isfinite(split.ratio):
    ADDED UNPINNED custom_components/heatpump_optimizer/coordinator.py:2687 RETURN_DEL: return longest_sample_hours(_ctx_of(coord)._config.optimization_interval
    ADDED UNPINNED custom_components/heatpump_optimizer/coordinator.py:2692 RETURN_DEL: return float(coord._sysid.interval_in_force(_ctx_of(coord)._config.optim
    ADDED UNPINNED custom_components/heatpump_optimizer/coordinator.py:2827 BOOLOP: if schedule.mode == MODE_ENTITY and entity_value is None:
    ADDED UNPINNED custom_components/heatpump_optimizer/coordinator.py:2827 GUARD_OFF: if schedule.mode == MODE_ENTITY and entity_value is None:
    ADDED UNPINNED custom_components/heatpump_optimizer/coordinator.py:2830 RETURN_DEL: return point if until is None else schedule.settled_fee(when, until, poi
    ADDED UNPINNED custom_components/heatpump_optimizer/coordinator.py:5247 CMP_BOUND*2: if dt_h < HOUSE_LOSS_MIN_SAMPLE_HOURS or dt_h > _longest_h(self):
    ADDED UNPINNED custom_components/heatpump_optimizer/coordinator.py:5247 GUARD_OFF: if dt_h < HOUSE_LOSS_MIN_SAMPLE_HOURS or dt_h > _longest_h(self):
    ADDED UNPINNED custom_components/heatpump_optimizer/coordinator.py:5330 GUARD_OFF: if loss_residual_rejected(residual, "house heat loss"):
    ADDED UNPINNED custom_components/heatpump_optimizer/coordinator.py:7190 CMP_BOUND: "lower_floor_loss_learned": lower.samples > 0,
    ADDED UNPINNED custom_components/heatpump_optimizer/coordinator.py:7466 GUARD_OFF: if not result:
    ADDED UNPINNED custom_components/heatpump_optimizer/coordinator.py:8192 GUARD_OFF: if (reading := _outage_reading(last_tick_iso, now, ahead, 60.0 * _longes
    ADDED UNPINNED custom_components/heatpump_optimizer/coordinator.py:9041 CMP_BOUND*2: if 0.25 * _interval_in_force(self) <= window.seconds / 60.0 <= 3.0 * _ct
    ADDED UNPINNED custom_components/heatpump_optimizer/coordinator.py:9041 GUARD_OFF: if 0.25 * _interval_in_force(self) <= window.seconds / 60.0 <= 3.0 * _ct
    ADDED UNPINNED custom_components/heatpump_optimizer/coordinator.py:9114 GUARD_OFF: if pairs_interval(elapsed, _longest_h(self, PAIR_MAX_H)):
    ADDED UNPINNED custom_components/heatpump_optimizer/coordinator.py:9134 BOOLOP: if self._measured_power is not None and paid is not None
    ADDED UNPINNED custom_components/heatpump_optimizer/coordinator.py:9317 GUARD_OFF: if self._mode not in SOLVING_MODES or _interval_in_force(self) != ctx._c
    ADDED UNPINNED custom_components/heatpump_optimizer/coordinator.py:9327 CLAMP_DROP*2: steps = max(1, int(round(ctx._config.optimization_interval / max(ctx._op
    ADDED UNPINNED custom_components/heatpump_optimizer/coordinator.py:9363 CMP_BOUND: if energy > 0:
    ADDED UNPINNED custom_components/heatpump_optimizer/coordinator.py:9363 GUARD_OFF: if energy > 0:
    ADDED UNPINNED custom_components/heatpump_optimizer/coordinator.py:9394 GUARD_OFF: if metered:
    ADDED UNPINNED custom_components/heatpump_optimizer/currency.py:95 RETURN_DEL: return getattr(getattr(entry, "runtime_data", None), "currency", None)
    ADDED UNPINNED custom_components/heatpump_optimizer/dhw_charges.py:99 GUARD_OFF: if not derate or space_demand is None:
    ADDED UNPINNED custom_components/heatpump_optimizer/dhw_charges.py:101 CLAMP_DROP: drawn = np.clip(np.asarray(space_demand, dtype=float)[:n_steps], 0.0, No
    ADDED UNPINNED custom_components/heatpump_optimizer/dhw_charges.py:102 RETURN_DEL: return np.pad(drawn, (0, n_steps - drawn.size))
    ADDED UNPINNED custom_components/heatpump_optimizer/dhw_charges.py:107 RETURN_DEL: return {} if beside_kw is None else {"beside_kw": beside_kw}
    ADDED UNPINNED custom_components/heatpump_optimizer/dhw_charges.py:113 CONST: _DHW_REFILL_WINDOW_HOURS = 6.0
    ADDED UNPINNED custom_components/heatpump_optimizer/dhw_charges.py:128 CLAMP_DROP: headroom = np.clip(p_total_max - demand, 0.0, None)
    ADDED UNPINNED custom_components/heatpump_optimizer/dhw_charges.py:129 CMP_BOUND: spare = demand < p_total_max - 1e-6
    ADDED UNPINNED custom_components/heatpump_optimizer/dhw_charges.py:130 CLAMP_DROP*2: window = max(1, int(round(_DHW_REFILL_WINDOW_HOURS / max(dt, 1e-6))))
    ADDED UNPINNED custom_components/heatpump_optimizer/dhw_charges.py:133 CLAMP_DROP: lo = max(0, j - window)
    ADDED UNPINNED custom_components/heatpump_optimizer/dhw_charges.py:134 CLAMP_DROP: hi = min(n_steps, j + window + 1)
    ADDED UNPINNED custom_components/heatpump_optimizer/dhw_charges.py:136 GUARD_OFF: if local.any():
    ADDED UNPINNED custom_components/heatpump_optimizer/dhw_charges.py:140 CLAMP_DROP: premium[j] = max(0.0, refill - float(prices[j]))
    ADDED UNPINNED custom_components/heatpump_optimizer/dhw_charges.py:141 CMP_BOUND: return (headroom, premium) if np.any(premium > 1e-9) else (None, None)
    ADDED UNPINNED custom_components/heatpump_optimizer/dhw_charges.py:141 RETURN_DEL: return (headroom, premium) if np.any(premium > 1e-9) else (None, None)
    ADDED UNPINNED custom_components/heatpump_optimizer/dhw_charges.py:161 CLAMP_DROP: run = max(0.1, p_max * 0.8, p_min if p_min <= p_max else 0.0)
    ADDED UNPINNED custom_components/heatpump_optimizer/dhw_charges.py:161 CMP_BOUND: run = max(0.1, p_max * 0.8, p_min if p_min <= p_max else 0.0)
    ADDED UNPINNED custom_components/heatpump_optimizer/dhw_charges.py:190 GUARD_OFF: if key not in columns:
    ADDED UNPINNED custom_components/heatpump_optimizer/dhw_charges.py:192 RETURN_DEL: return columns[key]
    ADDED UNPINNED custom_components/heatpump_optimizer/dhw_charges.py:256 RETURN_DEL: return dhw_power_kw(self.params, temp, np.where(fills, share, 0.0) * ful
    ADDED UNPINNED custom_components/heatpump_optimizer/dhw_charges.py:297 GUARD_OFF: if not k % 8:
    ADDED UNPINNED custom_components/heatpump_optimizer/dhw_planner.py:1023 BOOLOP: if self._beside_kw is None and (beside_kw := beside_series(derate, space
    ADDED UNPINNED custom_components/heatpump_optimizer/dhw_planner.py:1023 GUARD_OFF: if self._beside_kw is None and (beside_kw := beside_series(derate, space
    ADDED UNPINNED custom_components/heatpump_optimizer/dhw_planner.py:1421 CLAMP_DROP: demand = np.zeros(n_steps) if space_demand is None else np.clip(np.asarr
    ADDED UNPINNED custom_components/heatpump_optimizer/dhw_planner.py:1455 CLAMP_DROP: slope = np.divide(g(p_dhw_max) - g(np.minimum(headroom, p_dhw_max)), ove
    ADDED UNPINNED custom_components/heatpump_optimizer/dhw_planner.py:1456 CMP_BOUND: out=np.ones(n_steps), where=over > 0)
    ADDED UNPINNED custom_components/heatpump_optimizer/dhw_planner.py:1597 RETURN_DEL: return self._dhw_plan_temps(plan, initial_temp, ctx.outdoor_temps, draw_
    ADDED UNPINNED custom_components/heatpump_optimizer/diagnosis.py:71 GUARD_OFF: if model.params.two_zone_enabled or model.params.nzone_active:
    ADDED UNPINNED custom_components/heatpump_optimizer/duty_legs.py:43 CONST: LEG_TOLERANCE_MINUTES = 1e-6
    ADDED UNPINNED custom_components/heatpump_optimizer/duty_legs.py:85 CMP_BOUND: return minutes < bound - LEG_TOLERANCE_MINUTES
    ADDED UNPINNED custom_components/heatpump_optimizer/duty_legs.py:85 RETURN_DEL: return minutes < bound - LEG_TOLERANCE_MINUTES
    ADDED UNPINNED custom_components/heatpump_optimizer/duty_legs.py:392 GUARD_OFF: if not rule.served:
    ADDED UNPINNED custom_components/heatpump_optimizer/duty_legs.py:400 RETURN_DEL: return unserved
    ADDED UNPINNED custom_components/heatpump_optimizer/duty_legs.py:411 RETURN_DEL: return space
    ADDED UNPINNED custom_components/heatpump_optimizer/duty_legs.py:415 CONST: _SERVED_ROUNDS = 3
    ADDED UNPINNED custom_components/heatpump_optimizer/duty_legs.py:429 GUARD_OFF: if served is space:
    ADDED UNPINNED custom_components/heatpump_optimizer/duty_legs.py:433 RETURN_DEL: return served_heating(space, dhw_kw, floor, rule), bounds
    ADDED UNPINNED custom_components/heatpump_optimizer/duty_switch.py:734 RETURN_DEL: return _kept_leg(rec, duty, now, rule, legs[i:], start, observed, late_m
    ADDED UNPINNED custom_components/heatpump_optimizer/duty_switch.py:760 CMP_BOUND*2: if 0.0 <= age_min < keep or duty_legs.short_of(_kept_minutes(legs, start
    ADDED UNPINNED custom_components/heatpump_optimizer/duty_switch.py:760 GUARD_OFF: if 0.0 <= age_min < keep or duty_legs.short_of(_kept_minutes(legs, start
    ADDED UNPINNED custom_components/heatpump_optimizer/duty_switch.py:799 GUARD_OFF: if leg in (duty, "idle"):
    ADDED UNPINNED custom_components/heatpump_optimizer/duty_switch.py:801 CMP_BOUND: elif at + minutes > elapsed:
    ADDED UNPINNED custom_components/heatpump_optimizer/duty_switch.py:801 GUARD_OFF: elif at + minutes > elapsed:
    ADDED UNPINNED custom_components/heatpump_optimizer/duty_switch.py:802 CMP_BOUND: if at <= elapsed:
    ADDED UNPINNED custom_components/heatpump_optimizer/duty_switch.py:802 GUARD_OFF: if at <= elapsed:
    ADDED UNPINNED custom_components/heatpump_optimizer/duty_switch.py:804 CLAMP_DROP*2: return at - elapsed + (0.0 if begun is None else min(max(elapsed - begun
    ADDED UNPINNED custom_components/heatpump_optimizer/duty_switch.py:804 RETURN_DEL: return at - elapsed + (0.0 if begun is None else min(max(elapsed - begun
    ADDED UNPINNED custom_components/heatpump_optimizer/early_cutoff.py:213 CLAMP_DROP: held.cut_at = min(held.cut_at, now)  # the clock was set back: the off t
    ADDED UNPINNED custom_components/heatpump_optimizer/external_heat.py:295 CMP_BOUND*2: if not 0.0 < dt_h <= max_sample_h:
    ADDED UNPINNED custom_components/heatpump_optimizer/external_heat.py:295 GUARD_OFF: if not 0.0 < dt_h <= max_sample_h:
    ADDED UNPINNED custom_components/heatpump_optimizer/external_heat.py:299 GUARD_OFF: if e is None or not wood_coupled(obs.plant):
    ADDED UNPINNED custom_components/heatpump_optimizer/external_heat.py:310 BOOLOP: if e is None and wood_coupled(obs.plant):
    ADDED UNPINNED custom_components/heatpump_optimizer/external_heat.py:310 GUARD_OFF: if e is None and wood_coupled(obs.plant):
    ADDED UNPINNED custom_components/heatpump_optimizer/external_heat.py:312 RETURN_DEL: return account_provenance(e, held[0], prev, obs, max_sample_h)
    ADDED UNPINNED custom_components/heatpump_optimizer/external_heat.py:602 GUARD_OFF: if elapsed < 0.0:  # the clock was set back: the fade starts again, and 
    ADDED UNPINNED custom_components/heatpump_optimizer/fabric_learning.py:96 CONST: HOUSE_LOSS_MIN_DELTA = 6.0
    ADDED UNPINNED custom_components/heatpump_optimizer/fabric_learning.py:99 CONST: HOUSE_LOSS_MAX_RESIDUAL = 1.0  # °C
    ADDED UNPINNED custom_components/heatpump_optimizer/fabric_learning.py:109 CMP_BOUND: if abs(residual) <= HOUSE_LOSS_MAX_RESIDUAL:
    ADDED UNPINNED custom_components/heatpump_optimizer/fabric_learning.py:109 GUARD_OFF: if abs(residual) <= HOUSE_LOSS_MAX_RESIDUAL:
    ADDED UNPINNED custom_components/heatpump_optimizer/fabric_learning.py:116 RETURN_DEL: return True
    ADDED UNPINNED custom_components/heatpump_optimizer/fabric_learning.py:308 CONST: JOINT_GAINS_MIN_DT_VAR = 2.0
    ADDED UNPINNED custom_components/heatpump_optimizer/fabric_learning.py:314 CLAMP_DROP: return max(floor, 1.25 * interval_min / 60.0)
    ADDED UNPINNED custom_components/heatpump_optimizer/fabric_learning.py:314 RETURN_DEL: return max(floor, 1.25 * interval_min / 60.0)
    ADDED UNPINNED custom_components/heatpump_optimizer/fabric_learning.py:330 CMP_BOUND*2: if last is None or not 0.0 < utc_elapsed_seconds(at, last[0]) / 3600.0 <
    ADDED UNPINNED custom_components/heatpump_optimizer/fabric_learning.py:330 GUARD_OFF: if last is None or not 0.0 < utc_elapsed_seconds(at, last[0]) / 3600.0 <
    ADDED UNPINNED custom_components/heatpump_optimizer/fabric_learning.py:334 RETURN_DEL: return True
    ADDED UNPINNED custom_components/heatpump_optimizer/fabric_learning.py:344 CMP_BOUND: if (total := float(n.sum())) < JOINT_GAINS_MIN_SAMPLES:
    ADDED UNPINNED custom_components/heatpump_optimizer/fabric_learning.py:344 GUARD_OFF: if (total := float(n.sum())) < JOINT_GAINS_MIN_SAMPLES:
    ADDED UNPINNED custom_components/heatpump_optimizer/fabric_learning.py:346 CMP_BOUND: per = np.divide(1.0, n, out=np.zeros(24), where=n > 0.0)
    ADDED UNPINNED custom_components/heatpump_optimizer/fabric_learning.py:348 CMP_BOUND: if spread < JOINT_GAINS_MIN_DT_VAR:
    ADDED UNPINNED custom_components/heatpump_optimizer/fabric_learning.py:348 GUARD_OFF: if spread < JOINT_GAINS_MIN_DT_VAR:
    ADDED UNPINNED custom_components/heatpump_optimizer/fabric_learning.py:351 RETURN_DEL: return ua, (y + ua * x) * per, n
    ADDED UNPINNED custom_components/heatpump_optimizer/fabric_learning.py:396 GUARD_OFF: if not moments.add(hour, previous_time, delta_t, z, dt_h) or (fit := mom
    ADDED UNPINNED custom_components/heatpump_optimizer/fabric_learning.py:402 CLAMP_DROP: level = float(np.clip(np.average(g_hat, weights=weight), 0.0, g_hi))
    ADDED UNPINNED custom_components/heatpump_optimizer/fabric_learning.py:404 CLAMP_DROP: target = np.where(weight > 0.0, np.clip(g_hat, 0.0, g_hi), old + level -
    ADDED UNPINNED custom_components/heatpump_optimizer/fabric_learning.py:404 CMP_BOUND: target = np.where(weight > 0.0, np.clip(g_hat, 0.0, g_hi), old + level -
    ADDED UNPINNED custom_components/heatpump_optimizer/fabric_learning.py:405 CLAMP_DROP: new_profile = np.clip(old + HOUSE_LOSS_ALPHA * (target - old), 0.0, g_hi
    ADDED UNPINNED custom_components/heatpump_optimizer/fabric_learning.py:406 RETURN_DEL: return float(scale + HOUSE_LOSS_ALPHA * (target_scale - scale)), [float(
    ADDED UNPINNED custom_components/heatpump_optimizer/fabric_learning.py:411 GUARD_OFF: if not isinstance(stored, list) or len(stored) != 24:
    ADDED UNPINNED custom_components/heatpump_optimizer/fabric_learning.py:414 CLAMP_DROP: return [max(0.0, float(g)) for g in stored]
    ADDED UNPINNED custom_components/heatpump_optimizer/fd_gradient.py:32 GUARD_OFF: if batch is None:
    ADDED UNPINNED custom_components/heatpump_optimizer/fd_gradient.py:36 GUARD_OFF: if isinstance(batch, partial):
    ADDED UNPINNED custom_components/heatpump_optimizer/fd_gradient.py:40 GUARD_OFF: if key not in done:
    ADDED UNPINNED custom_components/heatpump_optimizer/fd_gradient.py:43 RETURN_DEL: return copy.deepcopy(done[key])
    ADDED UNPINNED custom_components/heatpump_optimizer/flow_lift.py:193 CMP_BOUND*2: if 0.0 <= lead <= FLOW_SUPPLY_MAX_C:
    ADDED UNPINNED custom_components/heatpump_optimizer/flow_lift.py:193 GUARD_OFF: if 0.0 <= lead <= FLOW_SUPPLY_MAX_C:
    ADDED UNPINNED custom_components/heatpump_optimizer/flow_lift.py:269 CMP_BOUND*2: if not 0.0 < dt_h <= max_h:
    ADDED UNPINNED custom_components/heatpump_optimizer/flow_lift.py:269 GUARD_OFF: if not 0.0 < dt_h <= max_h:
    ADDED UNPINNED custom_components/heatpump_optimizer/flow_meter.py:254 RETURN_DEL: return {"base": "house_flow_meter_direct_slab"} if zone_bypasses_valve(p
    ADDED UNPINNED custom_components/heatpump_optimizer/grid_fee.py:424 RETURN_DEL: return point if math.isclose(mean, point, rel_tol=1e-9) else mean
    ADDED UNPINNED custom_components/heatpump_optimizer/inputs.py:279 RETURN_DEL: return utc_instant(now) - utc_instant(stamp)
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:230 GUARD_OFF: if price is None or added is None:
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:232 RETURN_DEL: return float(price + added) if fee else float(price)
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:234 GUARD_OFF: if all(p.surplus is None for p in self.pieces):
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:236 RETURN_DEL: return tuple((p.hours, of(p), p.surplus) for p in self.pieces)
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:271 RETURN_DEL: return cast(float, _mean_of(paid, hours)), share
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:301 BOOLOP: if spot is None and (known := reads.spots([start])):
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:301 GUARD_OFF: if spot is None and (known := reads.spots([start])):
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:303 RETURN_DEL: return row
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:309 GUARD_OFF: if first is None or all(v == first for v in values):
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:311 RETURN_DEL: return sum(cast(float, v) * h for v, h in zip(values, hours)) / sum(hour
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:319 RETURN_DEL: return SettledPart(found[0][0], sum(hours), spot, fee, scenario, pieces)
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:324 GUARD_OFF: if held := pending.get("price_steps"):
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:351 CMP_BOUND: row = next((r for r, x in zip(reversed(rows), reversed(offsets)) if x <=
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:357 GUARD_OFF: if len(parts) == 1:
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:359 RETURN_DEL: return parts
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:368 GUARD_OFF: if part.spot is None or part.fee is None:
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:371 RETURN_DEL: return _mean_of(prices, [part.hours for part in parts])
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:644 GUARD_OFF: if first:
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:691 CLAMP_DROP: actual = drawn(over, export_price, float(actual_kwh) / max(float(dt), 1e
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:698 GUARD_OFF: if terms.wood_free:
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:783 CMP_BOUND: if kwh < 1e-6:  # all covered: two accumulated sums leave a residue
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:783 GUARD_OFF: if kwh < 1e-6:  # all covered: two accumulated sums leave a residue
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:785 RETURN_DEL: return {"kwh": kwh, "sek": sum(part["sek"] for part in parts) - covered[
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:870 GUARD_OFF: if at[1]:
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:905 CMP_BOUND: if part.fee is not None and part.fee != 0.0 and bought > 0:
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:905 GUARD_OFF: if part.fee is not None and part.fee != 0.0 and bought > 0:
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:907 BOOLOP: fee_sek = energy * (price - at_spot) if share and part.spot is not None 
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:909 GUARD_OFF: if resistive_line:
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:911 BOOLOP: if share and part.spot is not None:
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:911 GUARD_OFF: if share and part.spot is not None:
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:913 GUARD_OFF: if not np.isfinite(price):
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:1047 BOOLOP: if code == REASON_SOLAR_SURPLUS and covered is not None:
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:1047 GUARD_OFF: if code == REASON_SOLAR_SURPLUS and covered is not None:
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:1049 CMP_BOUND: if covered < 1.0:
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:1049 GUARD_OFF: if covered < 1.0:
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:1052 CMP_BOUND: if kwh <= 0.0:
    ADDED UNPINNED custom_components/heatpump_optimizer/ledger.py:1052 GUARD_OFF: if kwh <= 0.0:
    ADDED UNPINNED custom_components/heatpump_optimizer/narrative.py:232 BOOLOP: if reason == REASON_SOLAR_SURPLUS and covered is not None:
    ADDED UNPINNED custom_components/heatpump_optimizer/narrative.py:232 GUARD_OFF: if reason == REASON_SOLAR_SURPLUS and covered is not None:
    ADDED UNPINNED custom_components/heatpump_optimizer/narrative.py:233 CMP_BOUND: solar = kwh * (covered[i] if i < len(covered) else 0.0)
    ADDED UNPINNED custom_components/heatpump_optimizer/narrative.py:235 CMP_BOUND: if kwh - solar > 1e-9:
    ADDED UNPINNED custom_components/heatpump_optimizer/narrative.py:235 GUARD_OFF: if kwh - solar > 1e-9:
    ADDED UNPINNED custom_components/heatpump_optimizer/off_restore.py:291 GUARD_OFF: if not marks and held.writing.get(key) is marks:
    ADDED UNPINNED custom_components/heatpump_optimizer/open_meteo.py:203 CMP_BOUND*2: if value is None or value < 0.0 or value > max_value:
    ADDED UNPINNED custom_components/heatpump_optimizer/open_meteo.py:203 GUARD_OFF: if value is None or value < 0.0 or value > max_value:
    ADDED UNPINNED custom_components/heatpump_optimizer/open_meteo.py:327 CMP_BOUND*2: return not timedelta(0) <= age < timedelta(minutes=OPEN_METEO_MIN_REFRES
    ADDED UNPINNED custom_components/heatpump_optimizer/open_meteo.py:327 RETURN_DEL: return not timedelta(0) <= age < timedelta(minutes=OPEN_METEO_MIN_REFRES
    ADDED UNPINNED custom_components/heatpump_optimizer/optimizer.py:745 GUARD_OFF: if _engaged(opt):
    ADDED UNPINNED custom_components/heatpump_optimizer/optimizer.py:747 RETURN_DEL: return served if solved is None else solved[1]
    ADDED UNPINNED custom_components/heatpump_optimizer/optimizer.py:749 RETURN_DEL: return np.asarray(run.x, dtype=float)
    ADDED UNPINNED custom_components/heatpump_optimizer/optimizer.py:751 RETURN_DEL: return space, (bounds, *scope[1:])
    ADDED UNPINNED custom_components/heatpump_optimizer/optimizer.py:1563 BOOLOP: _scoped_minimize, batch_objective if jac and memo is not None else None,
    ADDED UNPINNED custom_components/heatpump_optimizer/optimizer.py:2480 GUARD_OFF: if sunny[i]:
    ADDED UNPINNED custom_components/heatpump_optimizer/optimizer.py:2487 BOOLOP: if harsher[i] and not prices[i] <= cheap_cut < dearest:
    ADDED UNPINNED custom_components/heatpump_optimizer/optimizer.py:2487 CMP_BOUND*2: if harsher[i] and not prices[i] <= cheap_cut < dearest:
    ADDED UNPINNED custom_components/heatpump_optimizer/optimizer.py:2487 GUARD_OFF: if harsher[i] and not prices[i] <= cheap_cut < dearest:
    ADDED UNPINNED custom_components/heatpump_optimizer/optimizer.py:4333 BOOLOP: shared = self.model.params.cop_partload_derate and np.any((dhw_power > 1
    ADDED UNPINNED custom_components/heatpump_optimizer/optimizer.py:4333 CMP_BOUND*2: shared = self.model.params.cop_partload_derate and np.any((dhw_power > 1
    ADDED UNPINNED custom_components/heatpump_optimizer/optimizer.py:4334 GUARD_OFF: if not bool(np.any(pinned)) and not coil_replan and not shared:
    ADDED UNPINNED custom_components/heatpump_optimizer/optimizer.py:6532 CLAMP_DROP*2: displaced = max(0.0, space_baseline_cost) + max(0.0, -end.cost)
    ADDED UNPINNED custom_components/heatpump_optimizer/optimizer.py:6533 CLAMP_DROP: start = min(capped, uncapped)
    ADDED UNPINNED custom_components/heatpump_optimizer/optimizer.py:6534 CLAMP_DROP*3: given_up = max(0.0, min(0.0, end.held_over) - start) + max(0.0, -end.cos
    ADDED UNPINNED custom_components/heatpump_optimizer/optimizer.py:6535 CLAMP_DROP*2: return max(start, -min(displaced, given_up))
    ADDED UNPINNED custom_components/heatpump_optimizer/optimizer.py:6535 RETURN_DEL: return max(start, -min(displaced, given_up))
    ADDED UNPINNED custom_components/heatpump_optimizer/plan_slots.py:33 CLAMP_DROP: m = 0 if values is None else min(n, len(values))
    ADDED UNPINNED custom_components/heatpump_optimizer/plan_slots.py:34 GUARD_OFF: if m:
    ADDED UNPINNED custom_components/heatpump_optimizer/plan_slots.py:36 RETURN_DEL: return out
    ADDED UNPINNED custom_components/heatpump_optimizer/plan_slots.py:43 RETURN_DEL: return draw, _aligned(getattr(result, "pv_surplus", None), n)
    ADDED UNPINNED custom_components/heatpump_optimizer/plan_slots.py:49 RETURN_DEL: return share
    ADDED UNPINNED custom_components/heatpump_optimizer/plan_slots.py:54 GUARD_OFF: if not getattr(result, "pv_surplus", None):
    ADDED UNPINNED custom_components/heatpump_optimizer/plan_slots.py:56 RETURN_DEL: return {"pv_export_price": round(result.pv_export_price, 4)}
    ADDED UNPINNED custom_components/heatpump_optimizer/plan_slots.py:70 RETURN_DEL: return paid
    ADDED UNPINNED custom_components/heatpump_optimizer/plan_slots.py:75 RETURN_DEL: return float(sum(p * price for p, price in zip(powers, prices))) * dt_ho
    ADDED UNPINNED custom_components/heatpump_optimizer/plan_slots.py:84 GUARD_OFF: if result.combi_dhw_fraction is None and result.pv_surplus and result.dh
    ADDED UNPINNED custom_components/heatpump_optimizer/plan_slots.py:86 RETURN_DEL: return result
    ADDED UNPINNED custom_components/heatpump_optimizer/process_plant.py:139 GUARD_OFF: if is_zone_place(dst):
    ADDED UNPINNED custom_components/heatpump_optimizer/process_plant.py:220 GUARD_OFF: if zone_place(zone) in zones:
    ADDED UNPINNED custom_components/heatpump_optimizer/process_plant.py:222 BOOLOP: return zones[1] if zone == "lower" and len(zones) > 1 else (zones or ["u
    ADDED UNPINNED custom_components/heatpump_optimizer/process_plant.py:222 CMP_BOUND: return zones[1] if zone == "lower" and len(zones) > 1 else (zones or ["u
    ADDED UNPINNED custom_components/heatpump_optimizer/process_plant.py:222 RETURN_DEL: return zones[1] if zone == "lower" and len(zones) > 1 else (zones or ["u
    ADDED UNPINNED custom_components/heatpump_optimizer/process_plant.py:356 BOOLOP: if is_zone_place(dst) and fed[src] > 1:
    ADDED UNPINNED custom_components/heatpump_optimizer/process_plant.py:356 CMP_BOUND: if is_zone_place(dst) and fed[src] > 1:
    ADDED UNPINNED custom_components/heatpump_optimizer/process_plant.py:356 GUARD_OFF: if is_zone_place(dst) and fed[src] > 1:
    ADDED UNPINNED custom_components/heatpump_optimizer/published_plan.py:27 GUARD_OFF: if TYPE_CHECKING:  # annotations alone: a plan is drawn without loading 
    ADDED UNPINNED custom_components/heatpump_optimizer/published_plan.py:309 RETURN_DEL: return data
    ADDED UNPINNED custom_components/heatpump_optimizer/pv.py:126 GUARD_OFF: if held is None or first is None or not config.enabled:
    ADDED UNPINNED custom_components/heatpump_optimizer/pv.py:130 CMP_BOUND*2: return float(surplus[step]) if 0 <= step < len(surplus) else None
    ADDED UNPINNED custom_components/heatpump_optimizer/pv.py:130 RETURN_DEL: return float(surplus[step]) if 0 <= step < len(surplus) else None
    ADDED UNPINNED custom_components/heatpump_optimizer/pv.py:153 CLAMP_DROP: covered = np.minimum(draw, np.asarray(surplus_kw, dtype=float))
    ADDED UNPINNED custom_components/heatpump_optimizer/pv.py:156 RETURN_DEL: return float(share) if share.ndim == 0 else share
    ADDED UNPINNED custom_components/heatpump_optimizer/pv.py:175 GUARD_OFF: if not np.any(share):
    ADDED UNPINNED custom_components/heatpump_optimizer/pv.py:179 CMP_BOUND: paid = np.where(share > 0, imports - share * import_margin(imports, expo
    ADDED UNPINNED custom_components/heatpump_optimizer/pv.py:180 RETURN_DEL: return float(paid) if paid.ndim == 0 else paid
    ADDED UNPINNED custom_components/heatpump_optimizer/scenario_offer.py:500 BOOLOP: unit_class = pair[1].get("unit_class") if pair and isinstance(pair[1], M
    ADDED UNPINNED custom_components/heatpump_optimizer/scenario_offer.py:502 RETURN_DEL: return _STAT_UNITS.get(unit_class or "", unit)
    ADDED UNPINNED custom_components/heatpump_optimizer/scenario_offer.py:787 RETURN_DEL: return validate_scenario_input(flow.hass, cleaned, current, adopted_curr
    ADDED UNPINNED custom_components/heatpump_optimizer/scenario_savings.py:598 CMP_BOUND: b_coeff = (b_pre / cov_hours / w_mean) * scale_t if b_pre > 0 else 0.0
    ADDED UNPINNED custom_components/heatpump_optimizer/scenario_savings.py:599 CMP_BOUND: c_coeff = (c_pre / cov_hours / w_mean) * scale_t if c_pre > 0 else 0.0
    ADDED UNPINNED custom_components/heatpump_optimizer/scenario_savings.py:619 BOOLOP: if cov["kwh"] > 0 and pre > 0:
    ADDED UNPINNED custom_components/heatpump_optimizer/scenario_savings.py:619 CMP_BOUND*2: if cov["kwh"] > 0 and pre > 0:
    ADDED UNPINNED custom_components/heatpump_optimizer/scenario_savings.py:619 GUARD_OFF: if cov["kwh"] > 0 and pre > 0:
    ADDED UNPINNED custom_components/heatpump_optimizer/scenario_savings.py:620 CLAMP_DROP*2: sek = sek * max(0.0, 1.0 - cov["kwh"] / pre) + cov["sek"] * min(1.0, kwh
    ADDED UNPINNED custom_components/heatpump_optimizer/scenario_savings.py:621 CMP_BOUND: if kwh > 0 or name != SCENARIO_COMFORT_LINE:
    ADDED UNPINNED custom_components/heatpump_optimizer/scenario_savings.py:621 GUARD_OFF: if kwh > 0 or name != SCENARIO_COMFORT_LINE:
    ADDED UNPINNED custom_components/heatpump_optimizer/scenario_savings.py:631 CMP_BOUND: live = ledger.line(month, scenario + COVERED_SUFFIX) if live_h > 0 else 
    ADDED UNPINNED custom_components/heatpump_optimizer/scenario_savings.py:632 CLAMP_DROP: out.append({key: max(0.0, held[key] - live[key]) if key == "kwh" else he
    ADDED UNPINNED custom_components/heatpump_optimizer/scenario_savings.py:634 RETURN_DEL: return out
    ADDED UNPINNED custom_components/heatpump_optimizer/slab_seed.py:128 BOOLOP: if slabs and state.zone_temperatures is not None:
    ADDED UNPINNED custom_components/heatpump_optimizer/slab_seed.py:128 GUARD_OFF: if slabs and state.zone_temperatures is not None:
    ADDED UNPINNED custom_components/heatpump_optimizer/slab_seed.py:134 BOOLOP: floors = params.two_zone_enabled and not params.nzone_active
    ADDED UNPINNED custom_components/heatpump_optimizer/slot_drivers.py:45 CONST: WEATHER_PREHEAT_LOOKAHEAD_H = 12.0
    ADDED UNPINNED custom_components/heatpump_optimizer/slot_drivers.py:47 CONST: PREHEAT_MIN_ROOM_RISE_C = 0.01
    ADDED UNPINNED custom_components/heatpump_optimizer/slot_drivers.py:54 CMP_BOUND: out[: len(rise)] = rise > PREHEAT_MIN_ROOM_RISE_C
    ADDED UNPINNED custom_components/heatpump_optimizer/slot_drivers.py:55 RETURN_DEL: return out
    ADDED UNPINNED custom_components/heatpump_optimizer/slot_drivers.py:61 GUARD_OFF: if surplus is not None:
    ADDED UNPINNED custom_components/heatpump_optimizer/slot_drivers.py:63 CMP_BOUND*2: out[: len(sun)] = (sun > 1e-6) & (sun >= 0.5 * np.asarray(draw, dtype=fl
    ADDED UNPINNED custom_components/heatpump_optimizer/slot_drivers.py:64 RETURN_DEL: return out
    ADDED UNPINNED custom_components/heatpump_optimizer/slot_drivers.py:88 GUARD_OFF: if outdoor is None or targets is None:
    ADDED UNPINNED custom_components/heatpump_optimizer/slot_drivers.py:91 CLAMP_DROP: m = min(n_steps, len(heat_loss_factors))
    ADDED UNPINNED custom_components/heatpump_optimizer/slot_drivers.py:95 CLAMP_DROP: mean = float(np.mean(factor * np.maximum(np.asarray(targets, dtype=float
    ADDED UNPINNED custom_components/heatpump_optimizer/slot_drivers.py:99 CLAMP_DROP: now = factor[i] * max(targets[i] - out[i], 0.0)
    ADDED UNPINNED custom_components/heatpump_optimizer/slot_drivers.py:100 CLAMP_DROP: ahead[i] = need.max() - now > 0.1 * max(now, mean)
    ADDED UNPINNED custom_components/heatpump_optimizer/slot_drivers.py:100 CMP_BOUND: ahead[i] = need.max() - now > 0.1 * max(now, mean)
    ADDED UNPINNED custom_components/heatpump_optimizer/slot_drivers.py:101 RETURN_DEL: return ahead
    ADDED UNPINNED custom_components/heatpump_optimizer/sysid.py:137 GUARD_OFF: if phase not in (PHASE_SETTLING, PHASE_STEP, PHASE_RELAX):
    ADDED UNPINNED custom_components/heatpump_optimizer/sysid.py:139 CMP_BOUND: return max((d for d in (10.0, 15.0, 30.0) if d <= configured_min), defau
    ADDED UNPINNED custom_components/heatpump_optimizer/sysid.py:139 RETURN_DEL: return max((d for d in (10.0, 15.0, 30.0) if d <= configured_min), defau
    ADDED UNPINNED custom_components/heatpump_optimizer/sysid.py:1191 GUARD_OFF: if not np.isfinite(cost4):
    ADDED UNPINNED custom_components/heatpump_optimizer/sysid.py:1300 CONST: UNMETERED_WEIGHT_CAP = 0.5
    ADDED UNPINNED custom_components/heatpump_optimizer/sysid.py:1350 CLAMP_DROP: weight if result.heat_metered else min(weight, UNMETERED_WEIGHT_CAP),
    ADDED UNPINNED custom_components/heatpump_optimizer/sysid.py:1418 CMP_BOUND: (t for t in (probe.probe_since(), probe_run and probe_run.timestamp()) i
    ADDED UNPINNED custom_components/heatpump_optimizer/sysid.py:1486 CMP_BOUND*2: if days is None or not 0.0 <= days < cfg.min_days_between_runs:
    ADDED UNPINNED custom_components/heatpump_optimizer/sysid.py:1486 GUARD_OFF: if days is None or not 0.0 <= days < cfg.min_days_between_runs:
    ADDED UNPINNED custom_components/heatpump_optimizer/sysid.py:1641 CMP_BOUND: few = cheap_night_cycles(cfg, now, price_horizon, settle) < (PROBE_MIN_C
    ADDED UNPINNED custom_components/heatpump_optimizer/sysid.py:1642 RETURN_DEL: return TOO_FEW_HOURS_REASONS[kind] if few else None
    ADDED UNPINNED custom_components/heatpump_optimizer/sysid.py:1664 BOOLOP: gated = ok and experiment.kind != KIND_FIT
    ADDED UNPINNED custom_components/heatpump_optimizer/sysid.py:1686 CMP_BOUND: if left < PROBE_MIN_CYCLES:
    ADDED UNPINNED custom_components/heatpump_optimizer/sysid.py:1686 GUARD_OFF: if left < PROBE_MIN_CYCLES:
    ADDED UNPINNED custom_components/heatpump_optimizer/sysid.py:1691 CLAMP_DROP: replace(experiment.config, step_hours=min(experiment.config.step_hours, 
    ADDED UNPINNED custom_components/heatpump_optimizer/sysid.py:1730 GUARD_OFF: if experiment._first_command is None:
    ADDED UNPINNED custom_components/heatpump_optimizer/sysid.py:1732 CLAMP_DROP: index = min(int((elapsed - experiment._first_command) / CYCLE_HOURS + 0.
    ADDED UNPINNED custom_components/heatpump_optimizer/sysid.py:1746 RETURN_DEL: return f"ceiling probe ran {ran_h:.1f} h at {experiment._step_power:.2f}
    ADDED UNPINNED custom_components/heatpump_optimizer/sysid.py:2716 CMP_BOUND: heat_metered=all(s.measured or not s.power_kw > 0.0 for s in usable),
    ADDED UNPINNED custom_components/heatpump_optimizer/sysid.py:2784 BOOLOP: stands = self._commanded_at is not None and 0.0 <= utc_elapsed_seconds(n
    ADDED UNPINNED custom_components/heatpump_optimizer/sysid.py:2784 CMP_BOUND*2: stands = self._commanded_at is not None and 0.0 <= utc_elapsed_seconds(n
    ADDED UNPINNED custom_components/heatpump_optimizer/sysid.py:2785 RETURN_DEL: return due if stands else experiment_interval(configured_min, self.phase
    ADDED UNPINNED custom_components/heatpump_optimizer/thermal_model.py:270 CLAMP_DROP: g, thermal_mass_kwh_per_k=max(g.thermal_mass_kwh_per_k, THERMAL_MASS_FLO
    ADDED UNPINNED custom_components/heatpump_optimizer/thermal_model.py:271 CLAMP_DROP: slab_mass_kwh_per_k=max(g.slab_mass_kwh_per_k, THERMAL_MASS_FLOOR) if g.
    ADDED UNPINNED custom_components/heatpump_optimizer/thermal_model.py:273 GUARD_OFF: if len(self.zone_loss_ratios) != len(self.zone_groups):
    ADDED UNPINNED custom_components/heatpump_optimizer/thermal_model.py:410 GUARD_OFF: if self.nzone_active and throttling and zone_bypasses_valve(self):
    ADDED UNPINNED custom_components/heatpump_optimizer/thermal_model.py:421 BOOLOP: elif self.several_zones and self.wood_tank_configured:
    ADDED UNPINNED custom_components/heatpump_optimizer/thermal_model.py:421 GUARD_OFF: elif self.several_zones and self.wood_tank_configured:
    ADDED UNPINNED custom_components/heatpump_optimizer/thermal_model.py:634 RETURN_DEL: return bool(self.zone_groups)
    ADDED UNPINNED custom_components/heatpump_optimizer/thermal_model.py:639 CMP_BOUND: return len(self.zone_groups) > 1 if self.nzone_active else self.two_zone
    ADDED UNPINNED custom_components/heatpump_optimizer/thermal_model.py:639 RETURN_DEL: return len(self.zone_groups) > 1 if self.nzone_active else self.two_zone
    ADDED UNPINNED custom_components/heatpump_optimizer/thermal_model.py:658 GUARD_OFF: if self.nzone_active:
    ADDED UNPINNED custom_components/heatpump_optimizer/thermal_model.py:870 BOOLOP: if (cached := self._dhw_inlet_cache) is not None and cached[0] == key:
    ADDED UNPINNED custom_components/heatpump_optimizer/thermal_model.py:870 GUARD_OFF: if (cached := self._dhw_inlet_cache) is not None and cached[0] == key:
    ADDED UNPINNED custom_components/heatpump_optimizer/thermal_model.py:2093 RETURN_DEL: return heat
    ADDED UNPINNED custom_components/heatpump_optimizer/thermal_model.py:2113 GUARD_OFF: if measured_kw is not None:
    ADDED UNPINNED custom_components/heatpump_optimizer/thermal_model.py:2116 RETURN_DEL: return _nzone_pump_heat(model, power, power if level_kw is None else lev
    ADDED UNPINNED custom_components/heatpump_optimizer/thermal_model.py:2534 RETURN_DEL: return dhw_added_power_kw(params, temp, 0.0, heat_per_cop, cop, beside_k
    ADDED UNPINNED custom_components/heatpump_optimizer/thermal_model.py:2542 CLAMP_DROP*2: heat_per_cop = np.minimum(heat_per_cop, np.maximum(cap - heat_per_cop_kw
