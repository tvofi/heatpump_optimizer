# Set-point control laws judged in a closed loop with the real planner.
#
# Loop, one process per row, law and solve phase, in one-minute passes. At minute 0 and every 30 minutes at the phase
#   minute, HeatPumpOptimizer solves from the house's current true state, on the row's price and weather series (15-minute
#   steps, 24 h horizon, from the step containing now), told whether the pump's compressor runs. That result is the
#   coordinator's plan for the production pump_arbiter._arbitrate, with the arm's law as pa._feedback. The synthetic pump of
#   m4_effect.py (integrating speed loop, return control, start hysteresis, water node) answers, and its mean electrical kW
#   over the minute is what the house gets: a second ThermalModel, advanced one minute, hot water too where the row has it.
#   So the house is the product's own model, the pump and its water loop are independent of it, and planner and house share
#   prices and weather. The pump's lowest and highest draw are the house's. The pump's water node still loses heat to a
#   fixed 21 degC room (m4_effect.ROOM_C), not to the simulated one; its size per setup is m4_bar.PLANTS'. A hot-water
#   charge draws m4_effect's 2 kW (an on/off compressor: its full power). A throttling valve follows the plan's targets.
#   The set-point entity's minimum is m4_bar.py's 15 degC, so the gate is 20 degC on return (20 - 3 = 17 < 21, no idle
#   gate starts) and 25 degC on flow (pump_arbiter._gate_floor_c is hardcoded 25 degC; with space_hyst=3.0 and
#   ROOM_C=21.0, 25 - 3 = 22 > 21, so idle flow water cooling to 22 degC causes synthetic-plant gate starts, reported
#   separately as gate_starts).
# Metric: one number a run: sum(kWh * price), plus the optimizer's own comfort terms at its default weights on the true
#   room at the end of each 15-minute step, less the heat left in slab, room, buffer and tank over what main left at the
#   same phase, at optimizer._refill_price(prices) * heat / COP (the model's COP at the mean outdoor temperature).
#   Per row the mean of d = cost(arm) - cost(main) over the phases and its standard error, as m5_level.py's: WORSE: mean >
#   se and mean > 0.0005; BETTER: mean < -se. `starts`: compressor starts (`gstarts`: subset started at the gate).
#   `qual`: qualifying_passes/active_passes (on=True / on=True with power>=ran_kw); rows with active_passes=0 print
#   VACUOUS and do not count as partial-load coverage. `psteps`: 15-min steps booked strictly between 0 and max kW on
#   duty "space". `absdev_kw`: mean |kW drawn - kW booked| per 15-minute step, booked being the plan in force in each
#   minute. `maxroom`: highest K over the maximum / under the minimum. `under_h`: hours under the minimum. `dhw`:
#   lowest tank temperature / hours under the hot-water minimum.
#   On the arm's line, total is the sum of the row means; starts, under_h, kwh and dhw hours are sums over rows and phases.
# Command (repository root):
#   PYTHONPATH=tests/hastub python3 dev/audit/harnesses/m6_solver.py --arm p [--row 'floor/*' ...] [--phases 0,5,10]
#       [--hours N] [--jobs N] [--json FILE] [--null]
#   --arm takes m5_level.py's laws. --row is a fnmatch pattern over the row names (all rows without it).
# Controls: --null runs main against main and every d must be exactly 0. --arm bad must come out WORSE. Exit 1 where a
#   control does not do that. A setup the configuration cannot build is printed as SKIPPED.
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_v] = "1"

import argparse  # noqa: E402
import asyncio  # noqa: E402
import copy  # noqa: E402
import dataclasses  # noqa: E402
import fnmatch  # noqa: E402
import json  # noqa: E402
import multiprocessing as mp  # noqa: E402
import statistics  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
import weakref  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402
from types import SimpleNamespace  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m5_level as m5  # noqa: E402

arms, pa, bar, m4 = m5.arms, m5.pa, m5.bar, m5.arms.m4
# m4_rate.py, imported on the way, pins the arbiter's reader to a fixed clock; this loop keeps production's.
pa._reader = pa._reader.__defaults__[0]

from profiles import house, prices, solve_inputs, weather  # noqa: E402

from heatpump_optimizer import draw_range, duty_switch, hybrid_source, solve_gate, solve_lead, solve_record  # noqa: E402
from heatpump_optimizer.thermal_model import levels_clamped, probe_install  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig, _refill_price  # noqa: E402
from heatpump_optimizer.presets import (  # noqa: E402
    EMITTER_FLOOR, EMITTER_RADIATORS, STRUCTURE_MASONRY, STRUCTURE_TIMBER_CRAWLSPACE, STRUCTURE_TIMBER_SLAB,
    BuildingPreset, derive)
from heatpump_optimizer.flow_lift import FlowCurveBias, charge_offset_priors  # noqa: E402
from heatpump_optimizer.thermal_model import (  # noqa: E402
    ThermalModel, ThermalParameters, ThermalState, WeatherSeries, direct_limits)

START = datetime(2026, 1, 15, 0, 0, tzinfo=timezone.utc)
STEP = 15  # minutes
UNIT = ["return"]  # --unit: which water temperature the set-point entity holds, and which sensor is mapped
CYCLE = [30]  # --cycle: minutes between two solves, the entry's optimization_interval
HORIZON = 96
#: R13: the set-point entity's step and the water sensor's, K, and the heating start hysteresis read (0: none is read).
STEP_K, SENSOR_K, HYST_K = (float(os.environ.get(k, d)) for k, d in (("STEP_K", "1"), ("SENSOR_K", "1"), ("HYST_K", "0")))
#: The planner arm: "main" applies the learned floor as solve_record.solve_band does, "floor" wherever one is learned.
PLANNER = ["main"]
TRACK = {"room_temperature": 0, "slab_temperature": 1, "upper_floor_temperature": 2, "lower_floor_temperature": 3,
         "dhw_temperature": 4, "buffer_tank_temperature": 5, "wood_tank_temperature": 6}
DRAWS = {}


def band_of(draw, params, cfg, now_s):
    return draw_range.solve_band(draw, params, probe_install(cfg), now_s, applies_floor="floor" in PLANNER[0] or levels_clamped(cfg))


_EVIDENCE = draw_range.floor_evidence


def _loop_evidence(draw):
    """The proposal: under the power loop every ask at or under the floor in force is an ask for the least, as the loop aims there."""
    if not PLANNER[0].startswith("floor"):
        return _EVIDENCE(draw)
    f, n = draw_range.floor_in_force_kw(draw), min(draw.floor_since, len(draw.samples))
    got = [d for d, a, _ in draw._evidence(len(draw.samples) - n) if 0.0 < a <= (1.0 + draw_range.AGREE_TOLERANCE) * f]
    return draw_range._low_end_kw(got), len(got)


draw_range.floor_evidence = _loop_evidence


def relearned(old):
    """The settled record's samples folded again under the arm in hand."""
    new = draw_range.DrawRange()
    for (d, a), c in zip(old.samples, old.commands):
        new.observe(d, a, *old.config, c)
    new.idle.extend(old.idle)
    return new


#: The draw a run held over its plan on a coarse step at the last pass, kW: the set-point could not go under the water.
PINNED = [None]


def note_pinned(a, out):
    """The spike's own answer: ``power_loop.LoopState.held_kw``, as the coordinator asks it."""
    PINNED[0] = a[0].loop.held_kw(a[2]) if a[0].loop.run is not None else None


def held_params(params, band):
    """The proposal: while a run is pinned, the solve's lowest level is what it holds."""
    got = solve_record.band_fields(band)
    if "now" in PLANNER[0] and PINNED[0] is not None:
        got = {"max_electrical_power": band.max_kw, "min_electrical_power": min(max(band.min_kw, PINNED[0]), band.max_kw)}
    return got


def arm_config(config, band):
    on = PLANNER[0].startswith("clamp") or PLANNER[0].startswith("now") and PINNED[0] is not None or PLANNER[0].startswith("floor") and band.min_source == "metered"
    return dataclasses.replace(config, clamp_planned_levels=True) if on else config



def planner_of(config, params, band, cfg, inputs, in_force, now):
    """The solve's optimizer under the arm in hand, the level it was told and its inputs. ``rule`` asks the spike's own functions."""
    if PLANNER[0].startswith("rule"):
        own = dataclasses.replace(copy.deepcopy(params), **solve_record.band_fields(band))
        level = solve_record.run_level(PINNED[0], cfg, own, inputs.limits.power_caps_extra)
        inputs, level = led(config, own, inputs, band, level, in_force, now)
        config, own = solve_record.on_level(config, own, level)
        return HeatPumpOptimizer(ThermalModel(own), config), level, inputs
    inputs, _ = led(config, params, inputs, band, None, in_force, now)
    told = PINNED[0] if "now" in PLANNER[0] else None
    return HeatPumpOptimizer(ThermalModel(dataclasses.replace(copy.deepcopy(params), **held_params(params, band))), arm_config(config, band)), told, inputs


#: What a solve takes, s (``LEAD_S``): its plan lands that much later, through the product's own ``solve_lead`` and ``solve_gate``.
LEAD_S = float(os.environ.get("LEAD_S", "0"))


def expected_lead_s():
    gate = solve_gate.SolveGate()
    gate.lately_s.extend([LEAD_S] * solve_gate.LATELY_SOLVES)
    return solve_gate.expected_s(gate)


def led(config, params, inputs, band, level, in_force, now):
    """The record the solve gets where the plan lands ``LEAD_S`` later. Arm ``rule asked`` is round 2's shape: the part of a
    step that is gone counts at what the plan in force asked, on a level too."""
    lead, asked = expected_lead_s() if in_force is not None else 0.0, "asked" in PLANNER[0]
    record = solve_record.SolveRecord(config, params, inputs, dataclasses.replace(band, held_kw=None if asked else level))
    record = solve_lead.held_record(record, in_force, now, lead)
    return record.inputs, level if asked else record.band.held_kw


def landed(plan, limits, optimizer, asked):
    """``solve_lead.landed``; for ``rule asked`` with round 2's rule, which makes up the part that is gone on a level too."""
    params = optimizer.model.params
    was = SimpleNamespace(model=SimpleNamespace(params=dataclasses.replace(params, band_low_kw=None)))
    return solve_lead.landed(plan, limits, was if asked else optimizer)


def _derived(structure=STRUCTURE_TIMBER_SLAB, emitter=EMITTER_FLOOR):
    return derive(BuildingPreset(structure=structure, lower_emitter=emitter))


#: name -> (house() arguments, has hot water, m4_bar plant for the pump's water node, what the built model must say)
SETUPS = {
    "floor": (_derived(), False, "floor", {}),
    "radiators": (_derived(emitter=EMITTER_RADIATORS), False, "radiators", {}),
    "two_zone": (dict(two_zone=True), False, "zones shut", {"two_zone_enabled": True}),
    "buffer": (dict(_derived(), buffer_tank_volume=500.0), False, "buffer", {"buffer_is_store": False}),
    "buffer_valve": (dict(_derived(), buffer_tank_volume=500.0, mixing_valve_mode="smart_write"), False, "buffer",
                     {"buffer_is_store": True}),
    "light": (_derived(STRUCTURE_TIMBER_CRAWLSPACE), False, "light house", {}),
    "heavy": (_derived(STRUCTURE_MASONRY), False, "heavy house", {}),
    "on_off": (dict(_derived(), compressor_modulation="on_off", heat_pump_min_power=5.99), False, "on/off", {}),
    "floor_dhw": (_derived(), True, "floor", {"dhw_enabled": True}),
    "radiators_dhw": (_derived(emitter=EMITTER_RADIATORS), True, "radiators", {"dhw_enabled": True}),
    "buffer_valve_dhw": (dict(_derived(), buffer_tank_volume=500.0, mixing_valve_mode="smart_write"), True, "buffer",
                         {"buffer_is_store": True, "dhw_enabled": True}),
    "light_dhw": (_derived(STRUCTURE_TIMBER_CRAWLSPACE), True, "light house", {"dhw_enabled": True}),
    "heavy_dhw": (_derived(STRUCTURE_MASONRY), True, "heavy house", {"dhw_enabled": True}),
    "two_zone_dhw": (dict(two_zone=True), True, "zones shut", {"two_zone_enabled": True, "dhw_enabled": True}),
    "wood_4way": (dict(two_zone=True, buffer_tank_volume=500.0, mixing_valve_mode="smart_write", topology_layout="two_tank_4way",
                       wood_furnace_enabled=True, wood_tank_top_entity="sensor.wood_top", wood_tank_volume=500.0),
                  False, "buffer", {"topology_layout": "two_tank_4way", "wood_tank_configured": True}),
    "upper_direct": (dict(two_zone=True, buffer_tank_volume=500.0, mixing_valve_mode="smart_write",
                          topology_layout="valve_upper_direct_slab"), False, "zones shut",
                     {"topology_layout": "valve_upper_direct_slab"}),
    "combi": (dict(_derived(), buffer_tank_volume=500.0, mixing_valve_mode="smart_write", dhw_combi_tank_enabled=True),
              True, "buffer", {}),
    "source": (dict(_derived(), buffer_tank_volume=500.0, mixing_valve_mode="smart_write", hybrid_source_enabled=True,
                    hybrid_source_cost=0.9, hybrid_source_capacity_kw=6.0), False, "buffer", {"buffer_is_store": True}),
    "solar": (_derived(), False, "floor", {}),
}
#: Heat from the wood furnace into its tank, kW, and the hours it burns; solar surplus at noon, kW, and what an exported kWh pays.
BURN_KW, BURN_H = {"wood_4way": 8.0}, (17, 21)
SURPLUS_KW, EXPORT = {"solar": 3.0}, 0.3
SERIES = (("winter_typical", "winter_cold"), ("winter_moderate", "winter_mild"), ("shoulder", "shoulder"))
#: (Ki kW/(K min), stop margin K, the set-point entity's step K)
CELLS = ((0.04, 0.5, 0.5), (0.08, 2.0, 0.1), (0.2, 1.0, 0.5))
ROWS = {f"{name}/{price}": {"setup": name, "price": price, "weather": wx, "cell": CELLS[(s + i) % 3]}
        for s, name in enumerate(SETUPS) for i, (price, wx) in enumerate(SERIES)}


def entry(setup):
    """The whole config entry: the house, and the pump's entities as m4_effect's install names them."""
    over, dhw, _plant, _must = SETUPS[setup]
    cfg = {**house(**over), "dhw_enabled": dhw, "pump_duty_mode": "control", "space_setpoint_entity": m4.SET,
           "space_setpoint_unit": UNIT[0], "heat_pump_return_temp_entity": m4.RET, "heat_pump_power_entity": "sensor.m4_power",
           "heat_pump_mode_entity": m4.MODE, "space_setpoint_power_feedback": True, "optimization_interval": CYCLE[0], **({"clamp_planned_levels": True} if os.environ.get("CLAMP") else {})}
    if dhw:
        cfg.update({"dhw_setpoint_entity": m4.DHW, "dhw_temp_entity": m4.TANK})
    if UNIT[0] == "flow":
        cfg["heat_pump_supply_temp_entity"] = arms.SUP
    return cfg


def solve_config(cfg, coord=None):
    """The OptimizationConfig a scheduled solve reads: coordinator._solve_hubs' fields that this entry decides."""
    ec = EntryConfig.from_mapping(cfg)
    return dataclasses.replace(OptimizationConfig.from_mapping(cfg), price_risk_lambda=ec.price_risk_lambda,
                               cycling_cost=ec.compressor_cycling_cost, pv_export_price=ec.pv_export_price,
                               **(duty_switch._fields(None, ec) if coord is None else duty_switch.planner_fields(coord, ec)))


def build(setup):
    """The setup's configuration and the model's parameters from it, with coordinator._model_corrections' fields of a new
    install; ValueError where the model is not the one named."""
    _over, _dhw, _plant, must = SETUPS[setup]
    cfg = entry(setup)
    params = ThermalParameters.from_config(cfg)
    params = dataclasses.replace(params, flow_curve_indoor_target=cfg["target_temperature"],
                                 **FlowCurveBias().charge_fields(charge_offset_priors("heat_pump_supply_temp_entity" in cfg, params)))
    for key, want in must.items():
        if getattr(params, key) != want:
            raise ValueError(f"{key} is {getattr(params, key)}, not {want}")
    return cfg, params


def unread(setup):
    """The house's keys that change neither the model nor the solve's settings when left out, and are not the default."""
    def seen(cfg):
        return repr((ThermalParameters.from_config(cfg), solve_config(cfg)))
    cfg = entry(setup)
    blank = EntryConfig.from_mapping({})
    return [key for key in house(**SETUPS[setup][0]) if seen(cfg) == seen({k: v for k, v in cfg.items() if k != key})
            and cfg[key] != getattr(blank, key, None)]


class Pump(m4.Pump):
    """m4_effect's pump, also summing the electrical energy of each leg over a minute."""

    def minute(self, m):
        if UNIT[0] == "flow":
            self.c.hass.states.get(arms.SUP).state = f"{np.floor(self.cv() / SENSOR_K + 0.5) * SENSOR_K:.2f}"
        self.space_e = self.dhw_e = 0.0
        super().minute(m)

    def _sub(self, dt):
        super()._sub(dt)
        self.space_e += self.s * dt if self.run else 0.0
        self.dhw_e += self.DHW_KW * dt if self.dhw_run else 0.0


class Coord(m4.Coord):
    """m4_effect's install with the true state and the model's own parameters handed to the arbiter."""

    def __init__(self, model, config, state, cfg):
        super().__init__(None, water=28.0, tank=state.dhw_temperature)
        self.hass.states.get(m4.SET).attributes["min"] = int(os.environ.get("ENTITY_MIN", "15"))  # m4_bar.py's 15
        if UNIT[0] == "flow":
            self.hass.states._states[arms.SUP] = arms.FakeState("28.00", unit="°C")
        self.config = EntryConfig.from_mapping(cfg)
        self.model, self.params, self.state, self.opt_config = model, model.params, state, config

    def arbiter_inputs(self):
        return dataclasses.replace(super().arbiter_inputs(), thermal=self.model, params=self.params,
                                   state=self.state, opt_config=self.opt_config)


def _capture_caches(coord):
    """Collect module-level WeakKeyDictionary entries keyed on coord, coord.entry, or coord.hass."""
    keys = (coord, coord.entry, coord.hass)
    seen, found = set(), []
    for mod in list(sys.modules.values()):
        if mod is None or not getattr(mod, "__name__", "").startswith("heatpump_optimizer."):
            continue
        for val in list(vars(mod).values()):
            if not isinstance(val, weakref.WeakKeyDictionary) or id(val) in seen:
                continue
            seen.add(id(val))
            for role, key in enumerate(keys):
                if key in val:
                    found.append((val, role, val[key]))
    return found


def _clone_memo(root):
    """Pre-seed deepcopy memo with fresh loop-independent asyncio primitives (locks, futures, _Reads)."""
    memo, seen = {}, set()
    stack = [root]
    while stack:
        obj = stack.pop()
        oid = id(obj)
        if oid in seen:
            continue
        seen.add(oid)
        if isinstance(obj, asyncio.Lock):
            memo[oid] = asyncio.Lock()
            continue
        if isinstance(obj, asyncio.Future):
            memo[oid] = None
            continue
        if type(obj).__name__ == "_Reads" and type(obj).__module__.endswith(".store"):
            memo[oid] = type(obj)()
            continue
        if isinstance(obj, dict):
            stack.extend(obj.values())
        elif isinstance(obj, (list, tuple, set)):
            stack.extend(obj)
        elif hasattr(obj, "__dict__"):
            stack.extend(vars(obj).values())
    return memo


def _clone_snapshot(coord, pump, state, caches):
    """Deep-copy (coord, pump, state) and re-register their WeakKeyDictionary entries without os.fork()."""
    src = {"coord": coord, "pump": pump, "state": state, "vals": [v for _, _, v in caches]}
    bundle = copy.deepcopy(src, _clone_memo(src))
    c2, p2, s2, vals = bundle["coord"], bundle["pump"], bundle["state"], bundle["vals"]
    keys = (c2, c2.entry, c2.hass)
    for (wkd, role, _orig), v2 in zip(caches, vals):
        wkd[keys[role]] = v2
    return c2, p2, s2


def one(job):
    """One row at one solve phase: a settling time under main, then each law from a deep-copied snapshot."""
    tags, name, phase, hours, settle, UNIT[0], CYCLE[0] = job
    row = ROWS[name]
    setup, dhw = row["setup"], SETUPS[row["setup"]][1]
    m4.T0 = START
    m4.UNIT[0], (ki, margin, m4.ENTITY_STEP[0]) = UNIT[0], (*row["cell"][:2], STEP_K)
    cfg, params = build(setup)
    m4.F_KW, m4.P_KW = params.min_electrical_power, params.max_electrical_power
    m4.Pump.KI, m4.Pump.STOP_MARGIN, m4.Pump.CV = ki, margin, "supply" if UNIT[0] == "flow" else "return"
    m4.Pump.C_W, m4.Pump.UA = bar.PLANTS[SETUPS[setup][2]][:2]
    m4.Pump.DHW_KW = m4.P_KW if setup in ("on_off", "combi") else 2.0

    law, errors, q_stats = [m5.install("main")], [], [0, 0]

    def feedback(*a):
        if len(a) >= 5 and a[4]:
            q_stats[0] += 1
            pw = pa.finite_float(a[1].measured_power_kw)
            if pw is not None and pw >= pa.ran_kw(a[1]):
                q_stats[1] += 1
        try:
            out = law[0](*a)
            note_pinned(a, out)
            return out
        except Exception as err:  # the arbiter may swallow it, and the run would read as a result
            errors.append(repr(err))
            raise
    pa._feedback = feedback
    fresh_loop()

    # The planner and the house each have their own model of the same parameters.
    plant, target, combi = ThermalModel(params), cfg["target_temperature"], (params.combi_heat_stop_c is not None)
    first, minutes = int(settle * 60), int((settle + hours) * 60)
    span = minutes // STEP + HORIZON + 1

    def series(x):
        return np.tile(x, span // HORIZON + 1)[:span]
    price, hour_of = series(prices(row["price"], START)), (np.arange(span) * STEP / 60) % 24
    outdoor, wind, rain, solar = (series(a) for a in weather(row["weather"], START))
    burn = np.where((hour_of >= BURN_H[0]) & (hour_of < BURN_H[1]), BURN_KW.get(setup, 0.0), 0.0)
    surplus = SURPLUS_KW.get(setup, 0.0) * np.clip(np.sin((hour_of - 8) / 8 * np.pi), 0, None) * (hour_of < 16)
    export = EXPORT if surplus.any() else 0.0
    source, _reading = hybrid_source.forecast(EntryConfig.from_mapping(cfg), hybrid_source.HybridFlags(True, False), None, HORIZON,
                                              cooling=False)

    store = 50.0 if combi else 35.0
    state0 = ThermalState(room_temperature=target, slab_temperature=target + 1.0, outdoor_temperature=float(outdoor[0]),
                          upper_floor_temperature=target, lower_floor_temperature=target,
                          dhw_temperature=store if combi else 52.0, buffer_tank_temperature=store,
                          wood_tank_temperature=40.0 if params.wood_tank_configured else None,
                          dhw_start_hysteresis_k=5.0 if dhw else None, space_start_hysteresis_k=HYST_K or None)
    coord0 = Coord(ThermalModel(params), solve_config(cfg), state0, cfg)
    pump0 = Pump(coord0, water=28.0, tank=state0.dhw_temperature, space_hyst=float(os.environ.get("PUMP_START_K", "5")), dhw_hyst=5.0 if dhw else 1e9)
    bounds_of = solve_config(cfg)
    gate_c = pa._gate_c(coord0.arbiter_inputs())

    def follow(coord, pump, state, begin, end):
        """The closed loop from minute ``begin`` to ``end``; what it cost, its tracks and its counts."""
        q_stats[0] = q_stats[1] = 0
        started, starts, gate_starts, partial_steps = time.monotonic(), pump.starts, 0, 0
        steps, k0 = (end - begin) // STEP, begin // STEP
        draw, floors = relearned(DRAWS["draw"]) if begin else draw_range.DrawRange(), []
        lands, first_of = [], []  # the plans under way; what each asked where it landed, and the draw there and ten minutes on
        told = []  # (minute, the level held, the level the solve got)
        DRAWS["draw"] = DRAWS["draw"] if begin else draw
        booked, drawn, setpoints, plans = np.zeros(steps), np.zeros(steps), np.zeros(steps), []
        ends = {k: [] for k in ("room", "upper", "lower")}
        bill = kwh = under_h = over = below = dhw_under_h = 0.0
        dhw_min, solves, solve_s = state.dhw_temperature, 0, 0.0
        for m in range(begin, end):
            k = m // STEP
            state.outdoor_temperature, state.solar_radiation = float(outdoor[k]), float(solar[k])
            state.external_heat_active = bool(burn[k])
            pump.tank = state.dhw_temperature
            if m == 0 or m % CYCLE[0] == phase:
                began = time.monotonic()
                state.dhw_charge_under_way = pump.dhw_run
                cut = slice(k, k + HORIZON)
                fire = np.where(np.cumprod(burn[cut] > 0), burn[cut], 0.0)  # a fire is forecast once it burns, for what is left of it
                config = solve_config(cfg, coord)
                now_s = (START + timedelta(minutes=m)).timestamp()
                if m > begin and "split" in DRAWS and not (begin and m < begin + CYCLE[0]):
                    draw_range.fold(draw, coord.power, DRAWS["split"], params, frozen=False, distorted=False, defrost=False,
                                    command=pa._flow_command(coord.arbiter_inputs(), pump.held), span=draw_range.Span(now_s - 60 * CYCLE[0], now_s, pump.dhw_run))
                band = DRAWS["band"] = band_of(draw, params, cfg, now_s)
                floors.append((m, None if draw.floor_kw is None else round(draw.floor_kw, 3), None if PINNED[0] is None else round(PINNED[0], 2)))
                inputs = solve_inputs(
                    initial_state=copy.copy(state), prices=price[cut], outdoor_temps=outdoor[cut], wind_speeds=wind[cut],
                    precipitation=rain[cut], solar_radiation=solar[cut], start_time=START + timedelta(minutes=k * STEP),
                    external_heat_kw=fire if fire.any() else None, pv_surplus=surplus[cut] if surplus.any() else None)
                if source:
                    inputs = dataclasses.replace(inputs, forecast=dataclasses.replace(inputs.forecast, **source))
                if export:
                    config = dataclasses.replace(config, pv_export_price=export)
                optimizer, got_kw, inputs = planner_of(config, params, band, cfg, inputs, coord.plan, START + timedelta(minutes=m))
                told.append((m, None if PINNED[0] is None else round(PINNED[0], 2), None if got_kw is None else round(got_kw, 2)))
                if coord.plan is not None:  # coordinator._warm_seeded
                    optimizer._prev_shipped_plan = np.asarray(coord.plan.power_schedule, dtype=float).copy()
                band = DRAWS["band"]
                booked_plan = optimizer.optimize(inputs=dataclasses.replace(inputs, compressor_running=pump.run))
                coming = landed(booked_plan, inputs.limits, optimizer, "asked" in PLANNER[0])
                coming.solve_band = band.as_dict()
                if "stamp" in PLANNER[0]:  # the trap: the arbiter maps and aims by the told level too
                    coming.solve_band["planned_min_kw"] = held_params(params, band).get("min_electrical_power", band.min_kw)
                lands.append((m + int(LEAD_S // 60) if coord.plan is not None else m, coming, optimizer.config, got_kw, booked_plan))
                solve_s += time.monotonic() - began
                solves += 1
            while lands and lands[0][0] <= m:
                _, coming, coord.opt_config, on_kw, booked_plan = lands.pop(0)
                coord.plan = coming
                DRAWS["split"] = (float(coming.power_schedule[0]), float(coming.dhw_power_schedule[0]) if dhw else 0.0)
                j = int((START + timedelta(minutes=m) - coming.timestamps[0]).total_seconds() // (STEP * 60))
                first_of.append({"m": m, "level": on_kw, "booked": round(float(booked_plan.power_schedule[j]), 3),
                                 "asked": round(float(coming.power_schedule[j]), 3), "draw": round(float(pump.s if pump.run else 0.0), 3), "after": None})
            for row in first_of:
                if row["m"] + 10 == m:
                    row["after"] = round(float(pump.s if pump.run else 0.0), 3)
            plan, now = coord.plan, START + timedelta(minutes=m)
            i = int((now - plan.timestamps[0]).total_seconds() // (STEP * 60))
            sp_kw = float(plan.power_schedule[i])
            want = sp_kw + (plan.dhw_power_schedule[i] if dhw else 0.0)
            if m % STEP == 0:
                plans.append(round(float(want), 3))
                if 0.0 < sp_kw < m4.P_KW and pa.step_duty(plan, now) == "space":
                    partial_steps += 1
            prev_starts = pump.starts
            pump.minute(m)
            if pump.starts > prev_starts and pump.sp <= gate_c + 1e-6:
                gate_starts += pump.starts - prev_starts
            space_kw, dhw_kw = pump.space_e, pump.dhw_e  # kW*min over one minute: the minute's mean kW
            total = space_kw + dhw_kw
            booked[k - k0] += want / STEP
            drawn[k - k0] += total / STEP
            setpoints[k - k0] += pump.sp / STEP
            own = min(total, float(surplus[k]))
            bill += ((total - own) * price[k] + own * export) / 60.0
            kwh += total / 60.0

            valve = float(plan.valve_target_schedule[i]) if plan.valve_target_schedule else None
            hour, last = now.hour + now.minute / 60.0, []
            one_step = None if not source else dataclasses.replace(source["second_source"], capacity_kw=source["second_source"].capacity_kw[:1])
            tracks = plant.simulate_trajectory_with_dhw(
                state, np.array([space_kw]), np.array([dhw_kw]),
                WeatherSeries(outdoor_temps=outdoor[k:k + 1], wind_speeds=wind[k:k + 1], precipitation=rain[k:k + 1],
                              solar_radiation=solar[k:k + 1], external_heat_kw=burn[k:k + 1] if burn[k] else None,
                              second_source=one_step),
                step_hours=np.array([hour]), dt_hours=1 / 60, dhw_draw_rates=None if dhw else np.zeros(1),
                valve_targets=None if valve is None else np.array([valve]), end_state=last)
            if source:
                bill += float(tracks[7][0]) / 60.0 * float(source["source_cost"][0])
            for f in ("room_temperature", "slab_temperature", "upper_floor_temperature", "lower_floor_temperature",
                      "buffer_tank_temperature", "wood_tank_temperature") + (("dhw_temperature",) if dhw else ()):
                got = tracks[TRACK[f]]
                got = None if got is None else got[-1]
                setattr(state, f, None if got is None else float(got))

            zones = ((state.upper_floor_temperature, state.lower_floor_temperature) if params.two_zone_enabled
                     else (state.room_temperature,))
            low_c, high_c = bounds_of.get_temp_bounds(hour, now)
            under_h += (min(zones) < low_c) / 60.0
            below, over = max(below, low_c - min(zones)), max(over, max(zones) - high_c)
            if dhw:
                dhw_min = min(dhw_min, state.dhw_temperature)
                dhw_under_h += (state.dhw_temperature < params.dhw_min_temp) / 60.0
            if m % STEP == STEP - 1:
                ends["room"].append(state.room_temperature)
                ends["upper"].append(state.upper_floor_temperature)
                ends["lower"].append(state.lower_floor_temperature)
        if errors:
            raise RuntimeError(f"{name} phase {phase}: {errors[:3]}")

        # the optimizer's own comfort terms over the true trajectory, one sample at the end of each step
        whens = [START + timedelta(minutes=STEP * k) for k in range(k0, k0 + steps)]
        hod = [w.hour + w.minute / 60.0 for w in whens]
        targets = np.array([bounds_of.get_comfort_temp(h, w) for h, w in zip(hod, whens)])
        bounds = np.array([bounds_of.get_temp_bounds(h, w) for h, w in zip(hod, whens)])
        penalty, pull = HeatPumpOptimizer(ThermalModel(params), bounds_of)._comfort_terms(
            *(np.array([target] + ends[z]) for z in ("room", "upper", "lower")),
            targets, bounds[:, 0], bounds[:, 1], np.maximum(targets - bounds[:, 0], 1.0))

        p = params
        heat = p.slab_thermal_mass * state.slab_temperature + p.buffer_tank_thermal_mass * state.buffer_tank_temperature
        if p.two_zone_enabled:
            heat += (p.upper_floor_thermal_mass * state.upper_floor_temperature
                     + p.lower_floor_thermal_mass * state.lower_floor_temperature)
        else:
            heat += p.room_thermal_mass * state.room_temperature
        if dhw and not combi:  # a combi store is one node, counted above
            heat += p.dhw_tank_thermal_mass * state.dhw_temperature
        if state.wood_tank_temperature is not None:
            heat += p.wood_tank_thermal_mass * state.wood_tank_temperature
        cop = plant.compute_cop(float(np.mean(outdoor[k0:k0 + steps])))
        return {"floors": floors, "draw": draw.summary(), "bill": float(bill), "comfort": float(penalty + pull), "heat": float(heat),
                "heat_price": float(_refill_price(price[k0:k0 + steps]) / cop), "kwh": float(kwh),
                "starts": pump.starts - starts, "gate_starts": gate_starts,
                "qualifying_passes": q_stats[0], "active_passes": q_stats[1],
                "partial_booked_steps": partial_steps,
                "under_h": under_h, "above": float(over), "below": float(below), "dhw_min": float(dhw_min) if dhw else None,
                "dhw_under_h": dhw_under_h if dhw else None, "gap_sum": float(np.abs(drawn - booked).sum()), "gap_steps": steps,
                "booked": [round(float(x), 3) for x in booked], "drawn": [round(float(x), 3) for x in drawn],
                "setpoints": [round(float(x), 2) for x in setpoints], "plan_at_step_start": plans,
                "room": [round(float(x), 3) for x in ends["room"]], "clamped": bool(bounds_of.clamp_planned_levels),
                "solves": solves, "solve_s": solve_s / max(1, solves), "seconds": time.monotonic() - started,
                "coldest": min(min(ends[z]) for z in (("upper", "lower") if params.two_zone_enabled else ("room",))),
                "warmth": statistics.fmean(x for z in (("upper", "lower") if params.two_zone_enabled else ("room",)) for x in ends[z]),
                "told": list(told), "landings": first_of,
                "room_end": float(state.room_temperature), "slab_end": float(state.slab_temperature)}

    if first:
        at = follow(coord0, pump0, state0, 0, first)
        settled = {"settled_room": at["room_end"], "settled_slab": at["slab_end"]}
    else:
        settled = {}
    caches = _capture_caches(coord0)
    out = []
    for tag, spec in tags.items():
        c2, p2, s2 = _clone_snapshot(coord0, pump0, state0, caches)
        fresh_loop()
        law[0] = m5.MAIN
        PLANNER[0] = spec
        PINNED[0] = None
        errors.clear()
        word = {**follow(c2, p2, s2, first, minutes), **settled}
        out.append((tag, name, phase, word))
    return out


def fresh_loop():
    asyncio.run = asyncio.new_event_loop().run_until_complete


def judge(mine, main, keys, phases):
    """Per row: mean and se of d, the parts' mean change, starts; each run's cost is filled in on the way."""
    out = {}
    for k in keys:
        a, b = [mine[k, p] for p in phases], [main[k, p] for p in phases]
        for x, y in zip(a + b, b + b):
            x["end"] = -(x["heat"] - y["heat"]) * y["heat_price"]
            x["cost"] = x["bill"] + x["comfort"] + x["end"]
        d = [x["cost"] - y["cost"] for x, y in zip(a, b)]
        mean, se = m5.stat(d)
        out[k] = {"d": d, "mean": mean, "se": se, "worse": mean > se and mean > 0.0005, "better": mean < -se,
                  "parts": {n: statistics.fmean(x[n] - y[n] for x, y in zip(a, b)) for n in m5.PARTS},
                  "starts_main": sum(x["starts"] for x in b), "starts_arm": sum(x["starts"] for x in a),
                  "cost_main": statistics.fmean(x["cost"] for x in b), "cost_arm": statistics.fmean(x["cost"] for x in a)}
    return out


def report(name, judged, mine, main):
    def total(got, field):
        return sum(r[field] for r in got.values())

    def room(got):
        return f"+{max(r['above'] for r in got.values()):.2f}/-{max(r['below'] for r in got.values()):.2f}"

    def tank(got):
        wet = [r for r in got.values() if r["dhw_min"] is not None]
        return f"{min(r['dhw_min'] for r in wet):.1f}C/{sum(r['dhw_under_h'] for r in wet):.2f}h" if wet else "none"

    def gap(got):
        return total(got, "gap_sum") / max(1, total(got, "gap_steps"))
    rows = judged.values()
    print(f"RESULT arm={name} rows={len(judged)}"
          f" worse={sum(r['worse'] for r in rows)} better={sum(r['better'] for r in rows)}"
          f" sum_mean={sum(r['mean'] for r in rows):+.3f}"
          f" total main={sum(r['cost_main'] for r in rows):.3f} arm={sum(r['cost_arm'] for r in rows):.3f}"
          f" starts main={total(main, 'starts')} arm={total(mine, 'starts')}"
          f" gstarts main={total(main, 'gate_starts')} arm={total(mine, 'gate_starts')}"
          f" qual main={total(main, 'qualifying_passes')}/{total(main, 'active_passes')}"
          f" arm={total(mine, 'qualifying_passes')}/{total(mine, 'active_passes')}"
          f" absdev_kw main={gap(main):.3f} arm={gap(mine):.3f} maxroom main={room(main)} arm={room(mine)} K"
          f" under_h main={total(main, 'under_h'):.2f} arm={total(mine, 'under_h'):.2f}"
          f" dhw main={tank(main)} arm={tank(mine)} kwh main={total(main, 'kwh'):.2f} arm={total(mine, 'kwh'):.2f}")
    for k, r in judged.items():
        got, base = [v for (n, _), v in mine.items() if n == k], [v for (n, _), v in main.items() if n == k]
        q_m, a_m = sum(x["qualifying_passes"] for x in base), sum(x["active_passes"] for x in base)
        q_a, a_a = sum(x["qualifying_passes"] for x in got), sum(x["active_passes"] for x in got)
        p_m, p_a = sum(x["partial_booked_steps"] for x in base), sum(x["partial_booked_steps"] for x in got)
        g_m, g_a = sum(x["gate_starts"] for x in base), sum(x["gate_starts"] for x in got)
        word = "VACUOUS" if (a_m == 0 and a_a == 0) else "WORSE" if r["worse"] else "BETTER" if r["better"] else "same"
        print(f"  {word:7s} {k} mean={r['mean']:+.3f} se={r['se']:.3f} "
              + " ".join(f"{p}={r['parts'][p]:+.3f}" for p in m5.PARTS)
              + f" cost main={r['cost_main']:.3f} arm={r['cost_arm']:.3f}"
              + f" starts main={r['starts_main']} arm={r['starts_arm']} gstarts={g_m}/{g_a}"
              + f" qual={q_m}/{a_m}:{q_a}/{a_a} psteps={p_m}/{p_a}"
              + "".join(f" {f} main={statistics.fmean(x[f] for x in base):.2f} arm={statistics.fmean(x[f] for x in got):.2f}"
                        for f in ("under_h", "above", "kwh"))
              + (f" dhw main={min(x['dhw_min'] for x in base):.1f}C/{statistics.fmean(x['dhw_under_h'] for x in base):.2f}h"
                 f" arm={min(x['dhw_min'] for x in got):.1f}C/{statistics.fmean(x['dhw_under_h'] for x in got):.2f}h"
                 if base[0]["dhw_min"] is not None else ""))


def main():
    began = time.monotonic()
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", action="append", default=[])
    ap.add_argument("--row", action="append", help="fnmatch over the row names, repeatable")
    ap.add_argument("--phases", default="0,5,10,15,20,25")
    ap.add_argument("--hours", type=float, default=24.0)
    ap.add_argument("--settle", type=float, default=24.0, help="hours under main before the laws part")
    ap.add_argument("--unit", choices=("return", "flow"), default="return")
    ap.add_argument("--cycle", type=int, default=30, help="minutes between two solves, 10 to 120; phases stay under it")
    ap.add_argument("--null", action="store_true")
    ap.add_argument("--json")
    ap.add_argument("--jobs", type=int, default=os.cpu_count())
    a = ap.parse_args()
    UNIT[0], CYCLE[0], m4.UNIT[0] = a.unit, a.cycle, a.unit
    names = list(dict.fromkeys(a.arm))
    for spec in names:  # an unknown law fails here, not in a worker
        kept = [getattr(arms, g) for g in m5.GLOBALS]
        for g, v in zip(m5.GLOBALS, kept):
            setattr(arms, g, v)
    rows = [n for n in ROWS if not a.row or any(fnmatch.fnmatch(n, pat) for pat in a.row)]
    for setup in dict.fromkeys(ROWS[n]["setup"] for n in rows):
        try:
            build(setup)
            print(f"SETTINGS {setup} unread={unread(setup)}")
        except ValueError as err:
            print(f"SKIPPED {setup} {err}")
            rows = [n for n in rows if ROWS[n]["setup"] != setup]
    if not rows:
        sys.exit("no rows")
    phases = [int(p) for p in a.phases.split(",")]
    tags = {"main": "main", **{n: n for n in names}, **({"null": "main"} if a.null else {})}
    jobs = [(tags, r, p, a.hours, a.settle, a.unit, a.cycle) for r in rows for p in phases]
    got = {tag: {} for tag in tags}
    with mp.get_context("fork").Pool(a.jobs, maxtasksperchild=1) as pool:
        for runs_ in pool.imap_unordered(one, jobs, chunksize=1):
            for tag, key, phase, res in runs_:
                got[tag][key, phase] = res
    failed, out = 0, {}
    for tag in tags:
        if tag == "main" and len(tags) > 1:
            continue
        judged = judge(got[tag], got["main"], rows, phases)
        report(tag, judged, got[tag], got["main"])
        out[tag] = judged
        if tag == "null":
            nonzero = sum(d != 0 for r in judged.values() for d in r["d"])
            print(f"RESULT null: {nonzero} of {len(rows) * len(phases)} d are not exactly 0")
            failed += nonzero > 0
        if tag == "bad":
            red = any(r["worse"] for r in judged.values())
            print(f"RESULT control bad: {'WORSE, as it must' if red else 'NOT worse: the control failed'}")
            failed += not red
    runs = [r for tag in got.values() for r in tag.values()]
    print(f"TIME wall={time.monotonic() - began:.1f}s row-runs={len(runs)}"
          f" s_per_row_run={statistics.fmean(r['seconds'] for r in runs):.2f}"
          f" s_per_solve={statistics.fmean(r['solve_s'] for r in runs):.2f} processes={a.jobs}")
    if a.json:
        with open(a.json, "w") as f:
            json.dump({"phases": phases, "hours": a.hours, "rows": {r: ROWS[r] for r in rows}, "judged": out,
                       "runs": {tag: {f"{k}@{p}": r for (k, p), r in runs_.items()} for tag, runs_ in got.items()}}, f)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
