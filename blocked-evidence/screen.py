"""Screening probe: does a truncated descent rank seeds as the full one does?"""
import os, sys, time
sys.argv, cells = sys.argv[:2], sys.argv[2:]
exec(open(os.path.join(os.path.dirname(__file__), "probe.py")).read().split("for name in only:")[0])
only = cells or list(CELLS)
for name in only:
    f = record(CELLS[name])
    kw = f["kw"]; args = kw["args"]; obj = f["objective"]
    lo, hi = (np.array(b, float) for b in zip(*f["bounds"]))
    ref = f["reference"][:len(lo)]; p = f["prices"][:len(lo)]
    prod = float(obj(f["x"], *args))
    seeds = {f"prod{i}": c for i, c in enumerate(f["candidates"])}
    e = float(np.sum(np.minimum(ref, hi)) * DT)
    seeds["ref"] = np.clip(ref, lo, hi)
    for fr in (1.0, 0.35, 0.2):
        seeds[f"refrank{fr}"] = np.clip(m._price_ranked_start(p, e * fr, f["p_max"], DT), lo, hi)
    gk = float(np.sum(f["candidates"][0]) * DT)
    seeds["guessdeep"] = np.clip(m._price_ranked_start(p, gk * 0.2, f["p_max"], DT), lo, hi)
    print(f"CELL {name} prod={prod:.6f} first_cpu={f['cpu']:.2f} maxiter={kw.get('maxiter')}", flush=True)
    for K in (5, 10, 20):
        t = time.process_time(); short = {}
        for k, c in seeds.items():
            r = m._lbfgsb_run(obj, kw.get("batch_objective"), c, f["bounds"], args, K)
            short[k] = (float(obj(r.x, *args)), np.asarray(r.x, float))
        tshort = time.process_time() - t
        order = sorted(short, key=lambda k: short[k][0])
        for keep in (3, 5):
            t = time.process_time()
            res = REAL(obj, [short[k][1] for k in order[:keep]], f["bounds"], **kw)
            v = float(obj(res.x, *args))
            print(f"  K={K:2d} keep={keep} top={order[:keep]} result={v:.6f} d={v-prod:+.6f} cpu={tshort + time.process_time()-t:.2f}", flush=True)
