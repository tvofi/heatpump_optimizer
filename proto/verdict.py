"""verdict.py FILES: cycles.py's rows. Every budget beside the pump alone (today, on a machine whose solves are all killed) and beside the full plan.
Noise: the largest of 0.02, 0.1 % of the bill, and what a millionth in the price moved the same row's full plan. Hot water stands alone (K*h under 45 C in the draw hours)."""
import collections, json, sys
D = collections.defaultdict(dict); no = collections.Counter()
for f in sys.argv[1:]:
    for l in open(f):
        d = json.loads(l)
        if "error" in d or "skip" in d: no[d.get("error") or d["skip"]] += 1; continue
        D[d["set"], d["row"], d["climate"], d["price"]][d["arm"]] = d
print("rows", len(D), "| arms left out:", dict(no))
nulls = sorted(abs(v[a]["number"] - v["none"]["number"]) for v in D.values() if "none" in v for a in v if a.startswith("none@"))
if nulls: print("null: a millionth in the price moves the number by", round(nulls[len(nulls) // 2], 3), "median,", round(nulls[int(.95 * len(nulls))], 3), "p95,", round(nulls[-1], 3), "most")
def set_against(new, old):
    c = collections.Counter(); bad = []; t = collections.Counter(); g = []
    for k, v in sorted(D.items()):
        if new not in v or old not in v: continue
        a, b = v[old], v[new]; tol = max(0.02, 0.001 * abs(a["bill"]), *(abs(v[x]["number"] - v["none"]["number"]) for x in v if x.startswith("none@")))
        d = b["number"] - a["number"]; w = "worse" if d > tol else "better" if d < -tol else "same"; c[w] += 1; g.append(d)
        for q in ("under", "over", "starts", "water", "bill"): t[q, 0] += a[q]; t[q, 1] += b[q]
        water = b["water"] > a["water"] + 0.05 + max([abs(v[x]["water"] - v["none"]["water"]) for x in v if x.startswith("none@")] or [0]); c["hot water missed more"] += water
        if w == "worse" or water: bad.append((d, water, k, a, b))
    g.sort()
    if g: print(f"\n{new} against {old}: {dict(c)} | number median {g[len(g) // 2]:+.2f}, mean {sum(g) / len(g):+.2f} | " + ", ".join(f"{q} {t[q, 0]:.0f} -> {t[q, 1]:.0f}" for q in ("under", "over", "starts", "water", "bill")))
    for d, water, k, a, b in sorted(bad, key=lambda x: (-x[1], -x[0]))[:40]:
        print(f"   {d:+8.2f}{' WATER' if water else ''} {k[0]} {k[1][:95]} {k[2]} {k[3]}: " + ", ".join(f"{q} {a[q]:.2f}->{b[q]:.2f}" for q in ("bill", "end", "comfort", "under", "over", "water", "starts") if abs(a[q] - b[q]) > .004))
arms = {a for v in D.values() for a in v}
for new, old in (("none", "alone"), ("75000", "alone"), ("18750", "alone"), ("75000", "none"), ("18750", "none"), ("once", "kill"), ("once", "none")):
    if {new, old} <= arms: set_against(new, old)
