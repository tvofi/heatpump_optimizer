"""D0.M6: does a 48 h plan cost more than a 24 h plan of the same house, end-of-run heat paid?

Metric: extra_bill_48 = sum(cost48 - cost24) of production's closed loop (re-plan every 2 h);
  extra_realised_48 = sum((cost48 - v48) - (cost24 - v24)), v an arm's end heat ABOVE the other's,
  per store, at loop.py one()'s refill price / COP (the arm's own, as there). d_ref24 and d_ref48
  are one()'s `realised` difference (48 h minus 24 h) with either arm as the reference.
  feed_same_day1/2: max abs difference (price, outdoor degC) of the two arms' executed feeds.
Hooks: those of loop.py `run`, `rolled`, `system`, `store_kwh`.
Null control: the `flat` cells of the same list.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s3/horizon.py
  --cells FILE|b1,b2 [--days 1] [--jobs 4] [--out FILE]    (a base cell has no horizon level)
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 4-core Linux cloud box.
"""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(k, "1")
import argparse, json, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import d0s3_lib as L
import loop

def feed(base):
    """(2, 192): price and outdoor temperature loop.run executes at each step, per horizon."""
    out = {}
    for h in ("24h", "48h"):
        _, inp = loop.system(f"{base}/{h}")
        fs = [loop.rolled(inp, k, inp.state, inp.start_time).forecast for k in range(192)]
        out[h] = np.array([[f.prices[0] for f in fs], [f.outdoor_temps[0] for f in fs]], dtype=float)
    return out

def one(job):
    name, days = job
    t0, w0 = time.process_time(), time.thread_time()
    out = dict(cell=name, days=days)
    try:
        f = feed(name)
        diff = np.abs(f["48h"] - f["24h"])
        for day, s in ((1, slice(0, 96)), (2, slice(96, 192))):
            out[f"feed_same_day{day}"] = dict(price=float(diff[0, s].max()), outdoor=float(diff[1, s].max()))
        r = {h: loop.run(f"{name}/{h}", "prod", days, 120, 1.0) for h in ("24h", "48h")}
        p = r["24h"]["params"]
        out["params_same"] = p == r["48h"]["params"]
        for h, v in r.items():
            out[h] = {k: v[k] for k in ("cost", "kwh", "min_room", "mean_room", "below", "above", "min_tank", "tank_short", "bad", "starts", "end", "refill", "cop")}
        kwh = lambda end: loop.store_kwh(p, end, p.two_zone_enabled)
        price = {h: v["refill"] / max(v["cop"], 1e-6) for h, v in r.items()}
        c24, c48 = r["24h"]["cost"], r["48h"]["cost"]
        e24, e48 = r["24h"]["end"], r["48h"]["end"]
        top = {k: v if v is None else max(v, e48[k]) for k, v in e24.items()}  # per-store maximum
        out["extra_bill"] = c48 - c24
        out["d_ref24"] = c48 + (kwh(e24) - kwh(e48)) * price["48h"] - c24
        out["d_ref48"] = c48 - (c24 + (kwh(e48) - kwh(e24)) * price["24h"])
        out["extra_realised"] = (c48 - (kwh(top) - kwh(e24)) * price["48h"]) - (c24 - (kwh(top) - kwh(e48)) * price["24h"])
    except Exception as e:  # noqa: BLE001 - a cell that cannot run is reported by name
        out["error"] = f"{type(e).__name__}: {e}"
    out["tf"] = (time.process_time() - t0) / max(1e-9, time.thread_time() - w0)
    return out

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--cells", required=True); ap.add_argument("--days", type=float, default=1); ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--out", default=os.path.join(HERE, "results", "horizon.jsonl"))
    a = ap.parse_args()
    cells = open(a.cells).read().split() if os.path.exists(a.cells) else a.cells.split(",")
    done = {(r["cell"], r["days"]) for r in map(json.loads, open(a.out))} if os.path.exists(a.out) else set()
    with ProcessPoolExecutor(a.jobs) as ex, open(a.out, "a") as fh:
        for fu in as_completed([ex.submit(one, (c, a.days)) for c in cells if (c, a.days) not in done]):
            fh.write(json.dumps(fu.result()) + "\n"); fh.flush()
    rows = [r for r in map(json.loads, open(a.out)) if r["days"] == a.days and r["cell"] in cells]
    good = [r for r in rows if "error" not in r]
    for r in rows:
        print(r["cell"], r.get("error") or " ".join(f"{k}={r[k]}" for k in ("feed_same_day1", "feed_same_day2", "params_same")))
    print(f"RESULT cells={len(rows)} count\nRESULT errors={len(rows) - len(good)} count")
    for tag, g in (("", good), ("_flat", [r for r in good if r["cell"].startswith("flat/")])):
        print(f"RESULT extra_bill_48{tag}={sum(r['extra_bill'] for r in g):.4f} SEK")
        print(f"RESULT extra_realised_48{tag}={sum(r['extra_realised'] for r in g):.4f} SEK")
    print(f"RESULT thread_factor={max((r['tf'] for r in good), default=0):.3f} ratio\nRESULT load1={L.load1():.2f} load")
