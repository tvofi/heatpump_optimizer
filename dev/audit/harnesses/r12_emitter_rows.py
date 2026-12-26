"""R12-OWNER-EMITTER-CONDUCTANCE: what the emitters' evidence does to a house, before and after, in a closed loop.

The product's solver at its 15 minutes and its own ``emitter_evidence.EmitterEvidence``, against
an own plant: one-minute steps, own emitters, own valve curve, rooms read in 0.5 K steps, the pump's
heat read 15 % high (``_heat_low``: 15 % low). 72 h, a plan every 6 h, three starts.

A ``fire`` row burns wood (``hours``, default 17-21; a plan every hour from 1 h before the burn to 3 h after it,
the product's forecast reaching two, every 6 h otherwise)
with the product's own ExternalHeatDetector and forecast in the loop, and its evidence refused while the
detector suppresses (the store freeze) or ``wood_surplus_k`` is above 0 (the reading's own). ``wood``: "folded" (default) burns into the store; "tank" burns into the wood furnace's own
500 L (cut out at 95 C), which the valve draws first while it is the hotter, the model still one tank; "own" is that plant with the model's two-tank layout.
``flue``: an entity says a fire burns (default True with a wood tank, absent folded; False: inferred only).
``off``: external heat detection is disabled (the ``_fire_off`` rows).

usage: PYTHONPATH=tests/hastub:tests:custom_components OPENBLAS_NUM_THREADS=1 python3 dev/audit/harnesses/r12_emitter_rows.py
    <row> <today|evidence> <start offset K>   one run, one json line
    all <file.jsonl> [row ...]                every run still missing from the file, one process per core
    table <file.jsonl>                        the verdicts, and RESULT rows=<n> worse=<n>
env: DAYS (3), STARTS (0,.2,.4), BIAS (0) K the rooms' thermometers read wrong.

The one number: the bill plus the solver's own comfort terms on the plant's true floors, less the end heat at
what it costs to make again. Noise: today's spread over the starts. Worse: the mean rises by more than that.
A run whose evidence never moves is today's run to the bit, so ``all`` books it as both."""
import dataclasses as dc
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
             "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

START = datetime(2025, 1, 15); DAYS, REPLAN, STEP = int(os.environ.get("DAYS", "3")), 6, 15
BIAS = float(os.environ.get("BIAS", "0"))
STARTS = tuple(map(float, os.environ.get("STARTS", "0,.2,.4").split(",")))  # K on the tank's first temperature
KNOWN = ("rad", "floor")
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
 # a 4-way valve's outlet 4 K under the store; a fire of 6 kW into the store 17-21 h that the plan does not know, its hours and 2 h after refused: the wood stay holds them
 "measured_4way": {**M, "drop": 4.}, "large_4way": {**L, "drop": 4.}, "one_rad_large_4way": one(.60, "rad", drop=4., **BIG),
 "measured_fire": {**M, "fire": 6.}, "large_fire": {**L, "fire": 6.}, "one_rad_large_fire": one(.60, "rad", fire=6., **BIG),
 "large_heat_low_fire": {**L, "fire": 6., "read": .85}, "large_4way_fire": {**L, "fire": 6., "drop": 4.}, "one_rad_fire": one(.17, "rad", fire=6.), "small_pump_fire": dict(ua=(.09, .33), loss=(.10, .08), kw=2.5, cop=3., tank=500., fire=6.),
 # a stove-size burn, hard to detect; a long one
 "measured_fire_small": {**M, "fire": 1.5}, "large_fire_small": {**L, "fire": 1.5}, "measured_fire_long": {**M, "fire": 6., "hours": (6, 22)},
 # today's value by name in Part 1; their stays hold them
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
# the wood furnace's own tank: modelled as one store with the pump's ("tank"), or as its own ("own", two zones only)
for _base in ("measured", "large", "small_pump", "one_rad", "one_rad_large", "large_4way", "large_heat_low", "measured_min19", "floor_rad_weak", "middling"):
    ROWS[_base + "_fire_tank"] = {**ROWS[_base], "fire": 6., "wood": "tank"}
    if "one" not in ROWS[_base]: ROWS[_base + "_fire_own"] = {**ROWS[_base], "fire": 6., "wood": "own"}
for _name in ("measured_fire_own", "measured_fire_tank", "large_fire_tank"):
    ROWS[_name + "_unseen"] = {**ROWS[_name], "flue": False}
# external heat detection switched off: the folded fire is neither seen nor refused
for _base in ("measured", "large", "middling", "floor_rad_weak", "one_rad"):
    ROWS[_base + "_fire_off"] = {**ROWS[_base], "fire": 6., "off": True}
ROWS = {n: {**r, "replan": 1} if "fire" in r else r for n, r in ROWS.items()}

if __name__ != "__main__" or sys.argv[1] not in ("all", "table"):
    import numpy as np
    import heatpump_optimizer.thermal_model as tm, heatpump_optimizer.valve_store as vs
    from heatpump_optimizer.emitter_evidence import EmitterEvidence, Reading
    from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
    from profiles import house, prices, weather, solve_inputs
    from heatpump_optimizer.external_heat import ExternalHeatConfig, ExternalHeatDetector, ExternalHeatObservation, wood_mean_temperature, wood_surplus_k

    def base_params(r):
        two = "one" not in r; k = r.get("told", r.get("kinds", KNOWN)); slab = k[1] == "floor" if two else r.get("told", r["one"]) == "floor"  # presets.py: the loop is the lower floor's
        p = tm.ThermalParameters.from_config(house(two_zone=two, buffer_tank_volume=r["tank"], mixing_valve_mode=r.get("mode", "manual")))
        kw = dict(max_electrical_power=r["kw"], cop_nominal=r["cop"], internal_gains=.2, window_area=0., dhw_enabled=bool(r.get("dhw")), mixing_valve_target=21.)
        if two: kw |= dict(upper_floor_heat_loss=r["loss"][0], lower_floor_heat_loss=r["loss"][1], upper_floor_thermal_mass=6., lower_floor_thermal_mass=6., inter_zone_transfer=r.get("exchange", .25), upper_floor_area_ratio=.5,
                           radiator_power_fraction={"floorfloor": 0., "radrad": 1.}.get("".join(k), .5), slab_thermal_mass=5. if slab else .5, slab_heat_transfer=.8 if slab else .3)
        else: kw |= dict(heat_loss_coefficient=r["loss"][0], room_thermal_mass=12., slab_thermal_mass=8. if slab else .5, slab_heat_transfer=1.5 if slab else .3)
        if "layout" in r: kw["topology_layout_override"] = r["layout"]
        named = {"rad": "radiators", "floor": "floor"}  # the answers as given; "told" on two floors: never answered
        kw |= dict(lower_floor_emitter=named[r.get("told", r["one"])]) if not two else {} if "told" in r else dict(upper_floor_emitter=named[k[0]], lower_floor_emitter=named[k[1]])
        kw |= dict(valve_flow_written=r.get("mode") == "smart_write")
        if r.get("wood") == "own": kw |= dict(wood_tank_configured=True, wood_tank_volume=500.)
        return dc.replace(p, **kw)

    def run(name, variant, offset):
        r = ROWS[name]; low_t = r.get("minimum", 20.); p = p0 = base_params(r); two = p0.two_zone_enabled; loss = r.get("true_loss", r["loss"]); L = sum(loss)
        kinds = r.get("kinds", KNOWN)
        fire, wood, replan = "fire" in r, r.get("wood"), r.get("replan", REPLAN); since, until = r.get("hours", (17, 21))
        det = ExternalHeatDetector(ExternalHeatConfig(enabled=not r.get("off"), wood_tank_volume_l=500.)) if fire else None
        flue = r.get("flue", wood is not None); Tw = Tw0 = 35.; Cw = 500. * 1.163e-3; model = tm.ThermalModel(p0)
        seen_h = forecast_kwh = burn_kwh = 0.; taken = lost = refused_kwh = 0.; peak = (0., 0.); drew = (0., 0.)  # drew: the last step's kW, and whether it heated
        ev = EmitterEvidence() if variant == "evidence" else None; at_move = None; most = 0.; why = "today"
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
        shown = [None, 0.]; pipe = Tb0 = Tb
        def room_c(): return (up + lo) / 2 + BIAS
        def detect(h, q_heat):  # one cycle of the coordinator's observation, at its quantities
            cop = model.compute_cop(ot[s]); rise = float(tm.delivered_heat_kw(p, max(cop, 1.0), p.max_electrical_power)) / p.buffer_tank_thermal_mass
            u = p.upper_floor_heat_loss + p.lower_floor_heat_loss_learned if p.two_zone_enabled else p.heat_loss_coefficient
            det.update(ExternalHeatObservation(now=START + timedelta(hours=h), buffer_temp=round(Tb, 1), commanded_power_kw=drew[0], measured_power_kw=drew[0] if drew[1] else 0.,
                buffer_max_rise_c_per_h=rise, override=since <= h % 24 < until if flue else None, outlet_temp=round(pipe, 1),
                wood_top=round(Tw + 2, 1) if wood else None, wood_bottom=round(Tw - 2, 1) if wood else None, hp_tank_temp=round(Tb, 1),
                space_demand_kw=max(0.0, u * p.house_heat_loss_scale * (room_c() - ot[s])), plant=p, pump_heat_kw=q_heat))
        def seen(t, tank, outlet):  # the two thermometers on the store and behind the valve: 0.1 K, or in steps of `coarse`; `slow`: the outlet's reading is renewed every so many hours
            g = r.get("coarse", .1)
            if shown[0] is None or t - shown[0] >= r.get("slow", 0.) - 1e-6: shown[:] = [t, outlet]
            return round(round(tank / g) * g, 2), round(round(shown[1] / g) * g, 2)
        for s in range(DAYS * 96):
            h = s / 4
            if fire:
                detect(h, r.get("read", 1.15) * drew[1]); seen_h += .25 * det.state.active
            due = s % (REPLAN * 4) == 0 or fire and (h - since + 1) % 24 < until - since + 4 and s % (replan * 4) == 0
            if due:
                solved = s
                if ev:
                    p = dc.replace(p0, emitter_evidence=ev.position); moved = h if moved is None and ev.index else moved
                model = tm.ThermalModel(p); sl = slice(s, s + 96); z = np.zeros(96)
                st = tm.ThermalState(room_temperature=(up + lo) / 2 + BIAS, slab_temperature=(Sl if kind(1) == "floor" else lo + 1.), outdoor_temperature=ot[s], upper_floor_temperature=up + BIAS, lower_floor_temperature=(up if "blind" in r else lo) + BIAS,
                                     buffer_tank_temperature=Tb, dhw_temperature=hw, dhw_hours_since_legionella=20.)
                free_kw = None
                if fire:
                    st = dc.replace(st, external_heat_active=det.suppressing, wood_tank_temperature=wood_mean_temperature(Tw + 2, Tw - 2) if wood == "own" else None)
                    if det.suppressing:
                        ahead = np.asarray(det.forecast_free_heat(96, STEP / 60, tank_modelled=p.two_tank_modelled), dtype=float)
                        if np.any(ahead > 0.0): free_kw = ahead; forecast_kwh += float(ahead[:4].sum()) * STEP / 60
                plan = HeatPumpOptimizer(model, cfg).optimize(inputs=solve_inputs(initial_state=st, prices=pr[sl], outdoor_temps=ot[sl], wind_speeds=z, precipitation=z, solar_radiation=z, start_time=START + timedelta(hours=h), external_heat_kw=free_kw))
            i = s - solved; kw = float(plan.power_schedule[i]); kd = float(plan.dhw_power_schedule[i]) if r.get("dhw") else 0.
            starts += kw + kd > .05 and not on; on = kw + kd > .05; flow = curve(ot[s])
            if r.get("mode") == "smart_write":
                vt = float(plan.valve_target_schedule[i]) if len(plan.valve_target_schedule) else 21.
                flow = model.flow_target_for_indoor(vt, ot[s])
            stands = r.get("stop") == "off" and kw <= .05 or r.get("stop") == "night" and (h % 24 >= 22 or h % 24 < 6)
            for mnt in range(15):
                q = kw * model.marginal_cop(ot[s], "buffer", Tb) if Tb < p0.buffer_max_temp else 0.
                cost += pr[s] * ((kw if q else 0.) + kd) * dt; mix = min((max(Tb, Tw) if wood else Tb) - r.get("drop", 0.), flow); burn = r.get("fire", 0.) * (since <= h % 24 < until); low = Tb if p0.slab_fed_direct and two else mix
                qu, ql = (0., 0.) if stands else (out(0, mix, up, Su) if r["ua"][0] else 0., out(1, low, lo, Sl) if r["ua"][1] else 0.)
                if wood:  # the valve mixes return water with the wood tank while that is the hotter, this minute no further down than the pump's
                    draw = qu + ql; take = min(draw, max(0., Tw - Tb) * Cw / dt); leak = vs.buffer_loss_kw(p0, Tw)
                    fed = min(burn, max(0., (95. - Tw) * Cw / dt + take + leak)); refused_kwh += dt * (burn - fed); burn = fed  # the furnace's thermal cut-out
                    lost += dt * (vs.buffer_loss_kw(p0, Tb) + leak + draw)
                    Tb, Tw = Tb + dt * (q - (draw - take) - vs.buffer_loss_kw(p0, Tb)) / C, Tw + dt * (burn - take - leak) / Cw
                else:
                    if fire: lost += dt * (vs.buffer_loss_kw(p0, Tb) + qu + ql)
                    Tb += dt * (q + burn - qu - ql - vs.buffer_loss_kw(p0, Tb)) / C
                if fire: taken += dt * (q + burn); burn_kwh += dt * burn; peak = max(peak[0], Tb), max(peak[1], Tw)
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
                if ev and mnt % 5 == 0:
                    tank_c, outlet_c = seen(h + mnt / 60, Tb, pipe); rooms = [round(2 * (t + BIAS)) / 2 for t in (up, up if "blind" in r else lo)]; was = ev.index
                    ev.observe(p, Reading(h + mnt / 60, tank_c, outlet_c, r.get("read", 1.15) * q, *rooms, ot[s], min(rooms), low_t, model.flow_target_for_indoor(21., ot[s]), refused=fire and (det.suppressing or bool(wood) and wood_surplus_k(Tw + 2, Tw - 2, tank_c) > 0.0)))
                    at_move = ev.follows if at_move is None and ev.index > was else at_move; most = max(most, ev.follows if ev.index == 0 else 0.)
                    why = ev.reason or "moved"
            drew = (kw + kd, q)
        # the one number: the bill, less the end heat at what it costs to make again, plus the solver's own comfort terms on the plant's true floors, per 15 min as the product does
        o = HeatPumpOptimizer(tm.ThermalModel(p0), cfg); t = np.array(track + [[up, lo]]); n = len(t) - 1; v = np.ones(n)
        comfort = float(np.sum(o._comfort_terms(t.mean(1), t[:, 0], t[:, 1], 21. * v, low_t * v, 23. * v, v)))
        slabs = sum((5. if two else 8.) * (x - 21) for i, x in ((0, Su), (1, Sl)) if kind(i) == "floor" and r["ua"][i])
        m0 = tm.ThermalModel(p0); To = float(ot[:96].mean()); cheap = float(np.percentile(pr[:96], 25))
        held = (6. * (up + lo - 42) + slabs + (.2326 * (hw - 52) if r.get("dhw") else 0.)) / float(m0.compute_cop(To)) + C * (Tb - 35) / float(m0.marginal_cop(To, "buffer", Tb))
        if wood: held += Cw * (Tw - Tw0) / float(m0.marginal_cop(To, "buffer", Tb))
        bill = cost - cheap * held
        extra = {}
        if fire:
            stored = C * (Tb - Tb0) + (Cw * (Tw - Tw0) if wood else 0.)
            extra = dict(fire_seen_h=seen_h, forecast_kwh=round(forecast_kwh, 2), burn_kwh=round(burn_kwh, 2), residual_pct=round(100 * (taken - lost - stored) / taken, 4),
                         peak_store_c=round(peak[0], 1), tw_max=round(peak[1], 1) if wood else None, burn_refused_kwh=round(refused_kwh, 2))
        return dict(**extra, row=name, variant=variant, start=offset, number=round(bill + comfort, 2), bill=round(bill, 2), under=round(under, 2), over=round(sum(max(0., max(x) - 23.) for x in track) / 4, 2), hottest=round(max(max(x) for x in track), 2), starts=int(starts),
                    hot=round(hw_min, 1) if r.get("dhw") else None, position=ev.position if ev else 0., moved=moved, windows=ev.windows if ev else 0, why=why, follow_at_move=None if at_move is None else round(at_move, 2), follow_most_while_held=round(most, 2) if ev else None)


def table(path):
    R = {}
    for l in open(path):
        d = json.loads(l); R.setdefault(d["row"], {}).setdefault(d["variant"], {})[d["start"]] = d
    rng = lambda v, k, f="{:.1f}": (lambda a: f.format(a[0]) if f.format(a[0]) == f.format(a[-1]) else f.format(a[0]) + " to " + f.format(a[-1]))(sorted(x[k] for x in v.values()))
    worse = 0
    print("row | today | after | mean change | noise (today's spread) | verdict | under 20 C, Kh | over 23 C, Kh | starts | hot water | position | first move, h | windows | reason")
    for name in ROWS:
        for var in ("evidence",):
            v, t = R.get(name, {}).get(var), R.get(name, {}).get("today")
            if not v or not t: continue
            ks = sorted(set(v) & set(t)); d = sum(v[k]["number"] - t[k]["number"] for k in ks) / len(ks); a = [t[k]["number"] for k in ks]; noise = max(a) - min(a)
            same = all(v[k]["number"] == t[k]["number"] and v[k]["position"] == 0 for k in ks); bad = d > noise and not same
            worse += bad and var == "evidence"
            pair = lambda k, f="{:.1f}": rng(t, k, f) + " -> " + rng(v, k, f)
            mv = [v[k]["moved"] for k in ks]
            print(f"{name} | {rng(t, 'number')} | {rng(v, 'number')} | {d:+.1f} | {noise:.1f} | {'same bits' if same else 'WORSE' if bad else 'better' if d < -noise else 'within noise'} | {pair('under')} | {pair('over')} | {pair('starts', '{:.0f}')}"
                  f" | {pair('hot') if t[ks[0]]['hot'] else '-'} | {rng(v, 'position')} | {', '.join('-' if m is None else f'{m:.0f}' for m in mv)} | {rng(v, 'windows', '{:.0f}')} | {', '.join(sorted({v[k]['why'] for k in ks}))}")
    print(f"RESULT rows={sum('evidence' in v for v in R.values())} worse={worse} unit=count")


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
        n, o = job; d = one_run(n, "evidence", o)
        if d and d["moved"] is None and (n, "today", o) not in have: book({**d, "variant": "today", "why": "today"})  # never moved: today's run
        one_run(n, "today", o)
    with ThreadPoolExecutor(os.cpu_count()) as ex: list(ex.map(go, [(n, o) for o in STARTS for n in only or ROWS]))


if __name__ == "__main__":
    if sys.argv[1] == "all": every(sys.argv[2], sys.argv[3:])
    elif sys.argv[1] == "table": table(sys.argv[2])
    else: print(json.dumps(run(sys.argv[1], sys.argv[2], float(sys.argv[3]))))
