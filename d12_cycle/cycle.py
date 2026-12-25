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
    home = next(p for p in (HERE + "/../d12_no_worse", HERE + "/../d12") if os.path.exists(p + "/rule.py"))
    sys.path.insert(0, os.path.abspath(home))
    src = open(home + "/solve.py").read()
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

    def live(w, variant):
        params, cfg, state, px, *series = problem("extra", w)
        goal, store, planned, cpu, plans, hot, beyond = float(params.dhw_legionella_temp), [state.dhw_temperature], [], 0.0, 0, 0.0, 0.0
        kept = []  # every plan, its first two steps as they were lived
        for k in range(64):
            turn = lambda x: np.roll(x, -2 * k)
            d = solve("extra", w, variant, (params, cfg, state, turn(px), *map(turn, series)), START.replace(hour=w.get("hour", 0)) + timedelta(minutes=30 * k))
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
        for name, w, variant in [(n, w, v) for _k, n, w in json.load(open(houses)) for v in range(4 if "out" in w else 1)][part::of]:  # a cold house stands near its edge: four prices
            try:
                got = live(w, variant)
            except Exception as err:  # noqa: BLE001 -- a house that fails is a row
                got = {"error": f"{type(err).__name__}: {err}"[:200]}
            print(json.dumps({"row": name, "variant": variant, "rule": rule.VERSION, **got}), file=f, flush=True)
else:  # compare MAIN[,MAIN2] HEAD[,HEAD2] HOUSES.json [PART/OF]: every house that was given has a word, or the run fails
    M, H = ({} for _ in range(2))
    for part, into in ((rest[0], M), (rest[1], H)):
        for p in part.split(","):
            for d in map(json.loads, open(p)):
                into.setdefault(d["row"], {})[d.get("variant", 0)] = d
    k, of = map(int, (rest[3] if len(rest) > 3 else "0/1").split("/"))
    want = [(n, v) for _k, n, w in json.load(open(rest[2])) for v in range(4 if "out" in w else 1)][k::of]
    lost = [f"{side}: {n}, price {v}" for side, got in (("main", M), ("head", H)) for n, v in want if v not in got.get(n, {})]
    kinds = {k: [] for k in ("MISSED BY THE HEAD ALONE", "FAILS ON THE HEAD ALONE", "THE HEAD MISSES IN MORE PRICES THAN MAIN", "LATER ON THE HEAD BY MORE THAN 2 H", "MISSED BY BOTH", "MISSED BY MAIN ALONE", "FAILS ON BOTH OR MAIN", "met on both")}
    show = lambda ds: " | ".join(d.get("error") or f"held at {d['held_at_h']} h, top {d['top']}, {d['kwh']} kWh in {d['plans'] / 2} h, {d.get('over_the_pump_kwh')} kWh more asked than the pump has" for _, d in sorted(ds.items()))
    for row in dict.fromkeys(n for n, _ in want):
        m, h = M.get(row, {}), H.get(row, {})
        if not m or not h:
            continue
        bad = {s: [d for d in x.values() if "error" in d] for s, x in (("m", m), ("h", h))}
        miss = {s: sum(d.get("held_at_h") is None for d in x.values()) for s, x in (("m", m), ("h", h))}
        key = ("FAILS ON BOTH OR MAIN" if bad["m"] else "FAILS ON THE HEAD ALONE" if bad["h"] else "MISSED BY THE HEAD ALONE" if miss["h"] and not miss["m"] else "THE HEAD MISSES IN MORE PRICES THAN MAIN" if miss["h"] > miss["m"] else
               "MISSED BY BOTH" if miss["h"] else "MISSED BY MAIN ALONE" if miss["m"] else
               "LATER ON THE HEAD BY MORE THAN 2 H" if min(d["held_at_h"] for d in h.values()) > max(d["held_at_h"] for d in m.values()) + 2 else "met on both")
        kinds[key].append(f"{row}\n      main: {show(m)}\n      head: {show(h)}")
    both = [n.split("\n")[0] for n in kinds["MISSED BY BOTH"]]
    print("MISSED BY BOTH counts as equal, no miss of the head's:", len(both), *("   " + n for n in both), sep="\n")
    print("HOUSES", sum(map(len, kinds.values())), "of", len({n for n, _ in want}), "given;", {k: len(v) for k, v in kinds.items()})
    for k, v in kinds.items():
        if k != "met on both":
            print(f"\n{k}: {len(v)}", *("   " + x for x in v), sep="\n")
    print(f"\nLIVES WITH NO LINE, their process died: {len(lost)}", *("   " + x for x in lost), sep="\n")
    worse = any(kinds[k] for k in list(kinds)[:4])
    lost += [n.split("\n")[0] + ": an error on main" for n in kinds["FAILS ON BOTH OR MAIN"]]
    print("EXIT", 1 if lost else 2 if worse else 0)
    sys.exit(1 if lost else 2 if worse else 0)
