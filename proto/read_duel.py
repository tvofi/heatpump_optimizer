"""read_duel.py FILES: each arm against today's plan, one number per house in the reference plant. WORSE: the arm's best variant is past today's worst by more than 0.1 % of the bill (0.02 at least)."""
import collections, json, statistics as st, sys
rows = [json.loads(l) for f in sys.argv[1:] for l in open(f)]
n = max(int(k[5:]) for r in rows for k in r if k.startswith("today")) + 1
print(len(rows), "houses;", sum("skip" in r for r in rows), "combi stores left out;", sum("error" in r for r in rows), "errors")
rows = [r for r in rows if f"exact{n-1}" in r]
print("compared", len(rows), dict(collections.Counter(f"{r['zones']} zone, valve {r['mode'] != 'none'}" for r in rows)))
val = lambda r, a, k: [r[f"{a}{v}"][k] for v in range(n)]
for a in ("one", "exact"):
    c, lines = collections.Counter(), []
    for r in rows:
        t, x = val(r, "today", "obj_fine"), val(r, a, "obj_fine")
        tol = max(0.02, 0.001 * abs(r["today0"]["bill"]))
        w = "worse" if min(x) > max(t) + tol else "better" if max(x) < min(t) - tol else "equal"
        c[w] += 1
        if w != "equal": lines.append((w, f"{st.mean(x) - st.mean(t):+.3f}", f"null {max(t) - min(t):.3f}", f"bill {r['today0']['bill']:.1f}", r["row"][:95]))
    miss = [[r[k + "0"]["miss_k"] for r in rows] for k in ("today", a)]
    print(a, dict(c), f"sum {sum(st.mean(val(r, a, 'obj_fine')) - st.mean(val(r, 'today', 'obj_fine')) for r in rows):+.2f} of {sum(r['today0']['bill'] for r in rows):.0f}",
          "| cold K*h", *[round(sum(st.mean(val(r, k, "cold")) for r in rows), 2) for k in ("today", a)], "| starts", *[round(sum(st.mean(val(r, k, "starts")) for r in rows)) for k in ("today", a)],
          "| own plant against 30 s, median K", *[round(st.median(m), 4) for m in miss], "| cpu x", round(sum(sum(val(r, a, "cpu")) for r in rows) / sum(sum(val(r, "today", "cpu")) for r in rows), 2))
    for l in sorted(lines): print("   ", *l, sep="  ")
