"""Shipped-objective delta of `race.py --perturb seeds-in-production` vs the unperturbed capture, per cell.
Run: python3 shipped_table.py   (reads out/*.json). Metric: 100*(J_base - J_sip)/|J_base|, J = shipped
OptimizationResult.objective_value; also the bill (predicted_cost) delta in SEK/day."""
import json, os, numpy as np
from cells import ARMS, PROFILES
H = os.path.dirname(os.path.abspath(__file__))
print(f"{'arm':28s}" + "".join(f"{p[:10]:>11s}" for p in PROFILES))
allv = {}
for f in sorted(ARMS):
    for a in ARMS[f]:
        line = f"{f[:6]+'/'+a:28s}"
        for p in PROFILES:
            b = json.load(open(f"{H}/out/{f}__{p}__{a}.json")); s = json.load(open(f"{H}/out/{f}__{p}__{a}__seeds-in-production.json"))
            v = 100 * (b["objective_value"] - s["objective_value"]) / abs(b["objective_value"])
            allv[(f, a, p)] = (v, b["objective_value"] - s["objective_value"], b["predicted_cost"], s["predicted_cost"], b["objective_value"])
            line += f"{v:11.3f}"
        print(line)
nf = np.array([v[0] for k, v in allv.items() if k[2] != "flat"]); fl = np.array([v[0] for k, v in allv.items() if k[2] == "flat"])
print(f"RESULT nonflat n={nf.size} better={(nf>1e-3).sum()} worse={(nf<-1e-3).sum()} mean={nf.mean():.4f}% range={nf.min():.3f}..{nf.max():.3f}% drop_best_mean={np.delete(nf, nf.argmax()).mean():.4f}%")
print(f"RESULT flat    n={fl.size} better={(fl>1e-3).sum()} worse={(fl<-1e-3).sum()} mean={fl.mean():.4f}% range={fl.min():.3f}..{fl.max():.3f}%")
for k, v in sorted(allv.items(), key=lambda t: -abs(t[1][0]))[:15]:
    print("TOP", "/".join(k), f"{v[0]:+.3f}% dJ={v[1]:+.4f} J={v[4]:.3f} bill {v[2]:.3f}->{v[3]:.3f}")
