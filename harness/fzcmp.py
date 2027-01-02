"""fzcmp.py A B: random houses on two trees. Where commands differ, was the step planned for both duties at an earlier minute and for one now?"""
import json, sys
a, b = (json.load(open(f"{t}.json")) for t in sys.argv[1:3])
keys = [k for k in a if "err" not in a[k] and "err" not in b[k]]
print("runs", len(keys), "errors", sum("err" in r for d in (a, b) for r in d.values()))


def left_both(rows, m):
    """Whether the quarter of minute ``m`` was planned both earlier and is planned one duty at ``m``."""
    return rows[m][1] != "b" and any(rows[j][1] == "b" for j in range(m - m % 15, m))


replanned = [k for k in keys if any(left_both(a[k]["rows"], m) for m in range(len(a[k]["rows"])))]
diff = [k for k in keys if a[k]["writes"] != b[k]["writes"]]
first = {}
for k in diff:
    w = [x["writes"] for x in (a[k], b[k])]
    i = next((i for i, (x, y) in enumerate(zip(*w)) if x != y), min(map(len, w)))
    first[k] = min(x[i][0] for x in w if i < len(x))
odd = [k for k in diff if not left_both(a[k]["rows"], first[k])]
print("runs with a both step re-planned to one duty inside it:", len(replanned), "| different commands:", len(diff), "| different without such a step:", len(odd), odd[:5])


def runs(R, what):
    v = [None, *(x[4] for x in R["rows"])]
    return sum(y == what != x for x, y in zip(v, v[1:]))


def short(R, least):
    n, out, v = 0, 0, [x[2] for x in R["rows"]]
    for x, y in zip(v, v[1:]):
        n += 1
        if x != y:
            out += x == "dhw" and y == "heat" and n < least
            n = 0
    return out


for name, D in zip(sys.argv[1:3], (a, b)):
    print(name, "| over the", len(diff), "different runs: compressor starts", sum(runs(D[k], "h") + runs(D[k], "d") for k in diff), "mode writes", sum(w[1].endswith("pump_mode") for k in diff for w in D[k]["writes"]),
          "| minutes in Heating in a hot-water step outside the hold", sum(x[1] == "d" and x[2] == "heat" and not x[5] for k in diff for x in D[k]["rows"]),
          "| lowest tank, mean", round(sum(min(x[8] for x in D[k]["rows"]) for k in diff) / max(1, len(diff)), 3),
          "| hot water left for heating before its shortest run, all runs", sum(short(D[k], 10 if D[k]["legs"][1] is None else D[k]["legs"][1]) for k in keys))
