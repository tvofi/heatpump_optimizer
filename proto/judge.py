"""The rows tally.py calls worse, solved again: python3 proto/judge.py list FILES > cases.json ; loop.py ... cases.json ;
python3 proto/judge.py FILES. Four solves a side (the price moved by a millionth). Worse: the best with the feature is over the worst without it."""
import sys, json, collections
D = collections.defaultdict(lambda: collections.defaultdict(list)); listing = sys.argv[1] == "list"
for f in sys.argv[2 if listing else 1:]:
    for l in open(f):
        d = json.loads(l)
        if "error" not in d: D[d["row"], d["tank"], d["four"]][{"null": "today"}.get(d["rule"], d["rule"].split("@")[0])].append(d)
if listing:
    out = []
    for k, v in D.items():
        a = [x["number"] for x in v["today"] if x["rule"] == "today"][0]
        if any(x["number"] > a + max(0.02, 0.001 * abs(a)) or x["missed"] > v["today"][0]["missed"] + 0.05 for r in ("stop", "hold", "part1", "rail", "told") for x in v.get(r, [])): out.append(list(k))
    print(json.dumps(out)); sys.exit()
for rule in ("stop", "hold", "part1", "rail", "told"):
    c = collections.Counter()
    for k, v in sorted(D.items()):
        a, b = [x["number"] for x in v["today"]], [x["number"] for x in v.get(rule, [])]
        if len(b) < 2: continue
        tol = max(0.02, 0.001 * abs(sorted(a)[len(a) // 2])); water = min(x["missed"] for x in v[rule]) > max(x["missed"] for x in v["today"]) + 0.05
        med = lambda z: (sorted(z)[(len(z) - 1) // 2] + sorted(z)[len(z) // 2]) / 2
        w = "WORSE" if min(b) > max(a) + tol else "leans worse" if med(b) > med(a) + tol else "better" if max(b) < min(a) - tol else "not worse"; c[w] += 1; c["HOT WATER MISSED MORE"] += water
        if w in ("WORSE", "leans worse") or water: print(f"  {rule} {w}{' HOT WATER' if water else ''}: {k[0][:90]} tank {k[1]:.0f} {'4' if k[2] else '3'}-way today {min(a):.2f}..{max(a):.2f} with {min(b):.2f}..{max(b):.2f}")
    print(rule, "cases solved again:", dict(c))
