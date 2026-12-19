"""Probe: coordinator.py:4609 CMP_BOUND in HeatPumpOptimizerCoordinator._async_drive_pumps (`> 0.01` -> `>= 0.01`).

Command (from the wt root):
  OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 <scratchpad>/out/probes/coordinator_4609_CMP_BOUND.py
Instrumented: the real _async_drive_pumps coroutine on a duck-typed coordinator with a space
  circulation pump configured (module _space_pump_to_drive patched to name it), a plan booking no heat (8 zero steps), the current
  action {"heat_pump_on": False, "displace_value": 0.01}, room 22 C, outdoor 5 C, delivered floor 18 C,
  so every other rail in pump_schedule.space_pump_should_run is clear; circulation.command is a
  recorder (the real one writes the switch). Control case displace 0.02.
Metric keys: space_cmd_0.01 / space_cmd_0.02 = (on, reason) the space pump is commanded with.
Arms: orig, mutant, null (comment-only edit).
"""
import asyncio, os, sys, types
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mut  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters, ThermalState  # noqa: E402

F = "custom_components/heatpump_optimizer/coordinator.py"
L = 4609
OLD = '                abs(finite_float(action.get("displace_value"), 0.0)) > 0.01'
ARMS = {"orig": None, "mutant": OLD.replace("> 0.01", ">= 0.01"), "null": OLD + "  # probe-null"}

def drive(mod, displace):
    cmds = []
    async def command(hass, entry, config, which, on, reason):
        cmds.append((which, on, reason))
    mod.circulation = types.SimpleNamespace(DHW="dhw", SPACE="space", command=command)
    mod._space_pump_to_drive = lambda coord: "switch.space_pump"
    fake = types.SimpleNamespace(
        _config=types.SimpleNamespace(vvc_pump_entity=None), _mode="auto",
        _thermal_params=ThermalParameters(),
        _optimization_result=types.SimpleNamespace(power_schedule=[0.0] * 8, dhw_power_schedule=[0.0] * 8, timestamps=[]),
        _opt_config=types.SimpleNamespace(dt_hours=0.25),
        _current_action={"heat_pump_on": False, "displace_value": displace},
        _current_state=ThermalState(room_temperature=22.0, slab_temperature=23.0, outdoor_temperature=5.0),
        _delivered_floor=lambda now: 18.0, hass=None, entry=None,
    )
    asyncio.run(mod.HeatPumpOptimizerCoordinator._async_drive_pumps(fake))
    return [(on, r) for w, on, r in cmds if w == "space"]

for arm, new in ARMS.items():
    mod = _mut.load(F, L, OLD, new)
    print(f"RESULT {arm}.space_cmd_0.01={drive(mod, 0.01)!r}")
    print(f"RESULT {arm}.space_cmd_0.02={drive(mod, 0.02)!r}")
