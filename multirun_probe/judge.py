"""judge.py <base.json> <head.json> [equal]: each run of each cell against main's.
OVER    the run draws more mean kW than main's (more than 0.05)
STARTS  the run has more starts than main's
FAR     run 2 or later is further from the planned kW than main's (more than 0.05)
With `equal` every difference is printed: starts, or more than 0.05 kW."""
import json, statistics, sys
base, head = ({(r["row"], tuple(r["cell"])): r for r in json.load(open(p))} for p in sys.argv[1:3])
equal, worse, T = len(sys.argv) > 3, 0, 0.05
assert base.keys() == head.keys(), "the two files hold different cells"
for row in dict.fromkeys(k[0] for k in base):
    cells = [k for k in base if k[0] == row]
    for i in range(len(base[cells[0]]["runs"])):
        b, h = ([d[k]["runs"][i] for k in cells] for d in (base, head))
        notes = []
        for k, x, y in zip(cells, b, h):
            lvl, why = base[k]["lvl"], []
            if equal:
                why = ["DIFF"] if x["starts"] != y["starts"] or abs(x["kw"] - y["kw"]) > T else []
            else:
                if y["kw"] > x["kw"] + T:
                    why.append("OVER")
                if y["starts"] > x["starts"]:
                    why.append("STARTS")
                if i and abs(y["kw_settled"] - lvl) > abs(x["kw_settled"] - lvl) + T:
                    why.append("FAR")
            if why:
                worse += 1
                notes.append(f"    {'+'.join(why):18s} ki {k[1][0]} margin {k[1][1]} step {k[1][2]}: main {x['starts']} starts "
                             f"{x['kw']:.2f} kW ({x['kw_settled']:.2f}), head {y['starts']} starts {y['kw']:.2f} kW ({y['kw_settled']:.2f})")
        mean = lambda rs, f: statistics.mean(r[f] for r in rs)  # noqa: E731
        print(f"{row} run {i + 1}: main {sum(r['starts'] for r in b)} starts {mean(b, 'kw'):.2f} kW, "
              f"head {sum(r['starts'] for r in h)} starts {mean(h, 'kw'):.2f} kW; cells worse {len(notes)} of {len(cells)}")
        print(*notes, sep="\n", end="\n" if notes else "")
print("CELL RUNS WORSE", worse)
