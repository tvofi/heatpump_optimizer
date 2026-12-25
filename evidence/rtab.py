"""rtab.py <repaired.json> <batchB.json> <main and B cells.json>... : the repaired commit against main and against batch B, per cell, at both prices."""
import json, sys
rep, bb = (json.load(open(p)) for p in sys.argv[1:3])
rows = {}
for f in sys.argv[3:]:
    rows.update(json.load(open(f)))
cells = [c for c in dict.fromkeys(k.split("/")[0] for k in rows) if c not in ("buffer35", "buffer45")]
print("cell               main@main   new@main     diff    main@B     new@B      diff   new-B@B   evals main->B->new   scored one by one / batch rows, B -> new")
D = {}
for c in cells:
    if c not in rep:
        continue
    m, r, b = rows[c + "/hard"], rep[c], rows[c + "/blend"]
    x, y, z = r["hard"] - m["hard"], r["blend"] - m["blend"], r["blend"] - b["blend"]
    D[c] = (x, y, z, m["evals"], b["evals"], r["evals"])
    n = bb.get(c)
    if n:
        assert n["s"] == b["s"] or max(abs(p - q) for p, q in zip(n["s"], b["s"])) < 1e-9, c
    same = "  plan bit for bit batch B's" if n and n["s"] == r["s"] and n["d"] == r["d"] and n["published"] == r["published"] and n["evals"] == r["evals"] else ""
    print(f"{c:17s} {m['hard']:10.4f} {r['hard']:10.4f} {x:+9.4f} {m['blend']:10.4f} {r['blend']:10.4f} {y:+9.4f} {z:+9.4f}   {m['evals']}->{b['evals']}->{r['evals']}"
          + (f"   {n['sims']['one']}/{n['sims']['rows']} -> {r['sims']['one']}/{r['sims']['rows']}" if n else "") + same)
for what, pick in (("all", list(D)), ("with cycling cost", [c for c in D if "nocycle" not in c]), ("without", [c for c in D if "nocycle" in c])):
    if not pick:
        continue
    for i, who in enumerate(("main, at main's price", "main, at B's price", "batch B, at B's price")):
        w = [D[c][i] for c in pick]
        print(f"{what}, new against {who}: cells {len(w)}, lower {sum(t < -1e-3 for t in w)}, higher {sum(t > 1e-3 for t in w)}, equal {sum(abs(t) <= 1e-3 for t in w)}, mean {sum(w) / len(w):+.4f}, worst {max(w):+.4f}, best {min(w):+.4f}")
    e = [sum(D[c][j] for c in pick) for j in (3, 4, 5)]
    print(f"{what}, evaluations main {e[0]}, B {e[1]}, new {e[2]}: {100 * (e[2] / e[0] - 1):+.1f} % on main, {100 * (e[2] / e[1] - 1):+.1f} % on B; worst cell on main {max((100 * (D[c][5] / D[c][3] - 1), c) for c in pick)}")
