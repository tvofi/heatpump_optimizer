"""Per-challenger signed delta vs production on shipped calls, per profile. Run: python3 armstat.py <challenger>"""
import json, sys, os, numpy as np
from cells import ARMS, PROFILES
HERE = os.path.dirname(os.path.abspath(__file__))
ch = sys.argv[1]
allr = []
for p in PROFILES:
    rel = []
    for f in sorted(ARMS):
        for a in ARMS[f]:
            d = json.load(open(f"{HERE}/out/{f}__{p}__{a}.json"))
            for r in d["calls"]:
                if not r.get("shipped"): continue
                v = r["challengers"].get(ch, {})
                if "f" not in v or not v.get("feasible"): continue
                rel.append((r["f_prod"] - v["f"]) / max(abs(r["f_prod"]), 1e-9))
    rel = np.array(rel); allr.append((p, rel))
    print(f"{p:16s} n={len(rel):3d} better={int((rel>1e-6).sum()):3d} worse={int((rel<-1e-6).sum()):3d} mean={rel.mean()*100:+.4f}% min={rel.min()*100:+.3f}% max={rel.max()*100:+.3f}%")
nf = np.concatenate([r for p, r in allr if p != "flat"])
print(f"non-flat mean={nf.mean()*100:+.4f}%  flat mean={allr[-1][1].mean()*100:+.4f}%")
