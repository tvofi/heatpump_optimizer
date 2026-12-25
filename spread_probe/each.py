"""each.py OUT_DIR: every repeat of every row, tree by tree: 0 as given, 1 every price a millionth up, 2 a millionth down, 3 the start a millikelvin up."""
import glob, json, sys
import numpy as np
for tree in ("before", "head"):
    rows = {}
    for p in glob.glob(f"{sys.argv[1]}/{tree}.*.jsonl"):
        for d in map(json.loads, open(p)):
            rows.setdefault(d["row"], []).append(d)
    for row, ds in sorted(rows.items()):
        ds.sort(key=lambda d: d["rep"])
        print(f"EACH {tree} {row}")
        first = np.array(ds[0]["heat"])
        for d in ds:
            h = np.array(d["heat"])
            print(f"    {d['rep']}: obj {d['obj']:.3f} miss {d['miss']:.3f} bill {d['bill']:.3f} evals {d['evals']} moved {np.abs(h - first).sum() / 4:.2f} kWh, two-hour kWh",
                  (h.reshape(-1, 8).sum(1) / 4).round(1).tolist())
