"""Reviewer's own reproduction for (39). The null control: with no sensor moved since the cycle, the state must be the cycle's."""
import asyncio, logging, os, sys
sys.path[:0] = [os.path.join(os.getcwd(), p) for p in ("tests/hastub", "tests", "custom_components")]
logging.disable(logging.CRITICAL)
from datetime import timedelta
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer import const as C, coordinator as cm, pump_arbiter as pa

F4 = ("room_temperature", "dhw_temperature", "buffer_tank_temperature", "outdoor_temperature")


def S(v, unit="°C", age_h=0.0):
    s = FakeState(str(v), attributes={"unit_of_measurement": unit, "min": 5.0, "max": 70.0})
    try: s.last_updated = s.last_changed = s.last_reported = dt_util.utcnow() - timedelta(hours=age_h)
    except Exception: pass  # noqa: BLE001
    return s


def coord(extra, states):
    cfg = {"tibber_token": "x", "weather_entity": "weather.home", C.CONF_INDOOR_TEMP_ENTITY: "sensor.in", C.CONF_OUTDOOR_TEMP_ENTITY: "sensor.out",
           C.CONF_DHW_TEMP_ENTITY: "sensor.dhw", C.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buf", C.CONF_DHW_ENABLED: True, **extra}
    base = {"sensor.in": S(21.4), "sensor.out": S(-12.0), "sensor.dhw": S(48.5), "sensor.buf": S(41.0), **states}
    h = FakeHass(base)
    return h, cm.HeatPumpOptimizerCoordinator(h, FakeEntry(data=cfg))


async def cyc(c): await c._update_current_state()


def four(st): return {f: None if getattr(st, f) is None else round(float(getattr(st, f)), 3) for f in F4}


CASES = {
    "one zone": ({}, {}),
    "two floors, lower sensor 18": ({C.CONF_TWO_ZONE_MODE: True, C.CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.low"}, {"sensor.low": S(18.0)}),
    "combi store": ({C.CONF_DHW_COMBI_TANK_ENABLED: True, C.CONF_MIXING_VALVE_MODE: "manual", C.CONF_BUFFER_TANK_VOLUME: 500.0}, {}),
    "combi store, no buffer sensor": ({C.CONF_DHW_COMBI_TANK_ENABLED: True, C.CONF_MIXING_VALVE_MODE: "manual", C.CONF_BUFFER_TANK_VOLUME: 500.0, C.CONF_BUFFER_TANK_TEMP_ENTITY: ""}, {}),
    "combi store, buffer sensor only": ({C.CONF_DHW_COMBI_TANK_ENABLED: True, C.CONF_MIXING_VALVE_MODE: "manual", C.CONF_BUFFER_TANK_VOLUME: 500.0, C.CONF_DHW_TEMP_ENTITY: ""}, {}),
    "fahrenheit": ({}, {"sensor.in": S(70.0, "°F"), "sensor.out": S(10.0, "°F"), "sensor.dhw": S(120.0, "°F")}),
    "stale outdoor/tank (400 h)": ({}, {"sensor.out": S(-30.0, age_h=400), "sensor.dhw": S(20.0, age_h=400)}),
}
if __name__ == "__main__":
    for name, (extra, states) in CASES.items():
        try:
            h, c = coord(extra, states)
            asyncio.run(cyc(c))
            a, b = four(c._current_state), four(c.arbiter_inputs().state)
            print(f"unmoved  {name:34s} cycle {a}  arbiter differs: { {k: (a[k], b[k]) for k in a if a[k] != b[k]} }")
        except Exception as e:  # noqa: BLE001
            import traceback; print(name, "ERR", repr(e)); traceback.print_exc(limit=-3)
    h, c = coord({}, {}); asyncio.run(cyc(c))
    for what, sid, v in (("dhw moved to 30", "sensor.dhw", S(30.0)), ("buffer to 50", "sensor.buf", S(50.0)), ("room to 17", "sensor.in", S(17.0)), ("outdoor to -25", "sensor.out", S(-25.0)),
                         ("dhw unavailable", "sensor.dhw", FakeState("unavailable")), ("dhw stale 20", "sensor.dhw", S(20.0, age_h=400)),
                         ("dhw absurd 900", "sensor.dhw", S(900.0)), ("dhw nan", "sensor.dhw", S("nan")), ("outdoor absurd -200", "sensor.out", S(-200.0))):
        h, c = coord({}, {}); asyncio.run(cyc(c)); a = four(c._current_state)
        h.states._states[sid] = v
        i = c.arbiter_inputs(); b = four(i.state)
        print(f"moved    {what:22s} arbiter sees { {k: (a[k], b[k]) for k in a if a[k] != b[k]} }  dhw gate {pa._dhw_gate_c(i)}  cycle state untouched {four(c._current_state) == a}")
    combi = CASES["combi store"][0]
    for what, extra in (("combi, both probes", combi), ("combi, buffer probe only", {**combi, C.CONF_DHW_TEMP_ENTITY: ""})):
        h, c = coord(extra, {}); asyncio.run(cyc(c)); a = four(c._current_state)
        h.states._states["sensor.buf"] = S(25.0); b = four(c.arbiter_inputs().state)
        print(f"{what}: store falls 41 -> 25 before the next cycle; arbiter's hot water {b['dhw_temperature']}, buffer {b['buffer_tank_temperature']} (cycle had {a['dhw_temperature']})")
