"""tab.py <folder>...: a line per house: quick (chosen variant) and whole, least to most over its asks; worst loss; units a second"""
import json, glob, sys, collections, os
V = os.environ.get("V", "cont+hold"); by = collections.OrderedDict()
for d in sys.argv[1:]:
    for f in sorted(glob.glob(d + "/*.jsonl")):
        for l in open(f):
            r = json.loads(l); by.setdefault(r["house"], {}).setdefault(r["ask"], {})[r["how"]] = r
for h, asks in by.items():
    q = [(a, x["whole"], x[V]) for a, x in asks.items() if "whole" in x and V in x]
    if not q: continue
    pi = lambda i: f"{min(t[i]['pi'] for t in q):.1f}-{max(t[i]['pi'] for t in q):.1f}"
    lose = max(q, key=lambda t: t[2]["obj"] - t[1]["obj"]); sp = max(q, key=lambda t: abs(t[2]["cost"] - t[1]["cost"]))
    se = [abs(t[2]["settled"] - t[1]["settled"]) for t in q if "settled" in t[2] and "settled" in t[1]]
    u = lambda i: sum(t[i].get("units", 0) for t in q) / max(sum(t[i]["cpu"] for t in q), 1e-9)
    print(f"{h:38s} asks {len(q)} quick {pi(2):12s} whole {pi(1):12s} loss {lose[2]['obj']-lose[1]['obj']:+.2f} ({lose[0]}) spend off {sp[2]['cost']-sp[1]['cost']:+.2f} of {sp[1]['cost']:.0f} ({sp[0]}) settled off {max(se, default=float('nan')):.2f} room {max(abs(t[2]['coldest']-t[1]['coldest']) for t in q):.2f} units/s {u(2):.0f} {u(1):.0f}")
