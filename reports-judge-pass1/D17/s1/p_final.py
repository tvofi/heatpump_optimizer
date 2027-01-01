"""D17-s1 p_final: the pre-fill's remaining roles, the valve outlet, the solar location, the read-only pages.

METRIC: per item, 1 when the documented effect is delivered. RUN: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1/p_final.py
NULL CONTROL: the same page or house without the item. BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig, asyncio, traceback, inspect, re
from datetime import timedelta
from unittest import mock
from l_seeded import entry, go, NOW, M_, MS, V, VS, W, WS, C
from f_pages import step, opts
from b_sweep import flat, diff
from heatpump_optimizer import modbus_prefill as mp
R = {}
def rec(k, ok, note=""): R[k] = bool(ok); print("OK  " if ok else "MISS", k, str(note)[:330], flush=True)
def sect(f):
    try: f()
    except Exception: rec(f.__name__, False, traceback.format_exc()[-420:])
def prefill():
    addr = {404: "520", 405: "650", 406: "420", 518: str(22 * 256), 519: str(6 * 256), 601: "120", 711: str(5 * 256 + 30), 712: str(7 * 256), 713: "1", 714: "2", 4109: "0"}
    st = {f"sensor.vp_gchv_r{a}": v for a, v in addr.items()}; src = inspect.getsource(mp)
    names = set(re.findall(r'"((?:sensor|binary_sensor)\.\{[a-z_]+\}_[a-z0-9_]+)"', src)) | {f"{d}.{{p}}_{n}" for d, n in re.findall(r'\("(sensor|binary_sensor)", "([a-z0-9_]+)"\)', src)}
    for n in names:
        eid = re.sub(r"\{[a-z_]+\}", "vp", n); st.setdefault(eid, "off" if eid.startswith("binary") else "E1" if "desc" in eid else "30.0")
    print("names", sorted(st)[-24:]); rig.FLOW_STATES = st
    flow, e, h = rig.new_flow({k: v for k, v in rig.BASE_DATA.items() if "outdoor" not in k}, {"two_zone_mode": "on"}); step(flow, "modbus_prefill"); r = step(flow, "modbus_prefill", {"modbus_prefill_prefix": "vp"})
    sug = {str(k): (getattr(k, "description", None) or {}).get("suggested_value") for k in r["data_schema"].schema}; sug = {k: v for k, v in sug.items() if v not in (None, "", [])}
    r2 = step(flow, "modbus_prefill", {**sug, "silent_mode_power_fraction": 0.6, "after_save": "close"}); o = opts(e, r2)
    for k in sug: rec("modbus_prefill." + k, o.get(k) == (0.6 if k == "silent_mode_power_fraction" else sug[k]), (sug[k], o.get(k), r2.get("errors")))
    print("not offered:", [k for k in rig.OPT_STEPS["modbus_prefill"]["data"] if k not in sug])
def outlet():
    out = {}
    for v in (None, "sensor.out"):
        st = {**VS, "sensor.out": "33"}; e = entry("building", "valve_outlet_temp_entity", v, {**M_, **V}, st)
        h, c, d = go(e, st, cycles=5, mins=15, dyn=lambda i: {"sensor.buf": str(48 - 2 * i), "sensor.pw": "0.0", "sensor.th": "0.0"}); out[v] = (repr(vars(c._learned.emitter_learner))[:1500], {k: x for k, x in flat(d).items() if "emitter" in k})
    a, b = out.values(); i = next((i for i, (x, y) in enumerate(zip(a[0], b[0])) if x != y), None); rec("building.valve_outlet_temp_entity", a != b, (a[0][max(0, (i or 0) - 60):(i or 0) + 100], b[0][max(0, (i or 0) - 60):(i or 0) + 100], a[1]))
def location():
    seen = {}
    for loc in (None, {"latitude": 10.0, "longitude": 20.0}):
        e = entry("entities_metering", "solar_location", loc, {"solar_forecast_source": "open_meteo"}, {}); h, c = rig.build_coord(e, {}); k = C.HeatPumpOptimizerCoordinator
        fns = [n for n in dir(k) if "solar" in n or "meteo" in n]; cfg = c._config; seen[str(loc)] = {n: getattr(cfg, n) for n in dir(cfg) if "solar_loc" in n or "latit" in n}
        urls = []
        import heatpump_optimizer.open_meteo as om
        for n, f in vars(om).items():
            if inspect.isfunction(f) and any(q in inspect.signature(f).parameters for q in ("latitude", "lat", "config")): urls.append(n + str(inspect.signature(f)))
    rec("entities_metering.solar_location", seen["None"] != list(seen.values())[1], (seen, fns, urls))
def pages():
    rig.FLOW_STATES = {}
    for s in ("all_settings", "setup_overview"):
        t = {}
        for o in ({}, {"price_weight": 3.7, "dhw_setpoint": 57.0, "two_zone_mode": "on"}): f = step(rig.new_flow(rig.BASE_DATA, o)[0], s); t[len(o)] = str(f.get("description_placeholders"))
        rec("options-step " + s, t[0] != t[3] and (s != "all_settings" or "3.7" in t[3]), len(t[3]))
    form = lambda s: step(rig.new_flow(rig.BASE_DATA, {})[0], s)
    menus = [s for s in rig.OPT_STEPS if form(s).get("type") == "menu"]; bad = []
    for s in menus:
        for m in form(s)["menu_options"]:
            fl = rig.new_flow(rig.BASE_DATA, {})[0]; m = m if isinstance(m, str) else m[0]
            try: r = step(fl, m); bad += [] if r.get("type") in ("form", "menu", "abort") else [(s, m)]
            except Exception as x: bad.append((s, m, repr(x)[:80]))
    rec("options-step menus", not bad, (len(menus), bad))
def defrostmap():
    out = []
    for v in (True, False):
        e = entry("thermal_model", "heat_pump_cop_map_includes_defrost", v, {"heat_pump_cop_map": "-15 -5 5\n35 2.0 2.4 3.0\n50 1.5 1.8 2.2"}, {}); h, c = rig.build_coord(e, {}); m = c._thermal_model
        with mock.patch.object(type(m), "_derate_factor", lambda self, *a, **k: 0.8): m.params.defrost_derate = m.params.defrost_derate or object(); out.append((round(float(m.compute_cop(0.0, 95.0)), 3), m.params.cop_map.includes_defrost))
    rec("thermal_model.heat_pump_cop_map_includes_defrost", out[0][0] > out[1][0], out)
def woodlead():
    out = []
    for v in (0, 120):
        o = {**M_, **W, "wood_price_sek_m3": 900.0, "wood_type": "birch", "wood_packing": "packed", "wood_furnace_efficiency": 80, "external_heat_detection_enabled": True}; e = entry("building", "wood_lighting_lead_minutes", v, o, WS); h, c = rig.build_coord(e, WS)
        c._prices = [{**q, "total": 9.0 if 10 <= (NOW + timedelta(hours=i - 2)).hour < 20 else 0.1} for i, q in enumerate(c._prices)]; d = rig.run_cycles(c, 1); f = d["wood_fuel"]; out.append({k: x for k, x in f.items() if k in ("ready", "type", "sek_per_kwh", "lighting_start", "lighting_end", "cheaper_windows")})
    rec("building.wood_lighting_lead_minutes", out[0].get("lighting_start") != out[1].get("lighting_start"), out)
def heatermeter():
    from heatpump_optimizer import setup_check as sc
    import numpy as np
    out = []
    for m in (None, True, False):
        ev = sc.Evidence(c={}, entity={}, kw=np.full(4000, 7.0), max_kw=5.0, heater_unseen=True, heater_metered=m)
        with mock.patch.object(sc, "_running", lambda _e: np.full(4000, True)): out.append([(v.state, v.why) for v in sc.power(ev)])
    rec("entities_pump.heater_on_power_meter", out[1] != out[2], out)
if __name__ == "__main__":
    from heatpump_optimizer import wood_fuel as wf
    if '--src' in sys.argv: print(inspect.getsource(wf.wood_fuel_ready), inspect.getsource(wf._sane_fuel)[:900], wf.WOOD_KWH_M3)
    for f in (prefill, outlet, location, pages, defrostmap, woodlead, heatermeter): sect(f)
    print(f"RESULT final_ok={sum(R.values())} count"); print(f"RESULT final_missed={len(R) - sum(R.values())} count"); print(f"RESULT thread_factor={rig.thread_factor()}"); print(f"RESULT load1={rig.load1()}")
