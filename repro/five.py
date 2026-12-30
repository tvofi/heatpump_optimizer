"""The five supply readings through the loop: hot-water set-point 45, store maximum left at 70, with a plan that asks for storage and one that does not."""
import os, sys
sys.path[:0] = [os.path.join(os.getcwd(), p) for p in ("tests/hastub", "tests", "custom_components")]
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import const as C, pump_arbiter as pa
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
now = datetime(2026, 1, 15, 12, tzinfo=timezone.utc)
def writes(combi, store_to, smax=70.0, eps=None):
    out = []
    for s in (45.0, 47.0, 49.0, 52.0, 54.5):
        S = lambda v, u="°C", **a: FakeState(str(v), attributes={"unit_of_measurement": u, **a})
        cfg = {C.CONF_SPACE_SETPOINT_ENTITY: "number.flow", C.CONF_SPACE_SETPOINT_UNIT: "flow", C.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.supply", C.CONF_POWER_ENTITY: "sensor.p", C.CONF_SPACE_SETPOINT_POWER_FEEDBACK: True}
        hass = FakeHass({"number.flow": S(35.0, min=20.0, max=65.0, step=0.5), "sensor.supply": S(s), "sensor.p": S(1.0, "kW")})
        p = ThermalParameters(one_store=combi, dhw_enabled=True, mixing_valve_mode="manual", buffer_tank_volume=500.0, buffer_max_temp=smax, dhw_setpoint=45.0, dhw_min_temp=35.0)
        i = pa.ArbiterInputs(hass=hass, entry=FakeEntry(data=cfg), config=cfg, mode=C.MODE_AUTO, plan_stale=False, entry_released=False, state=ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=0.0, buffer_tank_temperature=s, dhw_temperature=s),
            plan=NS(power_schedule=[1.8] * 2, dhw_power_schedule=[0.0] * 2, buffer_temp_trajectory=store_to, timestamps=[now, now + timedelta(minutes=15)], solve_band=None, duty_floor_kw=None), thermal=ThermalModel(p), params=p, action=None, measured_power_kw=1.0, defrosting=False, disinfecting=False)
        h = pa.ArbiterState()
        out.append([pa._feedback(h, i, now + timedelta(minutes=k), pa._flow_target(i, "space", now), True) for k in range(2)][-1])
    return out
print("supply                         45    47    49    52    54.5")
for n, a in (("combi, plan lets it cool", (True, [44.0, 42.0, 40.0])), ("combi, plan charges to 55", (True, [44.0, 55.0, 55.0])), ("combi, same, store max 50", (True, [44.0, 50.0, 50.0], 50.0)), ("separate, plan lets it cool", (False, [44.0, 42.0, 40.0]))):
    print(f"{n:30s}", writes(*a))
