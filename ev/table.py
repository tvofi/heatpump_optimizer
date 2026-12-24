"""table.py <main.json or -> <cells.json>... : batch B's plan against main's per cell at both prices, and what committing k descents gives."""
import json, sys
import os
skip = ("buffer35", "buffer45") if os.environ.get("FAIR") else ("base",)
import os
skip = ("buffer35", "buffer45") if os.environ.get("FAIR") else ("base",)
here = "" if len(sys.argv) < 2 else sys.argv[1]
main = {} if here == "-" else json.load(open(here))
rows = {}
for f in sys.argv[2:]:
    rows.update(json.load(open(f)))
cells = [c for c in dict.fromkeys(k.split("/")[0] for k in rows) if c == "base" or c not in skip]


def off(r):  # the all-off plan's price, the last pair ranked
    return r["arms"][-1][1] if r["arms"] else float("inf")


print("cell               main@mainprice  B@mainprice   diff   main@Bprice  B@Bprice   diff   evals main->B")
d = {"main": [], "B": []}
for c in cells:
    m, b = rows[c + "/hard"], rows[c + "/blend"]
    if c in main:
        assert abs(main[c]["published"] - m["published"]) < 1e-4 and main[c]["evals"] == m["evals"], (c, main[c]["published"], m["published"], main[c]["evals"], m["evals"])
    x, y = b["hard"] - m["hard"], b["blend"] - m["blend"]
    if c not in skip:
        d["main"].append(x), d["B"].append(y)
    print(f"{c:18s} {m['hard']:12.4f} {b['hard']:12.4f} {x:+8.4f} {m['blend']:12.4f} {b['blend']:12.4f} {y:+8.4f}   {m['evals']}->{b['evals']}" + ("" if c not in main else "  main's own code: same"))
for cyc in (None, True, False):
    names = [c for c in cells if c not in skip]
    pick = [i for i, c in enumerate(names) if cyc is None or ("nocycle" not in c) == cyc]
    for n, v in d.items():
        w = [v[i] for i in pick]
        print({None: "all", True: "with cycling cost", False: "without"}[cyc], f"at {n}'s price: cells {len(w)}, B lower {sum(t < -1e-3 for t in w)}, B higher {sum(t > 1e-3 for t in w)}, equal {sum(abs(t) <= 1e-3 for t in w)}, mean {sum(w) / len(w):+.4f}, worst {max(w):+.4f}, best {min(w):+.4f}")
for arm in ("hard", "blend"):
    print("commit the k lowest descents,", {"hard": "main's sum", "blend": "batch B's sum"}[arm])
    tab = []
    for c in cells:
        r = rows[c + "/" + arm]
        e = next((x["each"] for x in r["log"] if len(x.get("each", ())) > 1), None)
        if e is None or c in skip:
            continue
        cost = [min(off(r), min(t[1] for t in e[:k])) for k in range(1, len(e) + 1)]
        tab.append((c, r["evals"], cost, [sum(t[2] for t in e[1:k]) for k in range(1, len(e) + 1)], r["published"], "nocycle" not in c))
    for cyc in (True, False):
        t = [x for x in tab if x[5] == cyc]
        if not t:
            continue
        for k in (1, 2, 3, 4, 7):
            i = [min(k, len(x[2])) - 1 for x in t]
            print(f"  {'with' if cyc else 'without'} cycling, k={k}: best end in {sum(x[2][j] <= x[2][-1] + 1e-3 for x, j in zip(t, i))} of {len(t)}, mean above best {sum(x[2][j] - x[2][-1] for x, j in zip(t, i)) / len(t):.4f}, worst {max(x[2][j] - x[2][-1] for x, j in zip(t, i)):.4f}, extra evaluations {100 * sum(x[3][j] for x, j in zip(t, i)) / sum(x[1] for x in t):.1f} %, worst cell {100 * max(x[3][j] / x[1] for x, j in zip(t, i)):.1f} %")
    for x in tab:
        if abs(x[2][0] - x[4]) > 2e-3:
            print("  note: k=1 is not the published plan at", x[0], x[2][0], x[4])
json.dump({c: 1 for c in cells}, sys.stdout) if here == "list" else None
