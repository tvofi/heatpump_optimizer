"""row_kh.py OUTDIR: degree hours per special-day row, variant by variant, from the plans d12_no_worse/run.sh keeps."""
import json, gzip, sys, numpy as np
for n in ("main", "head"):
    for x in gzip.open(f"{sys.argv[1]}/{n}-plans.jsonl.gz", "rt"):
        r = json.loads(x); t = np.array(r["dhw"])[1:]; need = np.array(r["need"]); m = min(len(t), len(need)); g = np.maximum(need[:m] - t[:m], 0)
        air = np.array([r["upper"], r["lower"]])[:, 1:]; fl = np.array(r["floor"])[:air.shape[1]]
        print(n, r["row"].split(", ")[-2:], r["variant"], f"hot water short {g.sum()/4:.2f} K h (most {g.max():.2f} K), tap under 40 C {np.maximum(40-t,0).sum()/4:.2f}, rooms cold {np.maximum(fl-air.min(0),0).sum()/4:.2f}, over 23 C {np.maximum(air.max(0)-23,0).sum()/4:.2f}, mean room {air.mean():.2f}, bill {r['bill']:.2f} deferred {r['deferred']:.2f} cpu {r['cpu']} steps {len(need)}")
