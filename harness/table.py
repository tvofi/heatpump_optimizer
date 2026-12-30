"""table.py <out dir>: ratios per tree and mode from worker.py's rows."""
import collections, glob, json, os, sys
import numpy as np
d = collections.defaultdict(lambda: collections.defaultdict(dict))
for f in sorted(glob.glob(os.path.join(sys.argv[1], "*.jsonl"))):
    tree = os.path.basename(f).split("-")[0]
    for line in open(f):
        if line.startswith("{"):
            r = json.loads(line); d[tree, r["mode"]][r["label"]][r["arm"]] = r
for (tree, mode), rows in d.items():
    errs = [(l, a, x["error"]) for l, v in rows.items() for a, x in v.items() if "error" in x]
    rows = {l: v for l, v in rows.items() if not any("error" in x for x in v.values())}
    print(f"\n== {tree} {mode}: {len(rows)} cases, {len(errs)} errors {errs[:2]}")
    bill = {l: v for l, v in rows.items() if v["soft"]["tariff"]}
    flat = [l for l, v in rows.items() if not v["soft"]["tariff"]]
    if flat:
        same = sum(len({(x["evals"], x["obj"]) for x in rows[l].values()}) == 1 for l in flat)
        print(f"   without a capacity tariff: {same} of {len(flat)} identical on every arm")
    groups = {"all": bill}
    if mode == "jitter":
        groups = {k: {l: v for l, v in bill.items() if l.startswith(k)} for k in ("base", "price", "start")}
    for g, sel in groups.items():
        if not sel: continue
        arms = next(iter(sel.values())).keys()
        S = {a: np.array([v[a]["evals"] for v in sel.values()]) for a in arms}
        J = {a: np.array([v[a]["obj"] for v in sel.values()]) for a in arms}
        for a, b in (("soft", "none"), ("soft", "tiny"), ("wide", "tiny"), ("none", "tiny")):
            if a not in S or b not in S: continue
            r = S[a] / S[b]; dj = J[a] - J[b]
            print(f"   {g:6s} {a}/{b}: total {S[a].sum()/S[b].sum():.3f} | median {np.median(r):.3f} min {r.min():.3f} max {r.max():.3f} | >0.9 in {(r>.9).sum()}/{len(r)} | dJ mean {dj.mean():+.4f} median {np.median(dj):+.4f} min {dj.min():+.3f} max {dj.max():+.3f} better/worse {(dj<-1e-3).sum()}/{(dj>1e-3).sum()}")
    if mode != "jitter":
        for l, v in bill.items():
            print(f"     {l:28s}", " ".join(f"{a}={x['evals']}/{x['obj']:.3f}" for a, x in v.items()))
