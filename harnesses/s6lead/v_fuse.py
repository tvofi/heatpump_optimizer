"""D6-s6-01, verifier's own measurement.
Metric: published leaves (any key or value, all platforms' entities, notices, events, card) that carry the live plan's own
floor shortfall, computed here as max(comfort floor - planned room) from the published forecast, over a sweep of house loads.
A leaf counts when its key speaks of a breach, shortfall, infeasibility or unreachable floor, or its number equals the shortfall.
Run from a tree root: PYTHONPATH=tests/hastub:tests:custom_components python3 v_fuse.py [--plant]
--plant adds the shortfall to one entity's leaves: the detector must then read 1 (positive control). Baseline 3b7bae2f. Exact.
"""
import os, sys
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v,"1")
import asyncio, importlib, logging, re
from datetime import datetime, timedelta, timezone
from unittest import mock
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as C
logging.disable(logging.CRITICAL)
T = datetime(2026, 2, 3, 5, 0, tzinfo=timezone.utc)
RX = re.compile(r"breach|shortfall|infeasib|unreach|floor_miss|below_(comfort|floor)", re.I)
def leaves(o, p=""):
    if isinstance(o, dict):
        for k, v in o.items(): yield from leaves(v, f"{p}/{k}")
    elif isinstance(o, (list, tuple)):
        for i, v in enumerate(o): yield from leaves(v, f"{p}[{i}]")
    else: yield p, o
def run(house, guard, out):
    h = FakeHass()
    for e, v, u in (("sensor.i",20.5,"°C"),("sensor.o",out,"°C"),("sensor.h",house,"kW"),("sensor.p",0.0,"kW")): h.states.set(e, FakeState(str(v), unit=u))
    en = FakeEntry(data={"tibber_token":"x","weather_entity":"weather.home","indoor_temp_entity":"sensor.i","outdoor_temp_entity":"sensor.o",
        "house_power_entity":"sensor.h","heat_pump_power_entity":"sensor.p","main_fuse_amperes":16,"main_fuse_phases":3,"fuse_guard_enabled":guard})
    c = C(h, en)
    c._prices = [{"total":1.0,"level":"NORMAL","starts_at":(T+timedelta(hours=k-26)).isoformat()} for k in range(74)]   # flat price
    c._weather_forecast = [{"datetime":(T+timedelta(hours=k)).isoformat(),"temperature":out,"wind_speed":2.0,"precipitation":0.0,"humidity":80.0} for k in range(48)]
    async def none(): return None
    c._fetch_tibber_prices = c._fetch_weather_forecast = c._fetch_solar_forecast = none
    c.data = asyncio.run(c._async_update_data()); en.runtime_data = c
    es = []
    for m in ("sensor","binary_sensor","climate","switch","button","datetime"):
        def add(new, *a, **k):
            for e in new: e.hass = h; es.append(e)
        asyncio.run(importlib.import_module("heatpump_optimizer."+m).async_setup_entry(h, en, add))
    plan = next(e for e in es if type(e).__name__=="SpaceHeatingPlanSensor").extra_state_attributes
    room = min(p["room"] for p in plan["forecast"] if p.get("room") is not None)
    floor = c.effective_config.min_temperature; miss = round(floor-room, 2)
    hit, n = [], 0
    for e in es:
        d = {"attrs": getattr(e,"extra_state_attributes",None) or {}}
        for a in ("native_value","is_on","hvac_action"):
            try: d[a] = getattr(e, a)
            except Exception: pass
        if "--plant" in sys.argv and e is es[0]: d["comfort_shortfall_c"] = miss
        for p, v in leaves(d):
            n += 1
            num = isinstance(v,(int,float)) and not isinstance(v,bool) and miss > .5 and abs(v-miss) < .005 and "forecast" not in p and "slots" not in p
            if (RX.search(p) or num or (isinstance(v,str) and RX.search(v))) and v is not None: hit.append((type(e).__name__, p, v))
    iss = [str(x)[:80] for x in getattr(h,"issues",[])]
    info = c.data.get("predictive_info") or {}
    return miss, info.get("power_cap_breach_c"), room, hit, n, iss, len(es)
with mock.patch.object(dt_util,"now",lambda *a,**k:T), mock.patch.object(dt_util,"utcnow",lambda *a,**k:T):
    tot = br = 0
    for out in (-15.0, -5.0):
        for house in (3.0, 6.0, 8.0, 9.5, 10.9):
            m = run(house, True, out); z = run(house, False, out)
            extra = [x for x in m[3] if x[:2] not in {y[:2] for y in z[3]} or "--plant" in sys.argv]
            if (m[1] or 0) > .5: br += 1; tot += bool(extra)
            print(f"out={out} house={house} kW: planned min room on {m[2]:.2f} off {z[2]:.2f}; internal breach {m[1]}; leaves {m[4]}, naming {[x for x in m[3]][:4]}, issues {m[5]}")
    print(f"RESULT cells_with_breach_over_0.5={br}"); print(f"RESULT cells_where_a_surface_names_it={tot}"); print("RESULT entities", m[6])
print("RESULT load1", os.getloadavg()[0])
