"""look.py <tag>: what differs between the two last trees beyond the order inside a minute, and the writes and standing minutes left."""
import glob, json, re, sys
S = {"Heating": "space", "DHW (Hot Water)": "dhw"}
books = lambda s, w: "space" if s > 0.5 and not w > 0.5 else "dhw" if w > 0.5 and not s > 0.5 else None
tag = sys.argv[1]
D = {t: {h["seed"]: h for f in sorted(glob.glob(f"out/mix/{t}-{tag}-*.json")) for h in json.load(open(f))} for t in ("v12", "old38", "new")}
cut = lambda x: [x[0], x[1], x[2], re.sub(r'\\"timestamp\\": \\"([0-9T:-]{16})[^"]*\\"', "T", x[3])]
key = lambda h: sorted(map(cut, h["writes"]))
n = 0
for s, o in D["old38"].items():
    w = D["new"][s]
    rows = [(x[:8], y[:8]) for x, y in zip(o["rows"], w["rows"]) if x[:8] != y[:8]]
    a, b = key(o), key(w)
    free = lambda k: [x for x in k if "number.freq" not in x[3]]
    if tag == "takes" and a == b and not rows:
        n += 1
    elif tag == "takes" or free(a) != free(b):
        print(s, o["house"]["pump"], o["house"]["first"], "only old", [x for x in a if x not in b][:3], "only new", [x for x in b if x not in a][:3], rows[:2])
    for t in ("new",):
        h = D[t][s]
        if h["house"]["duty"] != "control" or h["house"]["freq"] != "control":
            continue
        r = h["rows"]
        for x in h["freqs"]:
            if books(*r[x[0]][3:5]) and S.get(x[2]) and books(*r[x[0]][3:5]) != S[x[2]]:
                print("   WRONG", t, s, h["house"]["pump"], h["house"]["events"], x, r[x[0] - 1], r[x[0]])
        v = D["v12"][s]["rows"]
        st = lambda R: [x[0] for x in R if books(*x[3:5]) and S.get(x[1]) and S[x[1]] != books(*x[3:5]) and abs(x[2] - min(max(20 * (x[3] + x[4]), 20), 120)) < 1]
        if tag != "takes" and len(st(r)) > len(st(v)):
            m = st(r)[0]
            print("   STAND", s, h["house"]["pump"], st(r), "v12", st(v), [x for x in h["freqs"] if m - 40 < x[0] <= m], [[x[0], x[1][:3], *x[2:6]] for x in r if m - 3 < x[0] < m + 2])
print("the same but for the order inside a minute:", n)
