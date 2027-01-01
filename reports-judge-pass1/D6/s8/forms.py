"""Render every config and options form through production; print ordered fields with selector bounds.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s8/forms.py OUT.json"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(_v, "1")
import sys, asyncio, json
sys.path[:0] = ["tests", "custom_components"]
from harness import FakeEntry, FakeHass
from heatpump_optimizer import config_flow as cf
RICH = {"tibber_token": "x", "weather_entity": "weather.home", "price_source": "tibber", "dhw_enabled": True,
        "wood_furnace_enabled": True, "two_zone_mode": "on", "peak_tariff_enabled": True, "pv_enabled": True,
        "hybrid_source_enabled": True, "mixing_valve_mode": "manual", "buffer_tank_volume": 500.0,
        "heat_curve_displace_entity": "number.c", "building_preset_enabled": True}
def walk(schema, path=()):
    out = []
    for m, v in getattr(schema, "schema", {}).items():
        key = getattr(m, "schema", m); inner = getattr(v, "schema", None)
        if hasattr(inner, "schema"): out += walk(inner, path + (str(key),)); continue
        d = getattr(m, "default", None)
        try: d = d() if callable(d) else d
        except Exception: d = None
        if d is not None and not isinstance(d, (str, int, float, bool, list)): d = None
        c = getattr(v, "config", None); cfg = {}
        if c is not None:
            for a in ("min", "max", "step", "unit_of_measurement", "options", "translation_key"):
                x = c.get(a) if isinstance(c, dict) else getattr(c, a, None)
                if x is not None: cfg[a] = x if isinstance(x, (str, int, float)) else str(x)[:400]
        sv = (getattr(m, "description", None) or {}).get("suggested_value")
        out.append(dict(key=str(key), section="/".join(path), default=d, suggested=sv if isinstance(sv, (str, int, float, bool)) else None, sel=type(v).__name__, **cfg))
    return out
def render(data, options=None):
    pages = {}
    opt = cf.HeatPumpOptimizerOptionsFlow(FakeEntry(data=dict(data), options=options or {})); opt.hass = FakeHass()
    for p in cf._OPTION_PAGES:
        try: pages["options/" + p.step] = walk(asyncio.run(getattr(opt, f"async_step_{p.step}")()).get("data_schema"))
        except Exception as e: pages["options/" + p.step] = [dict(key="ERR " + repr(e)[:200], section="")]
    return pages
def initial():
    f = cf.HeatPumpOptimizerConfigFlow(); f.hass = FakeHass(); pages = {}
    for s in ("user","price_tibber","price_sensor","scenario_savings","user_sensors","quick_setup","device_prefill","temperature","building_describe","building_extras","thermal","zones","dhw","weather_sensitivity"):
        try:
            r = asyncio.run(getattr(f, f"async_step_{s}")())
            if s == "quick_setup" and r.get("step_id") == "device_prefill": r = asyncio.run(f.async_step_device_prefill({}))
            pages["config/" + s] = walk(r.get("data_schema"))
        except Exception as e: pages["config/" + s] = [dict(key="ERR " + repr(e)[:200], section="")]
    return pages
if __name__ == "__main__":
    out = {"min": {**initial(), **render({"tibber_token": "x", "weather_entity": "weather.home"})}, "rich": render(RICH)}
    json.dump(out, open(sys.argv[1], "w"), ensure_ascii=False, indent=0, default=str)
    for arm, pages in out.items():
        for s, rows in pages.items():
            print(f"## {arm} {s}")
            for r in rows:
                print(" ", r["section"], r["key"], "|", r.get("default"), r.get("suggested"), "|", r.get("min"), r.get("max"), r.get("unit_of_measurement"))
