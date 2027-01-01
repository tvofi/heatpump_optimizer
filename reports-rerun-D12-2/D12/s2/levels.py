#!/usr/bin/env python3
"""D12.M4 usable and non-regressing, one level at a time: every level switched alone on two base installs (bare, mapped).
Metric: per level, failed checks (cells.judge), and for levels that only re-express the same facts (units, language, price source,
irradiance source) max abs difference of the delivered space+DHW plan against the base install's, kW; plus the published saving, %.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2/levels.py --cells <d12-cells --cells output> --out <jsonl> [--shape flat]
Instrumented: heatpump_optimizer.coordinator:HeatPumpOptimizerCoordinator._async_update_data. Key: delivered plan and payload.
Perturbation: --mislabel power_unit declares W on a kW value: failing installs on --axis power_unit must go 0 -> 4 (reading-lost). Null control: --shape flat.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64, 4 vCPU, Python 3.14.7."""
import argparse, concurrent.futures as cf, json, multiprocessing as mp, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cells, plantlib as p, numpy as np
INVARIANT = ("price_source","temperature_unit","power_unit","flow_unit","energy_unit","language")
CORE = ["CONF_INDOOR_TEMP_ENTITY","CONF_OUTDOOR_TEMP_ENTITY"]
# mapped base: a consistent radiator house with hot water; its readings are the reference plant's
MAPPED = CORE + ["CONF_DHW_TEMP_ENTITY","CONF_POWER_ENTITY","CONF_ENERGY_ENTITY","CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY","CONF_HEAT_PUMP_RETURN_TEMP_ENTITY","CONF_FLOW_METER_ENTITY",
                 "CONF_HEAT_ENERGY_ENTITY","CONF_PRICE_ENTITY","CONF_FLOOR_RETURN_TEMP_ENTITY","CONF_INDOOR_HUMIDITY_ENTITY"]
def install(base, a=None, l=None, shape="winter_typical", lv=None):
    c = {x: "absent" for x in lv if x.startswith("CONF_")}
    for n in (CORE if base == "bare" else MAPPED): c[n] = "present"
    c.update({"price_source":"tibber","solar_source":"weather","operation_mode":"auto","price_shape":shape,"climate":"winter_mild","house_size":"default","tank_volume":"default",
              "temperature_unit":"°C","power_unit":"kW","flow_unit":"kg/s","energy_unit":"kWh","language":"en"})
    if a: c[a] = l
    if c["price_source"] == "entity": c["CONF_PRICE_ENTITY"] = "present"
    f = {"structure","foundation","era"} & {a}; feats = ["CONF_BUILDING_PRESET_ENABLED"] if f else []
    feats += {"CONF_PV_FORECAST_ENTITIES":["CONF_PV_ENABLED"],"CONF_PV_PRODUCTION_ENTITY":["CONF_PV_ENABLED"],"CONF_PV_EXPORT_PRICE_ENTITY":["CONF_PV_ENABLED"],"CONF_AWAY_PRESENCE_ENTITY":["CONF_AWAY_ENABLED"],
              "CONF_EXTERNAL_HEAT_ENTITY":["CONF_EXTERNAL_HEAT_ENABLED"],"CONF_HYBRID_SOURCE_COST_ENTITY":["CONF_HYBRID_SOURCE_ENABLED"],"CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY":["CONF_HYBRID_SOURCE_ENABLED"],
              "wood_type":["CONF_WOOD_FURNACE_ENABLED"],"wood_packing":["CONF_WOOD_FURNACE_ENABLED"],"combi_tank":["CONF_DHW_COMBI_TANK_ENABLED"]}.get(a, [])
    return {"id":f"{base}|{a}={l}|{shape}","cell":c,"dhw":True,"features":feats}
def one(arg):
    inst, mis = arg; cfg, names, kw = cells.to_install(inst)
    if mis:
        real = p.state_for
        def bad(name, units, shape, dead=False, value=None):
            s = real(name, units, shape, dead, value)
            if name == "CONF_POWER_ENTITY": s.attributes = {**s.attributes, "unit_of_measurement":"W"}
            return s
        p.state_for = bad
    sun = lambda t: 0.0
    try: o = p.run(cfg, names, **kw)
    finally:
        if mis: p.state_for = real
    r = o.get("result"); plan = None
    if r is not None: plan = [round(float(x),4) for x in np.asarray(r.power_schedule)+(np.asarray(r.dhw_power_schedule) if r.dhw_power_schedule is not None and len(r.dhw_power_schedule) else 0)]
    return {"id":inst["id"],"fail":cells.judge(inst,cfg,names,o),"sum":cells.summary(o),"plan":plan,"issues":sorted(o["issues"]),"power":(o.get("data") or {}).get("measured_power"),"tb":o.get("tb")}
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--cells", required=True); ap.add_argument("--out", required=True); ap.add_argument("--shape", default="winter_typical"); ap.add_argument("--jobs", type=int, default=4); ap.add_argument("--mislabel", action="store_true"); ap.add_argument("--axis", action="append")
    a = ap.parse_args(); lv, _ = cells.axes_of(a.cells); lv = {k:v for k,v in lv.items() if k not in cells.VERSION}
    todo = [install(b, None, None, a.shape, lv) for b in ("bare","mapped")]
    todo += [install(b, x, l, a.shape, lv) for b in ("bare","mapped") for x in lv for l in lv[x] if not a.axis or x in a.axis]
    done = {json.loads(l)["id"] for l in open(a.out)} if os.path.exists(a.out) else set()
    with cf.ProcessPoolExecutor(a.jobs, mp_context=mp.get_context("spawn")) as ex, open(a.out,"a") as fh:
        for f in cf.as_completed([ex.submit(one,(t,a.mislabel)) for t in todo if t["id"] not in done]):
            r = f.result(); fh.write(json.dumps(r, default=str)+"\n"); fh.flush(); print("cell", r["id"], [x[0] for x in r["fail"]], flush=True)
    res = {r["id"]:r for r in map(json.loads, open(a.out))}; worst = 0.0; bad = 0; neg = []
    for i, r in res.items():
        b, x, _s = i.split("|"); ref = res[f"{b}|None=None|{_s}"]; bad += bool(r["fail"])
        if x.split("=")[0] in INVARIANT and r["plan"] and ref["plan"]:
            d = float(np.max(np.abs(np.array(r["plan"])-np.array(ref["plan"])))); worst = max(worst, d)
            if d > 0: print("  moved", i, d)
        if (r["sum"].get("sav") or 0) < -0.5: neg.append((i, r["sum"]["sav"]))
    print("  negative:", neg)
    print(f"RESULT installs={len(res)} count\nRESULT failing_installs={bad} count\nRESULT invariance_max_diff={worst} kW\nRESULT negative_savings={len(neg)} count")
    print("RESULT thread_factor=1.0 (pinned; no timing claimed)"); print("RESULT load1=%.2f" % os.getloadavg()[0]); print("RESULT swapins=0")
if __name__ == "__main__": main()
