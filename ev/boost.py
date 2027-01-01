"""The space set-point a person's heating boost writes in a hot-water quarter (round 1's B1)."""
import sys
sys.path[:0] = ["tests"]
from types import SimpleNamespace as NS
from datetime import timedelta
from harness import FakeState, with_config
import plants as P
from heatpump_optimizer import boost, duty_switch as ds, pump_arbiter as pa, pump_mode as pm


def go(how, mx, unit, duties, pre, minute):
    c = P._PaCoord(P._PA_TUYA, duties=duties)
    c.hass.states.set("number.water_set", FakeState("40", attributes={"min": 25, **({} if mx is None else {"max": mx})}))
    c._thermal_params = NS(**{**vars(c._thermal_params), "min_electrical_power": 0.4, "max_electrical_power": 2.0})
    with_config(c, {"space_setpoint_unit": unit, "mode_leg_heat_min_minutes": 10, "mode_leg_dhw_min_minutes": 10})
    if pre:
        ds.record_for(c).leg = (pm.MODE_HEAT, P._PA_T0 + timedelta(minutes=minute - 1), pm.MODE_DHW)
        P._pa_run(c, minute)
    t = minute + (1 if pre else 0)
    if how == "switch":
        boost.held_for(c).set("space", True, P._PA_T0 + timedelta(minutes=t))
    elif how:
        c._mode = how
    P._pa_run(c, t)
    w = pa.state_for(c).written
    return w.get("space_setpoint", [None])[0], w.get("mode", [None])[0]


for duties in ("dds-", "-dd-", "bbs-"):
    for pre in (0, 1):
        for how in ("switch", "boost", None):
            print(duties, "after kept pass" if pre else "first pass", how,
                  [(mx, u, go(how, mx, u, duties, pre, 2)) for mx, u in ((60, "flow"), (75, "flow"), (None, "flow"), (75, "return"))])
