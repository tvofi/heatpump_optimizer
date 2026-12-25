"""cond.py TREE OUT ARM [N]: combi houses with one small circuit around the valve, and stores under a low limit of their own.

ARM "all": the everyday limit and the charges for the tap hold for a store with a circuit around the valve too (the tree as it is otherwise).
One line per row: hot water missed, the worst group over and under its limits (K*h), the bill, the hottest the store gets, how far it ends a
step over its limit where no disinfection asks for more, and whether a due disinfection was met.
"""
import cProfile, dataclasses, json, os, pstats, sys, time
J = os.path.dirname(os.path.abspath(__file__))
tree, out, arm = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), sys.argv[3]
most = int(sys.argv[4]) if len(sys.argv) > 4 else 10 ** 6
other = os.path.abspath(sys.argv[5]) if len(sys.argv) > 5 else None  # another tree's OUT: its plans, cut to one pump, are walked on this tree's plant too
sys.argv = ["solve.py", "run", tree, "x", "x"]
src = open(J + "/solve.py").read()
exec(src[:src.index('\nif what == "rows":')].replace("os.path.dirname(os.path.abspath(__file__))", repr(J)))
warnings.simplefilter("ignore")
import generality_matrix as M
from heatpump_optimizer.thermal_model import ThermalParameters

if arm == "all":
    ThermalParameters.combi_store_limited = property(lambda self: self.dhw_combi_tank_enabled and self.combi_tank_active)


seen = {}
if hasattr(O, "_within_limits"):
    limits_real = O._within_limits

    def limits_seen(opt, h, limits, draws, *a, **k):
        seen["at"] = opt, h, draws
        return limits_real(opt, h, limits, draws, *a, **k)
    O._within_limits = limits_seen


def everyday(opt, h):
    """What the tap alone asks of the store at the end of each step: a build with a disinfection just done."""
    fresh = dataclasses.replace(h, initial_state=dataclasses.replace(h.initial_state, dhw_hours_since_legionella=0.0))
    return np.asarray(O._dhw_build(O.DhwPlanner(opt.model, opt.config, None, None), fresh, float(opt.model.params.max_electrical_power))[1])


def lived(d, cfg, need):
    """A plan cut to what one pump gives, walked on this tree's plant with every group: draw, bill, hot water missed under ``need``, each group over and under."""
    opt, h, draws = seen["at"]
    tap = everyday(opt, h)
    space, hot, heat, beyond = within(d["space"], d["hot"], d["heat"] or d["space"], d["pump"])
    walk = O._joint_walk(opt, h, draws, np.array(heat), np.array(hot))
    air, tank = O._rooms(opt, h, walk, np.array(heat), np.array(hot), draws), np.array(walk[4])[1:]
    flux = O.combi_dhw_net_series(opt.model, walk[5], np.array(hot), draws, h.outdoor_temps, h.humidity, dt_hours=h.dt, level_kw=np.array(heat) + np.array(hot))
    price = float(opt._solve_objectives(h)[1](np.array(space), np.array(hot), flux, None))
    breach = float(O.hot_water_breach_cost(opt._dhw_requirement, walk[4], h.prices)) * opt.config.price_weight
    return {"tap": round(float(np.maximum(tap[:len(tank)] - tank, 0).sum()) / 4, 2), "objective": round(price, 2), "breach": round(breach, 2), "tank": [round(float(x), 1) for x in tank[::4]], "asked": round(float(np.max(np.array(d["space"]) + np.array(d["hot"]))), 2), "bill": round(float(np.dot(np.array(d["prices"])[:len(space)], np.array(space) + np.array(hot))) / 4, 2),
            "missed": round(float(np.maximum(need[:len(tank)] - tank, 0).sum()) / 4, 3), "over": [round(float(x), 2) for x in np.maximum(air - cfg.max_temp, 0).sum(axis=1) / 4],
            "under": [round(float(x), 2) for x in np.maximum(cfg.min_temp - air, 0).sum(axis=1) / 4], "hottest": [round(float(x), 1) for x in air.max(axis=1)], "store_max": round(float(tank.max()), 2)}


THEIRS = {} if other is None else {d["row"]: d for d in map(json.loads, open(other + ".plans"))}


def groups(share, around):
    """Two groups behind the valve, and a bath whose floor takes ``share`` of the emitters and drinks the store's water where ``around``."""
    return [
        {"group_id": "living", "label": "Living", "thermal_mass_kwh_per_k": 4.0, "ua_share": 0.55, "emitter_share": 0.6 - share / 2, "area_share": 0.55, "solar_share": 0.7},
        {"group_id": "beds", "label": "Beds", "thermal_mass_kwh_per_k": 3.0, "ua_share": 0.35, "emitter_share": 0.4 - share / 2, "area_share": 0.37, "solar_share": 0.3},
        {"group_id": "bath", "label": "Bath", "thermal_mass_kwh_per_k": 1.0, "ua_share": 0.1, "emitter_share": share, "area_share": 0.08, "solar_share": 0.0,
         "emitter_kind": "slab", "slab_mass_kwh_per_k": 1.5, "slab_transfer_kw_per_k": 0.3, "bypasses_valve": around}]


BASE = {**M.house(two_zone=False, dhw=False), "dhw_enabled": True, "dhw_combi_tank_enabled": True, "dhw_combi_legionella_force": True, "mixing_valve_mode": "manual",
        "buffer_tank_volume": 500.0, "dhw_setpoint": 55.0, "dhw_min_temperature": 45.0, "dhw_daily_consumption": 200.0, "dhw_windows": "06:00-08:30, 17:00-22:00"}
ROWS = []
for climate in ("winter_cold", "shoulder"):
    for share, around in ((0.1, True), (0.25, True), (0.1, False)):
        for limit in (50.0, 55.0):
            ROWS.append((f"groups, {climate}, bath {share:g}, {'around the valve' if around else 'behind it'}, limit {limit:g}",
                         {"zone_groups": groups(share, around), "dhw_setpoint": limit}, climate, 20.0))
for zones, two in (("one zone", {}), ("two zones", M.TWO_ZONE_KEYS | {"two_zone_mode": "on"})):
    for name, limits in (("tank 60", {"buffer_max_temperature": 60.0}), ("tank 52", {"buffer_max_temperature": 52.0}),
                         ("outlet 55", {"heat_pump_max_outlet_temp": 55.0}), ("outlet 50", {"heat_pump_max_outlet_temp": 50.0})):
        for due in (False, True):
            ROWS.append((f"{zones}, {name}, {'cycle due' if due else 'none due'}", {**two, **limits}, "winter_cold", 335.0 if due else 20.0))
for name, limits in (("tank 52", {"buffer_max_temperature": 52.0}), ("outlet 50", {"heat_pump_max_outlet_temp": 50.0})):
    for due in (False, True):
        ROWS.append((f"lower floor straight from the store, {name}, {'cycle due' if due else 'none due'}",
                     {**M.TWO_ZONE_KEYS, "two_zone_mode": "on", "topology_layout": "valve_upper_direct_slab", **limits}, "winter_cold", 335.0 if due else 20.0))
if "ONLY" in os.environ:
    ROWS = [row for row in ROWS if os.environ["ONLY"] in row[0]]
with open(out, "w") as f:
    for name, over, climate, hours in ROWS[:most]:
        given = problem("install", {"config": {**BASE, **over}, "price": "winter_typical", "climate": climate, "add": {"hours": hours}})
        params, cfg = given[:2]
        PROF = cProfile.Profile() if "PROF" in os.environ else None
        d = PROF.runcall(solve, "install", None, int(os.environ.get("PRICES", "0")), given=given) if PROF else solve("install", None, int(os.environ.get("PRICES", "0")), given=given)
        if PROF:
            for by in ("tottime", "cumtime"):
                pstats.Stats(PROF).sort_stats(by).print_stats(28)
        r, store = SOLVED[0], params.dhw_store
        air = np.array(list(r.zone_temps.values()) if getattr(r, "zone_temps", None) else [d["upper"], d["lower"]] if d["upper"] else [d["room"]], dtype=float)[:, 1:]
        tank, need = np.array(d["dhw"])[1:], np.array(d["need"])
        m = min(len(tank), len(need))
        asked = np.maximum(store.charge_max_temp, need[:m])
        hot = np.array(d["hot"])[:m] > 1e-6
        got = {"row": name, "bypass": bool(getattr(TM, "zone_bypasses_valve")(params)), "limited": bool(getattr(store, "limited", False)), "cpu": d["cpu"], "status": d["status"], "bill": d["bill"],
               "missed": round(float(np.maximum(need[:m] - tank[:m], 0).sum()) / 4, 3),
               "over": [round(float(x), 3) for x in np.maximum(air - cfg.max_temp, 0).sum(axis=1) / 4], "under": [round(float(x), 3) for x in np.maximum(cfg.min_temp - air, 0).sum(axis=1) / 4],
               "store_max": round(float(tank.max()), 2), "limit": store.charge_max_temp, "rating": store.rating_max_temp,
               "charged_over": round(float(np.max(np.where(hot, tank[:m] - np.maximum(asked, np.r_[np.array(d["dhw"])[0], tank[:m - 1]]), 0.0), initial=0.0)), 3),
               "ends_over": round(float(np.max(tank[:m] - asked)), 3), "cycle": round(float(need.max()), 2), "met": bool((tank[:m] >= need[:m] - 0.05)[int(np.argmax(need))])}
        with open(out + ".plans", "a") as g:
            print(json.dumps({"row": name, **{k: d[k] for k in ("space", "hot", "heat", "pump", "prices", "need")}}), file=g)
        if name in THEIRS and "at" in seen:
            got["lived"] = lived(d, cfg, need)
            got["theirs"] = lived(THEIRS[name], cfg, need)
            got["theirs by its own need"] = lived(THEIRS[name], cfg, np.array(THEIRS[name]["need"]))["missed"]
        print(json.dumps(got), file=f, flush=True)
        print(got, flush=True)
