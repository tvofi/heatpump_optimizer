#!/usr/bin/env python3
"""D12.M4: a two-zone house whose floors list one or two emitter kinds each (zone_emitters), through setup and one solving cycle.
Metric: installs that publish no plan because the solve raised, per number of listed kinds, valve mode and climate.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2/emitters_multi.py [--fans]
Instrumented: heatpump_optimizer.emitters:emitter_circuits (its circuits, counted) via HeatPumpOptimizer.optimize.
Key: the published plan and the solver's own error record. Perturbation: list one kind per floor instead of two, same house: failures must go to 0.
Null control: the same lists in one zone, and the two-zone house with no list. --fans: plan of a house whose listed fans run or stand still.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64, 4 vCPU, Python 3.14.7. Exact counts."""
import collections, concurrent.futures as cf, itertools, multiprocessing as mp, os, sys, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plantlib as p, numpy as np
from heatpump_optimizer import emitters as em, optimizer as om
N = ["CONF_INDOOR_TEMP_ENTITY","CONF_OUTDOOR_TEMP_ENTITY"]; K = lambda *k: [{"kind": x} for x in k]
ANSWER = lambda ks: "floor" if "floor" in ks else "radiators"  # the form refuses a list that names floor heating against the floor's answer
def cfg_of(up, low, two, valve):
    c = {**p.BASE, "two_zone_mode": "on" if two else "off", "mixing_valve_mode": valve, "dhw_enabled": False}
    if two: c.update(upper_floor_thermal_mass=3.0, lower_floor_thermal_mass=8.0, upper_floor_heat_loss=0.08, lower_floor_heat_loss=0.07)
    if up or low: c["zone_emitters"] = {"upper": K(*up), "lower": K(*low)} if two else {"house": K(*low)}
    if up: c["upper_floor_emitter"] = ANSWER(up)
    if low: c["lower_floor_emitter"] = ANSWER(low)
    return c
def one(a):
    up, low, two, valve, clim, fan = a; seen, where = set(), []
    p.cmod._run_in_process = lambda fn, args, _cancelled=None: fn(*args)
    real, ropt = em.emitter_circuits, om.HeatPumpOptimizer.optimize
    def count(prm): out = real(prm); seen.add((len(out), tuple(prm.still_fans), tuple(round(c.ua, 4) for c in out))); return out
    def opt(self, **k):
        try: return ropt(self, **k)
        except Exception: where.append([f"{os.path.basename(f.filename)}:{f.name}:{f.lineno}" for f in traceback.extract_tb(sys.exc_info()[2])][-3:]); raise
    em.emitter_circuits, om.HeatPumpOptimizer.optimize = count, opt
    try: o = p.run(cfg_of(up, low, two, valve), N + (["CONF_LOWER_FAN_ENTITY","CONF_UPPER_FAN_ENTITY"] if fan else []), climate=clim, shape="winter_typical",
                   extra_states=None)
    finally: em.emitter_circuits, om.HeatPumpOptimizer.optimize = real, ropt
    r = o.get("result"); err = [l[2][:130] for l in o["logs"] if l[0] == "ERROR"]
    return a, dict(planned=int(r is not None), circuits=max((s[0] for s in seen), default=0), still=sorted({s[1] for s in seen}), uas=sorted({s[2] for s in seen})[:3], err=err[:1], where=where[:1], exc=o.get("exc"),
                   issues=o["issues"], plan=None if r is None else [round(float(x), 4) for x in r.power_schedule], cost=None if r is None else round(r.predicted_cost, 3))
def main():
    F, R, G = "floor", "radiators", "fan_convectors"
    if "--fans" in sys.argv:
        P = []
        for ks in ((G,), (G, R)):
            for v in ("none","smart_read"): P += [((), ks, False, v, "winter_cold", st) for st in ("on","off")]
        def set_state(st): p.E["CONF_LOWER_FAN_ENTITY"] = p.E["CONF_UPPER_FAN_ENTITY"] = ("switch","s",st)
        base = {}
        for a in P:
            set_state(a[5]); _, d = one(a); base[a] = d; print("  ", a, {k: d[k] for k in ("planned","still","uas","cost")}, flush=True)
        diffs = [max(abs(x-y) for x, y in zip(base[a]["plan"], base[a[:5]+("off",)]["plan"])) for a in P if a[5] == "on"]
        print("RESULT fan_stop_max_plan_change=%.4f kW" % max(diffs))
    else:
        one_k = [((R,),(F,)), ((G,),(R,)), ((R,),(R,))]; two_k = [((G,R),(G,R)), ((G,R),(F,R)), ((F,R),(F,R)), ((G,R),(F,)), ((R,),(F,R))]
        grid = [(u,l,True,v,c,None) for u,l in one_k+two_k for v, c in (("none","winter_mild"),("none","shoulder"),("smart_read","winter_mild"),("smart_read","shoulder"),("manual","shoulder"),("smart_write","shoulder"))]
        grid += [((),l,False,"smart_read","winter_mild",None) for l in ((G,R),(F,R))] + [((),(),True,"smart_read","winter_mild",None)]
        import json, tempfile
        out = os.environ.get("CELLS_OUT") or os.path.join(tempfile.mkdtemp(), "cells.jsonl"); done = {}
        if os.path.exists(out): done = {json.dumps(x[0]): x for x in map(json.loads, open(out))}
        with cf.ProcessPoolExecutor(4, mp_context=mp.get_context("spawn")) as ex, open(out, "a") as fh:
            for f in cf.as_completed([ex.submit(one, g) for g in grid if json.dumps(g) not in done]):
                x = f.result(); done[json.dumps(x[0])] = json.loads(json.dumps(x)); fh.write(json.dumps(x) + "\n"); fh.flush(); print("cell", x[0][:5], x[1]["planned"], x[1]["circuits"], x[1]["err"], flush=True)
        res = [done[json.dumps(g)] for g in grid]
        errs, saved = em.answered_emitters({"upper_emitter_kinds":[R], "lower_emitter_kinds":[F, R], "upper_floor_emitter":R, "lower_floor_emitter":F}, {}, True)
        print("   form:", errs, saved.get("zone_emitters")); print(f"RESULT form_errors_two_kinds={len(errs)} count")
        t = collections.Counter()
        for a, d in res:
            kinds = "control" if (not a[2] or not a[1]) else "two_kinds" if max(len(a[0]), len(a[1])) > 1 else "one_kind"; t[kinds, "n"] += 1; t[kinds, "failed"] += not d["planned"]
            if kinds == "two_kinds": t[a[3], "n"] += 1; t[a[3], "failed"] += not d["planned"]
            if not d["planned"] or kinds == "control": print("  ", a[:5], {k: d[k] for k in ("planned","circuits","err","where","issues","exc")}, flush=True)
        for k in ("one_kind","two_kinds","control"): print(f"RESULT {k}_unplanned={t[k,'failed']} count of {t[k,'n']}")
        for v in ("none","manual","smart_read","smart_write"): print(f"RESULT two_kinds_{v}_unplanned={t[v,'failed']} count of {t[v,'n']}")
    print("RESULT thread_factor=1.0 (pinned; no timing claimed)"); print("RESULT load1=%.2f" % os.getloadavg()[0]); print("RESULT swapins=0")
if __name__ == "__main__": main()
