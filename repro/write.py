"""What a Control pass commands (pump_arbiter.desired), through the coordinator: findings 1 and 2."""
import asyncio, os, runpy, sys
from datetime import timedelta
from types import SimpleNamespace as NS
g = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "r39.py"), run_name="lib")
C, S, pa = g["C"], g["S"], g["pa"]
from dataclasses import replace
from homeassistant.util import dt as dt_util
now = dt_util.now()
combi = g["CASES"]["combi store"][0]
ctl = {C.CONF_PUMP_DUTY_MODE: "control", C.CONF_SPACE_SETPOINT_ENTITY: "number.flow", C.CONF_SPACE_SETPOINT_UNIT: "flow", "dhw_setpoint_entity": "number.dhw",
       C.CONF_DHW_SETPOINT: 45.0, C.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.supply", C.CONF_POWER_ENTITY: "sensor.p"}
def run(name, extra, d, b, supply=30.0, kw=0.0, fb=False):
    h, c = g["coord"]({**ctl, **extra, C.CONF_SPACE_SETPOINT_POWER_FEEDBACK: fb}, {"sensor.dhw": S(d), "sensor.buf": S(b), "number.flow": S(35.0), "number.dhw": S(45.0),
        "sensor.supply": S(supply), "sensor.p": S(kw, "kW")})
    asyncio.run(g["cyc"](c)); i = c.arbiter_inputs(); top = i.params.max_electrical_power
    pl = NS(power_schedule=[0.7 * top] * 8, dhw_power_schedule=[0.0] * 8, timestamps=[now + timedelta(minutes=15 * k - 1) for k in range(8)], solve_band=None, duty_floor_kw=None)
    i = replace(i, plan=pl, plan_stale=False); out = [pa.desired(c, i, "space", now + timedelta(minutes=k)) for k in range(3)][-1]
    print(f"{name:48s} hot-water set-point {out.dhw_setpoint}  heating set-point {out.space_setpoint}")
run("combi, probes 48.5 / 22, heating step", combi, 48.5, 22.0)
run("combi, probes 22 / 22 (null)", combi, 22.0, 22.0)
run("two tanks, 48.5 / 22 (null)", {}, 48.5, 22.0)
for s in (45.0, 48.0, 52.0): run(f"combi limit 45, loop on, supply {s}", combi, 45.0, 45.0, s, 1.0, True)
run("combi limit 45, loop off, supply 48 (null)", combi, 45.0, 45.0, 48.0, 1.0, False)
