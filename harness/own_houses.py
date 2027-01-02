"""Reviewer's own houses: whole plans, every field of the result by its bits, and exact evaluations and gradients.
   own_houses.py <tree> <index> -> one JSON line.   own_houses.py <tree> list"""
import os, sys, json, hashlib, math, time, re
for n in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(n, "1")
tree = sys.argv[1]
sys.path[:0] = [tree + "/tests/hastub", tree + "/custom_components", tree + "/tests"]
import dataclasses
from dataclasses import replace
import numpy as np
import golden
from profiles import solve_inputs
from heatpump_optimizer import optimizer as O, thermal_model as T, work as W, cop_law
from heatpump_optimizer.valve_store import SecondSource
from heatpump_optimizer.zone_groups import legacy_zone_groups
from heatpump_optimizer.zone_solver import ZoneComfort

V = {"mixing_valve_mode": "manual"}
WO = {**V, "wood_tank_top_entity": "sensor.w"}
JO = {"tank_coupling": "joined", "pump_inlet": "joining_pipe"}
SW = {"mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.v"}
KINDS = [  # name, configuration, flags
    ("direct1z", {}, {}), ("direct2z", {}, {"two_zone": 1}), ("direct1z_dhw", {}, {"dhw": 1}), ("direct2z_dhw", {}, {"two_zone": 1, "dhw": 1}),
    ("direct_curve", {"flow_curve_cop_enabled": True, "heat_pump_max_power": 3.0, "upper_floor_heat_loss": .2, "lower_floor_heat_loss": .2}, {"two_zone": 1, "dhw": 1}),
    ("rad_slab", V, {"two_zone": 1, "bend": 1}), ("rad_slab_dhw", V, {"two_zone": 1, "bend": 1, "dhw": 1}),
    ("valve1z", V, {}), ("valve1z_dhw", V, {"dhw": 1}), ("valve2z", V, {"two_zone": 1}), ("valve2z_dhw", V, {"two_zone": 1, "dhw": 1}),
    ("upper_valve", {**V, "topology_layout": "valve_upper_direct_slab"}, {"two_zone": 1}),
    ("smart", SW, {"two_zone": 1}),
    ("groups3", V, {"two_zone": 1, "groups": 3}), ("groups5_direct", {}, {"two_zone": 1, "groups": 5, "dhw": 1}), ("groups2_wood", WO, {"two_zone": 1, "groups": 2, "wood": 1}),
    ("combi_lay", {**V, "dhw_enabled": True, "combi_store": "layered"}, {"two_zone": 1, "dhw": 1, "combi": 1}),
    ("combi_uni", {**V, "dhw_enabled": True, "combi_store": "uniform"}, {"dhw": 1, "combi": 1}),
    ("wood", WO, {"two_zone": 1, "wood": 1}), ("wood1z_dhw", WO, {"wood": 1, "dhw": 1}), ("wood_joined", {**WO, **JO}, {"two_zone": 1, "wood": 1}),
    ("wood_coil", {**WO, "dhw_wood_coil_enabled": True}, {"two_zone": 1, "wood": 1, "dhw": 1}),
    ("fourway", {**WO, "topology_layout": "two_tank_4way"}, {"two_zone": 1, "wood": 1}),
    ("source", V, {"two_zone": 1, "source": 1}), ("source1z_dhw", V, {"source": 1, "dhw": 1}),
    ("copmap", V, {"two_zone": 1, "map": 1}), ("copmap_wood", WO, {"two_zone": 1, "wood": 1, "map": 1}), ("copmap_direct", {}, {"two_zone": 1, "map": 1, "dhw": 1}),
]
VARIANTS = ["plain", "odd", "cut", "slow", "cool", "odd2", "cap"]
LIST = [(k, v) for v in range(4) for k in range(len(KINDS))]  # 112
COPS = ((2.9, 3.4, 3.9, 4.6, 5.4), (2.3, 2.8, 3.2, 3.8, 4.4), (1.8, 2.2, 2.6, 3., 3.5), (1.4, 1.7, 2., 2.4, 2.8))


def build(i):
    k, v = LIST[i]
    name, cfg, fl = KINDS[k]
    rng = np.random.default_rng(77000 + i)
    what = VARIANTS[(k + 2 * v) % len(VARIANTS)]

    def u(a, b):
        return float(rng.uniform(a, b))
    vol = float(rng.choice([300, 500, 800] if fl.get("combi") else [35, 80, 150, 300, 500, 900]))
    cfg = dict(cfg)
    if "mixing_valve_mode" in cfg:
        cfg.update(buffer_tank_volume=vol, buffer_max_temperature=u(52, 75))
    if fl.get("wood"):
        cfg["wood_tank_volume"] = float(rng.choice([300, 500, 1000]))
    price = str(rng.choice(["winter_typical", "winter_extreme", "shoulder", "flat", "summer_negative", "summer_typical"]))
    weather = str(rng.choice(["winter_cold", "winter_cold", "winter_mild", "shoulder", "summer_cool"]))
    hours = 12 if (vol < 100 and fl.get("wood")) or (fl.get("source") and vol < 300) else int(rng.choice([6, 24, 24, 24]))
    st = {"room_temperature": u(18.5, 22.5), "upper_floor_temperature": u(18.5, 22.5), "lower_floor_temperature": u(18.5, 22.5),
          "slab_temperature": u(19, 27), "buffer_tank_temperature": u(20, 52), "dhw_temperature": u(38, 56), "dhw_hours_since_legionella": u(0, 170)}
    if fl.get("wood"):
        st["wood_tank_temperature"] = u(20, 85)
    oo = {"cycling_cost": float(rng.choice([0., 0., .6, 1.7]))}
    if rng.random() < .25:
        oo.update(peak_price_per_kw=u(5, 40), peak_threshold_kw=u(3, 7), peak_window_minutes=60, baseline_load_kw=u(0, 2))
    if rng.random() < .3:
        oo["clamp_planned_levels"] = True
    b = golden.make(two_zone=bool(fl.get("two_zone")), dhw=bool(fl.get("dhw")), price_profile=price, weather_profile=weather, hours=hours,
                    state_overrides=st, config_overrides=cfg, opt_overrides=oo, param_overrides={"cop_scale": u(.75, 1.3)})
    opt, n = b["optimizer"], len(b["prices"])
    m = opt.model
    if fl.get("bend"):
        m.params = replace(m.params, upper_floor_emitter="radiators", lower_floor_emitter="floor", emitter_evidence=1.0)
    if rng.random() < .3:
        m.params.charge_offset_space_k = u(1, 5)
    if rng.random() < .3:
        m.params.pump_max_outlet_c = u(45, 62)
    if fl.get("groups"):
        two = list(legacy_zone_groups(m.params))
        g = tuple(replace(two[j % 2], group_id=f"g{j}", adjacency=()) for j in range(fl["groups"]))
        m.params = replace(m.params, zone_groups=g)
        opt.config = replace(opt.config, zones=tuple(
            ZoneComfort(x.group_id, min_c=u(18, 20), day_c=u(20.5, 22), night_c=u(19.5, 20.5)) for x in g))
    if fl.get("map"):
        m.params.cop_map = cop_law.CopMap((-15., -5., 2., 7., 15.), (30., 40., 50., 60.),
                                          tuple(tuple(c * (1. + .01 * j) for j, c in enumerate(row)) for row in COPS), bool(rng.integers(2)))
    more = {}
    if fl.get("source"):
        m.params.second_source = True
        more = {"second_source": SecondSource(capacity_kw=np.full(n, u(1.5, 5)), hold_temp_c=None, design_spread_k=5.0),
                "source_cost": np.full(n, u(.3, 2.5))}
    if fl.get("wood") and rng.random() < .6:
        more["external_heat_kw"] = golden.external_heat_for(n) * u(.5, 1.5)
    if what.startswith("odd"):
        p = np.asarray(b["prices"]).copy()
        b["prices"] = p * u(.01, 30.) + rng.normal(0, .8, n) if what == "odd" else np.where(rng.random(n) < .1, u(-4, -1), p * 1e-3)
        more["pv_surplus"] = np.maximum(0., 4. * np.sin(np.linspace(0, math.pi, n)) + rng.normal(0, .5, n))
    if what == "cool":  # the pump cools or stands: no space heat, or a window without any
        more["space_blocked"] = bool(rng.integers(2)) if fl.get("dhw") else False
        more["off_steps"] = np.arange(n) % 48 < 12
    if what == "cap":
        more["power_caps_extra"] = rng.uniform(.45, 1.) * m.params.max_electrical_power * np.where(rng.random(n) < .3, .7, 1.)
    inp = solve_inputs(initial_state=b["state"], prices=b["prices"], outdoor_temps=np.asarray(b["outdoor"]) + u(-8, 4), wind_speeds=b["wind"],
                       precipitation=b["rain"], solar_radiation=b["solar"], start_time=golden.START, **more)
    units = None
    if what == "cut":
        units = float(rng.choice([18750, 32768, 65536]))
    if what == "slow":  # a slow computer, killed once: the budget both trees give it
        units = W.budget(W.after_timeout(W.Pace(need=90000.0), None), 15.0, "")
    if units is not None:
        inp = W.shortened(m.params, inp, units, 15.0)
    return f"{i}:{name}:{what}:{vol:g}l:{price}:{weather}:{hours}h:u{units}", opt, inp


def sha(b):
    return hashlib.sha1(b).hexdigest()[:12]


def walk(x, path, out, depth=0):
    if depth > 9:
        return
    if dataclasses.is_dataclass(x) and not isinstance(x, type):
        for f in dataclasses.fields(x):
            walk(getattr(x, f.name), path + "." + f.name, out, depth + 1)
    elif isinstance(x, dict):
        for k in sorted(x, key=str):
            walk(x[k], path + "." + str(k), out, depth + 1)
    elif isinstance(x, np.ndarray):
        out[path] = sha(str(x.shape).encode() + (x.tobytes() if x.dtype != object else repr(x.tolist()).encode()))
    elif isinstance(x, (list, tuple)):
        if all(isinstance(e, (int, float, str, bool, type(None))) for e in x):
            out[path] = sha(repr([float(e).hex() if isinstance(e, float) else e for e in x]).encode())
        else:
            for j, e in enumerate(x):
                walk(e, f"{path}[{j}]", out, depth + 1)
    elif isinstance(x, (float, np.floating)):
        out[path] = float(x).hex()
    elif isinstance(x, (int, str, bool, type(None), np.integer, np.bool_)):
        out[path] = repr(x)
    else:
        out[path] = type(x).__name__ + ":" + sha(re.sub(r"0x[0-9a-f]+", "", repr(x)).encode())


def main(i):
    label, opt, inp = build(i)
    c = dict(gradients=0, runs=0, nfev=0, batches=0, rows=0)
    fused, mini, sim = O._fused_value_and_gradient, O.minimize, T.ThermalModel.simulate_trajectory_batch

    def f2(*a, **k):
        g = fused(*a, **k)

        def one(*p):
            c["gradients"] += 1
            return g(*p)
        return one

    def m2(*a, **k):
        r = mini(*a, **k)
        c["runs"] += 1
        c["nfev"] += int(getattr(r, "nfev", 0))
        return r

    def s2(*a, **k):
        r = sim(*a, **k)
        c["batches"] += 1
        c["rows"] += len(next(iter(r.values())))
        return r
    O._fused_value_and_gradient, O.minimize, T.ThermalModel.simulate_trajectory_batch = f2, m2, s2
    out, t = {}, time.process_time()
    try:
        walk(opt.optimize(inputs=inp), "", out)
    except Exception as e:
        out["RAISED"] = repr(e)
    c["cpu"], c["spent"] = round(time.process_time() - t, 1), W.current().spent
    c["open"] = [getattr(opt, "_breach_width_k", 0), getattr(opt, "_floor_l1_scale", 1)]
    print(json.dumps({"label": label, "counts": c, "fields": out}), flush=True)


if sys.argv[2] == "list":
    print(len(LIST))
else:
    main(int(sys.argv[2]))
