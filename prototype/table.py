"""The table of the note, and the rule tried on every ask, from solves.jsonl."""
import collections, json, os
rows = {}
for d in (os.path.dirname(os.path.abspath(__file__)),):
    for f in (d + "/solves.jsonl",):
        for l in open(f):
            r = json.loads(l); k = (r["house"], r["ask"], r["how"]); rows[k] = {**rows.get(k, {}), **r}
T = collections.OrderedDict(); tot = collections.Counter(); miss = []
for how in ("cont+best", "cont+hold"):
    for (h, a, k), r in rows.items():
        if k != how or (h, a, "whole") not in rows: continue
        if how == "cont+hold" and (h, "B") in T: continue
        w, t = rows[(h, a, "whole")], rows[(h, "same", "today")]
        e = T.setdefault((h, "B" if how == "cont+best" else "H"), []); f = None
        if how == "cont+best" and r.get("ends"):
            A = abs(r["kwh"] - t["kwh"]) < 0.02 * t["kwh"] and abs(r["coldest"] - t["coldest"]) < 0.1
            lo = min(x[0] for x in r["ends"]); near = [x[1] for x in r["ends"] if x[0] <= lo + 0.03 * min(abs(lo), 150)]
            f = A or max(near) - min(near) > 0.05 * max(near)
            s = "settled" in w and "settled" in r
            err = (r["settled"] - w["settled"]) if s else r["cost"] - w["cost"]; room = r["coldest"] - w["coldest"]
            bad = abs(err) > 0.05 * w["cost"] or abs(room) > 0.3
            tot["asks"] += 1; tot["wait"] += f; tot["wait_right"] += f and not bad; tot["sure"] += not f; tot["A"] += A
            if s: tot["settled_max"] = max(tot["settled_max"], abs(err)); tot["settled_asks"] += 1
            if s and not f: tot["sure_settled_max"] = max(tot["sure_settled_max"], abs(err))
            if bad and not f: miss.append((h, a, round(err, 2), s, round(room, 2)))
        e.append((r["pi"], w["pi"], r["obj"] - w["obj"], f))
x = lambda v: f"{v:.1f}" if v < 9.95 else f"{v:.0f}"
print("| kind | asks | quick, s | whole, s | worst score lost | would wait |\n|---|---|---|---|---|---|")
for (h, k), e in sorted(T.items(), key=lambda i: max(v[0] for v in i[1])):
    q, w = [v[0] for v in e], [v[1] for v in e]; m = max(q); b = "**" if m > 60 else ""
    print(f"| {h}{' (plan only)' if k == 'H' else ''} | {len(e)} | {b}{x(min(q))} to {x(m)}{b} | {x(min(w))} to {x(max(w))} | {max(max(v[2] for v in e),0):.2f} | {sum(bool(v[3]) for v in e) if k == 'B' else '-'} |")
r = [v[0] / v[1] for (h, k), e in T.items() if k == "B" for v in e]
print(dict(tot), "kinds", len([1 for h, k in T if k == "B"]), "missed", miss, "ratio", min(r), sorted(r)[len(r)//2], max(r))
