import sys,time
sys.path[:0]=["tests","tests/hastub","custom_components"]
from datetime import datetime
from typing import Any
import numpy as np
from harness import *
import harness
R=harness.Results("x") if hasattr(harness,"Results") else None
class _R:
    def section(s,*a):pass
    def check(s,n,c,d=""):print("ok" if c else "FAIL",n[:70],d,flush=True)
R=_R()
from heatpump_optimizer.optimizer import HeatPumpOptimizer,OptimizationConfig
from heatpump_optimizer.thermal_model import *
from heatpump_optimizer import dhw_charges as _r12_dc
from profiles import solve_inputs
t=time.time()
# --- A store filled to its ceiling before the hour it is due at ---------------
R.section("A charge gives way to a block that holds the hour, in every solve")


def _gwy_solve(held, start_c=50.0, **store):
    """12 h with the cheap hours before the window: the plan with, or without, room made for a missed step, and its lowest step."""
    params = ThermalParameters(**{"dhw_enabled": True, "dhw_tank_volume": 200.0, "dhw_setpoint": 55.0, **store})
    opt = HeatPumpOptimizer(ThermalModel(params), OptimizationConfig(horizon_hours=12, time_step_minutes=15))
    keep = _r12_dc.hold_to_the_hour
    _r12_dc.hold_to_the_hour = keep if held else (lambda plan, *a: plan)
    try:
        res = opt.optimize(inputs=solve_inputs(
            initial_state=ThermalState(room_temperature=21.0, slab_temperature=23.0, dhw_temperature=start_c, buffer_tank_temperature=40.0),
            prices=np.where(np.arange(48) < 16, 0.1, 6.0), outdoor_temps=np.zeros(48), wind_speeds=np.zeros(48),
            precipitation=np.zeros(48), solar_radiation=np.zeros(48), start_time=datetime(2026, 1, 15)))
    finally:
        _r12_dc.hold_to_the_hour = keep
    hot = np.asarray(res.dhw_power_schedule)
    return res, float(np.min(hot[hot > 1e-6], initial=9.0)) - 0.6 * params.min_electrical_power


_gwy = {name: [_gwy_solve(held, **store) for held in (True, False)]
        for name, store in {"tank": {}, "combi": {"one_store": True, "dhw_effectiveness": 0.85},
                            "strong pump": {"dhw_tank_volume": 150.0, "min_electrical_power": 1.5}}.items()}
R.check("a store due at its ceiling after the cheap hours is served, tank or combi, in blocks the pump makes; null: with no room made both miss",
        all(on.dhw_breach_cost == 0.0 and spare >= -1e-9 and off.dhw_breach_cost > 0.0 for (on, spare), (off, _) in _gwy.values()),
        repr({k: [(r.dhw_breach_cost, round(s, 3)) for r, s in v] for k, v in _gwy.items()}))
_gwy_null = [_gwy_solve(held, start_c=54.0, dhw_min_temp=38.0, dhw_hourly_draw_pattern=[0.1] * 24)[0]
             for held in (True, False)]
R.check("null: a store that misses nothing keeps its plan to the bit",
        _gwy_null[1].dhw_breach_cost == 0.0 and np.array_equal(*(r.dhw_power_schedule for r in _gwy_null))
        and np.array_equal(*(r.power_schedule for r in _gwy_null)), repr([r.dhw_breach_cost for r in _gwy_null]))


print(round(time.time()-t,1),'s')
