"""tsum.py <times.jsonl>: median over runs of the loop ratio, and the ms it is made of."""
import json, sys, statistics as st
R = {}
for l in open(sys.argv[1]):
    if l.startswith("{"): r = json.loads(l); R.setdefault((r["fixture"], r["tree"]), []).append(r)
for (f, t), v in sorted(R.items()):
    q = sorted(x["ratio"] for x in v); print(f"{f:20} {t:5} n={len(v)} ratio med {st.median(q):.4f} min {q[0]:.4f} max {q[-1]:.4f} | loop ms med {st.median(x['loop_ms'] for x in v):.2f} ruler ms med {st.median(x['ruler_ms'] for x in v):.1f} | misses {sum(x['miss'] for x in v)}")
