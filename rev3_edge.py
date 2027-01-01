"""Round 3: a zone-group record whose excess is 0 over a weight, negative, or tiny. argv: <record prefix of rev3_groups.py save>; cwd = a tree."""
import json, sys, warnings
sys.argv, pre = [sys.argv[0], "x", "none"], sys.argv[1]
warnings.simplefilter("ignore")
import rev3_groups as r
p = r.H; i = list(r.CASES).index("days only, water 30"); rec, _ = json.load(open(f"{pre}.{i}.1.0.100"))
for what, s, w in (("as written", 0.0, 0.0), ("0 over a weight", 0.0, 5.0), ("negative", -5.0, 1.0), ("0.01 K", 0.01, 1.0)):
    lr = r.el.EmitterLearner()
    try: lr.load({**rec, "excess_sum": s, "excess_weight": w}, p, None, metered=True); print(what, [round(float(x), 4) for x in lr.scales], lr.zone_counts, lr.reason)
    except Exception as e: print(what, type(e).__name__, e)
