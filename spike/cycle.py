"""The wish through a whole entry: action, plan, store, restart, away, Off, no tank, combi store, and the water heater.

Run in the copy edit2.py was laid on: PYTHONPATH=tests:tests/hastub python3 ../spike/cycle.py
"""
import asyncio, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig as R
from datetime import timedelta
from homeassistant.util import dt as dt_util
from homeassistant.helpers import storage
from heatpump_optimizer import hot_water_by as H, water_heater as W, boost, const

WIN = {"dhw_windows": "06:00-08:00", "dhw_setpoint": 55.0, "dhw_min_temperature": 40.0}
SEP = {**WIN, "dhw_temp_entity": "sensor.tank"}


def entity(r):
    got = []
    asyncio.get_event_loop()
    async def go():
        await W.async_setup_entry(r.hass, r.entry, lambda es: got.extend(es))
        for e in got:
            e.hass = r.hass
    return go, got


def at(r, when):
    p = r.c._optimization_result
    if p is None:
        return None
    t = [dt_util.parse_datetime(x) if isinstance(x, str) else x for x in p.timestamps]
    tr = p.dhw_temp_trajectory
    best = min(range(min(len(t), len(tr))), key=lambda i: abs((t[i] - when).total_seconds()))
    return round(float(r.c.thermal_params.dhw_store.tap_temp_for_store(float(tr[best]))), 1)


def doc():
    d = getattr(storage, "_STORE_DISK", None) or getattr(storage, "_DISK", {})
    for k, v in d.items():
        if k.endswith("_boost"):
            return json.dumps(v, default=str)
    return None


async def main():
    BY = R.T0.replace(hour=19, minute=0)
    R.fresh()
    r = R.Rig(SEP); r.vals["sensor.tank"] = ("42", "°C")
    await r.start()
    print("A none   tap19", at(r, BY), "store", doc(), "errors", r.errors)
    await r.call("set_hot_water_by", {"by": BY.isoformat(), "temperature": 48.0}); await r.settle()
    print("B asked  tap19", at(r, BY), "wish", H.window(r.c), "store", doc())
    print("  windows today", r.c._dhw_effective_windows(), "errors", r.errors)
    await r.restart(); 
    print("C reboot tap19", at(r, BY), "wish", H.window(r.c), "errors", r.errors)
    go, got = entity(r); await go(); e = got[0]
    print("D entity", e.current_temperature, e.target_temperature, e.current_operation, e.is_away_mode_on, e.max_temp, e.extra_state_attributes, "available", e.available)
    await e.async_turn_away_mode_on(); await r.settle()
    print("E away   tap19", at(r, BY), "op", e.current_operation, "away", e.is_away_mode_on, "min", r.c.thermal_params.dhw_min_temp)
    await e.async_turn_away_mode_off(); await r.settle()
    await e.async_set_operation_mode("performance"); await r.settle()
    print("F boost", e.current_operation, boost.held_for(r.c).active("dhw", dt_util.now()))
    await e.async_set_operation_mode("eco"); await r.settle()
    print("  eco", e.current_operation)
    await e.async_set_temperature(temperature=52.0); await r.settle()
    w = H.window(r.c); print("G dial", e.target_temperature, w, "tap+45min", at(r, r.now + timedelta(minutes=45)))
    await r.call("set_mode", {"mode": "off"}); await r.settle()
    print("H off", e.current_operation, "wish kept", H.window(r.c) is not None)
    await r.call("set_mode", {"mode": "auto"}) if "auto" in str(const.__dict__.get("OPERATION_MODES", "auto")) else None
    r.now += timedelta(hours=2); r.touch(); await r.settle()
    print("I after the end", H.window(r.c), "store", doc(), "errors", r.errors)
    # unreadable stores, and a release without the record
    for bad in ({"value": "x", "until": (r.now + timedelta(hours=3)).isoformat()}, {"value": 900, "until": (r.now + timedelta(hours=3)).isoformat()}, {"value": 45.0}, [], {"value": 45.0, "until": (r.now - timedelta(hours=3)).isoformat()}):
        held = boost.held_for(r.c); held.book.held.clear()
        boost._adopt_stored(held, {"hot_water_by_dhw": bad}, dt_util.now()); print("J", bad, "->", H.window(r.c))
    # homes
    for name, cfg, drop in (("no tank", {"dhw_enabled": False, "dhw_tank_volume": 0.0}, ("dhw_temp_entity",)),
                            ("layered store", {**WIN, "combi_store": "layered", "buffer_tank_volume": 500.0, "dhw_tank_volume": 200.0, "mixing_valve_mode": "manual", "mixing_valve_target": 21.0}, ()),
                            ("no probe", {**WIN}, ("dhw_temp_entity",))):
        R.fresh(); r = R.Rig(cfg, drop=drop); r.vals["sensor.tank"] = ("42", "°C"); r.entry.entry_id = "e_" + name.replace(" ", "")
        await r.start(); a = at(r, BY) if r.c._optimization_result is not None and r.c.thermal_params.dhw_enabled else None
        no = await r.refused("set_hot_water_by", {"by": BY.isoformat(), "temperature": 50.0}); await r.settle()
        go, got = entity(r); await go(); e = got[0]
        ok = e.available
        print("K", name, "| refused:", no, "| tap19", a, "->", at(r, BY) if ok else None, "| entity available", ok, "| shown", (e.current_temperature, e.target_temperature, e.max_temp) if ok else None, "| errors", r.errors)

if __name__ == "__main__":
    asyncio.run(main())
