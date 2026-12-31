"""How far a flat script really divides: a lane pays the union of its blocks and of every block they need first.

    python3 pack.py REPO        (reads tests/case_closures.json: seconds and needs per block)

Greedy: heaviest closure first, into the lane whose union grows to the least; k lanes; also what holds the rest together."""
import json, sys, collections
d = json.load(open(sys.argv[1] + "/tests/case_closures.json"))
for s, e in d["scripts"].items():
    sp = e["spans"]; names = list(sp)
    fix = lambda x: names[x] if isinstance(x, int) else x
    nd = {n: {fix(x) for x in v.get("needs", []) if isinstance(x, int) or x in sp} for n, v in sp.items()}
    sec = {n: v["seconds"] + 0.01 for n, v in sp.items()}
    def clo(n, nd=nd):
        seen, st = {n}, [n]
        while st:
            for x in nd.get(st.pop(), ()):
                if x not in seen: seen.add(x); st.append(x)
        return seen
    C = {n: clo(n) for n in names}; W = lambda S: sum(sec[x] for x in S); tot = W(names)
    if tot < 100: continue
    out = []
    for k in (1, 2, 3, 4, 6, 8):
        L = [set() for _ in range(k)]
        for n in sorted(names, key=lambda n: -W(C[n])):
            if any(n in l for l in L): continue      # it already ran as another block's producer: once is enough
            b = min(L, key=lambda l: W(l | C[n])); b |= C[n]
        out.append((k, round(max(map(W, L))), round(sum(map(W, L)))))
    print(s, "total %.0f s; lanes: longest lane s / summed s" % tot, out)
    # which producers are pulled in most, by seconds they add
    pull = collections.Counter()
    for n in names:
        for m in C[n] - {n}: pull[m] += 1
    top = sorted(pull, key=lambda m: -pull[m] * sec[m])[:6]
    print("   producers that hold it together:", [(m[:44], pull[m], round(sec[m])) for m in top])
    h = max(sec, key=sec.get); print("   longest block", h[:50], round(sec[h]), "needs", len(C[h]) - 1, "more:", round(W(C[h]) - sec[h]), "s")
