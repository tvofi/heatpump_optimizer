"""Probe: thermal_model.py:3546 CMP_BOUND in ThermalModel.dhw_coast_hours (`cold <= 0.0` -> `cold < 0.0`).

Command (from the wt root):
  OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 <scratchpad>/out/probes/thermal_model_3546_CMP_BOUND.py
Instrumented: ThermalModel.dhw_hold_hours (the figure dhw_planner.py:1086 takes as max_lead_hours and
  coordinator.py:7734 / optimizer.py:6193 publish as dhw_hold_hours) on parameters built by
  ThermalParameters.from_config with hot water on, a separate tank, the plant-room temperature at the top
  of its config range (CONF_TANK_ROOM_TEMP 35 C, config_flow.py:1748) and the DHW minimum at the bottom
  of its range (CONF_DHW_MIN_TEMP 35 C, config_flow.py:1714): floor == ambient, so cold == 0.0 exactly.
  A second case (room 20 C) is the non-boundary control.
Metric keys: hold_hours_room35 = dhw_hold_hours() or the exception it raised; hold_hours_room20 = same at 20 C.
Arms: orig, mutant, null (comment-only edit).
"""
import os, sys, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _mut  # noqa: E402
from heatpump_optimizer import const  # noqa: E402

F = "custom_components/heatpump_optimizer/thermal_model.py"
L = 3546
OLD = "        if cold <= 0.0 or ua <= 0.0:"
ARMS = {"orig": None, "mutant": "        if cold < 0.0 or ua <= 0.0:", "null": OLD + "  # probe-null"}

def hold(mod, room):
    params = mod.ThermalParameters.from_config({const.CONF_DHW_ENABLED: True, const.CONF_TANK_ROOM_TEMP: room,
                                                const.CONF_DHW_MIN_TEMP: 35.0})
    try:
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            v = mod.ThermalModel(params).dhw_hold_hours()
        return f"{v!r} (warnings={[str(x.message) for x in w]}, store_ambient={params.dhw_store.ambient_c!r}, floor={params.dhw_store.store_temp_for_tap(params.dhw_min_temp)!r})"
    except Exception as e:  # noqa: BLE001
        return f"raised {type(e).__name__}: {e}"

for arm, new in ARMS.items():
    mod = _mut.load(F, L, OLD, new)
    print(f"RESULT {arm}.hold_hours_room35={hold(mod, 35.0)}")
    print(f"RESULT {arm}.hold_hours_room20={hold(mod, 20.0)}")
