VERDICT: PASS

head=3f8ce4bfef8f3d5d6df75428d7694d2882611710
command=PYTHONPATH=tests/hastub python3 tests/features_plan.py (system python 3.14.7 with numpy 2.5.5; no venv-ci present; not run with -I, which ignores PYTHONPATH)
rc=0
seconds=1048
FAIL lines: none
closing line: ALL 571 FEATURE CHECKS (PLAN SEAM) PASSED
ok lines: 571

Tracebacks logged inside passing checks (printed whole, as the log shows them):
    | Traceback (most recent call last):
    |   File "<repo>/custom_components/heatpump_optimizer/coordinator.py", line 9732, in _command_frequency
    |     if not await off_restore.in_flight(self.hass, self.entry, number_restore.FREQUENCY_RESTORE, self._freq_watchdog.command(
    |            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    |     ...<3 lines>...
    |     )):
    |     ^^
    |   File "<repo>/custom_components/heatpump_optimizer/off_restore.py", line 314, in in_flight
    |     return await write
    |            ^^^^^^^^^^^
    |   File "<repo>/custom_components/heatpump_optimizer/freq_control.py", line 386, in command
    |     await send(hz)
    |   File "<repo>/tests/features_plan.py", line 1397, in _rb_boom
    |     raise RuntimeError("number.set_value failed")
    | RuntimeError: number.set_value failed
    | Traceback (most recent call last):
    |   File "<repo>/custom_components/heatpump_optimizer/heat_curve.py", line 277, in publish_ecl110_topics
    |     await hass.services.async_call(
    |     ...<9 lines>...
    |     )
    |   File "<repo>/tests/features_plan.py", line 1490, in flaky
    |     raise RuntimeError("device timeout (injected once)")
    | RuntimeError: device timeout (injected once)
    | Traceback (most recent call last):
    |   File "<repo>/custom_components/heatpump_optimizer/coordinator.py", line 5646, in async_run_optimization
    |     self.async_update_listeners()
    |     ~~~~~~~~~~~~~~~~~~~~~~~~~~~^^
    |   File "<repo>/tests/features_plan.py", line 8913, in _update
    |     raise ValueError("cannot reshape array of size 0 into shape (0,newaxis)")
    | ValueError: cannot reshape array of size 0 into shape (0,newaxis)

Full log beside this file: features_plan.log (host paths replaced with placeholders).
