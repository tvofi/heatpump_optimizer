# RESULT: batchb-ac9c9d8b-b2

head=ac9c9d8b2c24a656aaa1971ef24ffe0ef025ef34
target=ac9c9d8b2c24a656aaa1971ef24ffe0ef025ef34
main=6f2a57ea021bb4e11cbdec687351f96efcf7078d
tree=7c8f13faafe0b06dd1adf9fb332f4c786ac5ec32

tests/class_ratchet.py rc=0 (64 s, logs/000.log)
tests/features_plan.py rc=0 (615 s, logs/001.log)
tests/features.py rc=1 (862 s, logs/002.log)
tests/physics_metamorphic.py rc=0 (5 s, logs/003.log)
tests/guard_pins.py rc=0 (10 s, logs/004.log)
tests/doc_claims.py rc=0 (279 s, logs/005.log)
typing_ruler rc=1 (0 s, logs/006.log)
optimality: NOT RUN to its end yet: running for 3 min, last line: ok   DHW combi: the first space multi-start reaches the plan its anchored seeds reach
tests/finite_boundary.py: NOT RUN

    the last lines:
    |   ok   and the nulls have something to detect: with the contributor's pair the plan moves on every install class
    | Traceback (most recent call last):
    |   File "./tests/features.py", line 98461, in <module>
    |     _dsp_stage = {name: _dsp_stage_scores(_dsp_priced[name]) for name in _dsp_accept}
    |                         ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^
    |   File "./tests/features.py", line 98453, in _dsp_stage_scores
    |     float(shipped[1](plan, *args)), float(own[1](first, *args)),
    |                                           ~~~~~~^^^^^^^^^^^^^^
    |   File "./custom_components/heatpump_optimizer/optimizer.py", line 5582, in objective
    |     _space_traj(heat_power, buffer_exo_kw, dhw_plan_power)
    |     ~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "./custom_components/heatpump_optimizer/optimizer.py", line 5562, in _space_traj
    |     return self.model.simulate_trajectory(
    |            ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^
    |         initial_state=initial_state,
    |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |     ...<4 lines>...
    |         step_hours=h.step_hours,
    |         ^^^^^^^^^^^^^^^^^^^^^^^^
    |     )
    |     ^
    |   File "./custom_components/heatpump_optimizer/thermal_model.py", line 4317, in simulate_trajectory
    |     state = self.simulate_step(
    |         state=state, electrical_power=power_schedule[i], outdoor_temp=outdoor_temps[i],
    |     ...<7 lines>...
    |         source=lift[i], room_heat_kw=None if room_kw is None else (float(room_kw[i, 0]), float(room_kw[i, 1])), level_kw=level[i], limits=limits,
    |     )
    |   File "./custom_components/heatpump_optimizer/thermal_model.py", line 4105, in simulate_step
    |     ) if two_zone else self._simulate_step_single(
    |                        ~~~~~~~~~~~~~~~~~~~~~~~~~~^
    |         state, electrical_power, outdoor_temp, wind_speed, precipitation, solar_radiation, dt, external_heat_kw,
    |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |         humidity, hour_of_day, measured_heat_kw, valve_target, exo_kw, source,
    |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |         cop, u_first, q_solar, room_heat_kw, level_kw, limits)
    |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |   File "./custom_components/heatpump_optimizer/thermal_model.py", line 3785, in _simulate_step_single
    |     pump_heat_kw = float(delivered_heat_kw(p, cop, electrical_power, level_kw)) if measured_heat_kw is None else measured_heat_kw
    |                    ~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    | TypeError: only 0-dimensional arrays can be converted to Python scalars
    FAIL mypy is pinned at 2.4.1  [found nothing]
    FAIL homeassistant-stubs is pinned at 2026.9.3  [found nothing]
    ..   third-party resolution (chosen by the stubs, recorded not asserted)  [aiohttp==3.14.5, numpy==2.5.5, scipy-stubs==MISSING, threadpoolctl==3.8.0, voluptuous==0.16.0]
    FAIL every third-party requirement is installed  [scipy-stubs absent; import-not-found would be non-zero]
    FAIL homeassistant-stubs is pinned at 2026.9.3  [found nothing]
    ..   third-party resolution (chosen by the stubs, recorded not asserted)  [aiohttp==3.14.5, numpy==2.5.5, scipy-stubs==MISSING, threadpoolctl==3.8.0, voluptuous==0.16.0]
    FAIL every third-party requirement is installed  [scipy-stubs absent; import-not-found would be non-zero]
    
    FAIL every third-party requirement is installed  [scipy-stubs absent; import-not-found would be non-zero]
    
    REFUSING to measure. A count from an unpinned tool is not the
    census (#504). Install exactly what --print-requirements names.
    the last lines:
    | 
    | === typing ruler (mypy 2.4.1, homeassistant-stubs 2026.9.3, stub-free) ===
    |   ok   every recorded typing count is a finite non-negative integer
    |   ok   interpreter is at least Python 3.14.2
    |   FAIL mypy is pinned at 2.4.1  [found nothing]
    |   FAIL homeassistant-stubs is pinned at 2026.9.3  [found nothing]
    |   ..   third-party resolution (chosen by the stubs, recorded not asserted)  [aiohttp==3.14.5, numpy==2.5.5, scipy-stubs==MISSING, threadpoolctl==3.8.0, voluptuous==0.16.0]
    |   FAIL every third-party requirement is installed  [scipy-stubs absent; import-not-found would be non-zero]
    | 
    | REFUSING to measure. A count from an unpinned tool is not the
    | census (#504). Install exactly what --print-requirements names.
    | 
    | 3 of 5 typing-ruler checks FAILED
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: tests/features.py rc=1: TypeError: only 0-dimensional arrays can be converted to Python scalars
REASON: typing_ruler rc=1: FAIL mypy is pinned at 2.4.1  [found nothing]
VERDICT: INCOMPLETE
