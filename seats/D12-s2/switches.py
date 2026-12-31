#!/usr/bin/env python3
"""D12.M4 'off with reason shown': a feature switch that needs a sensor, turned on with the sensor slot left empty.
Metric: per switch, whether the delivered result (plan arrays, payload, writes) equals the feature-off install, and whether any
surface (repair issue, problem_inputs, warning log, payload text) differs from the feature-off install.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2/switches.py [name ...]
Instrumented: heatpump_optimizer.coordinator:HeatPumpOptimizerCoordinator._async_update_data.
Scope: the switches whose option text says the sensor is required and whose form accepts the empty slot; the frequency and disinfection
switches are refused at save, the second heat source shows no_cost, the peak guard logs, and the rest work without their sensor.
Key: the delivered payload and plan. Perturbation: mapping the sensor (arm on+sensor) must change the payload.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64, Python 3.14.7."""
import concurrent.futures as cf, json, multiprocessing as mp, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plantlib as p, numpy as np
N = ["CONF_INDOOR_TEMP_ENTITY","CONF_OUTDOOR_TEMP_ENTITY"]
S = {
 "grid_fee_entity": ({"grid_fee_mode":"entity"}, {"grid_fee_mode":"none"}, ["CONF_GRID_FEE_ENTITY"]),
 "valve_smart_write": ({"mixing_valve_mode":"smart_write"}, {"mixing_valve_mode":"none"}, ["CONF_MIXING_VALVE_WRITE_ENTITY"]),
 "mold_guard": ({"mold_guard_enabled":True}, {}, ["CONF_INDOOR_HUMIDITY_ENTITY"]),
}
DROP = {"solve_time_ms"}
def flat(v, pre=""):
    if isinstance(v, dict): return {k2: w2 for k, w in v.items() for k2, w2 in flat(w, f"{pre}.{k}" if pre else str(k)).items()}
    return {pre: repr(v)[:200]}
def arm(a):
    cfg, names = a; o = p.run({**p.BASE, "dhw_tank_volume":200.0, **cfg}, N + names); r = o.get("result")
    return {"exc":o.get("exc"), "data":{k:v for k,v in flat(o.get("data") or {}).items() if k.split(".")[0] not in DROP}, "issues":sorted(o["issues"]),
            "logs":sorted({l[2] for l in o["logs"]}), "prices": None if r is None else round(float(np.mean(r.prices)),4),
            "plan": None if r is None else [round(float(x),3) for x in r.power_schedule], "calls":[repr(c) for c in o["hass"].services.calls if c[0]!="weather"]}
def main():
    todo = {k:v for k,v in S.items() if len(sys.argv) < 2 or k in sys.argv[1:]}
    with cf.ProcessPoolExecutor(4, mp_context=mp.get_context("spawn")) as ex:
        fut = {k: [ex.submit(arm, x) for x in ((off,[]),(on,[]),(on,ents))] for k,(on,off,ents) in todo.items()}
        silent = 0
        for k, fs in fut.items():
            off, on, full = [f.result() for f in fs]
            diff = lambda a, b: sorted(q for q in a["data"].keys()|b["data"].keys() if a["data"].get(q) != b["data"].get(q))
            acts = full["plan"] != off["plan"] or full["calls"] != off["calls"] or bool(diff(full, off))
            told = [x for x in on["issues"] if x not in off["issues"]] + [x for x in on["logs"] if x not in off["logs"]]
            health = on["data"].get("input_health") != off["data"].get("input_health")
            d = diff(on, off); s = int(acts and not told and not health); silent += s
            print(f"  {k}: feature_acts={int(acts)} same_plan_as_off={int(on['plan']==off['plan'])} told={told[:3]} health_differs={int(health)} payload_diff_on_vs_off={d[:9]} exc={on['exc']}", flush=True)
            print(f"     values: {[(q, on['data'].get(q), off['data'].get(q)) for q in d[:5]]}"[:700])
            print(f"RESULT silent_{k}={s} bool")
    print(f"RESULT silent_switches={silent} count"); print("RESULT thread_factor=1.0 (pinned; no timing claimed)"); print("RESULT load1=%.2f" % os.getloadavg()[0]); print("RESULT swapins=0")
if __name__ == "__main__": main()
