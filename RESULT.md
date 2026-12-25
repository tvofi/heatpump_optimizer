VERDICT: FAIL
head=4ec6feb20f2438cf12590147f148d98f153c0e72
## commands (name rc seconds)
features_dhw rc=0 seconds=104
features_actuation rc=1 seconds=2
features_inputs rc=1 seconds=52
## planned, not yet run
## FAIL lines (with following 3 lines) and tracebacks
FAIL in features_actuation rc=1
    | 104:Traceback (most recent call last):
    | 105-  File "<REPO>/tests/features_actuation.py", line 1483, in <module>
    | 106-    _sw_held, _sw_held_floors, _sw_held_c, _sw_held_p = _sw_hold({"kind": "power_sweep"})
    | 107-                                                        ~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^
    | 108-  File "<REPO>/tests/features_actuation.py", line 1478, in _sw_hold
    | 109-    written.append(sorted({pump.minute(_SW_T0 + timedelta(minutes=minutes * i + m)) for m in range(minutes)}))
    | 110-                           ~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    | 111-  File "<REPO>/tests/features_actuation.py", line 1456, in minute
    | 112-    _mr_aio.run(_mr_pa._arbitrate(c, self.held, c.arbiter_inputs(), "control", now))
    | 113-    ~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    | 114-  File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/runners.py", line 205, in run
    | 115-    return runner.run(main)
    | 116-           ~~~~~~~~~~^^^^^^
    | 117-  File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/runners.py", line 128, in run
    | 118-    return self._loop.run_until_complete(task)
    | 119-           ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^
    | 120-  File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/base_events.py", line 720, in run_until_complete
    | 121-    return future.result()
    | 122-           ~~~~~~~~~~~~~^^
    | 123-  File "<REPO>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1859, in _arbitrate
    | 124-    await _command(coord, inp, desired(coord, inp, served, now, frost=held.frost_holding), now)
    | 125-                               ~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    | 126-  File "<REPO>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1159, in desired
    | 127-    dhw = _dhw_write(inp)
    | 128-  File "<REPO>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1110, in _dhw_write
    | 129-    return None if _grid(inp, "dhw_setpoint") is None else _dhw_target(inp)
    | 130-                                                           ~~~~~~~~~~~^^^^^
    | 131-  File "<REPO>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1120, in _dhw_target
    | 132-    return dhw_step_target_c(inp.params, cycle, _grid(inp, "dhw_setpoint"))
    | 133-  File "<REPO>/custom_components/heatpump_optimizer/thermal_model.py", line 1941, in dhw_step_target_c
    | 134-    (max(params.dhw_setpoint, params.dhw_everyday_max_c), params.dhw_everyday_max_c) if target is None
FAIL in features_inputs rc=1
    | 155:Traceback (most recent call last):
    | 156-  File "<REPO>/tests/features_inputs.py", line 2460, in <module>
    | 157-    _ep_own = {k: _ep_row("hot_water", False, o) for k, o in _ep_sel.items()}
    | 158-                  ~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
    | 159-  File "<REPO>/tests/features_inputs.py", line 2455, in _ep_row
    | 160-    cmd = _ep_pa.desired(coord, coord.inp, served, now, frost=frost)
    | 161-  File "<REPO>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1159, in desired
    | 162-    dhw = _dhw_write(inp)
    | 163-  File "<REPO>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1110, in _dhw_write
    | 164-    return None if _grid(inp, "dhw_setpoint") is None else _dhw_target(inp)
    | 165-                                                           ~~~~~~~~~~~^^^^^
    | 166-  File "<REPO>/custom_components/heatpump_optimizer/pump_arbiter.py", line 1120, in _dhw_target
    | 167-    return dhw_step_target_c(inp.params, cycle, _grid(inp, "dhw_setpoint"))
    | 168-  File "<REPO>/custom_components/heatpump_optimizer/thermal_model.py", line 1941, in dhw_step_target_c
    | 169-    (max(params.dhw_setpoint, params.dhw_everyday_max_c), params.dhw_everyday_max_c) if target is None
    | 170-                              ^^^^^^^^^^^^^^^^^^^^^^^^^
    | 171-AttributeError: 'types.SimpleNamespace' object has no attribute 'dhw_everyday_max_c'
## notes
PYTHONPATH=tests/hastub; system python3 (venv-ci not present on this box); scripts run whole, no -I/-P
