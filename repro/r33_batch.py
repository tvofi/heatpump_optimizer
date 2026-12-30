"""Reviewer's own reproduction for (33): what the arbiter writes on a combi store limited by its own maximum."""
import sys, os
sys.path[:0] = [os.path.join(os.getcwd(), p) for p in ("tests/hastub", "tests", "custom_components")]
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import const as C, pump_arbiter as pa
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

STORE_LIMIT = os.environ.get("STORE_LIMIT", "1") == "1"  # 0: the limit is only the hot-water set-point
now = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)


def inputs(combi=True, setpoint=45.0, unit="flow", out=0.0, supply=44.0, power=None, level=None, flow_heat=None,
           mode=None, max_out=None, action=None, disinfecting=False, plan=True, feedback=False, high=65.0, **tpkw):
    S = lambda v, **a: FakeState(str(v), attributes={"unit_of_measurement": "°C", **a})
    hass = FakeHass({"number.flow": S(35.0, min=20.0, max=high, step=0.5), "sensor.supply": S(supply), "sensor.ret": S(supply - 5),
                     "sensor.p": FakeState(str(power or 0), attributes={"unit_of_measurement": "kW"})})
    cfg = {C.CONF_SPACE_SETPOINT_ENTITY: "number.flow", C.CONF_SPACE_SETPOINT_UNIT: unit,
           C.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.supply", C.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.ret",
           C.CONF_POWER_ENTITY: "sensor.p", C.CONF_DHW_COMBI_TANK_ENABLED: combi, C.CONF_DHW_ENABLED: True,
           C.CONF_MIXING_VALVE_MODE: "manual", C.CONF_BUFFER_TANK_VOLUME: 500.0, C.CONF_DHW_SETPOINT: setpoint}
    if feedback:
        cfg["space_setpoint_power_feedback"] = True
    if flow_heat:
        cfg[C.CONF_FLOW_HEAT_C] = flow_heat
    import dataclasses
    NEW = "one_store" in {f.name for f in dataclasses.fields(ThermalParameters)}
    how = {"one_store": combi, **({"buffer_max_temp": setpoint} if combi and STORE_LIMIT else {})} if NEW else {"dhw_combi_tank_enabled": combi}
    tp = ThermalParameters(**how, dhw_enabled=True, mixing_valve_mode="manual",
                           buffer_tank_volume=500.0, dhw_setpoint=setpoint, dhw_min_temp=35.0, pump_max_outlet_c=max_out, **tpkw)
    tm = ThermalModel(tp)
    st = ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=out,
                      buffer_tank_temperature=supply, dhw_temperature=supply)
    lvl = tp.max_electrical_power if level is None else level
    pl = NS(power_schedule=[lvl] * 8, dhw_power_schedule=[0.0] * 8, timestamps=[now + timedelta(minutes=15 * i) for i in range(8)],
            solve_band=None, duty_floor_kw=None) if plan else None
    return pa.ArbiterInputs(hass=hass, entry=FakeEntry(data=cfg), config=cfg, mode=mode or C.MODE_AUTO, plan=pl, plan_stale=False,
                            entry_released=False, state=st, thermal=tm, params=tp, action=action, measured_power_kw=power,
                            defrosting=False, disinfecting=disinfecting)


def show(name, fn):
    try:
        print(f"{name:78s} {fn()}")
    except Exception as e:  # noqa: BLE001
        print(f"{name:78s} ERR {type(e).__name__}: {e}")


P = inputs().params
print("stop:", getattr(P, "combi_heat_stop_c", None), " store max:", P.buffer_max_temp,
      " curve(0,-10,-25):", [round(inputs().thermal.curve_flow_temp(t), 2) for t in (0.0, -10.0, -25.0)])
F = lambda duty, **k: (lambda b: lambda: pa._flow_target(inputs(**k), duty, now, boosted=b))(k.pop("b", False))
show("space, full power, limit 45", F("space"))
show("both, full power, limit 45", F("both"))
show("space, boosted, limit 45", F("space", b=True))
show("baseline hold (stale plan), limit 45", F(None))
show("null: idle gate", F("idle"))
show("null: separate tank", F("space", combi=False))
show("null: limit 60", F("space", setpoint=60.0))
show("null: hold on separate tank", F(None, combi=False))
show("return target, space", F("space", unit="return"))
show("return target, separate", F("space", unit="return", combi=False))
show("pump outlet limit 50, separate tank", F("space", combi=False, max_out=50.0))
show("cycle: legionella action, both, flow_heat 65, limit 45, cycle 60",
     F("both", flow_heat=65.0, action={"dhw_reason": "legionella"}, disinfecting=True, dhw_legionella_temp=60.0))
show("cycle null: same, separate tank",
     F("both", combi=False, flow_heat=65.0, action={"dhw_reason": "legionella"}, disinfecting=True, dhw_legionella_temp=60.0))

print("-- power feedback loop: pump draws under the level, supply already at the stop")
for combi in (True, False):
    held = pa.ArbiterState()
    seq = []
    for i in range(6):
        t = now + timedelta(minutes=i)
        i_ = inputs(combi=combi, supply=45.0, power=1.0, level=1.8, feedback=True)
        base = pa._flow_target(i_, "space", t)
        on = pa._feedback_on(i_, "space", t, NS(active=lambda *a: False))
        seq.append((base, on, pa._feedback(held, i_, t, base, on)))
    print("combi" if combi else "separate", "(base target, loop on, written):", seq)
hot = []
for s in (45.0, 47.0, 49.0, 52.0, 54.5):
    held = pa.ArbiterState()
    i_ = inputs(supply=s, power=1.0, level=1.8, feedback=True)
    pa._feedback(held, i_, now, pa._flow_target(i_, "space", now), True)
    hot.append((s, pa._feedback(held, i_, now + timedelta(minutes=1), pa._flow_target(i_, "space", now), True)))
print("combi loop write by supply reading:", hot)

print("-- monotone: is any write higher than without the repair?")
real, worse, n = pa.__dict__.get("_combi_heat_stop_c"), [], 0
if real:
    for unit in ("flow", "return"):
        for setpoint in (38.0, 45.0, 55.0, 60.0):
            for out in (-30.0, -10.0, 5.0, 15.0):
                for supply in (22.0, 35.0, 50.0):
                    for duty in ("space", "both", "dhw", "idle", None):
                        for b in (False, True):
                            for fh in (None, 40.0, 65.0):
                                for lv in (0.5, None):
                                    kw = dict(unit=unit, setpoint=setpoint, out=out, supply=supply, flow_heat=fh, level=lv)
                                    pa._combi_heat_stop_c = real
                                    a = pa._flow_target(inputs(**kw), duty, now, boosted=b)
                                    pa._combi_heat_stop_c = lambda *_a, **_k: None
                                    z = pa._flow_target(inputs(**kw), duty, now, boosted=b)
                                    n += 1
                                    if a is not None and (z is None or a > z):
                                        worse.append((kw, duty, b, a, z))
    pa._combi_heat_stop_c = real
print("cases", n, "higher with the repair:", len(worse), worse[:3])
