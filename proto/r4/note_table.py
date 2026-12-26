"""note_table.py HOUSES.jsonl PLANT.jsonl: section 4's table, written from the run files: missed kWh / bill / rooms K h under the minimum."""
import json, sys
H = [json.loads(l) for l in open(sys.argv[1])]; P = [json.loads(l) for l in open(sys.argv[2])]
def cell(e, k, arm):
    if isinstance(k, str):
        r = [r for r in H if r["every"] == e and r["house"] == k and r["seed"] == 0 and r["arm"].split("/")[0] == {"today": "top", "0": "r3one@0.0", "0.7": "r3one@0.7"}[arm]]
        return "%.2f / %.1f / %.1f" % (r[0]["short_kwh"], r[0]["even"], r[0]["under"]) if r else "-"
    r = [r for r in P if r["every"] * 15 == e and (r["plant"], r["setup"]) == k and r["arm"] == {"today": "today1", "0": "r3one", "0.7": "r3xone@0.7"}[arm]]
    return "%.2f / %.1f / %.1f" % (r[0]["miss"], r[0]["net"], r[0]["room_low"]) if r else "-"
rows = [("layered, 21 K", "layered 21 K"), ("layered, 10 K", "layered 10 K"), ("one pipe pair", "coil, one pipe pair"), ("one pipe pair, family taps", "family taps, one pipe pair"), ("fresh-water station", "fresh-water station"),
        ("**about 6 K**", "about 6 K"), ("**fully mixed**", "fully mixed"), ("**fully mixed, family taps**", "family taps, fully mixed"), ("tank in tank, stirred", "inner tank, two pairs, stirred"),
        *[("wood tank, layered, install %s" % i, ("lay50", "d12-%s" % i)) for i in ("363", "97", "119")], *[("**wood tank, mixed, install %s**" % i, ("mixed", "d12-%s" % i)) for i in ("363", "97", "119")],
        ("**one tank with valve, mixed**", ("mixed", "field")), ("**direct slab, cold week, mixed**", ("mixed", "direct"))]
print("| Store | today, 30 min | `layered` (0) | default (0.7) | today, 2 h | `layered` (0) | default (0.7) |\n|---|---|---|---|---|---|---|")
for n, k in rows: print("| %s | %s |" % (n, " | ".join(cell(e, k, a) for e in (30, 120) for a in ("today", "0", "0.7"))))
