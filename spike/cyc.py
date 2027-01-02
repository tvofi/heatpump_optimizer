"""The reviewer's cases through a whole entry. Run from a tree's root: PYTHONPATH=tests:tests/hastub python3 ../h/cyc.py CASE"""
import asyncio, hashlib, json, os, sys
sys.path.insert(0, os.environ.get("SPIKE", "spike"))  # the design note's own folder, for its rig
import rig as R
from datetime import datetime, timedelta, timezone
from homeassistant.util import dt as dt_util
from heatpump_optimizer import boost
try:
    from heatpump_optimizer import hot_water_by as HW, water_heater as W
except ImportError:
    HW = W = None
WIN = {"dhw_windows": "06:00-08:00", "dhw_setpoint": 55.0, "dhw_min_temperature": 40.0}
DEG = "\u00b0C"
DEAR = lambda t: 2.9 if 17 <= t.hour < 20 else 0.5 if t.hour < 5 else 1.2


def setup(cfg=None, tank=42.0, drop=(), t0=None, **k):
    R.fresh()
    r = R.Rig({**WIN, **(cfg or {})}, drop=drop, price=k.pop("price", DEAR), **({"t0": t0} if t0 else {}), **k)
    r.vals["sensor.tank"] = (f"{tank:.2f}", DEG)
    return r


async def heater(r):
    got = []
    await W.async_setup_entry(r.hass, r.entry, lambda es: got.extend(es))
    for e in got:
        e.hass = r.hass
    return got[0]


def plan_at(r, when):
    p = r.c._optimization_result
    if p is None:
        return None
    t = [dt_util.parse_datetime(x) if isinstance(x, str) else x for x in p.timestamps]
    tr = p.dhw_temp_trajectory
    i = min(range(min(len(t), len(tr))), key=lambda i: abs((t[i] - when).total_seconds()))
    return round(float(r.c.thermal_params.dhw_store.tap_temp_for_store(float(tr[i]))), 1)


def seen(r, e=None):
    """What a person sees: the heater, the plan sensor, the notices."""
    out = {}
    if e is not None:
        out["heater"] = dict(now=e.current_temperature, target=e.target_temperature, state=e.current_operation, away=e.is_away_mode_on, attrs=e.extra_state_attributes)
    s = r.ents.get("sensor.dhw_heating_plan")
    if s is not None:
        a = dict(s.extra_state_attributes or {})
        out["plan"] = (s.native_value, {k: v for k, v in a.items() if any(w in k for w in ("wish", "by", "short", "breach", "expected", "required"))})
    out["issues"] = sorted(x[1] for x in (getattr(r.hass, "issues", None) or []))
    out["events"] = [ev for ev, _ in r.hass.fired if "heatpump" in ev]
    return out


def act(r):
    a = (r.c.data or {}).get("current_action") or {}
    return dict(dhw=a.get("dhw_power"), space=a.get("power"), dhw_reason=a.get("dhw_reason"), mode=r.act["select.mode"][0], setp=r.act["number.dhw"][0])


def drift(r, heat_kw=3.0, started=None, volume=200.0, refuse_above=None):
    """The next quarter's tank: 0.1 K lost, and warmed while the plan orders hot water (and the pump's own thermostat would start)."""
    t = float(r.vals["sensor.tank"][0])
    a = (r.c.data or {}).get("current_action") or {}
    kw = float(a.get("dhw_power") or 0.0)
    on = kw > 0 and (refuse_above is None or t < refuse_above)
    t += -0.1 + (kw * 2.6 * 0.25 / (volume * 0.001163) if on else 0.0)
    r.vals["sensor.tank"] = (f"{t:.2f}", DEG)
    return on


async def quarters(r, n, e=None, label="", **k):
    for _ in range(n):
        drift(r, **k)
        await r.cycle(15)
        w = HW.window(r.c)
        print(f"  {label}{r.now:%H:%M} tank={r.vals['sensor.tank'][0]} {act(r)} wish={None if w is None else (w.by.strftime('%H:%M'), round(w.tap_c, 1))} heater_target={None if e is None else e.target_temperature}")


async def unmet():
    "asked 60 min ahead, tank at 25 C, 500 l: cannot be met; what is seen then, at the time, and after the hour"
    r = setup({"dhw_tank_volume": 500.0, "heat_pump_max_power": 2.0}, tank=25.0); await r.start(); e = await heater(r)
    by = r.now + timedelta(minutes=68)
    print("before", seen(r, e))
    await r.call("set_hot_water_by", {"by": by.isoformat(), "temperature": 50.0}); await r.settle()
    print("asked for", by.strftime("%H:%M"), "expected then", plan_at(r, by), seen(r, e))
    await quarters(r, 5, e, volume=500.0)
    print("at its time", seen(r, e))
    await quarters(r, 5, e, volume=500.0)
    print("after the hour", seen(r, e), "errors", r.errors)


async def full():
    "no temperature given (full tank, 55): the tank was charged and stands 1.2 K under it at the due time; the pump's thermostat starts 5 K under"
    for start_tank, refuse in ((54.2, 50.0), (54.2, None), (50.5, 50.0)):
        r = setup(tank=start_tank, t0=R.T0.replace(hour=18, minute=2)); await r.start(); e = await heater(r)
        by = r.now.replace(hour=19, minute=0)
        await r.call("set_hot_water_by", {"by": by.isoformat()}); await r.settle()
        print("full tank asked, tank", start_tank, "pump starts under", refuse, "expected", plan_at(r, by), act(r))
        kwh = 0.0
        await quarters(r, 9, e, refuse_above=refuse)
        print("   errors", r.errors)


async def two():
    "two asks: an evening bath and a later one; then the dial"
    r = setup(tank=42.0); await r.start(); e = await heater(r)
    a, b = r.now.replace(hour=19, minute=0), r.now.replace(hour=22, minute=0)
    x = await r.call("set_hot_water_by", {"by": a.isoformat(), "temperature": 52.0}); await r.settle()
    print("first 19:00/52: plan at 19", plan_at(r, a), "answer", x, HW.window(r.c))
    x = await r.call("set_hot_water_by", {"by": b.isoformat(), "temperature": 45.0}); await r.settle()
    print("second 22:00/45: plan at 19", plan_at(r, a), "at 22", plan_at(r, b), "answer", x, HW.window(r.c))
    await r.call("set_hot_water_by", {"by": a.isoformat(), "temperature": 52.0}); await r.settle()
    await e.async_set_temperature(temperature=44.0); await r.settle()
    print("dial to 44 with 19:00/52 standing: plan at 19", plan_at(r, a), HW.window(r.c), seen(r, e)["heater"])
    await quarters(r, 3, e)
    print("then: plan at 19", plan_at(r, a), HW.window(r.c), "errors", r.errors)


async def restart():
    "restart between ask and time; inside the held hour; down over the due time; down over the whole hour"
    for name, minutes in (("before its time", 20), ("down over its time", 75), ("down over the whole hour", 140)):
        r = setup(tank=36.0, t0=R.T0.replace(hour=18, minute=2)); await r.start()
        by = r.now.replace(hour=19, minute=0)
        await r.call("set_hot_water_by", {"by": by.isoformat(), "temperature": 50.0}); await r.settle()
        before = (plan_at(r, by), act(r)["dhw"])
        await r.restart(minutes); e = await heater(r)
        print(name, "before", before, "now", r.now.strftime("%H:%M"), "wish", HW.window(r.c), "plan at 19", plan_at(r, by), act(r), seen(r, e), "errors", r.errors)


async def block():
    "a hot-water block pressed until late, then a wish inside it"
    for tank in (38.0, 42.0, 47.0):
        r = setup(tank=tank, t0=R.T0.replace(hour=17, minute=2)); await r.start(); e = await heater(r)
        by = r.now.replace(hour=19, minute=0)
        await boost.set_block(r.c, "dhw", True, duration=timedelta(hours=6)); await r.settle()
        await r.call("set_hot_water_by", {"by": by.isoformat(), "temperature": 50.0}); await r.settle()
        print("block on, tank", tank, "min 40, wish 50 at 19: expected", plan_at(r, by), act(r), seen(r, e))
        await quarters(r, 15, e)
        print("  seen at the end", seen(r, e), "errors", r.errors)


async def away():
    "away with a cold tank, then the wish; and the wish, then away"
    for first in ("away", "wish"):
        r = setup(tank=24.0); await r.start(); e = await heater(r)
        by = r.now.replace(hour=19, minute=0)
        async def wish():
            await r.call("set_hot_water_by", {"by": by.isoformat(), "temperature": 48.0}); await r.settle()
        async def go():
            await e.async_turn_away_mode_on(); await r.settle()
        for f in ((go, wish) if first in ("away",) else (wish, go)):
            await f(); print(first, "first:", f.__name__, "plan at 19", plan_at(r, by), "min", r.c.thermal_params.dhw_min_temp, seen(r, e)["heater"])
        print("  errors", r.errors)


async def nosensor():
    "no tank sensor"
    r = setup(tank=42.0, drop=("dhw_temp_entity",)); await r.start(); e = await heater(r)
    by = r.now.replace(hour=15, minute=0)
    print("before", seen(r, e))
    await r.call("set_hot_water_by", {"by": by.isoformat(), "temperature": 50.0}); await r.settle()
    print("asked", plan_at(r, by), seen(r, e), "data tank", r.c.data.get("dhw_temperature"), "measured", r.c._dhw_temperature)
    for _ in range(17):
        await r.cycle(15)
        w = HW.window(r.c)
        print(f"  {r.now:%H:%M} {act(r)} wish={None if w is None else w.by.strftime('%H:%M')} heater={e.current_temperature}/{e.target_temperature}")
    print("errors", r.errors)


async def modes():
    "what a wish does in Off, Comfort and Boost, and what is said"
    for mode in ("off", "comfort", "boost", "economy", "auto"):
        r = setup(tank=36.0, t0=R.T0.replace(hour=17, minute=2)); await r.start(); e = await heater(r)
        by = r.now.replace(hour=19, minute=0)
        bad = await r.refused("set_mode", {"mode": mode}); await r.settle()
        a0 = act(r)
        await r.call("set_hot_water_by", {"by": by.isoformat(), "temperature": 50.0}); await r.settle()
        print(mode, bad, "before", a0, "after", act(r), "plan at 19", plan_at(r, by), seen(r, e))
        await quarters(r, 9, e, label=mode + " ")


async def limit():
    "own tank at 55, pump's outlet limit 48: is a wish the pump cannot reach refused?"
    for cfg in ({"heat_pump_max_outlet_temp": 48.0}, {"heat_pump_max_outlet_temp": 48.0, "combi_store": "layered", "buffer_tank_volume": 500.0, "mixing_valve_mode": "manual", "mixing_valve_target": 21.0}):
        r = setup(cfg, tank=38.0); await r.start(); e = await heater(r)
        by = r.now.replace(hour=19, minute=0)
        print(list(cfg), "params outlet", r.c.thermal_params.pump_max_outlet_c, "set-point", r.c.thermal_params.dhw_setpoint, "heater max", e.max_temp)
        print("  refused:", await r.refused("set_hot_water_by", {"by": by.isoformat(), "temperature": 54.0})); await r.settle()
        w = HW.window(r.c)
        print("  wish", w, "expected", plan_at(r, by), seen(r, e))


async def null():
    "no wish: every published value over a day's cycles, in either tree"
    h = hashlib.sha256()
    for name, kw in (("own", {}), ("two", {"cfg": {"two_zone_enabled": True}}), ("layered", {"cfg": {"combi_store": "layered", "buffer_tank_volume": 500.0, "mixing_valve_mode": "manual", "mixing_valve_target": 21.0}}),
                     ("none", {"cfg": {"dhw_enabled": False, "dhw_tank_volume": 0.0}, "drop": ("dhw_temp_entity",)}), ("nosensor", {"drop": ("dhw_temp_entity",)}), ("vvc", {"cfg": {"vvc_entity": "switch.vvc"}}), ("block", {"press": True})):
        press = kw.pop("press", False)
        r = setup(**kw); await r.start(); h = hashlib.sha256(); keys = {}
        if press:
            await boost.set_block(r.c, "dhw", True)
        for _ in range(6):
            await r.cycle(45)
            for k, v in sorted((r.c.data or {}).items()):
                t = repr(v)
                h.update((k + t).encode()); keys.setdefault(k, hashlib.sha256()).update(t.encode())
            for k, v in sorted(r.ents.items()):
                for p in ("native_value", "is_on", "extra_state_attributes"):
                    try:
                        t = repr(getattr(v, p, None))
                    except Exception as x:  # noqa: BLE001
                        t = type(x).__name__
                    keys.setdefault(k + "." + p, hashlib.sha256()).update(t.encode())
            keys.setdefault("writes", hashlib.sha256()).update(repr(r.writes()).encode())
        print("CELL", name, json.dumps({k: v.hexdigest()[:10] for k, v in keys.items()}), "errors", r.errors)


if __name__=="__main__":
    for c in sys.argv[1:]:
        print("##", c, "-", (globals()[c].__doc__ or ""))
        try:
            asyncio.run(globals()[c]())
        except Exception:
            import traceback
            traceback.print_exc()
