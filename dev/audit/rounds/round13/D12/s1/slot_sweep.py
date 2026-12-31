#!/usr/bin/env python3
"""D12.M6: every optional entity slot of every accepted house switched, one at a time, at the solver's door.

Metric (one line): dead_slots = optional entity slots whose switch (unmapped <-> mapped with a live state) moves neither the solver's
inputs nor any published value in any house; raising = switches after which a refresh or a platform raises; unit_misreads = houses
whose solver inputs move when only the units of the sensors change.
Run (repository root):  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1/slot_sweep.py --shard 0/4 --out DIR
  then                  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1/slot_sweep.py --report DIR
Hooks: coordinator:HeatPumpOptimizerCoordinator._solve_record (captured), coordinator:_await_optimize (stopped after the capture).
Perturbation: the switch itself; the null switch (the same house again) must move nothing (RESULT null_moved=0).
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Expected raising=0, gone_raising=0, unit_misreads=0, null_moved=0. Machine: cloud container, 4 vCPU, Linux 6.18. Counts only; tolerance 0.
"""
import os, sys  # noqa: E401
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plant_cycle as pc
import argparse, collections, dataclasses, json, math, resource  # noqa: E401
from pathlib import Path
import numpy as np
import generality_matrix as g
from pair_cells import valid
from heatpump_optimizer import const, coordinator as cmod

CLOCK = ("solve_time_ms", "last_optimization", "next_optimization")
CAP = []


class Stop(Exception):
    pass


async def stopped(*a, **k):
    raise Stop("captured")


def flat(o, p="", out=None, depth=0):
    out = {} if out is None else out
    if dataclasses.is_dataclass(o) and not isinstance(o, type):
        o = {f.name: getattr(o, f.name, None) for f in dataclasses.fields(o)}
    if isinstance(o, np.ndarray):
        o = o.tolist()
    if isinstance(o, dict) and depth < 8:
        for k, v in o.items():
            if k not in CLOCK and "_memo" not in str(k) and k != "dhw_setpoint_grid":  # a cache keyed by the float, and the grid that names the unit it writes in by design
                flat(v, f"{p}.{k}", out, depth + 1)
    elif isinstance(o, (list, tuple)) and depth < 8:
        for i, v in enumerate(o):
            flat(v, f"{p}[{i}]", out, depth + 1)
    elif isinstance(o, (set, frozenset)) or hasattr(o, "isoformat"):
        out[p] = str(sorted(map(str, o))) if isinstance(o, (set, frozenset)) else str(o)
    elif isinstance(o, (int, float, str, bool, type(None))):
        out[p] = o
    return out


def far(a, b):
    if isinstance(a, float) or isinstance(b, float):
        try:
            return not math.isclose(a, b, rel_tol=1e-6, abs_tol=1e-6)
        except TypeError:
            return True
    return a != b


def shot(cfg, row, drop=(), cycles=2, step_min=30):
    CAP.clear()
    o = pc.drive(cfg, row, cycles=cycles, drop=drop, keep=True, step_min=step_min)
    faults = [f for f in o["faults"] if not f.startswith("refused:solve_failed")]
    return faults, flat(CAP[-1]) if CAP else {}, flat({**(o.get("pub") or {}), "writes": o.get("writes")}), o.get("detail")


def moved(a, b):
    return sorted(k for k in set(a) | set(b) if far(a.get(k, "<none>"), b.get(k, "<none>")))


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--shard", default="0/1"), a.add_argument("--out", type=Path), a.add_argument("--report", type=Path), a.add_argument("--houses", type=Path)
    a = a.parse_args()
    if a.report:
        return report(a.report)
    real = cmod.HeatPumpOptimizerCoordinator._solve_record

    def record(self, *x, **k):
        r = real(self, *x, **k)
        CAP.append(r)
        return r
    cmod.HeatPumpOptimizerCoordinator._solve_record = record
    cmod._await_optimize = stopped
    n, k = (int(x) for x in a.shard.split("/"))
    axes, _t, spec = g.load_population()
    a.out.mkdir(parents=True, exist_ok=True)
    cache = a.houses or a.out / "houses.json"
    rows = json.loads(cache.read_text())["houses"] if cache.exists() else g.houses()["houses"]
    f = a.out / f"slots-{n}-{k}.jsonl"
    done = {json.loads(l)["house"] for l in f.read_text().splitlines()} if f.exists() else set()
    slots = [x for x in axes if x.startswith("CONF_")]
    with f.open("a") as fh:
        for i in range(n, len(rows), k):
            if i in done:
                continue
            row = dict(rows[i])
            if row["operation_mode"] not in ("auto", "economy"):
                row["operation_mode"] = "auto"
            cfg, _ = g.gate_switches_by_forms(g.house_config(row, spec))
            f0, s0, p0, d0 = shot(cfg, row)
            rec = {"house": i, "faults": f0, "detail": d0, "inputs": len(s0), "slots": {}}
            f1, s1, p1, _d = shot(cfg, row)
            rec["null"] = moved(s0, s1)[:9] + moved(p0, p1)[:9]
            f2, s2, p2, _d = shot(cfg, {**row, **pc.UNITS})
            rec["units"] = {"faults": f2, "inputs": moved(s0, s2)[:12], "pub": moved(p0, p2)[:12]}
            for s in slots:
                key = getattr(const, s)
                was = bool(cfg.get(key))
                c = dict(cfg)
                if was:
                    c.pop(key)
                else:
                    c[key] = ["sensor.matrix_pv_forecast_1"] if s == "CONF_PV_FORECAST_ENTITIES" else g._entity_id_for(s)
                c2, errs = valid(c)
                fs, ss, ps, det = shot(c2, row)
                r = {"to": "absent" if was else "present", "refused": errs, "faults": fs, "inputs": len(moved(s0, ss)), "pub": len(moved(p0, ps)),
                     "eg": (moved(s0, ss) or moved(p0, ps))[:2]}
                if fs:
                    r["detail"] = det
                if was:  # mapped, but its entity is gone
                    fg, sg, pg, det = shot(cfg, row, drop=(s,))
                    r["gone"] = {"faults": fg, "inputs": len(moved(ss, sg)), "eg": moved(ss, sg)[:4], "detail": det if fg else None}
                rec["slots"][s] = r
            fh.write(json.dumps(rec, default=str) + "\n"), fh.flush()
            print("house", i, "base", f0, "null", rec["null"], "units", rec["units"]["inputs"][:3], "raise", [s for s, r in rec["slots"].items() if r["faults"] or (r.get("gone") or {}).get("faults")], flush=True)


def report(d):
    R = [json.loads(l) for q in sorted(d.glob("slots-*.jsonl")) for l in q.read_text().splitlines()]
    slots = sorted({s for r in R for s in r["slots"]})
    print(f"RESULT houses={len(R)} count\nRESULT base_faults={sum(bool(r['faults']) for r in R)} houses\nRESULT null_moved={sum(bool(r['null']) for r in R)} houses")
    for r in R:  # rows written before the grid and the memo left flat()
        r["units"]["inputs"] = [x for x in r["units"]["inputs"] if "dhw_setpoint_grid" not in x and "_memo" not in x]
    print(f"RESULT unit_misreads={sum(bool(r['units']['inputs']) for r in R)} houses")
    for k, v in collections.Counter(x for r in R for x in r["units"]["inputs"]).most_common(12):
        print("unit", v, k)
    ok = [(s, r["slots"][s]) for r in R for s in slots if not r["slots"][s]["refused"]]
    print(f"RESULT switches={len(ok)} accepted\nRESULT raising={sum(bool(x['faults']) for _s, x in ok)} switches\nRESULT gone_raising={sum(bool((x.get('gone') or {}).get('faults')) for _s, x in ok)} switches")
    dead = [s for s in slots if not any(x["inputs"] or x["pub"] for t, x in ok if t == s)]
    noin = [s for s in slots if s not in dead and not any(x["inputs"] for t, x in ok if t == s)]
    print(f"RESULT dead_slots={len(dead)} of {len(slots)}\ndead {dead}\npublish-only {noin}")
    for s in slots:
        x = [y for t, y in ok if t == s]
        print("slot", s, "accepted", len(x), "inputs", sum(bool(y["inputs"]) for y in x), "pub", sum(bool(y["pub"]) for y in x), "gone!=unmapped", sum(bool((y.get("gone") or {}).get("inputs")) for y in x))
    for k, v in collections.Counter((s, f) for s, x in ok for f in x["faults"] + ((x.get("gone") or {}).get("faults") or [])).most_common(20):
        print("fault", v, k)
    print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_nswap}")


if __name__ == "__main__":
    main()
