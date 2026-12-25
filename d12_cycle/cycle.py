"""Does a due disinfection cycle reach its temperature and hold it, in every kind of store, one zone and two?

cycle.py rows ROWS.json OUT.json            the houses, from d12_no_worse/rows.json's installs
cycle.py run TREE HOUSES.json OUT.jsonl K/N every house replanned each half hour, its plan's first two steps lived on the tree's own walk
cycle.py compare MAIN.jsonl HEAD.jsonl      a house the head leaves short of what main did, or far later

Eight hours before the cycle is due each house starts at 50 C and lives up to 32 h, until the store has stood within half a kelvin
of the cycle's temperature for half an hour. A HARD row: a cycle missed is worse whatever it saved. The planner alone: what
the coordinator holds between two plans (a started cycle, a committed run) is not here, for both trees alike.
"""
import dataclasses
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
what, rest = sys.argv[1], sys.argv[2:]
STORES = ("separate", "separate + wood coil", "combi external_station", "combi internal_coil", "combi tank_in_tank", "combi custom")
DAYS = (("winter_typical", "winter_cold"), ("winter_moderate", "winter_mild"), ("winter_narrow", "winter_cold"), ("shoulder", "winter_mild"))

if what == "rows":
    got, i = [], 0
    installs = [r for r in json.load(open(rest[0])) if r[0] == "install" and "/zones=" in r[1]]
    for _, name, w in installs:
        kind = dict(p.split("=", 1) for p in name.split(" ", 1)[1].split("/")[1:])
        if kind["dhw"] not in STORES or kind["buffer"] != "large" or kind["valve"] != "True" or (kind["wood"] == "True") != kind["dhw"].endswith("coil"):
            if not (kind["dhw"] == "combi internal_coil" and kind["buffer"] == "large" and kind["valve"] == "True" and kind["wood"] == "False"):
                continue
        for limit in (55.0, 50.0) if kind["dhw"].startswith("combi") else (55.0,):
            price, climate = DAYS[(i + i // 12) % 4]
            i += 1
            got.append(["extra", f"{name}, limit {limit:.0f}, {climate}", {"config": {**w["config"], "dhw_setpoint": limit, "dhw_legionella_enabled": True,
                        "dhw_legionella_temperature": 60.0, "dhw_legionella_interval_days": 7}, "price": price, "climate": climate, "add": {"hours": 160.0}}])
    json.dump(got, open(rest[1], "w"))
    print("houses", len(got))
elif what == "run":
    tree, houses, out = (os.path.abspath(p) for p in rest[:3])
    part, of = map(int, rest[3].split("/"))
    src = open(next(p for p in (HERE + "/../d12_no_worse/solve.py", HERE + "/../d12/solve.py") if os.path.exists(p))).read()
    sys.argv = ["solve.py", "run", tree]
    os.chdir(tree)
    sys.path[:0] = [tree + "/tests"]
    exec(src[:src.index('if what == "rows":')].replace("ROWS_IN = os.path.abspath(tree)", 'ROWS_IN = ""').replace("os.chdir(tree if", 'os.chdir("." if'))
    ENDS = {"room": "room_temperature", "slab": "slab_temperature", "upper": "upper_floor_temperature", "lower": "lower_floor_temperature",
            "buffer": "buffer_tank_temperature", "wood": "wood_tank_temperature", "dhw": "dhw_temperature"}

    day = problem

    def problem(kind, w):  # noqa: F811 -- a house on a day of one temperature
        if "out" not in w:
            return day(kind, w)
        params = TM.ThermalParameters.from_config(w["config"])
        cfg, at = O.OptimizationConfig(), float(w["start"])
        state = TM.ThermalState(room_temperature=21.0, slab_temperature=26.0, dhw_temperature=at, buffer_tank_temperature=at,
                                outdoor_temperature=float(w["out"]), dhw_hours_since_legionella=160.0)
        px = np.where(np.arange(96) < 32, 0.4, 2.2) if w["price"] == "night" else 1.0 + 0.8 * np.sin(np.arange(96) / 96 * 4 * np.pi) if w["price"] == "wave" else np.asarray(price_day(w["price"], START.replace(hour=w.get("hour", 0))), dtype=float)[:96]
        assert params.cop_flow_carnot, "a combi store without the valve's pump law is no real house"
        return params, cfg, state, px, np.full(96, float(w["out"])), np.zeros(96), np.zeros(96), np.zeros(96)

    def live(w):
        params, cfg, state, px, *series = problem("extra", w)
        goal, store, planned, cpu, plans, hot, beyond = float(params.dhw_legionella_temp), [state.dhw_temperature], [], 0.0, 0, 0.0, 0.0
        kept = []  # every plan, its first two steps as they were lived
        for k in range(64):
            turn = lambda x: np.roll(x, -2 * k)
            d = solve("extra", w, 0, (params, cfg, state, turn(px), *map(turn, series)), START.replace(hour=w.get("hour", 0)) + timedelta(minutes=30 * k))
            if d["status"].startswith("failed"):
                return {"error": d["status"]}
            d = delivered(d, 2)  # a step gives at most the pump's maximum
            beyond += d["beyond_lived"]
            kept.append({"lived_from_h": k / 2, **{x: [round(v, 4) for v in d[x]] for x in ("space", "hot", "heat", "valve", "dhw")}, "over_the_pump_kwh_in_the_plan": d["beyond"]})
            cpu, plans = cpu + d["cpu"], plans + 1
            planned.append(round(max(d["dhw"]), 2))
            store += d["dhw"][1:3]
            hot += sum(d["space"][:2] + d["hot"][:2]) / 4
            state = dataclasses.replace(state, **{name: d[key][2] for key, name in ENDS.items() if d[key]},
                                        dhw_hours_since_legionella=160.0 + 0.5 * (k + 1), outdoor_temperature=float(turn(series[0])[2]))
            held = next((i for i in range(2, len(store)) if min(store[i - 2:i + 1]) >= goal - 0.5), None)
            if held is not None:
                break
        return {"goal": goal, "held_at_h": None if held is None else 160.0 + held / 4, "reached_at_h": next((160.0 + i / 4 for i, t in enumerate(store) if t >= goal - 0.5), None),
                "top": round(max(store), 2), "plans": plans, "planned_top": [min(planned), max(planned)], "kwh": round(hot, 2), "over_the_pump_kwh": round(beyond, 2), "cpu": round(cpu, 1), "store": [round(t, 1) for t in store], "kept": kept}

    from datetime import timedelta
    with open(out, "w") as f:
        for kind, name, w in json.load(open(houses))[part::of]:
            try:
                got = live(w)
            except Exception as err:  # noqa: BLE001 -- a house that fails is a row
                got = {"error": f"{type(err).__name__}: {err}"[:200]}
            print(json.dumps({"row": name, **got}), file=f, flush=True)
else:
    M, H = ({d["row"]: d for p in part.split(",") for d in map(json.loads, open(p))} for part in rest[:2])
    kinds = {k: [] for k in ("MISSED BY THE HEAD ALONE", "LATER ON THE HEAD BY MORE THAN 2 H", "FAILS ON THE HEAD ALONE", "MISSED BY BOTH", "MISSED BY MAIN ALONE", "FAILS ON BOTH OR MAIN", "met on both")}
    for row, h in H.items():
        m = M.get(row, {"error": "no row"})
        show = lambda d: d.get("error") or f"held at {d['held_at_h']} h, reached at {d['reached_at_h']} h, top {d['top']}, plans' tops {d['planned_top']}, {d['kwh']} kWh in {d['plans'] / 2} h, {d.get('over_the_pump_kwh')} kWh more planned over the pump's maximum"
        key = ("FAILS ON THE HEAD ALONE" if "error" in h and "error" not in m else "FAILS ON BOTH OR MAIN" if "error" in m else
               "MISSED BY BOTH" if h["held_at_h"] is None and m["held_at_h"] is None else "MISSED BY THE HEAD ALONE" if h["held_at_h"] is None else
               "MISSED BY MAIN ALONE" if m["held_at_h"] is None else "LATER ON THE HEAD BY MORE THAN 2 H" if h["held_at_h"] > m["held_at_h"] + 2 else "met on both")
        kinds[key].append(f"{row}\n      main: {show(m)}\n      head: {show(h)}")
    print("HOUSES", len(H), {k: len(v) for k, v in kinds.items()})
    for k, v in kinds.items():
        if k != "met on both":
            print(f"\n{k}: {len(v)}", *("   " + x for x in v), sep="\n")
