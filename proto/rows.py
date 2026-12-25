"""Before and after, closed loop, at the product's 15 minutes: its solver against an own plant (one-minute steps, own emitters, own valve).
env: BIAS (0) K the thermometers read wrong; DAYS (3); STARTS (0,.2,.4). To leave a rule out: NO_STORE_RULE, NO_COLD_RULE (=1); HALF (.5) another limit for the store rule.
limits.jsonl holds revision 4's runs at other limits. box.sh runs everything, one start per box. The rules tried and dropped (a range, a trial step, a question, two positions at 2fd88b5e; the pump-on against the pump-off windows at 18e749c4) are in this file there.
usage: rows.py <row> <today|evidence|let_in|forced|fixed=0.3> <start offset K>   one run, one json line on stdout
       rows.py all <file.jsonl> [row ...]                       every run still missing from the file, one process per core
       rows.py table <file.jsonl>                               the verdicts
PYTHONPATH=tests/hastub:tests:custom_components:proto, OPENBLAS_NUM_THREADS=1. A 72 h run is 12 plans of 24 h.
today = the pump's nameplate over 15 K. evidence = design.md section 3 with its two conditions and its stays. let_in = the conditions, but not the stay. forced = neither (revision 2). fixed = one position throughout.
A run whose evidence never moves is today's run to the bit (same plans, same plant): `all` then books it as both."""
import json, os, subprocess, sys, dataclasses as dc
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
START = datetime(2025, 1, 15); DAYS, REPLAN, STEP = int(os.environ.get("DAYS", "3")), 6, 15
BIAS = float(os.environ.get("BIAS", "0"))  # K the rooms' thermometers read wrong
STARTS = tuple(map(float, os.environ.get("STARTS", "0,.2,.4").split(",")))  # K on the tank's first temperature
KNOWN = ("rad", "floor")
COLD = os.environ.get("NO_COLD_RULE") is None  # it counts and moves only while a floor behind the valve is cold
STORE = os.environ.get("NO_STORE_RULE") is None  # it rises only where the store is what holds the heat back
HALF = float(os.environ.get("HALF", ".5"))  # K per K
# ua: true emitters upstairs and down, kW/K (radiators at 30 K, output as excess^1.3). kinds: upstairs, downstairs; a floor has its own slab
M = dict(ua=(.09, .24), loss=(.10, .08), kw=5., cop=4., tank=500.)
L = dict(ua=(.35, .35), loss=(.10, .08), kw=3., cop=3.5, tank=500.)
def one(ua, kind, **k): return {**dict(ua=(ua, 0.) if kind == "rad" else (0., ua), loss=(.18, 0.), kw=5., cop=4., tank=500., one=kind), **k}
BIG = dict(kw=3., cop=3.5)
ROWS = {
 # radiators above, floor heating below
 "measured": M, "measured_100L": {**M, "tank": 100.}, "measured_hot_water": {**M, "dhw": True}, "measured_flow_write": {**M, "mode": "smart_write"},
 "measured_heat_low": {**M, "read": .85}, "measured_cold": {**M, "colder": 5.}, "large": L, "large_flow_write": {**L, "mode": "smart_write"},
 "measured_exchange": {**M, "exchange": .5}, "large_exchange": {**L, "exchange": .5}, "large_heat_low": {**L, "read": .85}, "large_cold": {**L, "colder": 5.}, "small_pump": dict(ua=(.09, .33), loss=(.10, .08), kw=2.5, cop=3., tank=500.),
 # _exchange: the exchange between the floors configured 0.5 kW/K, as shipped, and truly 0.25
 # one zone
 "one_floor": one(.45, "floor"), "one_rad": one(.17, "rad"), "one_rad_mid": one(.30, "rad", **BIG), "one_rad_mid_heat_low": one(.30, "rad", read=.85, **BIG),
 "one_rad_large": one(.60, "rad", **BIG), "one_rad_large_heat_low": one(.60, "rad", read=.85, **BIG),
 # floor heating above, radiators below: exchanged in the model, as today
 "floor_rad_strong": {**L, "kinds": ("floor", "rad")}, "floor_rad_weak": {**M, "ua": (.24, .09), "kinds": ("floor", "rad")},
 "floor_rad_strong_heat_low": {**L, "kinds": ("floor", "rad"), "read": .85},
 # the emitters' water stands whenever the heat pump is off, or every night; no entity says so
 "measured_stop": {**M, "stop": "off"}, "large_stop": {**L, "stop": "off"}, "floor_rad_strong_stop": {**L, "kinds": ("floor", "rad"), "stop": "off"},
 "floor_rad_strong_stop_cold": {**L, "kinds": ("floor", "rad"), "stop": "off", "colder": 5.}, "floor_rad_weak_stop": {**M, "ua": (.24, .09), "kinds": ("floor", "rad"), "stop": "off"},
 "one_floor_stop": one(.45, "floor", stop="off"), "one_rad_stop": one(.17, "rad", stop="off"), "one_rad_large_stop": one(.60, "rad", stop="off", **BIG),
 # the water stands, and the sensor at the outlet warms towards the store through the pipe all the same, time constant 1 h
 "measured_stop_warm_pipe": {**M, "stop": "off", "creep": 1.}, "large_stop_warm_pipe": {**L, "stop": "off", "creep": 1.}, "one_rad_stop_warm_pipe": one(.17, "rad", stop="off", creep=1.), "one_rad_large_stop_warm_pipe": one(.60, "rad", stop="off", creep=1., **BIG),
 "one_floor_stop_warm_pipe": one(.45, "floor", stop="off", creep=1.), "floor_rad_strong_stop_warm_pipe": {**L, "kinds": ("floor", "rad"), "stop": "off", "creep": 1.},
 "measured_night": {**M, "stop": "night"}, "large_night": {**L, "stop": "night"},
 # a 4-way valve's outlet 4 K under the store; a fire of 6 kW into the store 17-21 h that the plan does not know, its hours and 2 h after void: stays, let_in shows why
 "measured_4way": {**M, "drop": 4.}, "large_4way": {**L, "drop": 4.}, "one_rad_large_4way": one(.60, "rad", drop=4., **BIG),
 "measured_fire": {**M, "fire": 6.}, "large_fire": {**L, "fire": 6.}, "one_rad_large_fire": one(.60, "rad", fire=6., **BIG),
 "large_heat_low_fire": {**L, "fire": 6., "read": .85}, "large_4way_fire": {**L, "fire": 6., "drop": 4.}, "one_rad_fire": one(.17, "rad", fire=6.), "small_pump_fire": dict(ua=(.09, .33), loss=(.10, .08), kw=2.5, cop=3., tank=500., fire=6.),
 # today's value by name in Part 1; forced shows why
 "rad_rad_weak": {**M, "ua": (.09, .09), "kinds": ("rad", "rad")}, "rad_rad_strong": {**L, "kinds": ("rad", "rad")},
 "floor_floor_weak": {**M, "ua": (.24, .24), "kinds": ("floor", "floor")}, "floor_floor_strong": {**L, "ua": (.60, .60), "kinds": ("floor", "floor")},
 # radiator thermostats that report nothing: open 0.5 K under their setting, shut 0.5 K over it; _all: the floor loops have them too
 "large_trv21": {**L, "trv": 21.}, "one_rad_mid_trv21": one(.30, "rad", trv=21., **BIG), "one_rad_large_trv21": one(.60, "rad", trv=21., **BIG),
 "measured_trv21": {**M, "trv": 21.}, "measured_trv21_hot_curve": {**M, "trv": 21., "hot_curve": True},
 "one_rad_mid_trv22": one(.30, "rad", trv=22., **BIG),
 "large_trv20": {**L, "trv": 20.}, "one_rad_mid_trv20": one(.30, "rad", trv=20., **BIG), "one_rad_large_trv20": one(.60, "rad", trv=20., **BIG), "measured_trv20": {**M, "trv": 20.},
 "one_rad_mid_heat_low_trv20": one(.30, "rad", read=.85, trv=20., **BIG), "one_rad_trv20": one(.17, "rad", trv=20.), "one_floor_trv20_all": one(.45, "floor", trv=20., all=True),
 "large_trv19": {**L, "trv": 19.}, "one_rad_mid_trv19": one(.30, "rad", trv=19., **BIG),
 "large_trv21_all": {**L, "trv": 21., "all": True}, "large_heat_low_trv21_all": {**L, "read": .85, "trv": 21., "all": True}, "large_cold_trv21_all": {**L, "colder": 5., "trv": 21., "all": True},
 "large_flow_write_trv21_all": {**L, "mode": "smart_write", "trv": 21., "all": True}, "large_trv22_all": {**L, "trv": 22., "all": True}, "large_heat_low_trv20_all": {**L, "read": .85, "trv": 20., "all": True}, "large_trv20_all": {**L, "trv": 20., "all": True}, "one_floor_trv21_all": one(.45, "floor", trv=21., all=True), "measured_trv21_all": {**M, "trv": 21., "all": True},
 "large_4way_trv21_all": {**L, "drop": 4., "trv": 21., "all": True}, "large_stop_trv21_all": {**L, "stop": "off", "trv": 21., "all": True}, "floor_rad_strong_trv21": {**L, "kinds": ("floor", "rad"), "trv": 21.},
 # the minimum set to 19 (the form's default) and to 21: a floor is cold when it reads under it
 "measured_min19": {**M, "minimum": 19.}, "large_min19": {**L, "minimum": 19.}, "large_min19_trv21_all": {**L, "minimum": 19., "trv": 21., "all": True}, "large_min21_trv21_all": {**L, "minimum": 21., "trv": 21., "all": True}, "one_rad_mid_min21_trv21": one(.30, "rad", minimum=21., trv=21., **BIG),
 "middling": dict(ua=(.20, .30), loss=(.10, .08), kw=5., cop=4., tank=500.),
 # the emitter question never answered: the model has radiators above and floor heating below, the house has not
 "floor_floor_weak_unanswered": {**M, "ua": (.24, .24), "kinds": ("floor", "floor"), "told": KNOWN}, "rad_rad_strong_unanswered": {**L, "kinds": ("rad", "rad"), "told": KNOWN},
 "floor_floor_strong_unanswered": {**L, "ua": (.60, .60), "kinds": ("floor", "floor"), "told": KNOWN}, "rad_rad_weak_unanswered": {**M, "ua": (.09, .09), "kinds": ("rad", "rad"), "told": KNOWN},
 "measured_unanswered": {**M, "told": KNOWN}, "one_rad_unanswered": one(.17, "rad", told="floor"), "one_rad_mid_unanswered": one(.30, "rad", told="floor", **BIG), "one_rad_large_unanswered": one(.60, "rad", told="floor", **BIG),
 # the floors' thermostats set apart: the warm floor's are closed while the other floor is cold
 "large_trv21_19_all": {**L, "trv": (21., 19.), "all": True}, "large_trv22_19_all": {**L, "trv": (22., 19.), "all": True}, "large_trv19_21_all": {**L, "trv": (19., 21.), "all": True}, "large_trv19_22_all": {**L, "trv": (19., 22.), "all": True},
 "large_heat_low_trv21_19_all": {**L, "read": .85, "trv": (21., 19.), "all": True}, "large_heat_low_trv19_21_all": {**L, "read": .85, "trv": (19., 21.), "all": True},
 "weak_floor_trv21_all": {**L, "ua": (.35, .14), "trv": 21., "all": True}, "weak_floor_heat_low_trv21_all": {**L, "ua": (.35, .14), "read": .85, "trv": 21., "all": True},
 "measured_trv21_19_all": {**M, "trv": (21., 19.), "all": True}, "measured_trv19_21_all": {**M, "trv": (19., 21.), "all": True}, "middling_trv21_19_all": dict(ua=(.20, .30), loss=(.10, .08), kw=5., cop=4., tank=500., trv=(21., 19.), all=True),
 "floor_rad_strong_trv21_19_all": {**L, "kinds": ("floor", "rad"), "trv": (21., 19.), "all": True}, "floor_rad_strong_trv19_21_all": {**L, "kinds": ("floor", "rad"), "trv": (19., 21.), "all": True},
 "large_lossy_floor_heat_low": {**L, "true_loss": (.10, .128), "read": .85, "trv": 21., "all": True}, "large_lossy_top_heat_low": {**L, "true_loss": (.16, .08), "read": .85, "trv": 21., "all": True},
 "measured_one_thermometer": {**M, "blind": True}, "large_trv19_21_one_thermometer": {**L, "trv": (19., 21.), "all": True, "blind": True}, "weak_floor_trv21_one_thermometer": {**L, "ua": (.35, .14), "trv": 21., "all": True, "blind": True},
 "large_4way_trv21_19_all": {**L, "drop": 4., "trv": (21., 19.), "all": True}, "large_stop_trv21_19_all": {**L, "stop": "off", "trv": (21., 19.), "all": True},
 # a floor kept cool on purpose, under the house's own minimum: cold, and shut all the same
 "large_trv17_21_all": {**L, "trv": (17., 21.), "all": True}, "large_trv21_17_all": {**L, "trv": (21., 17.), "all": True}, "measured_trv21_17_all": {**M, "trv": (21., 17.), "all": True},
 "one_rad_mid_trv17": one(.30, "rad", trv=17., **BIG), "one_floor_trv17_all": one(.45, "floor", trv=17., all=True),
 # cool floors behind a valve curve set 8 K too hot, so that the valve stands open and the thermostats do the work
 "large_trv17_21_hot_valve": {**L, "trv": (17., 21.), "all": True, "curve": 8.}, "large_trv21_19_hot_valve": {**L, "trv": (21., 19.), "all": True, "curve": 8.},
 "large_trv17_21_flow_write": {**L, "trv": (17., 21.), "all": True, "mode": "smart_write"}, "large_trv17_21_4way": {**L, "trv": (17., 21.), "all": True, "drop": 4.}, "measured_night_trv21_all": {**M, "stop": "night", "trv": 21., "all": True},
 "measured_coarse_outlet": {**M, "coarse": .5}, "measured_slow_outlet": {**M, "slow": 2.}, "measured_big_tank": {**M, "tank": 3000.}, "measured_4way_coarse_outlet": {**M, "drop": 4., "coarse": .5},
 "large_trv17_21_coarse_outlet": {**L, "trv": (17., 21.), "all": True, "coarse": .5}, "large_trv17_21_slow_outlet": {**L, "trv": (17., 21.), "all": True, "slow": 2.}, "large_trv17_21_big_tank": {**L, "trv": (17., 21.), "all": True, "tank": 3000.}, "large_trv17_21_hot_valve_slow_outlet": {**L, "trv": (17., 21.), "all": True, "curve": 8., "slow": 2.},
 # a valve set so hot that it never throttles: the thermostats do all the work
 "large_trv17_21_open_valve": {**L, "trv": (17., 21.), "all": True, "curve": 25.}, "large_trv21_open_valve": {**L, "trv": 21., "all": True, "curve": 25.}, "weak_trv21_19_open_valve": {**M, "ua": (.09, .60), "trv": (21., 19.), "all": True, "curve": 25.}, "measured_trv21_open_valve": {**M, "trv": 21., "all": True, "curve": 25.},
 # the floors' thermostats set apart, and the plan sets the valve
 "large_trv20_flow_write": {**L, "trv": 20., "all": True, "mode": "smart_write"}, "large_trv21_19_flow_write": {**L, "trv": (21., 19.), "all": True, "mode": "smart_write"}, "large_trv19_21_flow_write": {**L, "trv": (19., 21.), "all": True, "mode": "smart_write"}, "large_trv21_17_flow_write": {**L, "trv": (21., 17.), "all": True, "mode": "smart_write"},
 "measured_hot_valve": {**M, "curve": 8.}, "measured_trv21_hot_valve": {**M, "trv": 21., "all": True, "curve": 8.}, "large_hot_valve": {**L, "curve": 8.}, "large_trv21_hot_valve": {**L, "trv": 21., "all": True, "curve": 8.},
 # what else warms a floor: 8 K milder weather, 1 kW of sun on each floor, a stove of 2 kW upstairs in the evening; a shut thermostat, then the weak emitters
 "large_trv17_21_mild_sun": {**L, "trv": (17., 21.), "all": True, "mild": 8., "sun": 1.}, "large_trv17_21_sun": {**L, "trv": (17., 21.), "all": True, "sun": 1.}, "large_trv17_21_stove": {**L, "trv": (17., 21.), "all": True, "stove": 2.}, "large_trv17_21_colder": {**L, "trv": (17., 21.), "all": True, "mild": -6.},
 "weak_above_strong_below_trv21_19_mild_sun": {**M, "ua": (.09, .60), "trv": (21., 19.), "all": True, "mild": 8., "sun": 1.}, "measured_mild_sun": {**M, "mild": 8., "sun": 1.}, "measured_colder": {**M, "mild": -6.},


 # one floor weak, the other strong, neither with a thermostat, and with the strong one's set low: one position moves both circuits
 "weak_above_strong_below": {**M, "ua": (.09, .60)}, "strong_above_weak_below": {**M, "ua": (.35, .08)},
 "weak_above_strong_below_trv21_19_all": {**M, "ua": (.09, .60), "trv": (21., 19.), "all": True}, "strong_above_weak_below_trv19_21_all": {**M, "ua": (.35, .08), "trv": (19., 21.), "all": True},
 "weak_above_strong_below_trv21_all": {**M, "ua": (.09, .60), "trv": 21., "all": True}, "strong_above_weak_below_trv21_all": {**M, "ua": (.35, .08), "trv": 21., "all": True},
 # the valve curve set too low by hand: the house is cold and no plan can warm it
 "measured_low_curve": {**M, "curve": -4.}, "large_low_curve": {**L, "curve": -4.}, "one_rad_mid_low_curve": one(.30, "rad", curve=-6., **BIG), "weak_above_strong_below_low_curve": {**M, "ua": (.09, .60), "curve": -3.},
 "measured_direct": {**M, "layout": "valve_upper_direct_slab"}, "large_direct": {**L, "layout": "valve_upper_direct_slab"},
}
def stays(r):
    k = r.get("kinds", KNOWN)
    return "direct_slab" if "layout" in r else "wood" if "fire" in r else "emitters_unanswered" if "told" in r and "one" not in r else "one_kind_two_floors" if "one" not in r and k[0] == k[1] else None

if __name__ != "__main__" or sys.argv[1] not in ("all", "table"):
    import numpy as np
    import heatpump_optimizer.thermal_model as tm, heatpump_optimizer.valve_store as vs
    from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
    from profiles import house, prices, weather, solve_inputs
    from start import first, with_ua, flow_target

    class Evidence:
        """One number for the house, 0 (today's value) to 1 (the first value), each circuit between the two on a log scale. The house's own tank says where: the draw each position predicts against the draw measured.
        It rises only where a truer figure can cure something: a floor is cold, and the store is what holds the heat back."""
        GRID = np.linspace(0, 1, 11)
        def __init__(s, base, kind, rules, minimum=20.):
            s.minimum = minimum; s.p = base; s.two = base.two_zone_enabled; s.rules = rules
            t = np.array(vs.two_zone_uas(base) if s.two else (0., vs.valve_ua(base)))
            f = np.array(first(base) if s.two else (0., first(base, kind)[0]))
            s.ua = np.array([[a ** (1 - g) * b ** g if a > 0 else 0. for a, b in zip(t, f)] for g in s.GRID])
            s.ll = np.zeros(11); s.n = 0; s.i = 0; s.w = None; s.why = "collecting"; s.moved = None; s.drawn = 2.5; s.day = []; s.follow = 0.; s.at_move = None; s.most = 0.; s.written = False
        def read(s, h, heat, tank, mix, up, slab_room):
            """Every 5 min: hour, the pump's heat (kW), tank, outlet, the two zones' thermometers (0.5 K steps)."""
            p = s.p
            if not hasattr(s, "S"): s.S = slab_room + 2.
            lift = np.array([max(0., mix - up) if s.two else 0., max(0., (tank if p.slab_fed_direct and s.two else mix) - s.S)])
            x = s.ua @ lift; q = x[s.i]; share = s.ua[s.i, 1] * lift[1] / q if q > 0 else 0.
            s.S += (share * s.drawn - p.slab_heat_transfer * (s.S - slab_room)) / p.slab_thermal_mass / 12
            if s.rules and COLD and (min(up, slab_room) if s.two else slab_room) >= s.minimum:  # no floor reads under the minimum: nothing to cure
                s.w = None; s.why = "no_cold_floor" if not s.n else s.why; return
            s.day = [d for d in s.day if d[0] > h - 24] + [(h, tank, mix)]
            if s.w is None: s.w = [h, tank, np.zeros(11), 0.]; return
            s.w[2] += x / 12; s.w[3] += heat / 12; el = h - s.w[0]; c = p.buffer_tank_volume * 1.163e-3
            d = c * (s.w[1] - tank) - vs.buffer_loss_kw(p, tank) * el + s.w[3]
            if el >= .99 and d > max(c, .5):
                s.ll -= .5 * (d - s.w[2]) ** 2 / ((.1 + .3 * d) ** 2 + (.25 * s.w[3]) ** 2); s.n += 1; s.drawn = d / el; s.w = None; s.judge(h)
            elif el >= 6: s.w = None
        def store_limits(s):
            """The outlet follows the tank, hour to hour over the last day: the two change together and by like amounts (the sum of their products over the larger of the two sums of squares). The valve stands open, so a warmer store reaches the rooms. The larger, because an outlet that the weather moves beside a tank that stands still follows nothing. Under a half it throttles or the water stands, and nothing the plan does to the store reaches anybody.
            Where the plan itself sets the valve, it is the plan that holds the heat back."""
            q = {round(12 * h): (a, b) for h, a, b in s.day}; D = np.array([(q[k][0] - q[k - 12][0], q[k][1] - q[k - 12][1]) for k in q if k - 12 in q]).reshape(-1, 2)
            s.follow = float((D[:, 0] * D[:, 1]).sum() / max(1e-9, *(D ** 2).sum(0)))
            return s.written or s.follow >= HALF
        def judge(s, h):
            j = int(s.ll.argmax())
            if s.n < 3 or s.ll[j] - s.ll[s.i] <= 3: return
            if s.rules and STORE and j > s.i and not s.store_limits(): s.why = "store_not_the_limit"; s.most = max(s.most, s.follow); return
            s.i = j; s.why = "moved"; s.at_move = s.follow if s.at_move is None else s.at_move; s.moved = s.moved if s.moved is not None else h
        def params(s):
            u = s.ua[s.i]; return s.p if s.i == 0 else with_ua(s.p, *(u if s.two else (u[1],)))

    def base_params(r):
        two = "one" not in r; k = r.get("told", r.get("kinds", KNOWN)); slab = k[1] == "floor" if two else r.get("told", r["one"]) == "floor"  # presets.py: the loop is the lower floor's
        p = tm.ThermalParameters.from_config(house(two_zone=two, buffer_tank_volume=r["tank"], mixing_valve_mode=r.get("mode", "manual")))
        kw = dict(max_electrical_power=r["kw"], cop_nominal=r["cop"], internal_gains=.2, window_area=0., dhw_enabled=bool(r.get("dhw")), mixing_valve_target=21.)
        if two: kw |= dict(upper_floor_heat_loss=r["loss"][0], lower_floor_heat_loss=r["loss"][1], upper_floor_thermal_mass=6., lower_floor_thermal_mass=6., inter_zone_transfer=r.get("exchange", .25), upper_floor_area_ratio=.5,
                           radiator_power_fraction={"floorfloor": 0., "radrad": 1.}.get("".join(k), .5), slab_thermal_mass=5. if slab else .5, slab_heat_transfer=.8 if slab else .3)
        else: kw |= dict(heat_loss_coefficient=r["loss"][0], room_thermal_mass=12., slab_thermal_mass=8. if slab else .5, slab_heat_transfer=1.5 if slab else .3)
        if "layout" in r: kw["topology_layout_override"] = r["layout"]
        return dc.replace(p, **kw)

    def run(name, variant, offset):
        r = ROWS[name]; low_t = r.get("minimum", 20.); p = p0 = base_params(r); two = p0.two_zone_enabled; loss = r.get("true_loss", r["loss"]); L = sum(loss)
        kinds = r.get("kinds", KNOWN); ev = None
        if variant == "forced" or variant == "let_in" or variant == "evidence" and not stays(r): ev = Evidence(p0, "radiators" if r.get("told", r.get("one")) == "rad" else "floor", variant != "forced", low_t)
        if ev: ev.written = r.get("mode") == "smart_write"  # the plan itself sets that valve
        if variant.startswith("fixed="):  # held at one position throughout, to see what the position itself does
            ev = Evidence(p0, "radiators" if r.get("one") == "rad" else "floor", True); ev.i = round(10 * float(variant[6:])); ev.judge = lambda h: None
        cfg = dc.replace(OptimizationConfig.from_mapping(house(two_zone=two)), horizon_hours=24., time_step_minutes=float(STEP), min_temp=low_t, target_temp=21., max_temp=23., comfort_temp_day=21., comfort_temp_night=21.)
        ot = np.tile(np.asarray(weather("winter_cold", START)[0])[:96], DAYS + 2) + 10. - r.get("colder", 0.); pr = np.tile(np.asarray(prices("winter_typical", START))[:96], DAYS + 2)
        if "mild" in r: ot = ot + np.interp(np.arange(len(ot)) / 4, [18, 30], [0., r["mild"]])  # K milder from hour 18 to 30, then so
        up = lo = 21.; Su = Sl = 23.; Tb = 35. + offset; hw = 52.; C = r["tank"] * 1.163e-3; dt = 1 / 60; ks = .8 if two else 1.5  # the plant's own slabs
        setting = lambda i: r["trv"][i] if isinstance(r.get("trv"), tuple) else r.get("trv")  # one thermostat setting, or one per floor
        def out(i, water, room, slab):  # kW of one floor's emitter
            t = setting(i)
            f = min(1., max(0., t + .5 - room)) if t and room and (kind(i) == "rad" or "all" in r) else 1.
            return f * r["ua"][i] * (30 * (max(0., water - room) / 30) ** 1.3 if kind(i) == "rad" else max(0., water - slab))
        kind = lambda i: kinds[i] if two else r["one"]
        def curve(To):  # the installer's valve: right for the true emitters, 1 K to spare
            need = max(0., L * (21 - To) - .2); a, b = 21., 75.; shut = "one" in r or "all" in r or "hot_curve" in r  # floor loops without a thermostat: the curve is set for open emitters
            for _ in range(30):
                m = (a + b) / 2; got = sum((out(i, m, min(21., setting(i) or 21.), 0) if shut else r["ua"][i] * 30 * (max(0., m - 21.) / 30) ** 1.3) if kind(i) == "rad" else u * ks / (u + ks) * (m - 21) for i, u in enumerate(r["ua"]) if u); a, b = (m, b) if got < need else (a, m)
            return a + 1. + r.get("curve", 0.)
        cost = under = 0.; starts = 0; on = False; hw_min = 99.; track = []; moved = None
        shown = [None, 0.]; pipe = Tb
        def seen(t, tank, outlet):  # the two thermometers on the store and behind the valve: 0.1 K, or in steps of `coarse`; `slow`: the outlet's reading is renewed every so many hours
            g = r.get("coarse", .1)
            if shown[0] is None or t - shown[0] >= r.get("slow", 0.) - 1e-6: shown[:] = [t, outlet]
            return round(round(tank / g) * g, 2), round(round(shown[1] / g) * g, 2)
        for s in range(DAYS * 96):
            h = s / 4
            if s % (REPLAN * 4) == 0:
                if ev:
                    p = ev.params(); moved = h if moved is None and ev.i else moved
                model = tm.ThermalModel(p); sl = slice(s, s + 96); z = np.zeros(96)
                st = tm.ThermalState(room_temperature=(up + lo) / 2 + BIAS, slab_temperature=(Sl if kind(1) == "floor" else lo + 1.), outdoor_temperature=ot[s], upper_floor_temperature=up + BIAS, lower_floor_temperature=(up if "blind" in r else lo) + BIAS,
                                     buffer_tank_temperature=Tb, dhw_temperature=hw, dhw_hours_since_legionella=20.)
                plan = HeatPumpOptimizer(model, cfg).optimize(inputs=solve_inputs(initial_state=st, prices=pr[sl], outdoor_temps=ot[sl], wind_speeds=z, precipitation=z, solar_radiation=z, start_time=START + timedelta(hours=h)))
            i = s % (REPLAN * 4); kw = float(plan.power_schedule[i]); kd = float(plan.dhw_power_schedule[i]) if r.get("dhw") else 0.
            starts += kw + kd > .05 and not on; on = kw + kd > .05; flow = curve(ot[s])
            if r.get("mode") == "smart_write":
                vt = float(plan.valve_target_schedule[i]) if len(plan.valve_target_schedule) else 21.
                flow = flow_target(model, vt, ot[s], True)
                if p is not p0: flow = min(flow, max(45., flow_target(tm.ThermalModel(p0), vt, ot[s], True)))
            stands = r.get("stop") == "off" and kw <= .05 or r.get("stop") == "night" and (h % 24 >= 22 or h % 24 < 6)
            for mnt in range(15):
                q = kw * model.marginal_cop(ot[s], "buffer", Tb) if Tb < p0.buffer_max_temp else 0.
                cost += pr[s] * ((kw if q else 0.) + kd) * dt; mix = min(Tb - r.get("drop", 0.), flow); burn = r.get("fire", 0.) * (17 <= h % 24 < 21); low = Tb if p0.slab_fed_direct and two else mix
                qu, ql = (0., 0.) if stands else (out(0, mix, up, Su) if r["ua"][0] else 0., out(1, low, lo, Sl) if r["ua"][1] else 0.)
                Tb += dt * (q + burn - qu - ql - vs.buffer_loss_kw(p0, Tb)) / C
                if r.get("dhw"): hw += dt * (kd * 2.6 - (4. if int(h) % 24 in (7, 20) and h % 1 < .75 else 0.) - .05) / .2326; hw_min = min(hw_min, hw)
                fu, fl = qu, ql
                if two:
                    if kind(0) == "floor": fu = ks * (Su - up); Su += dt * (qu - fu) / 5.
                    if kind(1) == "floor": fl = ks * (Sl - lo); Sl += dt * (ql - fl) / 5.
                    e = .25 * (up - lo); up, lo = up + dt * (fu + .1 - loss[0] * (up - ot[s]) - e) / 6., lo + dt * (fl + .1 - loss[1] * (lo - ot[s]) + e) / 6.
                else:
                    if kind(1) == "floor": fl = ks * (Sl - lo); Sl += dt * (ql - fl) / 8.
                    up += dt * (fu + fl + .2 - L * (up - ot[s])) / 12.; lo = up
                free = (r.get("sun", 0.) * (h >= 24 and 10 <= h % 24 < 15) + r.get("stove", 0.) * (h >= 24 and 17 <= h % 24 < 22)) * dt / (6. if two else 12.); up += free; lo = up if not two else lo + free * ("sun" in r)  # kW per floor the plan and the evidence do not know
                if mnt == 0: track.append((round(up, 4), round(lo, 4)))
                under += dt * max(0., low_t - min(up, lo))
                pipe = pipe + (Tb - pipe) * dt / r["creep"] if stands and "creep" in r else mix  # what the outlet's sensor feels
                if ev and "fire" in r and 17 <= h % 24 < 23: ev.w = None
                elif ev and mnt % 5 == 0: ev.read(h + mnt / 60, r.get("read", 1.15) * q, *seen(h + mnt / 60, Tb, pipe), round(2 * (up + BIAS)) / 2, round(2 * ((up if "blind" in r else lo) + BIAS)) / 2)
        # the one number: the bill, less the end heat at what it costs to make again, plus the solver's own comfort terms on the plant's true floors, per 15 min as the product does
        o = HeatPumpOptimizer(tm.ThermalModel(p0), cfg); t = np.array(track + [[up, lo]]); n = len(t) - 1; v = np.ones(n)
        comfort = float(np.sum(o._comfort_terms(t.mean(1), t[:, 0], t[:, 1], 21. * v, low_t * v, 23. * v, v)))
        slabs = sum((5. if two else 8.) * (x - 21) for i, x in ((0, Su), (1, Sl)) if kind(i) == "floor" and r["ua"][i])
        m0 = tm.ThermalModel(p0); To = float(ot[:96].mean()); cheap = float(np.percentile(pr[:96], 25))
        held = (6. * (up + lo - 42) + slabs + (.2326 * (hw - 52) if r.get("dhw") else 0.)) / float(m0.compute_cop(To)) + C * (Tb - 35) / float(m0.marginal_cop(To, "buffer", Tb))
        bill = cost - cheap * held
        return dict(row=name, variant=variant, start=offset, number=round(bill + comfort, 2), bill=round(bill, 2), under=round(under, 2), over=round(sum(max(0., max(x) - 23.) for x in track) / 4, 2), hottest=round(max(max(x) for x in track), 2), starts=int(starts),
                    hot=round(hw_min, 1) if r.get("dhw") else None, position=ev.i / 10 if ev else 0., moved=moved, windows=ev.n if ev else 0, why=ev.why if ev else stays(r) or "today", follow_at_move=None if not ev or ev.at_move is None else round(ev.at_move, 2), follow_most_while_held=round(ev.most, 2) if ev else None)

def table(path):
    R = {}
    for l in open(path):
        d = json.loads(l); R.setdefault(d["row"], {}).setdefault(d["variant"], {})[d["start"]] = d
    rng = lambda v, k, f="{:.1f}": (lambda a: f.format(a[0]) if f.format(a[0]) == f.format(a[-1]) else f.format(a[0]) + " to " + f.format(a[-1]))(sorted(x[k] for x in v.values()))
    worse = 0
    print("row | today | after | mean change | noise (today's spread) | verdict | under 20 C, Kh | over 23 C, Kh | starts | hot water | position | first move, h | windows | reason")
    for name in ROWS:
        for var in ("evidence", "let_in", "forced"):
            v, t = R.get(name, {}).get(var), R.get(name, {}).get("today")
            if not v or not t: continue
            ks = sorted(set(v) & set(t)); d = sum(v[k]["number"] - t[k]["number"] for k in ks) / len(ks); a = [t[k]["number"] for k in ks]; noise = max(a) - min(a)
            same = all(v[k]["number"] == t[k]["number"] and v[k]["position"] == 0 for k in ks); bad = d > noise and not same
            worse += bad and var == "evidence"
            pair = lambda k, f="{:.1f}": rng(t, k, f) + " -> " + rng(v, k, f)
            mv = [v[k]["moved"] for k in ks]
            print(f"{name}{'' if var == 'evidence' else ' LET IN' if var == 'let_in' else ' FORCED'} | {rng(t, 'number')} | {rng(v, 'number')} | {d:+.1f} | {noise:.1f} | {'same bits' if same else 'WORSE' if bad else 'better' if d < -noise else 'within noise'} | {pair('under')} | {pair('over')} | {pair('starts', '{:.0f}')}"
                  f" | {pair('hot') if t[ks[0]]['hot'] else '-'} | {rng(v, 'position')} | {', '.join('-' if m is None else f'{m:.0f}' for m in mv)} | {rng(v, 'windows', '{:.0f}')} | {', '.join(sorted({v[k]['why'] for k in ks}))}")
    for n, v in R.items():
        for k in sorted(k for k in v if k.startswith("fixed")): print(f"{n} {k} | {v['today'][0.]['number']} -> {v[k][0.]['number']}")
    print(f"rows judged with the design's two conditions and stays: {sum('evidence' in v for v in R.values())}, worse: {worse}")

def every(path, only):
    have = {(d["row"], d["variant"], d["start"]): d for d in map(json.loads, open(path))} if os.path.exists(path) else {}
    def book(d):
        have[d["row"], d["variant"], d["start"]] = d
        with open(path, "a") as f: f.write(json.dumps(d) + "\n")
    def one_run(*job):
        if job in have: return have[job]
        x = subprocess.run([sys.executable, __file__, *map(str, job)], capture_output=True, text=True)
        if x.returncode: print("FAILED", job, x.stderr[-600:], file=sys.stderr, flush=True); return None
        book(json.loads(x.stdout.splitlines()[-1])); return have[job]
    def go(job):
        n, o = job; v = {None: "evidence", "wood": "let_in", "emitters_unanswered": "let_in"}.get(stays(ROWS[n]), "forced"); d = one_run(n, v, o)
        if d and v == "evidence" and d["moved"] is None and (n, "today", o) not in have: book({**d, "variant": "today", "why": "today"})  # never moved: today's run
        one_run(n, "today", o)
    with ThreadPoolExecutor(os.cpu_count()) as ex: list(ex.map(go, [(n, o) for o in STARTS for n in only or ROWS]))
    if not only:  # what the two conditions cost and save, and what a position does by itself
        with ThreadPoolExecutor(os.cpu_count()) as ex: list(ex.map(lambda j: one_run(*j), [(n, "forced", o) for o in STARTS for n in ("measured", "measured_flow_write", "large_stop", "floor_rad_strong_stop", "one_rad_mid_heat_low")]
                                                                   + [(n, f"fixed={g}", 0.) for n in ("large", "large_fire") for g in (.1, .2, .3) if 0. in STARTS]))

if __name__ == "__main__":
    if sys.argv[1] == "all": every(sys.argv[2], sys.argv[3:])
    elif sys.argv[1] == "table": table(sys.argv[2])
    else: print(json.dumps(run(sys.argv[1], sys.argv[2], float(sys.argv[3]))))
