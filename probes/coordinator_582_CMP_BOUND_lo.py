"""Probe: coordinator.py:582 CMP_BOUND (lo edge) in _within_window.

Mutant: `    return value if value is None or lo < value <= hi else None`
Command (from the wt root):
  OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 <scratchpad>/out/probes/coordinator_582_CMP_BOUND_lo.py
Instrumented: HeatPumpOptimizerCoordinator._async_handle_ecl110_state_message (the MQTT state
  callback, coordinator.py:4266) on a duck-typed coordinator with the default displace window
  (DEFAULT_ECL110_DISPLACE_MIN/MAX = -20/+20), fed an ECL110 state payload reporting displace and
  effective_displace at the window's lo edge (-20), the value the integration itself commands
  when its clip pins the command (coordinator.py:7492). Then heat_curve.already_sent at the next
  step boundary for a command of 0 already sent (the re-assert decision, coordinator.py:7496).
Metric keys: published = what ctx.publish received (ecl110_effective_displace / ecl110_displace_command,
  the sensor.py:1479 entity and the climate attribute); current_displace = _ecl110_current_displace;
  boundary_resend_skipped = already_sent(...) for a 0 command (True = the device is NOT corrected).
Arms: orig, mutant, null (comment-only edit).
"""
import os, sys, types
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mut  # noqa: E402
from heatpump_optimizer import heat_curve, const  # noqa: E402

F = "custom_components/heatpump_optimizer/coordinator.py"
L = 582
OLD = "    return value if value is None or lo <= value <= hi else None"
ARMS = {"orig": None, "mutant": "    return value if value is None or lo < value <= hi else None", "null": OLD + "  # probe-null"}
PAYLOAD = '{"displace": -20, "effective_displace": -20}'

for arm, new in ARMS.items():
    mod = _mut.load(F, L, OLD, new)
    published = {}
    fake = types.SimpleNamespace(
        _ecl110_displace_min=const.DEFAULT_ECL110_DISPLACE_MIN,
        _ecl110_displace_max=const.DEFAULT_ECL110_DISPLACE_MAX,
        _ecl110_current_displace=0.0,
        publish=lambda coord, **kw: published.update(kw),
    )
    mod.HeatPumpOptimizerCoordinator._async_handle_ecl110_state_message(fake, types.SimpleNamespace(payload=PAYLOAD))
    last = {"command": {"displace": 0, "heat_pump_on": True}}
    skipped = heat_curve.already_sent(last, fake._ecl110_current_displace, 0, True)
    print(f"RESULT {arm}.published={dict(sorted(published.items()))!r}")
    print(f"RESULT {arm}.current_displace={fake._ecl110_current_displace!r}")
    print(f"RESULT {arm}.boundary_resend_skipped={skipped!r}")
