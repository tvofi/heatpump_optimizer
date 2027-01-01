#!/usr/bin/env python3
"""Plan payloads of off-reference houses for the card, and the five blueprints against what the integration offers (D12.M3).

Metric: blueprint literals (event, event field, attribute, service, default entity's sensor) the integration does not have.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3/surface_dump.py OUT.json
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Exact. Perturbation: --fault renames one blueprint event; the count goes up.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, json, re, sys
from pathlib import Path
sys.path[:0] = ["dev/audit/rounds/round13/D12/s3"]
import cycle_houses as ch
from heatpump_optimizer import const, notifier, sensor

def dump():
    H = ch.load_houses(); want, out = {}, {}
    for i, r in enumerate(H["rows"]):
        if r["house_size"] != "max": want.setdefault((r["hot_water"], r["layout"]), i)
    base = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.a", "outdoor_temp_entity": "sensor.b"}
    cells = [("reference_all", {**ch.gm.house(two_zone=False, dhw=True), **base, "pv_enabled": True, "pv_peak_kw": 8.0}, {}), ("minimal", base, {})]
    cells += [(f"house_{i}", H["configs"][i], H["rows"][i]) for i in sorted(want.values())]
    for name, cfg, row in cells:
        got = {}
        class Keep(Exception): pass
        real = ch.nonfinite
        def spy(d, path=""):
            if path == "" and isinstance(d, dict) and "forecast" not in got: got["data"] = d
            return real(d, path)
        ch.nonfinite = spy
        saved = {}
        orig = ch.build
        def build(c, r):
            h, e, co = orig(c, r); saved["x"] = (h, e, co); return h, e, co
        ch.build = build
        try: bad, _ = ch.run_house(cfg, row, 1, extras=False)
        finally: ch.nonfinite, ch.build = real, orig
        h, e, co = saved["x"]; co.data = got.get("data"); ents = []
        asyncio.run(sensor.async_setup_entry(h, e, lambda x, *a, **k: ents.extend(x)))
        plan = {}
        for x in ents:
            n = type(x).__name__
            key = {"SpaceHeatingPlanSensor": "space_plan", "DHWHeatingPlanSensor": "dhw_plan"}.get(n) or ("space_plan" if "Plan" in n and "Space" in n else "dhw_plan" if "Plan" in n and "D" in n[:1] else None)
            if key and key not in plan:
                x.hass = h; a = x.extra_state_attributes or {}
                if "forecast" in a: plan[key] = a
        out[name] = {"plan": plan, "dhw": bool(co._thermal_params.dhw_enabled), "bad": bad}
        print(name, "bad", bad, {k: len(v.get("forecast") or []) for k, v in plan.items()}, flush=True)
    return out

def blueprints(fault):
    miss, checked = [], 0
    src = "\n".join(p.read_text() for p in Path("custom_components/heatpump_optimizer").glob("[a-z_]*.py"))
    fields = {k: set(v) for k, v in notifier.EVENT_DATA.items()}
    for f in sorted(Path("blueprints/automation").glob("*.yaml")):
        t = f.read_text()
        if fault: t = t.replace("heatpump_optimizer_plan_stale", "heatpump_optimizer_plan_gone")
        ev = set(re.findall(r"event_type: (\S+)", t))
        for e in ev:
            checked += 1
            if e not in fields: miss.append((f.name, "event", e))
        allf = set().union(*fields.values()) | set(notifier.OPTIONAL_EVENT_DATA)
        for x in set(re.findall(r"\bdata\.(\w+)", t)):
            checked += 1
            if x not in allf: miss.append((f.name, "field", x))
        for x in set(re.findall(r"state_attr\([^,]+, '(\w+)'", t)) | set(re.findall(r"attribute: (\w+)", t)):
            checked += 1
            if f'"{x}"' not in src: miss.append((f.name, "attribute", x))
        for x in set(re.findall(r"heatpump_optimizer\.(\w+)", t)):
            checked += 1
            if f'"{x}"' not in src: miss.append((f.name, "service", x))
    print("missing", miss); print(f"RESULT blueprint_literals={checked} count\nRESULT blueprint_missing={len(miss)} count")

if __name__ == "__main__":
    blueprints("--fault" in sys.argv)
    if sys.argv[-1].endswith(".json"): Path(sys.argv[-1]).write_text(json.dumps(dump(), default=str))
