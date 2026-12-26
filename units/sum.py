"""sum.py OUT K...: per unit how many plans differ from money as it is, and by how much, houses with a combi store apart"""
import json, sys
O, KS = sys.argv[1], sys.argv[2:]
def load(t):
    return {r["row"]: r for k in KS for r in map(json.loads, open(f"{O}/{t}-{k}.jsonl"))}
def combi(r):
    return r["row"][0] != "X"
for base, tags in (("u-1", ("null", "one-64", "u-64", "one-10", "u-0.1", "u-10", "u-100")), ("m-1", ("m-64", "m-10"))):
    a = load(base)
    for t in tags:
        b = load(t)
        for name, want in (("T I S rows", True), ("X rows", False)):
            ks = [k for k in a if k in b and combi(a[k]) is want]
            moved = [k for k in ks if a[k]["plan"] != b[k]["plan"]]
            tot = lambda r, f: sum(r[k][f] or 0.0 for k in ks)
            print(f"{t:7} {name:10} rows {len(ks)} other plan {len(moved)}", *(f"{f} {tot(a, f):.2f}->{tot(b, f):.2f}" for f in ("missed", "over", "under", "bill", "cpu")),
                  "largest bill moves", [(k, a[k]["bill"], b[k]["bill"]) for k in sorted(moved, key=lambda k: -abs(a[k]["bill"] - b[k]["bill"]))[:5]])
