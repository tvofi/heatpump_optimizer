"""compare.py base.jsonl head.jsonl"""
import sys, json
from collections import defaultdict
load = lambda p: {r["id"]: r for r in map(json.loads, open(p))}
a, b = load(sys.argv[1]), load(sys.argv[2])
def md(x, y, *keys):
    best = 0.0
    for k in keys:
        u, v = x["arrays"].get(k, []), y["arrays"].get(k, [])
        if len(u) != len(v): return float("inf")
        best = max([best] + [abs(p - q) for p, q in zip(u, v)])
    return best
ROOM = ("room_temp_trajectory", "upper_temp_trajectory", "lower_temp_trajectory")
rows, errs = [], []
for i in sorted(set(a) | set(b), key=str):
    x, y = a.get(i), b.get(i)
    if x is None or y is None or "error" in x or "error" in y:
        errs.append((i, "missing" if x is None else x.get("error", "ok"), "missing" if y is None else y.get("error", "ok"))); continue
    zk = tuple(k for k in set(x["arrays"]) | set(y["arrays"]) if k.startswith("zone:"))
    diffk = sorted(k for k in set(x["sha"]) | set(y["sha"]) if x["sha"].get(k) != y["sha"].get(k))
    same = not diffk and x["cost"] == y["cost"]
    dc = 100 * (y["cost"] - x["cost"]) / abs(x["cost"]) if x["cost"] else (0.0 if y["cost"] == 0 else float("inf"))
    rows.append(dict(id=i, same=same, space=md(x, y, "power_schedule"), dhw=md(x, y, "dhw_power_schedule"),
                     room=md(x, y, *ROOM, *zk), tank=md(x, y, "dhw_temp_trajectory"), cost=dc, diffk=diffk,
                     status=(x["status"], y["status"]), axes=x["axes"], secs=(x["secs"], y["secs"])))
diff = sorted((r for r in rows if not r["same"]), key=lambda r: (-abs(r["cost"]), -r["space"], -r["dhw"]))
print(f"compared={len(rows)} identical={len(rows)-len(diff)} differing={len(diff)} errors={len(errs)}")
print("errors:", errs)
print("status mismatch:", [(r["id"], r["status"]) for r in rows if r["status"][0] != r["status"][1]])
print("secs total base/head:", round(sum(r["secs"][0] for r in rows)), round(sum(r["secs"][1] for r in rows)))
print("id | space kW | dhw kW | room C | tank C | cost % | hw valve zones wood layout dhwL/bufL emitter | differing arrays")
for r in diff[:40]:
    x = r["axes"]
    print(f"{r['id']} | {r['space']:.3g} | {r['dhw']:.3g} | {r['room']:.3g} | {r['tank']:.3g} | {r['cost']:+.3g} | "
          f"{x['hot_water']} {x['valve']} {x['zones']} {int(x['wood_tank'])} {x['layout']} {x['dhw_vol']:g}/{x['buffer_vol']:g} {x['emitter']} | {','.join(k.replace('_trajectory','').replace('_schedule','') for k in r['diffk']) or 'cost only'}")
for ax in ("hot_water", "valve", "zones", "wood_tank", "layout", "emitter", "dhw_vol", "buffer_vol"):
    t = defaultdict(lambda: [0, 0])
    for r in rows:
        t[r["axes"][ax]][0] += not r["same"]; t[r["axes"][ax]][1] += 1
    print(f"{ax}: " + ", ".join(f"{k}={d}/{n}" for k, (d, n) in sorted(t.items(), key=str)))
