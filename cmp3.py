"""cmp3.py <tag> <tree>...: the same seeded houses in several trees: writes for the other duty, minutes they stand, own duty at another Hz."""
import glob, json, sys
from collections import defaultdict
S = {"Heating": "space", "DHW (Hot Water)": "dhw"}
books = lambda s, w: "space" if s > 0.5 and not w > 0.5 else "dhw" if w > 0.5 and not s > 0.5 else None
tag, trees = sys.argv[1], sys.argv[2:]
D = {t: {h["seed"]: h for f in sorted(glob.glob(f"out/mix/{t}-{tag}-*.json")) for h in json.load(open(f))} for t in trees}
tab = defaultdict(lambda: defaultdict(lambda: [0] * 6))
worse = []
for seed in D[trees[0]]:
    got = {}
    for t in trees:
        h = D[t][seed]
        if h["err"]:
            print("ERR", t, seed, h["err"][-300:])
            continue
        r = h["rows"]
        ctl = h["house"]["duty"] == "control" and h["house"]["freq"] == "control"
        w = [x for x in h["freqs"] if ctl and books(r[x[0]][3], r[x[0]][4]) and S.get(x[2]) and books(r[x[0]][3], r[x[0]][4]) != S[x[2]]]
        other = [x for x in r if ctl and books(x[3], x[4]) and S.get(x[1]) and S[x[1]] != books(x[3], x[4])]
        own = [x for x in r if ctl and books(x[3], x[4]) and S.get(x[1]) == books(x[3], x[4])]
        hz = lambda x: min(max(20.0 * (x[3] + x[4]), 20), 120)
        stand = sum(abs(x[2] - hz(x)) < 1 for x in other)
        lack = sum(abs(x[2] - hz(x)) >= 1 for x in own)
        got[t] = (len(w), stand, lack, len(h["calls"]))
        c = tab[h["house"]["pump"]][t]
        for i, v in enumerate((1, len(w), stand, lack, len(h["calls"]), len(h["freqs"]))):
            c[i] += v
    b, n = got[trees[0]], got[trees[-1]]
    if n[0] > b[0] or n[1] > b[1] or n[2] > b[2]:
        worse.append((seed, D[trees[0]][seed]["house"]["pump"], {t: got[t] for t in trees}))
print("pump, tree: houses, writes for the other duty, minutes they stand, own duty at another Hz, mode calls, frequency writes")
for p in tab:
    for t in trees:
        print(f"{p:8s} {t:6s}", tab[p][t])
print(len(worse), f"houses where {trees[-1]} is above {trees[0]} in writes, standing minutes or own-duty minutes:", worse[:12])
a, b = trees[-2], trees[-1]
strip = lambda h: [[x[0], x[1], x[2], x[3].split("timestamp")[0]] for x in h["writes"]]
free = lambda h: [x for x in strip(h) if "number.freq" not in x[3]]
same = [s for s in D[a] if strip(D[a][s]) == strip(D[b][s]) and [x[:8] for x in D[a][s]["rows"]] == [x[:8] for x in D[b][s]["rows"]]]
print(f"{a} against {b}: {len(same)} of {len(D[a])} houses the same in every write and reading;",
      sum(free(D[a][s]) == free(D[b][s]) for s in D[a]), "the same in every write but the frequency's")
for s in [s for s in D[a] if s not in same][:int(8)]:
    d = [(x[:8], y[:8]) for x, y in zip(D[a][s]["rows"], D[b][s]["rows"]) if x[:8] != y[:8]][:2]
    o = [x for x in free(D[a][s]) if x not in free(D[b][s])][:2], [x for x in free(D[b][s]) if x not in free(D[a][s])][:2]
    print("  ", s, D[a][s]["house"]["pump"], D[a][s]["house"]["first"], "frost", D[a][s]["house"]["frost"], d, o, D[a][s]["freqs"][:6], D[b][s]["freqs"][:6])
