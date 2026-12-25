"""k.py <cells.json>... : B with the k lowest descents committed, against main's plan, both at B's price (batch B's peak sum)."""
import json, sys
rows = {}
for f in sys.argv[1:]:
    rows.update(json.load(open(f)))
cells = [c for c in dict.fromkeys(k.split("/")[0] for k in rows) if c not in ("buffer35", "buffer45")]
for k in (1, 2, 3, 4, 7):
    v = {}
    for c in cells:
        r, m = rows[c + "/blend"], rows[c + "/hard"]
        e = next((x["each"] for x in r["log"] if len(x.get("each", ())) > 1), [])
        v[c] = min([r["published"], *[t[1] for t in e[:k]]]) - m["blend"]
    w = list(v.values())
    print(f"k={k}: lower {sum(x < -1e-3 for x in w)}, higher {sum(x > 1e-3 for x in w)} of {len(w)}, mean {sum(w)/len(w):+.4f}, worst {max(w):+.4f}; higher at", {c: round(x, 3) for c, x in v.items() if x > 1e-3})
