"""stepsum.py OUT_DIR: per row, the mean of the four draws of each tree and form."""
import glob, json, sys
from collections import defaultdict
got = defaultdict(dict)
order = []
for p in sorted(glob.glob(sys.argv[1] + "/*.jsonl")):
    for l in open(p):
        d = json.loads(l)
        key = f'{d["label"]}:{d["form"]}'
        if key not in order:
            order.append(key)
        if "space" not in d:
            got[d["row"]].setdefault(key, []).append(None)
            print("NOT SOLVED", key, d["row"], d["variant"], d["status"])
            continue
        st, zones = d["dhw"][1:], [z for z in (d["room"], d["upper"], d["lower"]) if len(z)]
        p_ = [a + b for a, b in zip(d["space"], d["hot"] or [0] * len(d["space"]))]
        on = [q > 0.05 for q in p_]
        got[d["row"]].setdefault(key, []).append((
            d["bill"], sum(max(0, n - t) for n, t in zip(d["need"], st)) / 4,
            sum(max(0, x - d["max"]) for z in zones for x in z[1:]) / 4,
            sum(max(0, f + 0.5 - x) for z in zones for x, f in zip(z[1:], d["floor"])) / 4,
            sum(b and not a for a, b in zip([False] + on, on)), sum(p_) / 4, st[-1] if st else 0.0, d["cpu"]))
print("row | tree:form | bill  missed hot water K*h  over max K*h  under min K*h  starts  kWh  store end C  solve s | worst over, worst missed")
for row, t in got.items():
    print("\n" + row)
    for key in order:
        x = [v for v in t.get(key, []) if v]
        if x:
            m = [sum(c) / len(x) for c in zip(*x)]
            print(f"  {key:22s} {m[0]:7.1f} {m[1]:7.1f} {m[2]:7.2f} {m[3]:7.2f} {m[4]:5.1f} {m[5]:6.1f} {m[6]:6.1f} {m[7]:6.1f} | {max(v[2] for v in x):.2f} {max(v[1] for v in x):.1f}  n={len(x)}")
