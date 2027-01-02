"""The first hours after an update from v12.0.0, on the documents v12.0.0 wrote: each tree side by side.  updread.py <house> ..."""
import json, os, sys
from collections import Counter
H = os.environ.get("JOIN_OUT", os.environ["JOIN_OUT"]) + "/h"
NOISE = {".payload.solve_time_ms", ".payload.peak_threshold_kw", "let_land_first"}
def same(a, b):
    try: return abs(float(a) - float(b)) <= 1e-9 * max(1.0, abs(float(a)))
    except (TypeError, ValueError): return a == b
for house in sys.argv[1:]:
    R = {}
    for t in ("main", "s", "l", "b", "slb", "tslb"):
        p = f"{H}/{t}__update-{house}__live.json"
        if os.path.exists(p):
            d = json.load(open(p)); R[t] = {(tag, k): v for tag, _, x in d["rows"] for k, v in x.items()}
            if d["failed"]: print("FAILED", t, d["failed"][-200:])
    T = [t for t in R]
    print(f"=== update:{house}: trees {' '.join(T)}; {len(R['main'])} values a run")
    D = lambda a, b: {k for k in R[a].keys() | R[b].keys() if k[1] not in NOISE and not same(R[a].get(k, "<absent>"), R[b].get(k, "<absent>"))}
    if {"slb", "tslb"} <= set(T): print("  tslb against slb:", len(D("slb", "tslb")), dict(Counter(k[1] for k in D("slb", "tslb")).most_common(6)))
    if {"s", "l", "b", "slb"} <= set(T):
        J = D("main", "slb"); al = {m: D("main", m) for m in "slb"}
        only = [k for k in J if not any(k in al[m] for m in "slb")]
        own = [k for k in J if any(k in al[m] and same(R[m].get(k, "<absent>"), R["slb"].get(k, "<absent>")) for m in "slb")]
        print(f"  the join differs from main in {len(J)} values; {len(own)} are one member's own, {len(J) - len(own) - len(only)} combine members, {len(only)} change only in the join", only[:6])
        print("  changed alone:", {m: len(al[m]) for m in "slb"})
    steps = [t for t in dict.fromkeys(k[0] for k in R["main"])]
    for t in steps:
        if (t, ".block.on") not in R["main"]: continue
        sign = lambda r: "." if not r.get((t, ".block.on")) else "r" if r.get((t, ".block.held_off.space")) else "1"
        num = lambda r, k: "-" if r.get((t, k)) is None else f"{r[(t, k)]:.1f}"
        print(f"    {t[:30]:30s} block {' '.join(sign(R[x]) for x in T)} | plan kWh {' '.join(num(R[x], '.payload.space_plan.total_energy_kwh') for x in T)} | slab {' '.join(num(R[x], '.state.slab_temperature') for x in T)} | errors {[R[x].get((t, '.errors')) for x in T if R[x].get((t, '.errors')) not in ('[]', None)]}")
    a, b = "10 disk before the restart", "12 disk after the parked boot"
    for x in T:
        was = {k[1]: v for k, v in R[x].items() if k[0] == a}; now = {k[1]: v for k, v in R[x].items() if k[0] == b}
        name = lambda k: k.split(".")[1].split("_e1_")[-1]
        print(f"    parked boot, {x}: {len(was)} stored values, lost {dict(Counter(name(k) for k in was if k not in now))} changed {dict(Counter(name(k) for k in was if k in now and not same(was[k], now[k])))}")
