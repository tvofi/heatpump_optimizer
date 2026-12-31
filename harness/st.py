"""Reviewer's own: the 55 stress scenarios solved in <tree>, every result field kept to the bit. st.py <tree> <out> <shard> <shards>"""
import os, sys, pickle, dataclasses, re
tree, out, shard, shards = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); sys.argv = sys.argv[:1]
sys.path[:0] = [f"{tree}/tests/hastub", f"{tree}/tests", f"{tree}/custom_components"]
src = open(os.path.expanduser("~/plans.py")).read(); ns = {}
exec("import dataclasses, numpy as np\n" + src[src.index("def flat("):src.index("rows = {}")], ns)
import numpy as np, stress
from heatpump_optimizer import dhw_charges as dc
seen = {"holds": 0, "searches": 0, "moved": 0, "placed": 0, "steps": 0}; H, S = dc.hold_to_the_hour, dc._hold_hour
def hold(plan, *a, **k):
    got = H(plan, *a, **k); seen["holds"] += 1; seen["moved"] += int(not np.array_equal(got, plan)); seen["placed"] += int(np.sum((got > 0) & (plan <= 0))); return got
def search(*a, **k): seen["searches"] += 1; return S(*a, **k)
dc.hold_to_the_hour, dc._hold_hour = hold, search
rows = {}; tagkeys = ("store", "zones", "two", "groups", "one_store", "coil", "humid", "outlet", "partload", "off", "ext", "minutes", "shape")
for i, combo in enumerate(stress.sweep_combinations()):
    if i % shards != shard: continue
    combo = dict(combo); label = combo.pop("label"); seen.update(dict.fromkeys(seen, 0))
    res = stress.build_case(**combo)["result"]
    rows[label] = dict(tag=dict.fromkeys(tagkeys, "stress"), got={f.name: ns["flat"](getattr(res, f.name)) for f in dataclasses.fields(res) if f.name != "solve_time_ms"}, dhw=float(np.sum(res.dhw_power_schedule)), reach=dict(seen))
pickle.dump(rows, open(out, "wb")); print("scenarios", len(rows))
