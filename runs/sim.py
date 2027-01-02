"""A real coordinator stepped by the minute: cycles every 30 min and when the limit's listener asks; the supply switch follows its calls.
Run: PYTHONPATH=<repo>/tests/hastub python3 sim.py REPO ARM"""
import sys, asyncio, logging
from datetime import timedelta
REPO, ARM = sys.argv[1], sys.argv[2]
sys.path[:0] = [f"{REPO}/{d}" for d in ("tests", "tests/hastub", "custom_components")]
logging.disable(logging.CRITICAL)
from unittest import mock
import numpy as np
from harness import FakeState
from homeassistant.util import dt as dt_util
from plants import _R9F13_NOW as NOW, _r9f13_make as make
from heatpump_optimizer import coordinator as cm, boost
try: from heatpump_optimizer import power_limit as pl
except ImportError: pl = None
ON = {"compressor_modulation": "on_off", "heat_pump_min_power": 3.0, "heat_pump_max_power": 3.0, "heat_pump_switch_entity": "switch.hp"}
MOD = {**ON, "compressor_modulation": "modulating", "heat_pump_min_power": 1.0, "heat_pump_max_power": 5.0}
LIM = {"power_limit_entity": "input_number.limit"}
HOT = {"dhw_enabled": True, "dhw_tank_volume": 200.0, "dhw_windows": "06:00-09:00,17:00-22:00", "dhw_temp_entity": "sensor.tank"}
FUSE = {"fuse_guard_enabled": True, "main_fuse_amperes": 16, "house_power_entity": "sensor.house"}

class Sim:
    def __init__(s, name, cfg, room=20.5, tank=52.0, out=2.0, hour=12, interval=30):
        s.t0 = NOW.replace(hour=hour); s.m = 0; s.iv = interval; dt_util.freeze(s.t0)
        s.hass, s.entry, s.c = make("rev " + name, {**cfg, "optimization_interval": interval})
        s.jobs, s.timers, s.log, s.fail = [], [], [], False
        s.entry.async_create_background_task = lambda h, j, name=None, **k: (s.jobs.append(name or ""), j.close())[0]
        for w in s.c._weather_forecast: w["temperature"] = float(out)
        s.put("sensor.outdoor", out); s.put("sensor.indoor", room); s.put("sensor.tank", tank, "°C"); s.put("switch.hp", "off")
    def put(s, e, v, unit=None, fire=False):
        n = dt_util.utcnow(); s.hass.states.set(e, FakeState(str(v), attributes={"unit_of_measurement": unit} if unit else {}, last_updated=n, last_reported=n))
        if fire:
            for ids, heard in getattr(s.hass, "state_listeners", []):
                if e in ids: heard(None)
    def limit(s, v, unit="kW"): s.put("input_number.limit", v, unit, True)
    async def cycle(s):
        n0 = len(s.hass.services.calls); await s.c._async_update_data()
        for x in s.hass.services.calls[n0:]:
            if x[0] == "switch": s.put("switch.hp", "on" if x[1] == "turn_on" else "off")
        s.last = s.m
        r, a = s.c._optimization_result, s.c._current_action
        i = cm.plan_step_index(r, dt_util.now()) if hasattr(cm, "plan_step_index") and r else 0
        s.log.append(dict(m=s.m, outside=getattr(r, "outside_kw", None), cap=None if getattr(r, "ceilings_kw", None) is None else float(r.ceilings_kw[0]),
                          stale=s.c._plan_is_stale(), kw=(round(a.get("power") or 0, 2), round(a.get("dhw_power") or 0, 2)), why=(a.get("space_reason"), a.get("dhw_reason")),
                          sw=s.hass.states.get("switch.hp").state, on=a.get("heat_pump_on")))
    async def run(s, until, events):
        async def solve(_h, o, i):
            if s.fail: raise RuntimeError("no")
            return cm.optimize_in_process(o, i)
        later = lambda h, d, cb: (s.timers.append([s.m + d / 60.0, cb]), lambda: s.timers.clear())[1]
        ctx = [mock.patch.object(cm, "_await_optimize", solve)] + ([mock.patch.object(pl, "async_call_later", later)] if pl else [])
        for x in ctx: x.start()
        try:
            await s.cycle()
            while s.m < until:
                s.m += 1; dt_util.freeze(s.t0 + timedelta(minutes=s.m)); 
                for e in ("sensor.outdoor", "sensor.indoor"): s.put(e, s.hass.states.get(e).state)
                s.put("sensor.tank", s.hass.states.get("sensor.tank").state, "°C")
                for at, fn in events:
                    if at == s.m: fn(s)
                for t in [t for t in s.timers if t[0] <= s.m]: s.timers.remove(t); t[1](dt_util.now())
                if any("refresh" in j for j in s.jobs) or s.m - s.last >= s.iv: s.jobs.clear(); await s.cycle()
        finally:
            for x in ctx: x.stop()
        return s
def show(tag, s, rows=99):
    print(f"== {tag}")
    for r in s.log[:rows]: print("  ", r["m"], "limit", r["outside"], "ceiling", r["cap"], "kW", r["kw"], "switch", r["sw"], r["why"], "STALE" if r["stale"] else "")
L = lambda v, u="kW": (lambda s: s.limit(v, u))
def go(tag, cfg, until, ev, rows=99, **k):
    s = Sim(tag, cfg, **k); asyncio.run(s.run(until, ev)); show(tag, s, rows); return s

if ARM == "ends":      # a limit of 0 at minute 5, and eight ways it ends at minute 40
    for how in ("unavailable", "off", "nan", "", "inf", "-1", "99", "4"):
        s = Sim("end " + how, {**MOD, **LIM}); s.put("input_number.limit", 9, "kW")
        asyncio.run(s.run(75, [(5, L(0)), (40, L(how))])); show(f"ends by {how!r} at 40", s)
elif ARM == "ends2":
    s = Sim("removed", {**MOD, **LIM}); s.put("input_number.limit", 9, "kW")
    def rm(s):
        s.hass.states._states.pop("input_number.limit", None) if hasattr(s.hass.states, "_states") else s.hass.states.set("input_number.limit", None)
        for ids, h in s.hass.state_listeners:
            if "input_number.limit" in ids: h(None)
    try: asyncio.run(s.run(75, [(5, L(0)), (40, rm)])); show("entity removed at 40", s)
    except Exception as e: print("removed ERR", repr(e))
    def bad(s): s.fail = True
    go("lifted at 40 while every later solve fails", {**MOD, **LIM}, 200, [(5, L(0)), (39, bad), (40, L("unavailable"))])
    go("unit lost at 40", {**MOD, **LIM}, 75, [(5, L(0)), (40, L(0, None))])
elif ARM == "silent":  # written once at 5, never again
    go("silent after 5, interval 30", {**MOD, **LIM}, 400, [(5, L(0))])
elif ARM == "flap":    # a boost while the house meter also carries the pump and no pump meter is configured
    for other in (7.5, 9.0):
        for meter in (False, True):
            cfg = {**ON, **FUSE, **({"heat_pump_power_entity": "sensor.pump"} if meter else {})}
            s = Sim(f"flap {other} {meter}", cfg, room=20.0)
            def press(s): boost.held_for(s.c).until["space"] = s.t0 + timedelta(hours=4); s.jobs.append("refresh")
            old = s.cycle
            async def cyc(s=s, old=old, other=other):
                pump = 3.0 if s.hass.states.get("switch.hp").state == "on" else 0.0
                s.put("sensor.house", round(1000 * (other + pump)), "W"); s.put("sensor.pump", round(1000 * pump), "W")
                await old()
            s.cycle = cyc; asyncio.run(s.run(200, [(5, press)])); show(f"boost, other loads {other} kW of 11.04, pump meter {meter}", s)
elif ARM == "comfort":  # Comfort for 5 h on the same two meters; also the plan, as on main
    for meter in (False, True):
        for mode in ("comfort", "auto"):
            cfg = {**ON, **FUSE, **({"heat_pump_power_entity": "sensor.pump"} if meter else {})}
            s = Sim(f"comfort {meter} {mode}", cfg, room=19.1, out=-15.0 if False else 2.0); s.c._mode = mode; old = s.cycle
            async def cyc(s=s, old=old):
                pump = 3.0 if s.hass.states.get("switch.hp").state == "on" else 0.0
                s.put("sensor.house", round(1000 * (7.5 + pump)), "W"); s.put("sensor.pump", round(1000 * pump), "W")
                await old()
            s.cycle = cyc; asyncio.run(s.run(300, [])); show(f"{mode}, other loads 7.5 kW of 11.04, pump meter {meter}", s)
elif ARM == "noprice":  # Comfort, the fuse full once, then no readable prices while the house load falls to 1 kW
    s = Sim("noprice", {**ON, **FUSE}, room=19.1); s.c._mode = "comfort"; s.put("sensor.house", 10900, "W"); old = s.cycle
    async def cyc(s=s, old=old):
        try: await old()
        except Exception as e: print("   cycle raised", type(e).__name__, "at", s.m); s.last = s.m; 
        a = s.c._current_action; print("   ", s.m, "house W", s.hass.states.get("sensor.house").state, "fuse room", boost.held_for(s.c).fuse, "action", a.get("power"), a.get("space_reason"), [x[1] for x in s.hass.services.calls if x[0] == "switch"][-3:])
    s.cycle = cyc
    def dead(s):
        async def gone(*a, **k): raise cm.UpdateFailed("no price")
        s.c._fetch_tibber_prices = gone; s.put("sensor.house", 1000, "W"); s.c._prices = []
    asyncio.run(s.run(200, [(10, dead)]))
elif ARM == "block":  # a person's own hot-water block that gave way inside the window, limit 0, tank cold: does the next plan warm it?
    for lim in (0, None):
        s = Sim(f"block {lim}", {**ON, **(LIM if lim is not None else {}), **HOT}, room=21.0, tank=30.0, hour=17)
        if lim is not None: s.put("input_number.limit", lim, "kW")
        h = boost.held_for(s.c); h.blocked["dhw"] = s.t0 + timedelta(hours=8); h.block_length["dhw"] = timedelta(hours=8)
        asyncio.run(s.run(95, [])); show(f"own block held off, limit {lim}: {h.held_off}", s)
elif ARM == "probe":  # an experiment's command of 3 kW runs while the plan stands idle; a limit of 0.5 kW comes at minute 5
    s = Sim("probe", {**ON, **LIM}, room=20.5); old = s.cycle
    async def here(_h, f, *a): return f(*a)
    s.put("input_number.limit", "unavailable")
    s.c._sysid.phase = "step"; s.c._learning_frozen = lambda *_a, **_k: None
    with mock.patch.object(cm, "_await_off_loop", here), mock.patch.object(type(s.c._sysid), "step", lambda *_a, **_k: 3.0), mock.patch.object(type(s.c._sysid), "active", True):
        asyncio.run(s.run(65, [(5, L(0.5))])); show("experiment at 3 kW, limit 0.5 at minute 5", s); print(s.c._sysid.result.reason, [r.get("on") for r in s.log])
elif ARM == "hygiene":  # a disinfection under way when a limit of 0 comes
    from heatpump_optimizer import legionella as lg
    for lim in (0, None):
        s = Sim(f"hyg {lim}", {**ON, **(LIM if lim is not None else {}), **HOT, "dhw_legionella_enabled": True, "dhw_legionella_interval_days": 7.0}, room=21.5, tank=56.0, hour=12)
        def begin(s):
            g = s.c._legionella; g.cycle = lg.RunningCycle(dt_util.now()); g.cycle.shown = True
        ev = [(1, begin)] + ([(2, L(lim))] if lim is not None else [])
        try: asyncio.run(s.run(125, ev))
        except Exception as e: print("ERR", repr(e))
        show(f"disinfection under way, limit {lim}", s); g = s.c._legionella
        print("   duty", g.cycle_duty, "params active", s.c._ctx._thermal_params.legionella_cycle_active, "step_supply", cm.pump_arbiter.step_supply(s.c.arbiter_inputs(), boost.held_for(s.c), dt_util.now()), [x[1] for x in s.hass.services.calls if x[0] == "switch"])
        d = s.c._build_data_dict().get("power_limit"); print("   told", d)
elif ARM == "handback":  # a plan that stands idle, then every solve fails: is the switch given back once it is stale? with and without a limit
    def bad(s): s.fail = True
    for lim in ((0, None) if pl else (None,)):
        s = Sim(f"hb {lim}", {**MOD, **(LIM if lim is not None else {})}, room=21.5)
        s.put("switch.hp", "on")
        if lim is not None: s.put("input_number.limit", lim, "kW")
        asyncio.run(s.run(200, [(1, bad)] + ([(40, L("unavailable"))] if lim is not None else []))); show(f"idle plan, solves fail from 1, limit {lim} lifted at 40", s)
        print("   calls", [x[:2] for x in s.hass.services.calls])
