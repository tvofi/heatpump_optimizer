"""python table.py OUT/PART: one line a row, main | before | head, then the times' ratios."""
import json
import sys
rows = {t: {r["row"]: r for r in map(json.loads, open(f"{sys.argv[1]}-{t}.jsonl"))} for t in ("main", "before", "head")}
print("row | main: price, price with main's warmth, miss bill over under missed cpu | before: ... evaluations | head: ... evaluations | cpu head/main")
for k, m in rows["main"].items():
    say = [f"{r['obj']:.2f} {r['was']:.2f} {r['miss']:.0f} {r['bill']} {r['over']} {r['under']} {r['missed']} {r['cpu']}" + ("" if r["evals"] is None else f" {r['evals']}") for r in (m, rows["before"][k], rows["head"][k])]
    print(k, "|", " | ".join(say), "|", round(rows["head"][k]["cpu"] / max(m["cpu"], 1e-3), 2), "same plan as main" if m["sha"] == rows["head"][k]["sha"] else "")
cpu = {t: [r["cpu"] for r in v.values()] for t, v in rows.items()}
print({t: ("longest", max(v), "sum", round(sum(v), 1)) for t, v in cpu.items()}, "largest ratio head/main", max(rows["head"][k]["cpu"] / max(m["cpu"], 1e-3) for k, m in rows["main"].items()),
      "ratio on main's longest row", max(((m["cpu"], rows["head"][k]["cpu"] / m["cpu"]) for k, m in rows["main"].items())))
