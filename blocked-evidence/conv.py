"""Convergence probe: why each seed's descent stops, and whether repeated restarts keep falling."""
import os, sys, time
sys.argv, cells = sys.argv[:2], sys.argv[2:]
exec(open(os.path.join(os.path.dirname(__file__), "probe.py")).read().split("for name in only:")[0])
for name in cells:
    f = record(CELLS[name])
    kw = f["kw"]; args = kw["args"]; obj = f["objective"]; bo = kw.get("batch_objective")
    lo, hi = (np.array(b, float) for b in zip(*f["bounds"]))
    ref = f["reference"][:len(lo)]; p = f["prices"][:len(lo)]
    e = float(np.sum(np.minimum(ref, hi)) * DT)
    seeds = {f"prod{i}": c for i, c in enumerate(f["candidates"])}
    for fr in (0.35, 0.2):
        seeds[f"refrank{fr}"] = np.clip(m._price_ranked_start(p, e * fr, f["p_max"], DT), lo, hi)
    print(f"CELL {name} n={len(lo)} maxiter={kw.get('maxiter')}", flush=True)
    for k, c in seeds.items():
        x = c; vals = []; info = []
        for rnd in range(6):
            r = m._lbfgsb_run(obj, bo, x, f["bounds"], args, kw.get("maxiter", 300))
            x = np.asarray(r.x, float); vals.append(float(obj(x, *args)))
            info.append(f"{r.nit}/{str(r.message)[:22]}")
        nb = int(np.sum((x > lo + 1e-6) & (x < hi - 1e-6)))
        print(f"  {k:12s} " + " ".join(f"{v:.4f}" for v in vals) + f" interior={nb} | {info[0]} | {info[-1]}", flush=True)
