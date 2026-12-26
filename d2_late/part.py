"""part.py TREE TAG GROUPS VARIANTS: rows.py with, from the environment, KEYS (only these rows), NTH, DIV (every amount of money in the solve
divided by it), DEAR (the dearest price of the day, zero, or a price below 0 for every step), COLD (a start costs 1.0 and the rooms begin
0.1 K over their minimum). Each row also says whether a second valve plan was made and whether it won, the heat bought and the end store."""
import os
J = os.path.dirname(os.path.abspath(__file__)) + "/"
PART_KEYS = [k for k in os.environ.get("KEYS", "").split(",") if k]
PART_DIV, PART_DEAR, PART_COLD = float(os.environ.get("DIV", "1")), os.environ.get("DEAR"), os.environ.get("COLD")
PART_NTH = [int(x) for x in os.environ.get("NTH", "").split("/") if x]  # K/N: every N-th entry of rows.json from the K-th
src = open(J + "rows.py").read()
HOOK = '''
_problem, PART_HOLD = problem, {"made": 0, "won": 0, "due": False}
PART_MONEY = ("comfort_weight", "cycling_cost", "peak_price_per_kw", "pv_export_price")


def problem(kind, w):
    params, cfg, state, px, *rest = _problem(kind, w)
    if PART_DEAR is not None:
        px = px * 0.0 + min(float(PART_DEAR), 0.0) if float(PART_DEAR) <= 0.0 else px * float(PART_DEAR) / float(np.max(np.abs(px)))
    if PART_COLD:
        cfg = dataclasses.replace(cfg, cycling_cost=1.0)
        low = float(cfg.min_temp) + 0.1
        state = dataclasses.replace(state, room_temperature=low, upper_floor_temperature=low, lower_floor_temperature=low)
    if PART_DIV != 1.0:
        cfg = dataclasses.replace(cfg, **{k: getattr(cfg, k) / PART_DIV for k in PART_MONEY if isinstance(getattr(cfg, k, None), (int, float))})
    PART_HOLD.update(made=0, won=0, due=False)
    return (params, cfg, state, px / PART_DIV, *rest)


_derive, _better = O.HeatPumpOptimizer._derive_hold_schedule, O._better_objective


def derive(self, *a, **k):
    got = _derive(self, *a, **k)
    PART_HOLD["due"] = got is not None
    PART_HOLD["made"] += got is not None
    return got


def better(a, b, *more, **k):
    got = _better(a, b, *more, **k)
    if PART_HOLD["due"]:
        PART_HOLD["won"] += got is b
        PART_HOLD["due"] = False
    return got


O.HeatPumpOptimizer._derive_hold_schedule, O._better_objective = derive, better
'''
at = src.index("\ndef group(")
src = src[:at] + HOOK + src[at:]


def put(old, new):
    global src
    assert src.count(old) == 1, old
    src = src.replace(old, new)


put("        for v in range(variants):\n", "        if PART_KEYS and key not in PART_KEYS or PART_NTH and i % PART_NTH[1] != PART_NTH[0]:\n            continue\n        for v in range(variants):\n")
PART_LAST = "            print(json.dumps(r), file=f, flush=True)"
put(PART_LAST, '''            r.update(bill=round(r["bill"] * PART_DIV, 3), price=round(r["price"] * PART_DIV, 3), made=PART_HOLD["made"], won=PART_HOLD["won"], kwh=round(float(np.sum(s + hot)) / 4, 2),
                     heat=round(float(np.sum(s)) / 4, 2), end=round(float(d["dhw"][-1]), 1) if len(d["dhw"]) else None, rooms=[round(float(x[-1]), 2) for x in rooms], div=PART_DIV, dear=PART_DEAR)
''' + PART_LAST)
exec(compile(src, J + "rows.py", "exec"))
