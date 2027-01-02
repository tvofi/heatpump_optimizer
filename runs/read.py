"""Read atk.py's lines: python3 read.py FILE.jsonl ... -- starts, runs under an hour, the shortest pause, and the cost with a start at 0.1."""
import collections
import json
import sys

tot = collections.defaultdict(lambda: collections.defaultdict(float))
for path in sys.argv[1:]:
    for line in open(path):
        d = json.loads(line)
        if "error" in d:
            print(d)
            continue
        base = d["arms"]["main"]
        for tag, a in d["arms"].items():
            on, runs, off = [x > 0.05 for x in a["drawn"]], [], []
            n = 1
            for p, q in zip(on, on[1:] + [None]):
                if p == q:
                    n += 1
                else:
                    (runs if p else off).append(n / 4)
                    n = 1
            print(f"{' '.join(d['job'].split()[:3]):24s} {' '.join(d['job'].split()[3:])[:14]:14s} {tag:9s} over {a['over']:4.1f} of {a['kwh']:4.1f} cost {a['cost'] - base['cost']:+5.2f} of {base['cost']:5.2f} "
                  f"starts {a['starts']:2d} gate {a['gate']} runs under 1 h {sum(r < 1 for r in runs)} shortest run {min(runs, default=0):.2f} pause {min(off, default=0):.2f} h, cold {a['coldest']:.2f} "
                  f"under_h {a['under_h']:.1f} tank {a['tank'] or 0:.1f} level {a['level']}/{len(a['landings'])} push {len(a['push'])} {max(a['push'], default=0):.2f}")
            t = tot[tag, "all"], tot[tag, d["job"].split()[0]]
            for x in t:
                x["n"] += 1; x["starts"] += a["starts"]; x["main"] += base["starts"]; x["cost"] += a["cost"] - base["cost"]; x["short"] += sum(r < 1 for r in runs); x["over"] += a["over"]; x["push"] += len(a["push"])
for k, v in sorted(tot.items()):
    print(k, {n: round(x, 2) for n, x in v.items()})
