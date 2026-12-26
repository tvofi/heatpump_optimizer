"""table.py HOUSES.jsonl [PLANT.jsonl]: one line per store and interval, today beside each share; the hot-water miss of the first 12 hours, and after them."""
import collections, json, sys
R = [json.loads(l) for l in open(sys.argv[1])]
print("HOUSES, 24 h lived first, 48 h counted. arm: missed kWh first 12 h + after | even | rooms K h under | starts | hours with a miss over 0.005")
g = collections.defaultdict(list)
for r in R: g[r["every"], r["house"]].append(r)
for (e, h), rs in sorted(g.items()):
    print("%3d min %s (needs %.1f kWh)" % (e, h, rs[0]["need_kwh"]))
    for r in sorted(rs, key=lambda r: (r["arm"] != "top", r["arm"], r["seed"])):
        print("    %-10s %.2f + %.2f | %6.1f | %5.2f | %2d | began %s/%s | set %s share %s | %s" % (
            r["arm"].replace("top", "today").replace("r3one@", "share ").split("/")[0] + ("~%d" % r["seed"] if r["seed"] else ""), r["short_kwh"] - r["late_short"], r["late_short"], r["even"], r["under"], r["starts"],
            r["began"]["top"], r["began"]["low"], r["written"], r["share_read"], " ".join("%d:%.2f" % (i, v) for i, v in enumerate(r["by_hour"]) if v > .005)))
if len(sys.argv) > 2:
    P = [json.loads(l) for l in open(sys.argv[2])]
    print("SECOND PLANT, 24 h lived first, 24 h counted")
    g = collections.defaultdict(list)
    for r in P: g[r["every"] * 15, r["plant"], r["setup"]].append(r)
    for (e, p, s), rs in sorted(g.items()):
        print("%3d min %s store, %s, %s, wood tank modelled: %s" % (e, p, s, rs[0]["layout"], rs[0]["wood"]))
        for r in sorted(rs, key=lambda r: (r["arm"] != "today1", r["arm"])):
            print("    %-10s missed %.2f of %.1f | rooms %5.2f | net %7.2f | starts %d | share %s | %s | %s" % (r["arm"].replace("today1", "today").replace("r3xone@", "share ").replace("r3one", "share 0"), r["miss"], r["need"], r["room_low"], r["net"], r["starts"], r["share"], r["fingerprint"], " ".join("%d:%.2f" % (i, v) for i, v in enumerate(r["by_hour"]) if v > .005)))
    f = collections.Counter(r["fingerprint"] for r in P if r["every"] == 2)
    print("settings read, distinct:", len(f), "of", sum(f.values()), "rows (a store given two plants repeats its own)")
