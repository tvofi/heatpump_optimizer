"""python3 proto/tally.py FILES: loop.py's rows against today's by the one number. Noise: 0.02 or 0.1 % of the number, as d12_no_worse/compare.py."""
import sys, json, collections
D = collections.defaultdict(dict); err = collections.Counter()
for f in sys.argv[1:]:
    for l in open(f):
        d = json.loads(l)
        if "error" in d: err[d["error"]] += 1; continue
        D[d["row"], d["tank"], d["four"], d["climate"]][d["rule"]] = d
print("rows with a mask to play:", len({k[0] for k in D}), "cases:", len(D), "errors:", dict(err))
for rule in sorted({r for v in D.values() for r in v} - {"today"}):
    for key in ("number", "cheap price"):
        n = lambda d: d["number"] if key == "number" else d["number"] - d["end"] + d["cheap"]
        c = collections.Counter(); worst = []; tot = 0.0; by = collections.Counter()
        for k, v in D.items():
            if rule not in v or "today" not in v: continue
            a, b = v["today"], v[rule]; g = n(b) - n(a); tol = max(0.02, 0.001 * abs(n(a))); tot += g
            w = "WORSE" if g > tol else "better" if g < -tol else "equal"; c[w] += 1
            if b["missed"] > a["missed"] + 0.05: c["hot water missed more"] += 1
            if w == "WORSE": worst.append((g, k, a, b)); by[k[3], "4-way" if k[2] else "3-way", k[1]] += 1
        print(f"{rule:6s} {key:11s} {dict(c)} sum {tot:.1f}")
        if key == "number":
            for g, k, a, b in sorted(worst, key=lambda x: -x[0])[:8]:
                print(f"    +{g:.2f} {k[0][:78]} tank {k[1]:.0f} {'4' if k[2] else '3'}-way {k[3]} real {a['real']} | " + ", ".join(f"{q} {a[q]:.2f}->{b[q]:.2f}" for q in ("bill", "end", "limits", "pull", "peak")) + f", still {b['still']:.1f} h")
