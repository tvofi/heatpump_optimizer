"""table.py <out dir> [--rows]: evaluation ratio and objective difference per tree and mode, from worker.py's rows.

A case BINDS for a pair when either its count or its objective differs. geo is the geometric mean ratio over the binding
cases with a 95 % bootstrap interval (4000 resamples of cases)."""
import collections, glob, json, os, sys
import numpy as np
d = collections.defaultdict(dict)
for f in sorted(glob.glob(os.path.join(sys.argv[1], "*.jsonl"))):
    tree = os.path.basename(f).split("-")[0]
    for line in open(f):
        if line.startswith("{"):
            r = json.loads(line)
            mode, lab = r["mode"], r["label"]
            if mode == "jitter": mode += ":" + lab.rstrip("0123456789")
            if mode == "bindjit": mode += ":" + lab.rstrip("0123456789")
            for m in ([mode, "houses160"] if mode in ("houses", "more") else [mode]):
                d[tree, m].setdefault(lab, {})[r["arm"]] = r
rng = np.random.default_rng(7)
for (tree, mode), rows in sorted(d.items()):
    if mode == "houses160" and (tree, "more") not in d: continue
    errs = sum("error" in x for v in rows.values() for x in v.values())
    flat = [v for v in rows.values() if not v["soft"]["tariff"]]
    bill = [v for v in rows.values() if v["soft"]["tariff"]]
    extra = f"; {sum(len({(x['evals'], x['obj']) for x in v.values()}) == 1 for v in flat)} of {len(flat)} untariffed identical on every arm" if flat else ""
    print(f"\n{tree} {mode}: {len(rows)} cases, {errs} errors{extra}")
    for a, b in (("soft", "none"), ("soft", "tiny"), ("wide", "tiny"), ("wide", "soft"), ("none", "tiny")):
        sel = [(v[a], v[b]) for v in bill if a in v and b in v and "error" not in v[a] and "error" not in v[b]]
        if not sel: continue
        A, B = (np.array([x[i]["evals"] for x in sel], float) for i in (0, 1))
        dj = np.array([x["obj"] - y["obj"] for x, y in sel]); r = A / B
        bind = (A != B) | (np.abs(dj) > 1e-9); g = np.log(r[bind])
        ci = ""
        if len(g) > 1:
            q = np.exp(np.percentile(rng.choice(g, (4000, len(g))).mean(1), [2.5, 97.5])); ci = f"geo {np.exp(g.mean()):.3f} [{q[0]:.3f}, {q[1]:.3f}]"
        print(f"  {a}/{b}: binds {bind.sum()}/{len(r)} total {A.sum()/B.sum():.3f} {ci} range {r.min():.3f}..{r.max():.3f} >0.9 {(r > .9).sum()}"
              f" | dJ mean {dj.mean():+.4f} range {dj.min():+.3f}..{dj.max():+.3f} better {(dj < -1e-3).sum()} worse {(dj > 1e-3).sum()}")
    if "--rows" in sys.argv:
        for l, v in rows.items():
            if v["soft"]["tariff"]: print("   ", l, " ".join(f"{a}={x.get('evals')}/{x.get('obj', 0):.3f}" for a, x in v.items()))
