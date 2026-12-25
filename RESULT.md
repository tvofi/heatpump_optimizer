head=870f57cbe08fdcb8642ac932879ef7c4c5bad96f
main=88b4b39842
VERDICT: FAIL
Reason: seven of ten files end in uncaught exceptions on this head (missing attributes dhw_everyday_max_c, clamp_planned_levels on None; TypeError on _lim_refused limits kwarg); features_model and features_dhw also print FAIL lines. Not a PATH problem: the runs use PYTHONPATH=tests/hastub, python3 without -I.

features_dhw rc=1 seconds=133
features_plan rc=1 seconds=1
features_model rc=1 seconds=77
features_actuation rc=1 seconds=1
features_surface rc=1 seconds=4
features_inputs rc=1 seconds=36
block_duty rc=1 seconds=13
manual_plan rc=0 seconds=16
entities rc=1 seconds=1580
features rc=1 seconds=750

Planned commands: features_dhw features_plan features_model features_actuation features_surface features_inputs block_duty manual_plan entities features (each run whole, PYTHONPATH=tests/hastub, python3 tests/<name>.py, all ten ran, none NOT RUN)

== features_dhw.log (rc!=0), last 40 lines
    |   ok   a plan whose cheapest steps open on an Off hour runs its due disinfection cycle where the whole hold fits: 60 C for three steps, asked of the store at no Off step, and the pump rests through the Off hour
    |   ok   no step of a combi store's plan asks a 6 kW pump for more than 6 kW, heating and hot water together: at one price, pinned on for both, with a least draw, and through a disinfection cycle
    |   ok   where every third step is Off no stretch holds a cycle: none is planned, none is claimed, and nothing goes over the user's limit; the timer still runs, so it stays due
    |   ok   a cycle is placed where the pump may run for its whole hold: with steps 3 and 7 Off a hold of two more steps starts at 0 or 4 alone; a tank already hot may finish its hold at step 0; no such stretch, no start; null: a tank of its own, or no Off window, is asked as before
    |   FAIL the batch walks a combi store to the same limit as the scalar step, one zone, two and zone groups: over the user's only for small radiators in the cold  [{('one zone', 45.0, -15.0, 45.0): (44.236, 44.236), ('one zone', 15.0, 0.0, 45.0): (45.0, 45.0), ('two zones', 45.0, -15.0, 36.0): (36.71, 36.71), ('two zones', 15.0, 0.0, 36.0): (36.0, 36.0), ('two groups', 45.0, -15.0, 36.0): (38.643, 38.643), ('two groups', 15.0, 0.0, 36.0): (36.0, 36.0)}]
    | Traceback (most recent call last):
    |   File "<repo>/tests/features_dhw.py", line 889, in <module>
    |     _lim_kwh, _lim_top, _lim_n = _lim_refused(np.where(np.arange(96) < 32, 0.4, 2.2))[:3]
    |                                  ~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "<repo>/tests/features_dhw.py", line 878, in _lim_refused
    |     walk(**{k: v for k, v in shipped.items() if k != "end_state"})
    |     ~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "<repo>/custom_components/heatpump_optimizer/thermal_model.py", line 4296, in simulate_trajectory_with_dhw
    |     state = step(buffer_exo_kw=exo_i)
    |   File "<repo>/custom_components/heatpump_optimizer/thermal_model.py", line 3676, in simulate_step
    |     ) if two_zone else self._simulate_step_single(
    |                        ~~~~~~~~~~~~~~~~~~~~~~~~~~^
    |         state, electrical_power, outdoor_temp, wind_speed, precipitation, solar_radiation, dt, external_heat_kw,
    |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |         humidity, hour_of_day, measured_heat_kw, valve_target, exo_kw, source,
    |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |         cop, u_first, q_solar, room_heat_kw, level_kw, limits)
    |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "<repo>/custom_components/heatpump_optimizer/thermal_model.py", line 3486, in _simulate_step_single
    |     q_slab, dT_buf, refused, source_kw = single_valve_rates(
    |                                          ~~~~~~~~~~~~~~~~~~^
    |         p, new_buf, state.slab_temperature, thermal_power + buffer_exo_kw,
    |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |         outdoor_temp, u_eff, valve_target, dt_hours, source,
    |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |         emitter_factor=self._emitter_factor, room_heat_kw=room_heat_kw, pump_kw=pump_heat_kw, limits=limits,
    |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |     )
    |     ^
    |   File "<repo>/custom_components/heatpump_optimizer/valve_store.py", line 381, in single_valve_rates
    |     dT_buf, refused = tank_charge_rate(
    |                       ~~~~~~~~~~~~~~~~^
    |         p, dT_buf, thermal_power if pump_kw is None else pump_kw, T_buf, c_buf, dt_hours, flow_set, limits=limits)
    |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    | TypeError: _lim_refused.<locals>.<lambda>() got an unexpected keyword argument 'limits'
== features_plan.log (rc!=0), last 40 lines
    | -- minimum heating and hot-water mode legs (R11-OWNER-MODE-LEGS, #3859)
    | Traceback (most recent call last):
    |   File "<repo>/tests/features_plan.py", line 192, in <module>
    |     _ml_t1 = {name: _ml_writes(plans, options) for name, (plans, options) in {
    |                     ~~~~~~~~~~^^^^^^^^^^^^^^^^
    |   File "<repo>/tests/features_plan.py", line 181, in _ml_writes
    |     _asyncio.run(run())
    |     ~~~~~~~~~~~~^^^^^^^
    |   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/runners.py", line 205, in run
    |     return runner.run(main)
    |            ~~~~~~~~~~^^^^^^
    |   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/runners.py", line 128, in run
    |     return self._loop.run_until_complete(task)
    |            ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^
    |   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/base_events.py", line 720, in run_until_complete
    |     return future.result()
    |            ~~~~~~~~~~~~~^^
    |   File "<repo>/tests/features_plan.py", line 173, in run
    |     await _sa_pa.apply(c, now)
    |   File "<repo>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1832, in apply
    |     await _arbitrate(coord, held, inp, mode, now, faulted)
    |   File "<repo>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1859, in _arbitrate
    |     await _command(coord, inp, desired(coord, inp, served, now, frost=held.frost_holding), now)
    |   File "<repo>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1739, in _command
    |     done = await _write(coord, inp, slot, getattr(command, slot), now, command, release=release) and done
    |            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "<repo>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1606, in _write
    |     _report_write(duty_switch.record_for(coord), boost.held_for(coord), held, inp, slot, recorded, now, command,
    |     ~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |                   "release" if release else reason)
    |                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "<repo>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1644, in _report_write
    |     target_demand=_reads_below(room, planned) if target == "space" else _reads_below(tank, _dhw_target(inp)),
    |                                                                                            ~~~~~~~~~~~^^^^^
    |   File "<repo>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1120, in _dhw_target
    |     return dhw_step_target_c(inp.params, cycle, _grid(inp, "dhw_setpoint"))
    |   File "<repo>/custom_components/heatpump_optimizer/thermal_model.py", line 1940, in dhw_step_target_c
    |     (max(params.dhw_setpoint, params.dhw_everyday_max_c), params.dhw_everyday_max_c) if target is None
    |                               ^^^^^^^^^^^^^^^^^^^^^^^^^
    | AttributeError: 'types.SimpleNamespace' object has no attribute 'dhw_everyday_max_c'
== features_model.log (rc!=0), last 40 lines
    |   ok   the hot-water and top-up inverses undo the floored forward law, with and without the outlet's taper
    |   ok   refill_power_kwh never asks more electricity than the heat it buys, either sign; a warm refill and no heat read as before
    |   ok   the pump's heat now is the delivered heat: floored at the draw
    |   ok   every production call of a power inverse carries the COP that floors it
    |   ok   the planner's coil credit is the walk's own, a wood tank too small to give it included
    |   ok   the space solve's simulations derate at space + hot water, scalar, batch and published walk to the bit
    |   ok   a combi store's hot-water charge beside space heat is derated at the level of both
    |   ok   a walk of the hot water as planned charges the combi store at its own draw, the space leg still at the level of both
    |   ok   the buffer-cap repair replays and cuts at space + hot water: a two-leg step keeps a higher cap, no derate reads neither
    |   ok   a hot-water fill to the ceiling lands on it at derate 0 and 0.2, a floored COP included
    |   ok   a simulation carries the hot-water requirement where a disinfection cycle takes it over a combi store's limit, and only there
    |   ok   the solver hands its simulations the hot-water plan's draw, and nothing where there is none
    |   ok   4769 sweep: no modelled store passes its own ceiling at full power or its floor at the tap, over every plant shape
    |   ok   4769 sweep: a wood tank stays between inlet and its 95 C ceiling, and every COP reader at or under Carnot over -25..20 C
    |   ok   no derate takes no factor, no flux asks no bound, a step takes one COP, and a light unvalved slab reads alike in the batch
    |   ok   a space-off step publishes its bare COP whatever hot water draws
    |   ok   a wood tank's batch track is the scalar walk's
    |   ok   the combi's floor is the lower of inlet and room: a room under the inlet lets the tank give more
    |   ok   flow_setpoint_for_level: idle, a missing or non-finite figure and a thin band hold the ceiling; between them it slides; a floor above the ceiling never lifts it
    |   ok   near the outlet's ceiling the taper binds the forward law, its per-COP reading, and the top-up, which never turns negative
    |   ok   a zero COP prices a refill, a battery charge and a step finitely, at the floor each reads COP at
    |   FAIL the combi flux a published plan is scored on is derated at space + hot water, one and two zones; at derate 0 the level is not read  [{(False, 0.0): (True, True, True), (False, 0.3): (False, False, False), (True, 0.0): (True, True, True), (True, 0.3): (False, False, False)}]
    |   ok   the flux exchange hands the space step a combi flux derated at the level of both legs
    | Traceback (most recent call last):
    |   File "<repo>/tests/features_model.py", line 7767, in <module>
    |     _pl_opt._combi_flux_exchange(
    |     ~~~~~~~~~~~~~~~~~~~~~~~~~~~~^
    |         _NS_P6(model=_cl_m, config=None, _pv_surplus=None, _price_known=None, _dhw_requirement=None, _space_avail=None,
    |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |     ...<2 lines>...
    |                heat_loss_factors=None, solar_gains=None, room_heat_kw=None, second_source=None),
    |                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |         _NS_P6(charge_runs=None, builds={}), _lx_sp, _lx_dw, np.ones(4), 5.0)
    |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "<repo>/custom_components/heatpump_optimizer/optimizer.py", line 1998, in _combi_flux_exchange
    |     fastest = _cycle_flux(opt, h, space_power, draw_rates, p_max)
    |   File "<repo>/custom_components/heatpump_optimizer/optimizer.py", line 1935, in _cycle_flux
    |     p_max, model.params.min_electrical_power, opt.config.clamp_planned_levels, h.power_caps_extra, h.off_steps)[0])
    |                                               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    | AttributeError: 'NoneType' object has no attribute 'clamp_planned_levels'
== features_actuation.log (rc!=0), last 40 lines
    |   ok   at a level boundary the hour and the price are read again: a price past the cutoff before the third level ends the sweep with two held, a price gone unread before the fourth with three, and an hour outside the night window ends it too; nothing is aborted and the levels held are counted
    |   ok   a sweep's level index is clamped at both ends of its run: a pass at or minutes into the step, before the first boundary, holds the first level (not the last), and a tick landing a cycle or more past the last level holds the last one, still running, rather than indexing past the levels
    |   ok   the first level runs on the start's own judgement: a price that turned dear by its command still holds it, and the second boundary ends the sweep with one
    |   ok   successive presses complete the set: of three levels the night admits, the three holding the fewest rows at the arm run (2.5, 1.75 and 3.25 kW; the bottom and the top, with 2 and 3 rows, wait), still in run order
    |   ok   a probe's outcome is worded as before, and its step power is not the sweep's to set
    |   ok   the experiment's action has one owner: the plan's action with the command, its normalised power, the supply it books, the experiment's mode, its kind, and the experiment as both channels' reason; a zero command books the supply off and a zero band top does not divide by zero
    |   ok   pass_origin maps the sweep kind to the sweep origin, whatever duty the pass served; draw_range's routing reads the same word
    | Traceback (most recent call last):
    |   File "<repo>/tests/features_actuation.py", line 1316, in <module>
    |     _sw_held, _sw_held_floors, _sw_held_c, _sw_held_p = _sw_hold({"kind": "power_sweep"})
    |                                                         ~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "<repo>/tests/features_actuation.py", line 1311, in _sw_hold
    |     written.append(sorted({pump.minute(_SW_T0 + timedelta(minutes=minutes * i + m)) for m in range(minutes)}))
    |                            ~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "<repo>/tests/features_actuation.py", line 1289, in minute
    |     _mr_aio.run(_mr_pa._arbitrate(c, self.held, c.arbiter_inputs(), "control", now))
    |     ~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/runners.py", line 205, in run
    |     return runner.run(main)
    |            ~~~~~~~~~~^^^^^^
    |   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/runners.py", line 128, in run
    |     return self._loop.run_until_complete(task)
    |            ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^
    |   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/base_events.py", line 720, in run_until_complete
    |     return future.result()
    |            ~~~~~~~~~~~~~^^
    |   File "<repo>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1859, in _arbitrate
    |     await _command(coord, inp, desired(coord, inp, served, now, frost=held.frost_holding), now)
    |                                ~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "<repo>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1159, in desired
    |     dhw = _dhw_write(inp)
    |   File "<repo>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1110, in _dhw_write
    |     return None if _grid(inp, "dhw_setpoint") is None else _dhw_target(inp)
    |                                                            ~~~~~~~~~~~^^^^^
    |   File "<repo>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1120, in _dhw_target
    |     return dhw_step_target_c(inp.params, cycle, _grid(inp, "dhw_setpoint"))
    |   File "<repo>/custom_components/heatpump_optimizer/thermal_model.py", line 1940, in dhw_step_target_c
    |     (max(params.dhw_setpoint, params.dhw_everyday_max_c), params.dhw_everyday_max_c) if target is None
    |                               ^^^^^^^^^^^^^^^^^^^^^^^^^
    | AttributeError: 'types.SimpleNamespace' object has no attribute 'dhw_everyday_max_c'
== features_surface.log (rc!=0), last 40 lines
    | heatpump_optimizer_test_entry_pump_duty: stored instant 2026-01-11T04:45:00+00:00 is ahead of the clock; bounded to 2026-01-10T06:00:00+00:00
    | heatpump_optimizer_test_entry_pump_duty: stored instant 2026-01-11T05:00:00+00:00 is ahead of the clock; bounded to 2026-01-10T06:00:00+00:00
    | heatpump_optimizer_test_entry_pump_duty: stored instant 2026-01-11T05:15:00+00:00 is ahead of the clock; bounded to 2026-01-10T06:00:00+00:00
    | heatpump_optimizer_test_entry_pump_duty: stored instant 2026-01-11T05:30:00+00:00 is ahead of the clock; bounded to 2026-01-10T06:00:00+00:00
    |   ok   frost hold replay: over 24 h no turn_off lands while the latch is set, where main writes some; the latch was set for the cold and the stale stretches and not at a warm 00:00; null control: opted out, the switch calls are main's
    |   figure: frost hold replay: turn_off while latched 0 (main 34), latched minutes 1020 of 1440, turn_off in all 14 (main 48); opted out == main: True
    | Traceback (most recent call last):
    |   File "<repo>/tests/features_surface.py", line 1853, in <module>
    |     _fh_tuya = _fh_pass()
    |   File "<repo>/tests/features_surface.py", line 1848, in _fh_pass
    |     _pa_run(coord, 0)
    |     ~~~~~~~^^^^^^^^^^
    |   File "<repo>/tests/plants.py", line 324, in _pa_run
    |     _pa_aio.run(_pa.apply(coord, _PA_T0 + timedelta(minutes=minutes)))
    |     ~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/runners.py", line 205, in run
    |     return runner.run(main)
    |            ~~~~~~~~~~^^^^^^
    |   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/runners.py", line 128, in run
    |     return self._loop.run_until_complete(task)
    |            ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^
    |   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/base_events.py", line 720, in run_until_complete
    |     return future.result()
    |            ~~~~~~~~~~~~~^^
    |   File "<repo>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1832, in apply
    |     await _arbitrate(coord, held, inp, mode, now, faulted)
    |   File "<repo>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1859, in _arbitrate
    |     await _command(coord, inp, desired(coord, inp, served, now, frost=held.frost_holding), now)
    |                                ~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "<repo>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1159, in desired
    |     dhw = _dhw_write(inp)
    |   File "<repo>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1110, in _dhw_write
    |     return None if _grid(inp, "dhw_setpoint") is None else _dhw_target(inp)
    |                                                            ~~~~~~~~~~~^^^^^
    |   File "<repo>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1120, in _dhw_target
    |     return dhw_step_target_c(inp.params, cycle, _grid(inp, "dhw_setpoint"))
    |   File "<repo>/custom_components/heatpump_optimizer/thermal_model.py", line 1940, in dhw_step_target_c
    |     (max(params.dhw_setpoint, params.dhw_everyday_max_c), params.dhw_everyday_max_c) if target is None
    |                               ^^^^^^^^^^^^^^^^^^^^^^^^^
    | AttributeError: 'types.SimpleNamespace' object has no attribute 'dhw_everyday_max_c'
== features_inputs.log (rc!=0), last 40 lines
    |   ok   a plain draw is learned alike with and without the counter: its booking, both day-type profiles and their day counts, on a Saturday and after a charge's provisional fold
    |   ok   the meter's hot-water step: an unobserved space-plan cycle the tank rose past the band over is all hot water (2 kWh), a flat one is no hot water but may have been all of it (max 2 kWh), an observed hot-water cycle is hot water flat or not; a counter not declared to see the hot water, or one unread at the previous cycle, gives none, as does a caller that does not say (the default) and a meter that never read; a counter that did not move is a step of none
    |   ok   a counter unread at the previous cycle gives no step even when it reads now and has risen since its last read two cycles back; read at every cycle, the last cycle's 2 kWh is its step
    |   ok   an unflagged fall is held, an unheated interval ending exactly DHW_CHARGE_SETTLE_HOURS after it joins the wait, and the next unheated one releases all three as booked without the counter
    |   ok   the coordinator's cycle read gives the learner the counter's hot-water step where the counter is declared to see the hot water; not declared, or with the immersion element on, none
    |   ok   the coordinator's cycle hands the DHW learner the counter's hot-water step once it read at two cycles and is declared to see the hot water (2 kWh over a flat tank: none evidenced, all of it possible); a counter not declared to see it hands none, and the first cycle none
    | 
    | -- R11-OUTSIDE-HYBRID-SOURCE-P2 part E (#4001, Markus8510): the external-heat slot read by its unit
    |   ok   part E: a W or kW power reading in the external-heat slot is accepted, unit carried, not range-gated as a flue temperature (#4001)
    |   ok   part E: a temperature reading is still gated at FLUE_RANGE_C, in degC and in degF converted (#4001)
    |   ok   part E null control: a unitless reading is gated at FLUE_RANGE_C as before (#4001)
    |   ok   part E: FLUE_RANGE_C's upper end is inside the window, a hair above it is not (#4202)
    |   ok   part E: a power sensor reads on above 100 W: 12 kW and 12000 W on, 31 W and 0.031 kW of standby off (#4001)
    |   ok   part E: a unitless 0/1 reads off/on; any other unitless number is a flue probe exactly as before (12 off, 45 and 900 on) (#4001)
    |   ok   part E: a degC flue probe reads as before, a degF one converted once, and an energy unit reads nothing (#4001)
    |   ok   part E null control: an absent or unavailable slot reads nothing, as before (#4001)
    | 
    | -- a stale reading keeps its value and withholds its ok_value, at every coordinator site (R11-D3-PINS-ok-value)
    |   ok   census precondition: every coordinator ok_value line is a dhw/buffer/solar reading or an inline read of a census key by the census's read, and every census key's read applies an age limit
    |   ok   a reading past its age limit is stale, keeps its value, and its ok_value is None, on every key the coordinator reads ok_value from (R11-D3-PINS-ok-value)
    |   ok   null control: a fresh reading on the same keys is ok and its ok_value equals its value
    | 
    | -- R11-OUTSIDE-DHW-EVIDENCE-P3 (#4243, outside report): the duty role beyond the step ledger
    | Traceback (most recent call last):
    |   File "<repo>/tests/features_inputs.py", line 2442, in <module>
    |     _ep_own = {k: _ep_row("hot_water", False, o) for k, o in _ep_sel.items()}
    |                   ~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
    |   File "<repo>/tests/features_inputs.py", line 2437, in _ep_row
    |     cmd = _ep_pa.desired(coord, coord.inp, served, now, frost=frost)
    |   File "<repo>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1159, in desired
    |     dhw = _dhw_write(inp)
    |   File "<repo>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1110, in _dhw_write
    |     return None if _grid(inp, "dhw_setpoint") is None else _dhw_target(inp)
    |                                                            ~~~~~~~~~~~^^^^^
    |   File "<repo>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1120, in _dhw_target
    |     return dhw_step_target_c(inp.params, cycle, _grid(inp, "dhw_setpoint"))
    |   File "<repo>/custom_components/heatpump_optimizer/thermal_model.py", line 1940, in dhw_step_target_c
    |     (max(params.dhw_setpoint, params.dhw_everyday_max_c), params.dhw_everyday_max_c) if target is None
    |                               ^^^^^^^^^^^^^^^^^^^^^^^^^
    | AttributeError: 'types.SimpleNamespace' object has no attribute 'dhw_everyday_max_c'
== block_duty.log (rc!=0), last 40 lines
    |   File "<repo>/tests/block_duty.py", line 2473, in <module>
    |     raise SystemExit(main())
    |                      ~~~~^^
    |   File "<repo>/tests/block_duty.py", line 1009, in main
    |     _ledger_kept()
    |     ~~~~~~~~~~~~^^
    |   File "<repo>/tests/block_duty.py", line 2432, in _ledger_kept
    |     _dl_settled(_dl_ctl)
    |     ~~~~~~~~~~~^^^^^^^^^
    |   File "<repo>/tests/plants.py", line 339, in _pa_settled
    |     _pa_run(coord, minutes)
    |     ~~~~~~~^^^^^^^^^^^^^^^^
    |   File "<repo>/tests/plants.py", line 324, in _pa_run
    |     _pa_aio.run(_pa.apply(coord, _PA_T0 + timedelta(minutes=minutes)))
    |     ~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/runners.py", line 205, in run
    |     return runner.run(main)
    |            ~~~~~~~~~~^^^^^^
    |   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/runners.py", line 128, in run
    |     return self._loop.run_until_complete(task)
    |            ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^
    |   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/base_events.py", line 720, in run_until_complete
    |     return future.result()
    |            ~~~~~~~~~~~~~^^
    |   File "<repo>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1832, in apply
    |     await _arbitrate(coord, held, inp, mode, now, faulted)
    |   File "<repo>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1859, in _arbitrate
    |     await _command(coord, inp, desired(coord, inp, served, now, frost=held.frost_holding), now)
    |                                ~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "<repo>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1159, in desired
    |     dhw = _dhw_write(inp)
    |   File "<repo>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1110, in _dhw_write
    |     return None if _grid(inp, "dhw_setpoint") is None else _dhw_target(inp)
    |                                                            ~~~~~~~~~~~^^^^^
    |   File "<repo>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1120, in _dhw_target
    |     return dhw_step_target_c(inp.params, cycle, _grid(inp, "dhw_setpoint"))
    |   File "<repo>/custom_components/heatpump_optimizer/thermal_model.py", line 1940, in dhw_step_target_c
    |     (max(params.dhw_setpoint, params.dhw_everyday_max_c), params.dhw_everyday_max_c) if target is None
    |                               ^^^^^^^^^^^^^^^^^^^^^^^^^
    | AttributeError: 'types.SimpleNamespace' object has no attribute 'dhw_everyday_max_c'
== entities.log (rc!=0), last 40 lines
    |   ok   mutpin: the solar irradiance sensor merges the published solar diagnostics into its attributes, and an empty block adds nothing
    |   ok   mutpin: predictive insight reads normal on exactly 0.8 solar reduction and exactly 0.5 urgency, solar_anticipation below 0.8 and pre_heating above 0.5
    |   ok   mutpin: both plan sensors read 'no plan' before the first refresh (data None), 'heating now' on an active plan, and the slot count on an inactive one
    |   ok   mutpin: the contract comparison sensor without a configured comparison waits for its configuration, not for a settled month
    |   ok   mutpin: the plan narrative reads no state from items that are not a list, skips an item that is not a mapping, and reads idle on an all-idle list
    |   ok   mutpin: a waits-for-evidence subclass with no _waiting_for raises NotImplementedError on available, and every in-tree subclass overrides it
    | 
    | -- R11 N-confounded-learner barrier: the census of learner, fold and split-consumer seams, each dispositioned
    |   ok   R11 N-confounded-learner barrier: the census returns 332 seams (consumer arm 144, mutator arm 119, tripwire 140), its preconditions hold, and every seam is dispositioned with its guard deciding a branch
    |   ok   R11 N-confounded-learner barrier controls: a new caller of each producer, and a new function under each tripwire name, is an unlisted seam
    |   ok   R11 N-confounded-learner barrier controls: deleting the branch tests of each guarded seam refuses it and nothing else; a meter consumer folding a learner unguarded, a store write outside the sink arm, a route through no guarded seam and a missing seed each refuse
    | 
    | -- R11-OUTSIDE-SOLAR-FORECAST-SENSOR: registry, age limits and D12 population
    |   ok   pv_forecast_entities is registered in const, age maps, _FLOW_OPTIONAL_ENTITY_KEYS and FACTORY_KEPT
    |   ok   enumerate.py d12-cells lists both absent and present levels for CONF_PV_FORECAST_ENTITIES
    | 
    | -- R12-SEAM-entity-metadata: #4740 and #4768 class sweeps and dr-4 enum checks
    |   ok   HybridSourceSensor and DutyStepSensor pass enum, slug, all-language translation, and ValueError checks (dr-4)
    |   ok   hybrid_source.REASON_UNKNOWN stays 'unknown' while sensor_value maps it to 'availability_unknown'
    |   ok   no entity.*.*.state key is 'unknown' or 'unavailable' in any catalogue or icons.json; freeze_reason.unknown kept (#4740, dr-7)
    |   ok   every sensor (max-config) with °C/°F/K unit declares TEMPERATURE or TEMPERATURE_DELTA (#4740, #4471)
    |   ok   every stateful binary_sensor declares a state icon map in icons.json (#4740, #4474)
    |   ok   learning_reset/finalize buttons are categorised and DebugFinalizeButton default tracks collector (#4740, #4473, #4366)
    |   ok   no two entities share a display name in any catalogue, and device_info.name follows entry.title (#4768, #4364, #4365)
    |   ok   a chosen entry title is shown as typed, and only the default title follows the language (#4365, D8-s2-01)
    | 
    | -- R12-SEAM-dead-state (#4674): test-oracle and dead name-kept symbols absent
    |   ok   const.PLATFORMS is absent from production
    |   ok   __init__._LAZY_ATTRS is absent from production
    |   ok   __init__._lazy is absent from production
    |   ok   __init__.__getattr__ is absent from production
    |   ok   config_flow.HeatPumpOptimizerOptionsFlow._MENU_LABELS is absent from production
    |   ok   config_flow.HeatPumpOptimizerOptionsFlow._TOP_MENU is absent from production
    |   ok   config_flow.HeatPumpOptimizerOptionsFlow._OPTIONAL_ENTITY_KEYS is absent from production
    |   ok   climate.HeatPumpOptimizerClimate._enable_turn_on_off_backwards_compat is absent from production
    |   ok   coordinator.HeatPumpOptimizerCoordinator.dhw_temperature is absent from production
    |   ok   pump_signals.PumpSignals.dhw is absent from production
    |   ok   climate entity keeps TURN_ON and TURN_OFF supported features
    | 
    | 8 of 3341 ENTITY CHECKS FAILED
== features.log (rc!=0), last 40 lines
    | -- #1513 follow-up: a forecast's precipitation_unit is honoured
    |   ok   an inch entity's 0.1 in/h is planned and read as 2.54 mm/h
    |   ok   a cm entity's 0.1 cm/h is planned and read as 1.0 mm/h
    |   ok   null control: a mm or unit-less entity's rain is its own number
    | 
    | -- pump-duty arbiter — mode and set-points per plan step, held while the optimizer is active
    | Pump duty: number.water_set is declared an indoor set-point but its minimum is 21.4 degC; set its unit to Flow temperature. Not writing it.
    |   ok   #2351: an indoor set-point whose minimum is exactly the tolerance above the room target is written; one beyond it is refused as a declared flow set-point
    | Traceback (most recent call last):
    |   File "<repo>/tests/features.py", line 65653, in <module>
    |     _pa_run(_pa_lock, 1)
    |     ~~~~~~~^^^^^^^^^^^^^
    |   File "<repo>/tests/plants.py", line 324, in _pa_run
    |     _pa_aio.run(_pa.apply(coord, _PA_T0 + timedelta(minutes=minutes)))
    |     ~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/runners.py", line 205, in run
    |     return runner.run(main)
    |            ~~~~~~~~~~^^^^^^
    |   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/runners.py", line 128, in run
    |     return self._loop.run_until_complete(task)
    |            ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^
    |   File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/base_events.py", line 720, in run_until_complete
    |     return future.result()
    |            ~~~~~~~~~~~~~^^
    |   File "<repo>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1832, in apply
    |     await _arbitrate(coord, held, inp, mode, now, faulted)
    |   File "<repo>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1859, in _arbitrate
    |     await _command(coord, inp, desired(coord, inp, served, now, frost=held.frost_holding), now)
    |                                ~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "<repo>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1159, in desired
    |     dhw = _dhw_write(inp)
    |   File "<repo>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1110, in _dhw_write
    |     return None if _grid(inp, "dhw_setpoint") is None else _dhw_target(inp)
    |                                                            ~~~~~~~~~~~^^^^^
    |   File "<repo>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1120, in _dhw_target
    |     return dhw_step_target_c(inp.params, cycle, _grid(inp, "dhw_setpoint"))
    |   File "<repo>/custom_components/heatpump_optimizer/thermal_model.py", line 1940, in dhw_step_target_c
    |     (max(params.dhw_setpoint, params.dhw_everyday_max_c), params.dhw_everyday_max_c) if target is None
    |                               ^^^^^^^^^^^^^^^^^^^^^^^^^
    | AttributeError: 'types.SimpleNamespace' object has no attribute 'dhw_everyday_max_c'
