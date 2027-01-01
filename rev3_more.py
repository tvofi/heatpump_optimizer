"""Round 3. 1: store windows at other water temperatures, whose mean excess the load must use. 2: (head) a negative excess through a coordinator. argv: <record prefix> save|load"""
import json, sys
pre, mode = sys.argv[1:3]; sys.argv = [sys.argv[0], pre, mode]
import rev3_groups as r
from rev3_groups import el, em
r.CASES = {f"store windows, water {c}": (r.H, [(r.flat(c), c + 3, c + 10, False, n, None)]) for c, n in ((25, 50), (40, 50), (50, 50))}
r.CASES |= {f"days and windows, water {c}": (r.H, [(r.flat(c), c + 3, c + 10, False, 50, None), (r.flat(c), c + 2, c + 2, True, None, 1)]) for c in (40, 50)}
for k, case in enumerate(r.CASES):
    p = r.H; f = f"{pre}.more{k}"; lr = el.EmitterLearner(); ua, _ = r.run(case, 0.5, 50, lr); g = lambda l: sum(r.model(l, p)) / sum(ua)
    if mode == "save": json.dump(lr.as_dict(), open(f, "w")); print(case, lr.count, lr.zone_counts, f"v12.0.0 {g(lr):.3f}"); continue
    l2 = el.EmitterLearner(); l2.load(json.load(open(f)), p, None, metered=True); print(case, lr.count, lr.zone_counts, f"updated {g(l2):.3f} fresh {g(lr):.3f}")
if mode == "save":
    i = 1; rec, _ = json.load(open(f"{pre}.{i}.1.0.100")); rec |= {"excess_sum": -5.0, "excess_weight": 1.0}; json.dump(rec, open(pre + ".neg", "w"))
