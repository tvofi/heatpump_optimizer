"""What 32 hours of plans around a due disinfection cycle cost, one number per house: bill, comfort and end heat.

cost.py live SIDE TREE HOUSES.json OUT.jsonl K/N   each house lived for the whole 32 h, planned again every half hour, by TREE; four
                                                   times, at prices that differ by a millionth (the null)
cost.py price PLANT TREE HOUSES.json OUT.jsonl LIVES...   every life walked in ONE go through TREE's thermal model and priced with TREE's
                                                   own objective over those 32 h, on the same weather, draws and start
cost.py table PRICED...                            the verdict per house

The plant has the cycle due, as the house did; the PRICE of missed hot water is taken against the need without it: a store that came
nearer to a cycle it never completed gets nothing for that. NUMBER = the objective: bill, comfort in the rooms, starts and end
heat at the program's own weights. Hot water short is never bought with money, so it stands beside the number, in K*h (water) and at the
program's own price for it (miss): a main that leaves the house short is no measure of the price.
The cycle is a hard row of its own (cycle.py); a life that completes it here says so, and its clock starts again. PLANS (64) shortens a trial.
"""
import dataclasses
import json
import os
import sys
from datetime import timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
MODE, ARGS = sys.argv[1], sys.argv[2:]  # solve.py, run below, sets names of its own
PLANS = int(os.environ.get("PLANS", "64"))
ENDS = {"room": "room_temperature", "slab": "slab_temperature", "upper": "upper_floor_temperature", "lower": "lower_floor_temperature",
        "buffer": "buffer_tank_temperature", "wood": "wood_tank_temperature", "dhw": "dhw_temperature"}
if MODE in ("live", "price"):
    side, tree, houses, out, *more = ARGS
    tree, houses, out = (os.path.abspath(p) for p in (tree, houses, out))
    more = more if MODE == "live" else [os.path.abspath(p) for p in more]
    home = next(p for p in (HERE + "/../d12_no_worse", HERE + "/../d12") if os.path.exists(p + "/rule.py"))
    sys.path.insert(0, os.path.abspath(home))
    src = open(home + "/solve.py").read()
    sys.argv = ["solve.py", "run", tree]
    os.chdir(tree)
    sys.path[:0] = [tree + "/tests"]
    exec(src[:src.index('if what == "rows":')].replace("ROWS_IN = os.path.abspath(tree)", 'ROWS_IN = ""').replace("os.chdir(tree if", 'os.chdir("." if').replace("del WALKS[:-400]", "del WALKS[:-8000]"))
    HOUSES = [(n, w) for _k, n, w in json.load(open(houses))]
    warnings.simplefilter("ignore")

if MODE == "live":

    def first_heat(d):
        """The space heat of the plan's first two steps, from a walk that gives the plan's own first half hour: the published walk is not always
        kept whole by the head, and only these two steps are lived."""
        best = 9e9
        for name, _model, call, out in reversed(WALKS):
            if name != "simulate_trajectory_with_dhw":
                continue
            miss = max([float(np.max(np.abs(np.asarray(out[i], dtype=float)[:3] - np.array(d[k][:3])))) for i, k in ((0, "room"), (1, "slab"), (2, "upper"), (3, "lower"), (4, "dhw"))
                        if out[i] is not None and d[k]] + [float(np.max(np.abs(np.asarray(call["dhw_power_schedule"], dtype=float)[:2] - np.array(d["hot"][:2]))))])
            best = min(best, miss)
            if miss < 1e-5:
                return [round(float(v), 7) for v in np.asarray(call["space_power_schedule"], dtype=float)[:2]]
        raise LookupError(f"no walk gives the plan's first half hour: {len(WALKS)} walks, nearest {best:.4g}")

    def live(w, variant):
        params, cfg, state, px, *series = problem("extra", w)
        goal, store, got, since, held = float(params.dhw_legionella_temp), [state.dhw_temperature], {}, 160.0, None
        for k in range(PLANS):
            turn = lambda x: np.roll(x, -2 * k)
            d = solve("extra", w, variant, (params, cfg, state, turn(px), *map(turn, series)), START + timedelta(minutes=30 * k))
            if d["status"].startswith("failed"):
                return {"error": d["status"]}
            if not d["heat"]:
                d["heat"], got["found"] = first_heat(d), got.get("found", 0) + 1
            d = delivered(d, 2)  # a step gives at most the pump's maximum, and nobody pays for more
            got["over"] = got.get("over", 0.0) + d["beyond_lived"]
            for key in ("space", "hot", "heat", "valve"):
                got.setdefault(key, []).append(d[key][:2])
            got.setdefault("cpu", []).append(d["cpu"])
            store += d["dhw"][1:3]
            since += 0.5
            if held is None and len(store) > 2 and any(min(store[i - 2:i + 1]) >= goal - 0.5 for i in range(max(2, len(store) - 2), len(store))):
                held, since = 160.0 + (k + 1) / 2, 0.5
            state = dataclasses.replace(state, **{name: d[key][2] for key, name in ENDS.items() if d[key]},
                                        dhw_hours_since_legionella=since, outdoor_temperature=float(turn(series[0])[2]))
        flat = lambda key: [v for pair in got[key] for v in pair]
        return {"space": flat("space"), "hot": flat("hot"), "heat": flat("heat"), "valve": flat("valve"), "held_at_h": held, "over_the_pump_kwh": round(got["over"], 2), "found": got.get("found", 0), "cpu": round(sum(got["cpu"]), 1),
                "store": [round(t, 2) for t in store]}

    part, of = map(int, more[0].split("/"))
    with open(out, "w") as f:
        for name, variant in [(n, v) for v in range(4) for n, _ in HOUSES][part::of]:
            try:
                d = live(dict(HOUSES)[name], variant)
            except Exception as err:  # noqa: BLE001 -- a house that fails is a row
                d = {"error": f"{type(err).__name__}: {err}"[:200]}
            print(json.dumps({"row": name, "variant": variant, "by": side, **d}), file=f, flush=True)
elif MODE == "price":
    O.HeatPumpOptimizer._solve_objectives = objectives
    O.HeatPumpOptimizer._terminal_cost = capped(O.HeatPumpOptimizer._terminal_cost)  # heat above the user's limit earns nothing here either
    noted("simulate_trajectory", ("initial_state", "power_schedule", "weather"))
    noted("simulate_trajectory_with_dhw", ("initial_state", "space_power_schedule", "dhw_power_schedule", "weather"))
    day = problem
    n = 2 * PLANS

    from heatpump_optimizer import dhw_planner

    def problem(kind, w):  # the same day, and the first hours of it once more, as `live` turns it
        params, cfg, state, *series = day(kind, w)
        return params, dataclasses.replace(cfg, horizon_hours=PLANS // 2), state, *(np.concatenate([x, x])[:n] for x in series)

    lives = {}
    for p in more:
        for d in map(json.loads, open(p)):
            lives.setdefault(d["row"], []).append(d)
    with open(out, "w") as f:
        for row, ds in lives.items():
            CALLS.clear()
            w = dict(HOUSES)[row]
            need = np.array(solve("extra", {**w, "config": {**w["config"], "dhw_legionella_enabled": False}, "add": {"hours": 20.0}}, 0)["need"])
            CALLS.clear()
            yard = solve("extra", w, 0)
            name, model, call, opt, h = CALLS[0]
            print(row, "| walk arguments:", sorted(k for k, v in call.items() if v is not None), file=sys.stderr)
            for d in ds:
                got = {k: d.get(k) for k in ("row", "variant", "by", "held_at_h", "over_the_pump_kwh", "found", "cpu", "error") if d.get(k) is not None}
                if "error" not in d:
                    space, hot, heat = (np.array(d[k], dtype=float) for k in ("space", "hot", "heat"))
                    if len(heat) != n or len(space) != n or len(d["valve"]) not in (0, n):
                        got["error"] = f"{len(space)} steps of power, {len(heat)} of heat, {len(d['valve'])} of valve targets, want {n}"
                    else:
                        heat = space if np.array_equal(space, heat) else heat
                        now = {**call, "valve_targets": np.array(d["valve"]) if d["valve"] else None}
                        walk = getattr(model, name)(**{**now, "space_power_schedule": heat, "dhw_power_schedule": hot})
                        CAP.append(yard["top"])
                        full = score(opt, h, model, now, space, hot, heat, now["valve_targets"], walk)
                        CAP.clear()
                        air = [np.array(walk[i])[1:] for i in (2, 3) if walk[i] is not None and yard["upper"]] or [np.array(walk[0])[1:]]
                        tank = np.array(walk[4])[1:]
                        miss = float(dhw_planner.hot_water_breach_cost(need, np.array(walk[4]), np.array(yard["prices"]))) * float(opt.config.price_weight)
                        px, m = np.array(yard["prices"]), min(len(need), n)
                        on = (space + hot) > 0.05
                        got.update(number=round(full, 3), miss=round(miss, 3), bill=round(float(((space + hot) * px).sum()) / 4, 3), kwh=round(float((space + hot).sum()) / 4, 1),
                                   water=round(float(np.maximum(need[:m] - tank[:m], 0).sum()) / 4, 2), cold=round(float(np.maximum(np.array(yard["floor"]) - np.min(air, axis=0), 0).sum()) / 4, 2),
                                   hot=round(float(np.maximum(np.max(air, axis=0) - yard["max"], 0).sum()) / 4, 2), starts=int(on[0]) + int((on[1:] & ~on[:-1]).sum()),
                                   ends={k: round(float(walk[i][-1]), 2) for i, k in enumerate(("room", "slab", "upper", "lower", "store")) if walk[i] is not None},
                                   apart=round(float(np.max(np.abs(np.array(walk[4]) - np.array(d["store"])))), 2))
                        if d["by"] == side and got["apart"] > 0.1:
                            got["error"] = f"walked in one go on its own plant it is {got['apart']} K from the store it was lived with"
                print(json.dumps({"plant": side, **got}), file=f, flush=True)
elif MODE == "table":
    got, worse, broken = {}, [], []
    want = {n for _k, n, _w in json.load(open(ARGS[0]))[int(ARGS[1].split("/")[0])::int(ARGS[1].split("/")[1])]} if len(ARGS) > 2 else set()
    for p in ARGS[2:]:
        for d in map(json.loads, open(p)):
            got.setdefault((d["row"], d["plant"]), {}).setdefault(d["by"], {})[d["variant"]] = d
    for (row, plant), s in sorted(got.items()):
        m, h = (list(s.get(k, {}).values()) for k in ("main", "head"))
        bad = [d["error"] for d in m + h if "error" in d]
        if bad or len(m) < 4 or len(h) < 4:
            broken.append(row)
            print(f"{row}\n   on {plant}'s plant: INCOMPLETE main {len(m)}, head {len(h)} {bad[:2]}")
            continue
        a, b = ([d["number"] for d in x] for x in (m, h))
        tol = max(0.02, 0.001 * float(sorted(d["bill"] for d in m)[1]))
        word = "WORSE" if min(b) > max(a) + tol else "better" if max(b) < min(a) - tol else "within the noise"
        if word == "WORSE" and min(d["water"] for d in m) > max(d["water"] for d in h) + 0.05:
            word = "DEARER, BUT MAIN LEAVES HOT WATER SHORT"
        if min(d["water"] for d in h) > max(d["water"] for d in m) + 0.05:
            word += ", AND HOT WATER SHORTER ON THE HEAD"
        if plant == "main" and ("WORSE" in word or "SHORTER" in word or sum("held_at_h" in d for d in h) < sum("held_at_h" in d for d in m)):
            worse.append(row)
        show = lambda k: " | ".join(f"{min(d[k] for d in x):.2f}..{max(d[k] for d in x):.2f}" for x in (m, h))
        print(f"{row}\n   on {plant}'s plant: {word}: number main {min(a):.2f}..{max(a):.2f}, head {min(b):.2f}..{max(b):.2f}; main | head: "
              + ", ".join(f"{k} {show(k)}" for k in ("bill", "miss", "kwh", "water", "cold", "hot", "starts", "over_the_pump_kwh", "apart"))
              + f"; cycle held {sum('held_at_h' in d for d in m)} | {sum('held_at_h' in d for d in h)} of 4; store at the end {m[0]['ends']['store']} | {h[0]['ends']['store']}")
    gone = sorted(want - {row for row, _ in got})
    print("HOUSES WITH NO LIFE AT ALL:", len(gone), gone, "| the bill leaves fuel out, the number has it")
    sys.exit(1 if gone or broken else 2 if worse else 0)
