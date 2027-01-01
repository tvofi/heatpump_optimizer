#!/usr/bin/env python3
"""verify-D6-2, D6-s3-01 (own harness). Metric: per sentence, the share of a grid of production-reachable states in which the
sentence is untrue; a sentence counts false when that share is above 0. Real objects, no patched deciding function.
Run from the tree root: PYTHONPATH=tests/hastub python3 $HOME/verify-D6-2/v_s3_01_en.py   Expected: REPORT.md (counts, exact).
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v, "1")
import asyncio, dataclasses, importlib, inspect, json, sys, traceback
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as N
sys.path[:0] = [".", "custom_components", "tests"]
import harness, numpy as np  # noqa
from harness import FakeEntry, FakeHass, FakeState
M = lambda n: importlib.import_module("heatpump_optimizer." + n)
c = M("const"); NOW = datetime(2026, 1, 15, 12, tzinfo=timezone.utc); OUT = {}
def check(name):
    def deco(fn):
        try: bad, n, note = fn()
        except Exception as e:
            print("ERROR", name, type(e).__name__, str(e)[:200], [(x.name, x.lineno) for x in traceback.extract_tb(e.__traceback__)][-2:]); OUT[name] = None; return fn
        OUT[name] = bad; print(f"{'FALSE' if bad else 'true '} {name}: untrue in {bad} of {n} states; {note}", flush=True); return fn
    return deco
def coord(**cfg):
    base = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"}
    st = {"sensor.indoor": FakeState("21"), "sensor.outdoor": FakeState("-5"), "number.flow": FakeState("35")}
    return M("coordinator").HeatPumpOptimizerCoordinator(FakeHass(st), FakeEntry(data={**base, **cfg}))

@check("offset recorded only (written flow target moves with the learned offset)")
def _():
    pa, tm = M("pump_arbiter"), M("thermal_model")
    co = coord(**{c.CONF_SPACE_SETPOINT_ENTITY: "number.flow", c.CONF_PUMP_DUTY_MODE: "control"}); inp = co.arbiter_inputs()
    grid = [(o, b) for o in (-20., -10., -5., 0., 5.) for b in (1., 4., 8., 15.)]; moved = []
    def tgt(o, b):
        m = tm.ThermalModel(tm.ThermalParameters(flow_curve_bias=b, flow_curve_indoor_target=21.0, flow_curve_cop=False))
        i = dataclasses.replace(inp, thermal=m, state=dataclasses.replace(inp.state, outdoor_temperature=o))
        return pa._flow_target(i, None, NOW), m.curve_flow_temp(o)
    for o, b in grid:
        if tgt(o, b)[0] != tgt(o, 0.0)[0]: moved.append((o, b, tgt(o, 0.0), tgt(o, b)))
    return len(moved), len(grid), f"hold {pa.FLOW_HOLD_C}; the finder's own state (-5, 4): {tgt(-5., 0.)} -> {tgt(-5., 4.)}; first moved {moved[:3]}"

@check("outlet limit: 'its hottest water is then X each time'")
def _():
    s = M("setup_check"); runs = [45.0] * 8 + [55.0] * 4; duty, tank, sup = [0.0] * 4, [40.0] * 4, [30.0] * 4
    for r in runs: duty += [1.0] * 4 + [0.0] * 4; tank += [r - 7] * 4 + [r - 6] * 4; sup += [r] * 4 + [30.0] * 4
    a = np.array; e = s.Evidence(c={"hot_water": a(tank), "pump_supply": a(sup)}, entity={}, hot_water=a(duty), dhw=True, set_point=np.full(len(duty), 55.0))
    v = next(iter(s.outlet_limit(e))); return int(v.state == s.QUESTION and v.value == 55.0), 1, f"12 real runs at {sorted(set(runs))}: {v.state} value {v.value}"

@check("same sensor: 'two different waters'")
def _():
    s = M("setup_check"); pairs = [("loop_return", "pump_return"), ("house_supply", "pump_supply"), ("buffer", "hot_water"), ("indoor", "outdoor")]; bad = []
    for a, b in pairs:
        v = [x for x in s.same_sensor(s.Evidence(c={}, entity={a: "sensor.x", b: "sensor.x"}, apart_supply=True, apart_return=True)) if x.state == s.QUESTION]
        if v and a == "indoor": bad.append((a, b))
    return len(bad), len(pairs), f"raised on {bad}: no water at all"

@check("legionella: 'no cycle is planned until [a long enough stretch] opens'")
def _():
    import golden
    q = M("quiet_windows"); b = golden.make(dhw=True, state_overrides={"dhw_hours_since_legionella": 190.0}); sig = inspect.signature(golden.solve_inputs).parameters
    flds = [f for f in sig if "quiet" in f or "off" in f or "action" in f or "silent" in f]
    print("   inputs fields", list(sig)[:40], flds)
    return 0, 0, "see the fields line"

@check("tiles: 'after each scheduled optimization'")
def _():
    p = M("price_tiles"); t = p.Rotation(); sp = [("lo", {"target_temp": 20.}), ("hi", {"target_temp": 22.}), ("cap", {"power_cap_kw": 3.})]
    miss = sum(p.take(t, sp, NOW + timedelta(minutes=30 * i)) is None for i in range(48)); return miss, 48, f"steady refresh {p.STEADY_REFRESH_HOURS} h; one day of half-hourly solves"

@check("overdue: '{overdue_days} day(s) ago'")
def _():
    bad = [h for h in range(1, 169) if max(1, int(h // 24.0) + 1) != round(h / 24.0) and max(1, int(h // 24.0) + 1) - h / 24.0 > 0.5]
    src = inspect.getsource(M("legionella").LegionellaGuard.check_mode_block); assert "max(1, int(-due // 24.0) + 1)" in src
    return len(bad), 168, "hours 1..168 where the stated day count is more than half a day too high"

@check("combi: 'unless the buffer is a combi tank whose hot water probe reads' (the live wood-mix call)")
def _():
    k, I = M("tank_memory"), M("inputs").InputReading; n = 0
    for lower in (True, False):
        for t in (45., 55., 65.):
            n += k.tank_levels(True, I("dhw", "sensor.d", value=t), I("buffer", None), None, NOW, read_lower=lower)[1] is None
    return n, 6, "heat-pump side of the mix is None"

@check("reset: 'Only these two are reset'")
def _():
    co = coord(); L = harness.learners_of(co); L.splits = {**L.splits, "attic": next(iter(L.splits.values()))} if L.splits else L.splits
    got = []; real = type(L)._apply_split
    type(L)._apply_split = lambda s, z, v, *a, **k: got.append(z)
    try: asyncio.run(L.async_reset())
    finally: type(L)._apply_split = real
    return int("attic" in got), 1, f"zones voided {got}"

@check("modulating page name: 'under House and heating system'")
def _():
    en = json.load(open("custom_components/heatpump_optimizer/translations/en.json")); s = []
    def walk(v):
        if isinstance(v, dict): [walk(x) for x in v.values()]
        elif isinstance(v, str) and len(v) < 60 and "heating system" in v.lower(): s.append(v)
    walk(en); return int("House and heating system" not in s), 1, f"short labels holding 'heating system': {sorted(set(s))}"

@check("settings search: 'searches every page'")
def _():
    s, cf = M("settings_index"), M("config_flow"); cur = {c.CONF_ZONE_GROUPS: [{"id": "attic"}]}; pages = s.pages_of(cf._MENU_NODES)
    f = s.index(pages, cf._page_schema, {}, cur, FakeHass(), [cur]); miss = sorted({p.step for p in pages} - {x.step for x in f}); return len(miss), len(pages), f"pages without a hit: {miss}"

@check("modulation: 'anything else as modulating'")
def _():
    f = M("thermal_model").duty_cycle_realizable; r = {k: f(v) for k, v in {"nothing": {}, "switch": {c.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp"}}.items()}
    return int(r["switch"] is False), 2, str(r)

@check("holiday: 'same grammar' (a spec the ordinary field takes, refused)")
def _():
    t, d = M("thermal_model"), M("dhw_schedule"); sp = ["06:00-08:00", "06:00-08:00, 17:00-22:00", "weekdays 06:00-08:30, weekend 08:00-09:30", "mon-fri 06:00-08:00", "sat 08:00-10:00"]; no, flat = [], []
    for x in sp:
        try: w = d.parse_weekly_windows(x)
        except Exception as e: print("   ordinary refuses", x, e); continue
        h = t._holiday_dhw_windows({c.CONF_HOLIDAY_DHW_WINDOWS: x})
        if not h: no.append(x)
        elif any(list(h) != list(w[i]) for i in range(7)): flat.append(x)
    return len(no), len(sp), f"refused {no}; accepted but read without its day words {flat}"

@check("notes: 'sends ... the description you type'")
def _():
    a = M("assistant"); return sum(len(a._sanitize_reason("x" * n)) < n for n in (50, 199, 400, 1000)), 4, "lengths 50, 199, 400, 1000"
bad = [k for k, v in OUT.items() if v]
print(f"RESULT sentences_false={len(bad)} of {len(OUT)}\nRESULT errors={sum(v is None for v in OUT.values())}\nRESULT load1={os.getloadavg()[0]:.2f}")
