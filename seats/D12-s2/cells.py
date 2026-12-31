#!/usr/bin/env python3
"""D12.M2/M4: every level and every two-axis pair of the installation, drawn into whole installs, each set up and solved.
Metric: installs whose setup, plan, payload, entities or writes fail one of the named checks, over a greedy pairwise
covering array drawn (seeded) from `enumerate.py d12-cells --pairs`; pairs covered = pairs drawn into an executed install.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2/cells.py --cells <d12-cells --pairs output> --out <jsonl> [--jobs 4]
Instrumented: heatpump_optimizer.coordinator:HeatPumpOptimizerCoordinator._async_update_data (through async_setup_entry).
Key: the delivered payload, plan arrays, entity values and recorded service calls, never a configured input.
Perturbation: --drop CONF_X removes a sensor from every install; --break indoor raises in InputReader.read: fail count must move.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64, 4 vCPU, Python 3.14.7."""
import argparse, concurrent.futures as cf, itertools, json, math, multiprocessing as mp, os, random, resource, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plantlib as p
from heatpump_optimizer import const
import numpy as np

SIZES = {"tank_volume":{"min":50.0,"default":200.0,"max":1500.0},"house_size":{"min":(20.0,0.01),"default":(140.0,0.15),"max":(1000.0,1.0)}}
OPT = {"layout":"CONF_TOPOLOGY_LAYOUT","pump_duty_mode":"CONF_PUMP_DUTY_MODE","compressor_modulation":"CONF_COMPRESSOR_MODULATION",
 "heat_curve_target_kind":"CONF_HEAT_CURVE_TARGET_KIND","mixing_valve_mode":"CONF_MIXING_VALVE_MODE","valve_write_target":"CONF_MIXING_VALVE_WRITE_TARGET_KIND",
 "combi_tank":"CONF_DHW_COMBI_TANK_TYPE","two_zone_mode":"CONF_TWO_ZONE_MODE","space_setpoint_unit":"CONF_SPACE_SETPOINT_UNIT","wood_type":"CONF_WOOD_TYPE",
 "wood_packing":"CONF_WOOD_PACKING","price_source":"CONF_PRICE_SOURCE","solar_source":"CONF_SOLAR_FORECAST_SOURCE","grid_fee_mode":"CONF_GRID_FEE_MODE",
 "structure":"CONF_BUILDING_STRUCTURE","foundation":"CONF_BUILDING_FOUNDATION","era":"CONF_BUILDING_ERA"}
UNIT = ("temperature_unit","power_unit","flow_unit","energy_unit")
VERSION = ("ha_version_floor","ha_version_typed")
# Feature switches that make an optional entity matter; drawn per install, recorded with it.
FEATURES = ["CONF_PV_ENABLED","CONF_AWAY_ENABLED","CONF_EXTERNAL_HEAT_ENABLED","CONF_HYBRID_SOURCE_ENABLED","CONF_WOOD_FURNACE_ENABLED","CONF_FLOW_CURVE_COP_ENABLED",
 "CONF_BUILDING_PRESET_ENABLED","CONF_DHW_COMBI_TANK_ENABLED","CONF_DHW_WOOD_COIL_ENABLED","CONF_PEAK_TARIFF_ENABLED","CONF_FUSE_GUARD_ENABLED","CONF_COMFORT_LEARNING_ENABLED",
 "CONF_SYSID_ENABLED","CONF_MOLD_GUARD_ENABLED","CONF_CONFIDENCE_MARGINS_ENABLED","CONF_PRECIP_TYPE_ENABLED"]

def axes_of(path):
    lv, pairs = {}, set()
    for line in open(path):
        item = line.rstrip("\n").split("\t")[0]
        if item.startswith("level "): a, l = item[6:].split("=",1); lv.setdefault(a, []).append(l)
        elif item.startswith("pair "): pairs.add(item[5:])
    return lv, pairs

def pname(a, x, b, y):
    return f"{a}={x} & {b}={y}" if a < b else f"{b}={y} & {a}={x}"

def draw(lv, seed=13):
    """Greedy pairwise array: every pair of levels of two axes lands in at least one install."""
    rng = random.Random(seed); axes = [a for a in lv if a not in VERSION]
    left = {(a,x,b,y) for a, b in itertools.combinations(sorted(axes),2) for x in lv[a] for y in lv[b]}
    ident = lambda a,x,b,y: (a,x,b,y) if a < b else (b,y,a,x)
    out = []
    refuse = ("CONF_PRICE_ENTITY","absent","price_source","entity")
    while left:
        s = rng.choice(sorted(left - {refuse} or left)); cfg = {s[0]:s[1], s[2]:s[3]}
        order = [a for a in axes if a not in cfg]; rng.shuffle(order); order.sort(key=lambda a: -len(lv[a]))
        for a in order:
            sc = [(sum(ident(a,x,b,y) in left for b,y in cfg.items()), rng.random(), x) for x in lv[a]
                  if s == refuse or not (cfg.get("price_source") == "entity" and (a, x) == refuse[:2] or cfg.get("CONF_PRICE_ENTITY") == "absent" and (a, x) == refuse[2:])]
            cfg[a] = max(sc)[2]
        for (a,x),(b,y) in itertools.combinations(cfg.items(),2): left.discard(ident(a,x,b,y))
        out.append({"id":len(out),"cell":cfg,"dhw":rng.random()<.75,"features":[f for f in FEATURES if rng.random()<.5]})
    return out

def to_install(inst):
    c = inst["cell"]; cfg = dict(p.BASE)
    for a, k in OPT.items():
        if a in c: cfg[p.C(k)] = c[a]
    if "emitter" in c: cfg[p.C("CONF_UPPER_EMITTER")] = cfg[p.C("CONF_LOWER_EMITTER")] = c["emitter"]
    if "tank_volume" in c: cfg[p.C("CONF_DHW_TANK_VOLUME")] = SIZES["tank_volume"][c["tank_volume"]]
    if "house_size" in c:
        ar, hl = SIZES["house_size"][c["house_size"]]; cfg[p.C("CONF_HEATED_AREA")] = ar; cfg[p.C("CONF_HOUSE_HEAT_LOSS_COEFFICIENT")] = hl
    cfg[p.C("CONF_DHW_ENABLED")] = inst["dhw"]
    for f in inst["features"]: cfg[p.C(f)] = True
    if "CONF_PV_ENABLED" in inst["features"]: cfg["pv_peak_kw"] = 8.0
    if cfg.get(p.C("CONF_GRID_FEE_MODE")) == "rules": cfg["grid_fee_rules"] = "Mon-Fri 06:00-22:00 = 0.25"
    names = [a for a in c if a.startswith("CONF_") and c[a] == "present"]
    kw = dict(units={u:c[u] for u in UNIT if u in c}, shape=c.get("price_shape","winter_typical"), climate=c.get("climate","winter_cold"),
              language=c.get("language","en"), mode=c.get("operation_mode"))
    return cfg, names, kw

# payload key -> (entity axis, value in base unit): the reading must arrive whatever its unit, and be None when omitted
READS = {"floor_return_temperature":("CONF_FLOOR_RETURN_TEMP_ENTITY",27.0),"measured_power":("CONF_POWER_ENTITY",1.4),
         "measured_house_power":("CONF_HOUSE_POWER_ENTITY",2.4),"measured_energy":("CONF_ENERGY_ENTITY",5000.0)}

def nonfinite(v, path=""):
    if isinstance(v, dict): return [x for k, w in v.items() for x in nonfinite(w, f"{path}.{k}")]
    if isinstance(v, (list, tuple)): return [x for i, w in enumerate(v) for x in nonfinite(w, f"{path}[{i}]")]
    return [path] if isinstance(v, (float, np.floating)) and math.isnan(v) else []

def judge(inst, cfg, names, o):
    """[(check, detail)] of what failed."""
    f = []; bad = lambda c, d="": f.append((c, str(d)[:400]))
    c = inst["cell"]
    if c.get("price_source") == "entity" and "CONF_PRICE_ENTITY" not in names:  # the refusal cell: by name, or it fails
        if "ConfigEntryNotReady" not in str(o.get("exc")) or "Price entity is empty" not in str(o.get("tb")): bad("refusal", o.get("exc"))
        return f
    if o.get("exc") or not o.get("ok", False): bad("setup", o.get("exc") or "returned False"); return f
    d, r = o["data"] or {}, o["result"]; mode = inst["cell"].get("operation_mode","auto")
    if not o["success"]: bad("refresh", o["error"])
    if mode in const.SOLVING_MODES:
        if r is None: bad("plan", d.get("optimization_status"))
        else:
            for k in ("power_schedule","room_temp_trajectory","dhw_power_schedule","dhw_temp_trajectory","buffer_temp_trajectory","prices"):
                a = getattr(r, k, None)
                if a is not None and len(a) and not np.all(np.isfinite(np.asarray(a, float))): bad("plan-finite", k)
            if not inst["dhw"] and np.sum(r.dhw_power_schedule if r.dhw_power_schedule is not None else 0) > 0: bad("invented-dhw", np.sum(r.dhw_power_schedule))
            cap = float(cfg.get("heat_pump_max_power", const.DEFAULT_HEAT_PUMP_MAX_POWER) if hasattr(const,"DEFAULT_HEAT_PUMP_MAX_POWER") else 1e9)
            if np.max(r.power_schedule) > cap*1.001: bad("over-max-power", (np.max(r.power_schedule), cap))
    if o["entity_errors"]: bad("entity", o["entity_errors"][:3])
    for lvl, mod, msg, exc in o["logs"]:
        if lvl == "ERROR" or exc: bad("log", (lvl, mod, msg))
        elif "skipped" in msg.lower(): bad("step-skipped", (mod, msg))
    nn = nonfinite({k:v for k,v in d.items()})
    if nn: bad("nan", nn[:4])
    if d.get("dhw_enabled") and not inst["dhw"]: bad("invented-dhw-flag")
    if d.get("pv_enabled") and "CONF_PV_ENABLED" not in inst["features"]: bad("invented-pv")
    for k, (n, v) in READS.items():
        got = d.get(k)
        if n in names and (got is None or abs(got - v) > 0.02*max(1,abs(v))): bad("reading-lost", (k, got, v))
        if n not in names and got is not None: bad("reading-invented", (k, got))
    own = {p.eid(n) for n in names}
    for dom, svc, data in o["hass"].services.calls:
        if dom in ("weather","persistent_notification","notify","mqtt"): continue
        t = (data or {}).get("entity_id")
        for e in (t if isinstance(t, list) else [t]):
            if e not in own: bad("write-unmapped", (dom, svc, data))
    c = inst["cell"]
    if "CONF_DHW_INLET_ENTITY" in names and d.get("dhw_inlet_temperature") != 8.0: bad("reading-lost", ("dhw_inlet", d.get("dhw_inlet_temperature")))
    fee_unknown = c.get("grid_fee_mode") == "entity" and "CONF_GRID_FEE_ENTITY" not in names
    if fee_unknown and not any("fee" in str(i) for i in o["issues"]) and not any("fee" in str(q) for q in d.get("problem_inputs") or ()): bad("fee-unknown-undisclosed", (d.get("current_price"), d.get("current_grid_fee"), sorted(o["issues"])))
    exp = p.price_series(c.get("price_shape","winter_typical"))[6][1]
    if not fee_unknown:
        fee = d.get("current_grid_fee") or 0.0
        if d.get("current_price") is None or abs(d["current_price"] - exp - fee) > 0.02: bad("price", (d.get("current_price"), exp, fee))
    if (c.get("price_source") == "tibber") != bool(o["session"].posts): bad("tibber-http", len(o["session"].posts))
    if (c.get("solar_source") == "open_meteo") != bool(o["session"].gets): bad("open-meteo-http", len(o["session"].gets))
    return f

def summary(o):
    r, d = o.get("result"), o.get("data") or {}
    if r is None: return {"status": d.get("optimization_status")}
    g = lambda k: getattr(r, k, None)
    return {"status":g("status"),"cost":g("predicted_cost"),"base":g("baseline_cost"),"sav":g("savings_percentage"),"deferred":g("deferred_energy_cost"),
            "kwh":float(np.sum(g("power_schedule")))/4,"dhw_kwh":float(np.sum(g("dhw_power_schedule")))/4 if g("dhw_power_schedule") is not None else 0.0,
            "rmin":float(np.min(g("room_temp_trajectory"))),"rmax":float(np.max(g("room_temp_trajectory"))),"starts":g("compressor_starts"),
            "price_known":d.get("price_known_steps"),"input_health":d.get("input_health"),"entities":o.get("entities")}

def one(arg):
    inst, drop, brk = arg
    cfg, names, kw = to_install(inst); names = [n for n in names if n not in drop]
    if brk:
        from heatpump_optimizer import inputs
        real = inputs.InputReader.read
        def read(self, key, *a, **k):
            if key == p.C(brk): raise RuntimeError("perturbed read")
            return real(self, key, *a, **k)
        inputs.InputReader.read = read
    t = time.time()
    try: o = p.run(cfg, names, **kw)
    finally:
        if brk: inputs.InputReader.read = real
    j = {**inst, "cell":{**inst["cell"], **{n:"absent" for n in drop}}}
    return {"id":inst["id"],"fail":judge(j, cfg, names, o),"sum":summary(o),"s":round(time.time()-t,2),"tb":o.get("tb"),
            "issues":sorted(o["issues"]),"logs":[l[:3] for l in o["logs"]][:12],"calls":[list(c) for c in o["hass"].services.calls if c[0]!="weather"][:8]}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--cells", required=True); ap.add_argument("--out", required=True); ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--drop", action="append", default=[]); ap.add_argument("--break", dest="brk"); ap.add_argument("--limit", type=int); ap.add_argument("--seed", type=int, default=13)
    a = ap.parse_args(); lv, pairs = axes_of(a.cells); arr = draw(lv, a.seed)[:a.limit]
    done = {json.loads(l)["id"] for l in open(a.out)} if os.path.exists(a.out) else set()
    json.dump(arr, open(a.out + ".array.json","w"))
    todo = [(i, a.drop, a.brk) for i in arr if i["id"] not in done]
    with cf.ProcessPoolExecutor(a.jobs, mp_context=mp.get_context("spawn")) as ex, open(a.out,"a") as fh:
        for f in cf.as_completed([ex.submit(one, t) for t in todo]):
            r = f.result(); fh.write(json.dumps(r, default=str)+"\n"); fh.flush(); print("cell", r["id"], r["s"], [x[0] for x in r["fail"]], flush=True)
    res = [json.loads(l) for l in open(a.out)]; ids = {r["id"] for r in res}
    cov = {pname(x[0],x[1],y[0],y[1]) for i in arr if i["id"] in ids for x, y in itertools.combinations(i["cell"].items(),2)}
    import collections
    print("RESULT installs=%d count"%len(res)); print("RESULT failing_installs=%d count"%sum(bool(r["fail"]) for r in res))
    for k, v in sorted(collections.Counter(c for r in res for c in {x[0] for x in r["fail"]}).items()): print(f"RESULT fail_{k}={v} count")
    print("RESULT levels_drawn=%d count"%len({x for i in arr if i["id"] in ids for x in i["cell"].items()}))
    print("RESULT pairs_covered=%d count"%len(cov & pairs)); print("RESULT pairs_universe=%d count"%len(pairs))
    print("RESULT thread_factor=1.0 (pinned; no timing claimed)"); print("RESULT load1=%.2f"%os.getloadavg()[0]); print("RESULT swapins=%d"%resource.getrusage(resource.RUSAGE_SELF).ru_nswap)
if __name__ == "__main__": main()
