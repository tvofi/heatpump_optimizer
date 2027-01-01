"""Summary of results/*.jsonl for D0-s3 (no measurement of its own; reads race.py and loop.py output).
Command: python3 dev/audit/rounds/round13/D0/s3/summarise.py race|gaps|loop
`gaps` prints D0.M6's universe: each race cell whose best feasible challenger is more than 0.1 %
(and 0.001 units) cheaper, then the 24 coordinator cells."""
import json, os, sys, collections
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
rd = lambda f: [json.loads(l) for l in open(os.path.join(H, f))]
def gap(r): return r.get("gap", 0) > 1e-3 * max(1, abs(r["prod"]))
if __name__ == "__main__":
    m = sys.argv[1]
    if m == "gaps":
        R = rd("race.jsonl"); print("\n".join(sorted(r["cell"] for r in R if gap(r) and not r["cell"].startswith("coord")) + sorted(r["cell"] for r in R if r["cell"].startswith("coord"))))
    if m == "race":
        R = rd("race.jsonl"); G = [r for r in R if gap(r)]
        print("cells", len(R), "gap>0.1%", len(G), "errors", sum("error" in r for r in R), "dist>1e-6", sum(r["dist"] > 1e-6 for r in R), "binding", sum(r["binding"] > 0 for r in R))
        for ax in range(6):
            t = collections.defaultdict(list)
            for r in R:
                if not r["cell"].startswith("coord"): t[r["cell"].split("/")[ax]].append(r)
            for k, v in sorted(t.items()):
                g = sorted((max(0, r["gap"]) for r in v), reverse=True)
                print(f"  {k:28s} n={len(v)} gaps={sum(map(gap, v))} sum={sum(g):.3f} drop1={sum(g[1:]):.3f} max={g[0]:.3f} max_pct={max(100*r['gap']/max(1,abs(r['prod'])) for r in v):.2f} step0diff={sum(gap(r) and abs(r['step0'][0]-r['step0'][1])>0.05 for r in v)}")
        print("best arms", collections.Counter(r["best"] for r in G), "off_only wins", sum(r["prod"]-r["arms"]["off_only"] > 1e-3*max(1,abs(r["prod"])) for r in R))
        for r in sorted(G, key=lambda r: -r["gap"]/max(1, abs(r["prod"])))[:30]:
            print(f"{r['cell']:70s} J={r['prod']:.2f} gap={r['gap']:.3f} {100*r['gap']/max(1,abs(r['prod'])):.2f}% {r['best']} bill={r['cost']:.2f} dE={r['energy']-r['best_energy']:.2f} s0={r['step0'][0]:.2f}/{r['step0'][1]:.2f} l1={r['l1']:.1f}")
    if m == "loop":
        for r in sorted(rd(sys.argv[2] if len(sys.argv) > 2 else "loop.jsonl"), key=lambda r: r["cell"]):
            if "error" in r: print(r["cell"], r["error"]); continue
            p = r["arms"]["prod"]; s = f"{r['cell']:62s} d{r['days']} r{r['replan']} e{r['err']} prod={p['realised']:.2f}"
            for a, v in r["arms"].items():
                if a != "prod": s += f" | {a} {p['realised']-v['realised']:+.3f} ({100*(p['realised']-v['realised'])/max(1,abs(p['realised'])):+.2f}%) dT={v['mean_room']-p['mean_room']:+.3f} st={p['starts']}/{v['starts']} l1={v['l1_kwh']:.1f}"
            print(s)
