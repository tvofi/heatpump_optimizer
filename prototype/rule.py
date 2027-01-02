"""The rule of the note and the staged one, on every ask of the folders named."""
import collections, glob, json, sys
rows = {}
for d in sys.argv[1:]:
    for f in sorted(glob.glob(d + "/*.jsonl")):
        for l in open(f):
            r = json.loads(l); k = (r["house"], r["ask"], r["how"]); rows[k] = {**rows.get(k, {}), **r}


def still(r, t): return abs(r["kwh"] - t["kwh"]) < 0.02 * t["kwh"] and abs(r["coldest"] - t["coldest"]) < 0.1
def split(r):
    lo = min(x[0] for x in r["ends"]); near = [x[1] for x in r["ends"] if x[0] <= lo + 0.03 * min(abs(lo), 150)]
    return max(near) - min(near) > 0.05 * max(near)
def off(r, w):
    s = "settled" in w and "settled" in r
    e = r["settled"] - w["settled"] if s else r["cost"] - w["cost"]
    return e, s, r["coldest"] - w["coldest"], abs(e) > 0.05 * w["cost"] or abs(r["coldest"] - w["coldest"]) > 0.3


A, B, kinds, more = collections.Counter(), collections.Counter(), set(), set()
for (h, a, k), b in rows.items():
    if k != "cont+best" or a == "same" or (h, a, "whole") not in rows or not b.get("ends"): continue
    w, t, p = rows[(h, a, "whole")], rows[(h, "same", "today")], rows.get((h, a, "cont+hold"))
    wait = still(b, t) or split(b); e, s, room, bad = off(b, w)
    kinds.add(h); A["asks"] += 1; A["wait"] += wait; A["wait, right"] += wait and not bad; A["sure, off"] += bad and not wait
    if s: A["settled max"] = max(A["settled max"], abs(e))
    if bad and not wait: print("  NOTE RULE sure but off:", h, a, f"{e:+.2f}", "settled" if s else "plain", f"room {room:+.2f} score {b['obj'] - w['obj']:+.2f} quick {b['pi']} whole {w['pi']}")
    if p is None: continue
    more.add(h); two = still(p, t); c = b if two else p; e, s, room, bad = off(c, w); wait = two and split(b)
    B["asks"] += 1; B["second descent"] += two; B["wait"] += wait; B["wait, right"] += wait and not bad; B["sure, off"] += bad and not wait
    B["time"] += c["pi"]; B["time best"] += b["pi"]; B["time whole"] += w["pi"]; B["to stand"] += c["pi"] + wait * w["pi"]
    if bad and not wait: print("  STAGED sure but off:", h, a, f"{e:+.2f}", "settled" if s else "plain", f"room {room:+.2f} score {c['obj'] - w['obj']:+.2f} quick {c['pi']} whole {w['pi']}")
print("note rule", len(kinds), dict(A)); print("staged", len(more), {k: round(v, 1) for k, v in B.items()})
for (h, a, k), b in rows.items():
    if a == "same" and k == "cont+best":
        t = rows[(h, "same", "today")]
        print(f"NULL {h:36s} score {b['obj'] - t['obj']:+.3f} settled {b['settled'] - t['settled']:+.2f} plain {b['cost'] - t['cost']:+.2f} room {b['coldest'] - t['coldest']:+.2f} still {still(b, t)} split {split(b)} {b['pi']}")
