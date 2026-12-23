"""D6-s11 list B: do the Norwegian building/zones/thermal/tuning/weather/curve/rooms texts match production?

Command (from the export root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/probes_b.py
Expected: every probe HOLDS except those behind rows marked false (rows/b.tsv), 0 errored.
Baseline 3b7bae2f, machine "4-CPU Linux container".
"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from probe_lib import probe, main

import ast, asyncio, inspect, json, math
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS

import numpy as np

import harness
from heatpump_optimizer import (accuracy, config_flow as cf, const as C, cop_law, coordinator, external_heat as eh,
                                flow_lift, flow_meter, heat_curve, hybrid_source as hy, mixing_valve, optimizer as om,
                                presets, price_model, price_tiles, pump_schedule, room_source as rs, rooms, wear,
                                wood_fuel as wf, inputs as inp)
from heatpump_optimizer import thermal_model as tm
TP, TM = tm.ThermalParameters, tm.ThermalModel
NB = json.load(open("custom_components/heatpump_optimizer/translations/nb.json"))
HASS = harness.FakeHass()


def src(obj):
    return inspect.getsource(obj)


def fields(step, current=None):
    """{key: (marker, widget)} of one options page, sections flattened."""
    out = {}

    def walk(s):
        for k, v in s.schema.items():
            inner = getattr(v, "schema", None)
            if inner is not None and hasattr(inner, "schema"):
                walk(inner)
            else:
                out[str(k)] = (k, v)
    walk(cf._page_schema(step, current or {}, HASS))
    return out


def rng(step, key, current=None):
    c = fields(step, current)[key][1].config
    return c["min"], c["max"]


def default(step, key, current=None):
    d = fields(step, current)[key][0].default
    return d() if callable(d) else d


def label(path):
    x = NB
    for p in path.split("."):
        x = x[p]
    return x


def errs(submit, current=None):
    flow = cf.HeatPumpOptimizerOptionsFlow.__new__(cf.HeatPumpOptimizerOptionsFlow)
    return asyncio.run(flow._plumbing_errors(submit, current or {}))


VALVE = {C.CONF_MIXING_VALVE_MODE: mixing_valve.MODE_MANUAL}


# -- setup pages -------------------------------------------------------------
@probe
def building_menu_paths():
    s = src(cf.HeatPumpOptimizerConfigFlow.async_step_building)
    d = presets.derive(presets.BuildingPreset())
    opt = set(fields("thermal_model"))
    return ("building_describe" in s and '"thermal"' in s and set(d) >= {"house_thermal_mass", "slab_thermal_mass"}
            and {"house_thermal_mass", "slab_thermal_mass"} <= opt), f"source: menu; questionnaire derives {sorted(d)}; editable in options"


@probe
def zones_optional():
    s = src(cf.HeatPumpOptimizerConfigFlow.async_step_zones)
    keys = [k for k in ("radiator_power_fraction", "window_area", "lower_floor_thermal_mass", "upper_floor_thermal_mass") if k.upper() in s.upper()]
    return "vol.Optional" in s and "vol.Required" not in s and len(keys) == 4, f"source: all zones fields Optional {keys}"


@probe
def zones_toggle():
    on = tm.two_zone_from_config({C.CONF_TWO_ZONE_MODE: "on"})
    off = tm.two_zone_from_config({C.CONF_TWO_ZONE_MODE: "off", C.CONF_UPPER_FLOOR_THERMAL_MASS: 3, C.CONF_RADIATOR_POWER_FRACTION: .4})
    s = src(cf.HeatPumpOptimizerConfigFlow.async_step_zones)
    return on and not off and "TWO_ZONE_MODE_ON" in s and "TWO_ZONE_MODE_OFF" in s, f"on->{on} off with zone keys->{off}"


@probe
def zone_only_fields():
    # "two-zone only": a single-zone direct plant's weather curve must not read the zone losses.
    cfg = {C.CONF_UPPER_FLOOR_HEAT_LOSS: 0.5, C.CONF_LOWER_FLOOR_HEAT_LOSS: 0.5}
    a, b = TP.from_config({}), TP.from_config(cfg)
    ta = TM(a).flow_target_for_indoor(21.0, -10.0)
    tb = TM(b).flow_target_for_indoor(21.0, -10.0)
    return (not b.two_zone_enabled) and abs(ta - tb) < 1e-9, f"two_zone={b.two_zone_enabled}; single-zone curve flow {ta:.2f} -> {tb:.2f} when only the zone losses change"


@probe
def zone_mass_two_zone_only():
    r = {}
    for k in (C.CONF_UPPER_FLOOR_THERMAL_MASS, C.CONF_RADIATOR_POWER_FRACTION):
        p = TP.from_config({C.CONF_TWO_ZONE_MODE: "off", k: 0.9})
        r[k] = p.two_zone_enabled
    return not any(r.values()) and "_simulate_step_two_zone" in src(TM.simulate_step), f"source: two-zone step only; mode off -> {r}"


@probe
def zone_physics():
    p = TP.from_config({C.CONF_TWO_ZONE_MODE: "on"})
    s = src(tm)
    ok = "q_inter = p.inter_zone_transfer * (T_lower - T_upper)" in s and "num_upper / p.upper_floor_thermal_mass, num_lower / p.lower_floor_thermal_mass" in s
    ok &= p.upper_floor_thermal_mass < p.lower_floor_thermal_mass
    return ok, f"source: two-zone step; upper default {p.upper_floor_thermal_mass} < lower {p.lower_floor_thermal_mass}"


@probe
def inter_zone_warms_other():
    out = []
    for k in (0.05, 1.5):
        p = TP.from_config({C.CONF_TWO_ZONE_MODE: "on", C.CONF_INTER_ZONE_TRANSFER: k, C.CONF_RADIATOR_POWER_FRACTION: 1.0})
        m = TM(p)
        s = tm.ThermalState(room_temperature=21, slab_temperature=21, outdoor_temperature=0, upper_floor_temperature=21, lower_floor_temperature=21)
        for _ in range(24):
            s = m.simulate_step(s, 5.0, 0.0, 0.25) if False else m.simulate_step(state=s, electrical_power=5.0, outdoor_temp=0.0, dt_hours=0.25)
        out.append(s.lower_floor_temperature)
    return out[1] > out[0], f"radiators only upstairs: lower floor after 6h {out[0]:.2f} (k=.05) vs {out[1]:.2f} (k=1.5)"


@probe
def split_semantics():
    f0 = presets._radiator_fraction(presets.BuildingPreset(two_zone=True, upper_emitter="floor", lower_emitter="floor"))
    f1 = presets._radiator_fraction(presets.BuildingPreset(two_zone=True, upper_emitter="radiators", lower_emitter="radiators"))
    s = src(TM._simulate_step_two_zone)
    ok = "rad_fraction * " in s and "(1 - rad_fraction)" in s or "1.0 - rad_fraction" in s
    return ok and f0 == 0 and f1 == 1 and rng("thermal_model_zones", "radiator_power_fraction") == (0, 1) and C.DEFAULT_RADIATOR_POWER_FRACTION == 0.4, f"source: q_rad=frac*P; all-floor={f0}, all-rad={f1}, default {C.DEFAULT_RADIATOR_POWER_FRACTION}"


@probe
def area_ratio():
    d = presets.derive(presets.BuildingPreset(two_zone=True, upper_area_ratio=0.5))
    return C.DEFAULT_UPPER_FLOOR_AREA_RATIO == 0.5 and d["upper_floor_heat_loss"] == d["lower_floor_heat_loss"], f"ratio .5 -> equal losses {d['upper_floor_heat_loss']}/{d['lower_floor_heat_loss']}"


@probe
def litres():
    a = fields("building")["buffer_tank_volume"][1].config.get("unit_of_measurement")
    b = fields("hot_water_tank")["dhw_tank_volume"][1].config.get("unit_of_measurement")
    return a == "L" and b == "L", f"units {a} {b}"


@probe
def buffer_between():
    s = src(TM._simulate_step_two_zone)
    return "T_buf" in s and "q_floor" in s, "source: buffer node sits between pump heat and the emitter draws"


@probe
def buffer_store_rule():
    r = {(m, v): TP(mixing_valve_mode=m, buffer_tank_volume=v).buffer_is_store for m in ("none", "manual", "smart_read", "smart_write") for v in (99, 100)}
    want = {(m, v): m != "none" and v >= 100 for m, v in r}
    return r == want, f"store only throttling and >=100 L: {r == want}; default {C.DEFAULT_BUFFER_TANK_VOLUME} L"


# -- solar / weather ---------------------------------------------------------
@probe
def solar_formula():
    def q(**kw):
        return TM(TP(**kw)).compute_solar_gain(500.0)
    base = q(window_area=10, solar_orientation_factor=.5, solar_heat_gain_coefficient=.5)
    ok = math.isclose(base, 500 * 10 * .5 * .5 / 1000)
    ok &= q(window_area=10, solar_orientation_factor=1.0, solar_heat_gain_coefficient=.5) > base
    ok &= q(window_area=10, solar_orientation_factor=.5, solar_heat_gain_coefficient=.8) > base
    ok &= rng("thermal_model_zones", "solar_orientation_factor") == (0, 1)
    u = fields("building_preset")["window_area"][1].config.get("unit_of_measurement")
    return ok and u == "m²", f"gain=irr*area*orient*shgc/1000 ({base} kW), unit {u}"


@probe
def wind_loss():
    m = TM(TP(wind_sensitivity=0.1))
    r = [m.effective_heat_loss_coefficient(1.0, w) for w in (0, 1, 2)]
    hi = TM(TP(wind_sensitivity=0.2)).effective_heat_loss_coefficient(1.0, 8)
    s = src(om.HeatPumpOptimizer._power_to_displace_schedule)
    return math.isclose(r[1] - r[0], 0.1) and math.isclose(r[2] - r[1], 0.1) and hi > m.effective_heat_loss_coefficient(1.0, 8) and "wind_factor" in s, f"loss per m/s {r}; higher factor -> {hi:.2f} at 8 m/s"


@probe
def rain_loss():
    m = TM(TP(rain_heat_loss_multiplier=1.2))
    a, b = m.effective_heat_loss_coefficient(1.0, 0, 0.0), m.effective_heat_loss_coefficient(1.0, 0, 3.0)
    n = TM(TP(rain_heat_loss_multiplier=1.0)).effective_heat_loss_coefficient(1.0, 0, 3.0)
    return a == 1.0 and math.isclose(b, 1.2) and n == 1.0, f"dry {a}, 3 mm/h {b}, multiplier 1.0 -> {n}"


# -- thermal helps ------------------------------------------------------------
@probe
def mass_guidance():
    m = presets._STRUCTURE_MASS
    t = m[presets.STRUCTURE_TIMBER_SLAB]["fast"]
    s = m[presets.STRUCTURE_MASONRY]["fast"]
    return t == 0.02 and s >= 0.05, f"fast mass per m2: timber {t}, masonry {s}"


@probe
def slab_counted_apart():
    d = presets.derive(presets.BuildingPreset(heated_area_m2=100, lower_emitter="floor"))
    r = presets.derive(presets.BuildingPreset(heated_area_m2=100, lower_emitter="radiators"))
    fast, slow = 2.0, 5.5
    ok = math.isclose(d["house_thermal_mass"], fast) and d["slab_thermal_mass"] > slow
    ok2 = math.isclose(r["house_thermal_mass"], fast + slow) and r["slab_thermal_mass"] < 1
    return ok and ok2, f"floor: house {d['house_thermal_mass']} slab {d['slab_thermal_mass']}; radiators: house {r['house_thermal_mass']} loop {r['slab_thermal_mass']}"


@probe
def heat_loss_arith():
    m = TM(TP(heat_loss_coefficient=0.25))
    q = m.effective_heat_loss_coefficient(0.25) * 20
    return math.isclose(q, 5.0) and fields("thermal_model")["house_heat_loss_coefficient"][1].config["unit_of_measurement"] == "kW/°C", f"0.25*20 = {q} kW"


@probe
def radiator_vs_slab():
    r = presets.derive(presets.BuildingPreset(heated_area_m2=100, lower_emitter="radiators"))
    f = presets.derive(presets.BuildingPreset(heated_area_m2=100, lower_emitter="floor"))
    tr, tf = r["slab_thermal_mass"] / r["slab_heat_transfer"], f["slab_thermal_mass"] / f["slab_heat_transfer"]
    ok = math.isclose(r["slab_thermal_mass"], .2) and math.isclose(f["slab_thermal_mass"], 10) and math.isclose(r["slab_heat_transfer"], .2) and math.isclose(f["slab_heat_transfer"], 1.0) and tr < tf
    return ok, f"radiator {r['slab_thermal_mass']}/{r['slab_heat_transfer']} floor {f['slab_thermal_mass']}/{f['slab_heat_transfer']}; tau {tr:.1f}h vs {tf:.1f}h"


@probe
def slab_transfer_dynamics():
    out = []
    for k in (0.2, 2.0):
        m = TM(TP(slab_heat_transfer=k, slab_thermal_mass=10))
        s = tm.ThermalState(room_temperature=20, slab_temperature=20, outdoor_temperature=0)
        for _ in range(8):
            s = m.simulate_step(state=s, electrical_power=5.0, outdoor_temp=0.0, dt_hours=0.25)
        out.append(s.room_temperature)
    return out[0] < out[1], f"room after 2h of heating: transfer .2 -> {out[0]:.2f}, 2.0 -> {out[1]:.2f}"


@probe
def interval_replan():
    r = rng("tuning", "optimization_interval")
    s = src(coordinator.HeatPumpOptimizerCoordinator.__init__) + src(coordinator.HeatPumpOptimizerCoordinator)
    return "optimization_interval" in s and "timedelta(minutes=" in s, f"source: coordinator update interval from optimization_interval, range {r}"


def _solve(price_weight=1.0, comfort_weight=5.0, cheap=0.9, dear=1.2):
    import profiles
    cfg = om.OptimizationConfig(horizon_hours=24, time_step_minutes=30, target_temp=21.0, min_temp=19.0, max_temp=23.0,
                                price_weight=price_weight, comfort_weight=comfort_weight)
    opt = om.HeatPumpOptimizer(TM(TP()), cfg)
    n = cfg.n_steps
    prices = np.array([cheap if (i // 8) % 2 == 0 else dear for i in range(n)])
    return opt.optimize(inputs=profiles.solve_inputs(
        initial_state=tm.ThermalState(room_temperature=21, slab_temperature=23, outdoor_temperature=-2),
        prices=prices, outdoor_temps=np.full(n, -2.0), start_time=datetime(2026, 1, 12, 0, 0, tzinfo=timezone.utc))), prices


@probe
def price_weight_effect():
    out = []
    for w in (0.1, 5.0):
        res, pr = _solve(price_weight=w)
        p = np.asarray(res.power_schedule, float)
        rt = np.asarray(res.room_temp_trajectory, float)
        out.append((float((p * pr[:len(p)]).sum() / max(p.sum(), 1e-9)), float(rt.max() - rt.min())))
    return out[1][0] < out[0][0] and out[1][1] > out[0][1], f"(paid price, swing K) weight .1={out[0]} weight 5={out[1]}"


@probe
def comfort_band_norm():
    o = om.HeatPumpOptimizer(TM(TP()), om.OptimizationConfig(comfort_weight=5.0))
    t = np.full(5, 20.0)
    tgt = np.full(4, 21.0)
    c = [o._comfort_terms(t, t, t, tgt, np.full(4, 18.0), np.full(4, 24.0), np.full(4, b))[1] for b in (2.0, 6.0)]
    return c[1] < c[0] and "comfort_band" in src(om.HeatPumpOptimizer._comfort_terms_batch), f"pull cost same deviation: band 2 -> {c[0]:.3f}, band 6 -> {c[1]:.3f}"


@probe
def defaults_house():
    d = (C.DEFAULT_HOUSE_THERMAL_MASS, C.DEFAULT_HOUSE_HEAT_LOSS_COEFFICIENT, C.DEFAULT_SLAB_THERMAL_MASS, C.DEFAULT_SLAB_HEAT_TRANSFER)
    return d == (10.0, 0.15, 5.0, 0.8), f"defaults {d}"


# -- building page: valve -----------------------------------------------------
@probe
def building_page_groups():
    f = fields("building", {C.CONF_WOOD_FURNACE_ENABLED: True})
    need = {"mixing_valve_mode", "buffer_tank_volume", "buffer_max_temperature", "wood_tank_volume", "wood_tank_top_entity"}
    return need <= set(f), f"page holds {sorted(need & set(f))}"


@probe
def valve_none_default():
    d = default("building", "mixing_valve_mode")
    return d == "none" and label("selector.mixing_valve_mode.options.none") == "Ingen shuntventil" and not TP.from_config({}).cop_flow_carnot, f"default {d}"


@probe
def valve_single_two_zone():
    e1 = errs({C.CONF_MIXING_VALVE_MODE: "manual"})
    e2 = errs({C.CONF_MIXING_VALVE_MODE: "smart_write", C.CONF_MIXING_VALVE_WRITE_TARGET_KIND: "flow"})
    e3 = errs({C.CONF_MIXING_VALVE_WRITE_TARGET_KIND: "flow"}, {C.CONF_TWO_ZONE_MODE: "on"})
    return not e1 and e2.get(C.CONF_MIXING_VALVE_WRITE_TARGET_KIND) == "flow_target_needs_two_zone" and not e3, f"single-zone valve ok {e1}; flow single {e2}; flow two-zone {e3}"


@probe
def off_defaults():
    r = (C.DEFAULT_FLOW_CURVE_COP_ENABLED, C.DEFAULT_ROOM_LIFT_ENABLED, C.DEFAULT_NO_COOLING_CIRCUIT)
    return r == (False, False, False), f"flow_curve, room_lift, no_cooling defaults {r}"


@probe
def flow_curve_on():
    a = TP.from_config({C.CONF_FLOW_CURVE_COP_ENABLED: True})
    b = TP.from_config({C.CONF_FLOW_CURVE_COP_ENABLED: True, **VALVE})
    m = TM(a)
    base = m.curve_flow_temp(-10.0)
    a.flow_curve_bias = 5.0
    lifted = m.curve_flow_temp(-10.0)
    c0 = TM(TP.from_config({})).compute_cop(-10.0)
    c1 = m.compute_cop(-10.0)
    return a.flow_curve_cop and not b.flow_curve_cop and math.isclose(lifted - base, 5.0) and c1 <= c0, f"direct on {a.flow_curve_cop}, valve {b.flow_curve_cop}; supply {base:.1f}+bias->{lifted:.1f}; COP {c0:.2f}->{c1:.2f}"


@probe
def flow_curve_watch():
    def coord(supply_ent, supply):
        ctx = NS(_thermal_params=NS(flow_curve_cop=True, cop_map=None), _config=NS(heat_pump_supply_temp_entity=supply_ent),
                 _current_state=NS(outdoor_temperature=0.0))
        return NS(_ctx=ctx, _flow_bias=NS(last_supply_c=supply), _thermal_model=NS(lift_factor=lambda o, s: 0.8))
    w = coordinator._watch_lift
    r = (w(coord("sensor.s", 45.0), False), w(coord("sensor.s", None), False))
    return r[0] is not None and r[0][0] == 0.8 and r[1] is None, f"fresh -> {r[0]}; unreadable -> {r[1]}"


@probe
def flow_bias_bounds():
    lo = flow_lift.FlowBias() if hasattr(flow_lift, "FlowBias") else None
    cls = next(v for v in vars(flow_lift).values() if isinstance(v, type) and "bias_k" in getattr(v, "__annotations__", {}))
    fold = next(n for n, v in vars(cls).items() if callable(v) and "measured_supply" in str(inspect.signature(v)) and "curve_supply" in str(inspect.signature(v)))
    out = []
    for meas, curve in ((0.0, 50.0), (75.0, 25.0)):
        o = cls()
        for _ in range(20):
            getattr(o, fold)(meas, curve)
        out.append(o.bias_k)
    return out == [-15.0, 50.0] and flow_lift.FLOW_SUPPLY_MAX_C == 75.0, f"bias clamps {out} (curve 50 -> -15; curve 25 -> 75 supply)"


@probe
def flow_curve_refused_with_valve():
    e = errs({C.CONF_FLOW_CURVE_COP_ENABLED: True, **VALVE})
    return e.get(C.CONF_FLOW_CURVE_COP_ENABLED) == "flow_curve_needs_direct_plant", str(e)


@probe
def valve_modes():
    sel = mixing_valve.SELECTABLE_MODES
    names = [label(f"selector.mixing_valve_mode.options.{m}") for m in sel]
    s = src(coordinator.HeatPumpOptimizerCoordinator._command_valve_target)
    ok = names == ["Ingen shuntventil", "Satt for hånd", "Lest fra en sensor", "Styrt av optimalisereren"]
    ok &= "MODE_SMART_WRITE" in s and "mixing_valve_write_entity" in s
    return ok, f"source: only smart_write writes; labels {names}"


@probe
def valve_target():
    p = TP.from_config({})
    s = src(coordinator.HeatPumpOptimizerCoordinator._command_valve_target)
    ok = p.mixing_valve_target == 0.0 and "params.mixing_valve_target or params.comfort_ceiling" in s and p.comfort_ceiling == C.DEFAULT_MAX_TEMP
    ok &= rng("building", "mixing_valve_target") == (0, 30)
    return ok, f"source: 0 -> comfort ceiling {p.comfort_ceiling}; range 0-30 °C indoor"


@probe
def valve_target_entity():
    s = src(coordinator.HeatPumpOptimizerCoordinator)
    import re
    hits = [l.strip() for l in s.splitlines() if "mixing_valve_target_entity" in l or "CONF_MIXING_VALVE_TARGET_ENTITY" in l]
    return bool(hits), f"source: {hits[:2]}"


@probe
def valve_write():
    s = src(coordinator.HeatPumpOptimizerCoordinator._command_valve_target)
    v = mixing_valve.ValveTarget() if not inspect.signature(mixing_valve.ValveTarget).parameters else None
    cls = mixing_valve.ValveTarget
    obj = cls.__new__(cls)
    obj.commanded_c, obj.problem, obj.epsilon_k = None, None, 0.1
    sent = []

    async def arm():
        return True

    async def send(t):
        sent.append(t)
        return None

    async def go():
        for t in (21.0, 21.0, 22.0):
            await obj.command(t, arm, send)
    asyncio.run(go())
    dom = cf.setup_slots.ASSIGNABLE_KEYS[C.CONF_MIXING_VALVE_WRITE_ENTITY]
    return sent == [21.0, 22.0] and {"number", "climate"} <= set(dom) and "if not entity_id" in s, f"sends {sent}; domains {list(dom)}"


@probe
def valve_write_kind():
    s = src(coordinator.HeatPumpOptimizerCoordinator._command_valve_target)
    d = default("building", "mixing_valve_write_target_kind")
    f = TM(TP.from_config({C.CONF_TWO_ZONE_MODE: "on"})).flow_target_for_indoor(21.0, -10.0)
    return d == "indoor" and "flow_target_for_indoor" in s and f > 21, f"default {d}; flow converts 21 °C -> {f:.1f}"


@probe
def buffer_ceiling():
    p = TP.from_config({C.CONF_BUFFER_MAX_TEMP: 50.0, **VALVE, C.CONF_BUFFER_TANK_VOLUME: 200})
    m = TM(p)
    s = tm.ThermalState(room_temperature=23, slab_temperature=25, outdoor_temperature=5, buffer_tank_temperature=49.0)
    for _ in range(8):
        s = m.simulate_step(state=s, electrical_power=5.0, outdoor_temp=5.0, dt_hours=0.25)
    return s.buffer_tank_temperature <= 50.0 + 1e-6, f"buffer after 2h full power {s.buffer_tank_temperature:.2f} with max 50"


# -- plant room ----------------------------------------------------------------
@probe
def tank_room():
    p = TP.from_config({C.CONF_TANK_ROOM_TEMP: 5.0})
    p.buffer_room_current = None
    a = p.buffer_room_temp
    p.buffer_room_current = -3.0
    b = p.buffer_room_temp
    s = src(tm)
    ok = a == 5.0 and b == -3.0 and p.tank_room_temp == 5.0 and C.DEFAULT_TANK_ROOM_TEMP == 20.0
    ok &= "q_wood_loss = p.wood_tank_heat_loss_coefficient * (T_w - p.tank_room_temp)" in s and "p.dhw_inlet_reference, False, p.tank_room_temp" in s
    return ok, f"buffer room: number {a}, live probe {b}; wood/DHW keep tank_room_temp {p.tank_room_temp}; default {C.DEFAULT_TANK_ROOM_TEMP}"


# -- combi ---------------------------------------------------------------------
BASE = {C.CONF_DHW_COMBI_TANK_ENABLED: True, C.CONF_DHW_ENABLED: True, C.CONF_BUFFER_TANK_VOLUME: 100, **VALVE}


@probe
def combi_needs():
    def act(**kw):
        return TP.from_config({**BASE, **kw}).combi_tank_active
    r = [act(), act(**{C.CONF_MIXING_VALVE_MODE: "none"}), act(**{C.CONF_BUFFER_TANK_VOLUME: 99}), act(**{C.CONF_DHW_ENABLED: False}),
         act(**{C.CONF_TWO_ZONE_MODE: "on", C.CONF_WOOD_FURNACE_ENABLED: True, C.CONF_DHW_WOOD_COIL_ENABLED: True, C.CONF_WOOD_TANK_TOP_ENTITY: "sensor.a"})]
    return r == [True, False, False, False, False], f"active, no valve, 99 L, no DHW, wood coil = {r}"


@probe
def combi_volume_and_probe():
    p = TP.from_config({**BASE, C.CONF_BUFFER_TANK_VOLUME: 300})
    s = src(coordinator.tank_levels)
    return p.buffer_store_volume == 300 + p.combi_potable_volume_l and "return level, level" in s, f"store = buffer {p.buffer_tank_volume}+potable {p.combi_potable_volume_l}; source: one level read for both"


@probe
def erp_arith():
    return (65 - 20) == 45 and C.DEFAULT_TANK_ROOM_TEMP == 20 and C.DHW_COOLING_REFERENCE_AMBIENT_TEMP == 20, "65-20 = 45 K, reference room 20 °C"


@probe
def combi_presets():
    P = C.COMBI_TANK_PRESETS
    a = cf._combi_preset_fill({C.CONF_DHW_COMBI_TANK_TYPE: "tank_in_tank"}, {})
    b = cf._combi_preset_fill({C.CONF_DHW_COMBI_TANK_TYPE: "custom", C.CONF_COMBI_DHW_EFFECTIVENESS: .5}, {})
    eff = tuple(P[k].effectiveness for k in ("internal_coil", "tank_in_tank", "external_station"))
    ok = a[C.CONF_COMBI_DHW_EFFECTIVENESS] == .95 and C.CONF_COMBI_POTABLE_VOLUME_L in a and b[C.CONF_COMBI_DHW_EFFECTIVENESS] == .5
    ok &= eff == (.85, .95, .75) and P["external_station"].potable_volume_l == 0 and rng("building", "combi_dhw_effectiveness") == (.1, 1.0)
    ok &= label("selector.dhw_combi_tank_type.options.custom") == "Egendefinert" and label("selector.dhw_combi_tank_type.options.internal_coil").startswith("Intern spiral")
    return ok, f"fill {a}; eff {eff}; station potable {P['external_station'].potable_volume_l}; range {rng('building','combi_dhw_effectiveness')}"


@probe
def combi_eff_formula():
    p = TP.from_config({**BASE, C.CONF_COMBI_DHW_EFFECTIVENESS: 0.5, C.CONF_DHW_INLET_TEMP: 8})
    st = p.dhw_store
    tap, cold = st.tap_temp_for_store(58.0), 8.0
    eps = (tap - cold) / (58.0 - cold)
    return abs(eps - 0.5) < 0.02, f"eps from tap {tap:.1f}: {eps:.3f} (set .5)"


@probe
def combi_measure_labels():
    a, b = label("options.step.hot_water_tank.title"), label("options.step.hot_water_tank.sections.inlet.data.dhw_inlet_temp")
    return a == "Varmtvannsbereder og tilløp" and b == "Temperatur på kaldtvannstilløpet", f"{a} -> {b}"


@probe
def legionella_3l():
    def on(v, force=False):
        p = TP.from_config({**BASE, C.CONF_DHW_LEGIONELLA_ENABLED: True, C.CONF_COMBI_POTABLE_VOLUME_L: v, C.CONF_DHW_COMBI_LEGIONELLA_FORCE: force})
        return p.legionella_cycle_active
    r = (on(3), on(3.5), on(0), on(3, True))
    return r == (False, True, False, True), f"potable 3, 3.5, 0, 3+force -> {r}"


# -- wood ------------------------------------------------------------------------
WOOD = {C.CONF_WOOD_FURNACE_ENABLED: True, C.CONF_DHW_ENABLED: True, C.CONF_DHW_WOOD_COIL_ENABLED: True}


@probe
def wood_coil():
    two = {**WOOD, **VALVE, C.CONF_TWO_ZONE_MODE: "on"}
    a = TP.from_config({**two, C.CONF_WOOD_TANK_TOP_ENTITY: "sensor.a"})
    b = TP.from_config(two)
    ok = a.two_tank_modelled and a.dhw_coil_active and not b.two_tank_modelled and not b.dhw_coil_active
    return ok, f"with probe coil {a.dhw_coil_active} (two-tank {a.two_tank_modelled}); without {b.dhw_coil_active}"


def _det(**kw):
    d = eh.ExternalHeatDetector(eh.ExternalHeatConfig(enabled=True, **kw))
    return d


def _obs(t, dhw, **kw):
    sig = inspect.signature(eh.ExternalHeatObservation)
    base = dict(now=t, dhw_temp=dhw, buffer_temp=None, commanded_power_kw=0.0)
    base.update(kw)
    for n, pm in sig.parameters.items():
        if n not in base and pm.default is inspect.Parameter.empty:
            base[n] = None
    return eh.ExternalHeatObservation(**base)


@probe
def detection_idle_rise():
    d = _det()
    t = datetime(2026, 1, 1, tzinfo=timezone.utc)
    for i in range(5):
        d.update(_obs(t + timedelta(minutes=15 * i), 40 + i))
    return d.state.active and d.suppressing, f"4 K/h rise with compressor off -> active={d.state.active}"


@probe
def dhw_suppression():
    from heatpump_optimizer import dhw_planner
    s = src(dhw_planner)
    ok = 'getattr(initial_state, "external_heat_active"' in s and "schedule = np.where(mask, 0.0, schedule)" in s
    return ok, "source: dhw_planner zeroes covered discretionary DHW steps while external_heat_active"


@probe
def override_trusted():
    d = _det()
    t = datetime(2026, 1, 1, tzinfo=timezone.utc)
    d.update(_obs(t, 40, override=True))
    on = d.state.active
    d.update(_obs(t + timedelta(minutes=15), 60, override=False))
    off = d.state.active
    d2 = _det()
    for i in range(5):
        d2.update(_obs(t + timedelta(minutes=15 * i), 40 + i, override=False))
    return on and not off and not d2.state.active, f"override yes->{on}, no->{off}, rise+no->{d2.state.active}"


@probe
def flue_age():
    age = C.INPUT_MAX_AGE_MINUTES[C.CONF_EXTERNAL_HEAT_ENTITY]
    s = src(coordinator.HeatPumpOptimizerCoordinator._external_heat_override)
    ok = age == 60 and "max_age_minutes=UNBOUNDED" in s and "probe.stale" in s and "return None" in s
    return ok, f"source: numeric horizon {age} min, flag read unbounded"


@probe
def min_rise_threshold():
    t = datetime(2026, 1, 1, tzinfo=timezone.utc)
    r = []
    for mr in (1.5, 6.0):
        d = _det(min_rise_c_per_h=mr)
        for i in range(5):
            d.update(_obs(t + timedelta(minutes=15 * i), 40 + i))
        r.append(d.state.active)
    return r == [True, False], f"4 K/h with threshold 1.5/6 -> {r}"


@probe
def decay_hold():
    t = datetime(2026, 1, 1, tzinfo=timezone.utc)
    r = []
    for dm in (30.0, 180.0):
        d = _det(decay_minutes=dm)
        d.update(_obs(t, 40, override=True))
        d.update(_obs(t + timedelta(minutes=5), 40, override=False))
        d._decay(t + timedelta(minutes=65))
        r.append(d.suppressing)
    return r == [False, True], f"60 min after release: decay 30 -> {r[0]}, 180 -> {r[1]}"


@probe
def outlet_displacement():
    d = _det()
    t = datetime(2026, 1, 1, tzinfo=timezone.utc)
    d.update(_obs(t, 40, override=True, outlet_temp=45.0, hp_tank_temp=30.0, wood_top=70.0, wood_bottom=60.0, space_demand_kw=4.0))
    st = d.state
    full = st.displacement
    d2 = _det()
    d2.update(_obs(t, 40, override=True, outlet_temp=45.0, hp_tank_temp=None, wood_top=70.0, space_demand_kw=4.0))
    lv = coordinator.tank_levels(False, inp.InputReading.__new__(inp.InputReading), inp.InputReading.__new__(inp.InputReading), None, t) if False else None
    s = src(coordinator.HeatPumpOptimizerCoordinator._update_external_heat) if hasattr(coordinator.HeatPumpOptimizerCoordinator, "_update_external_heat") else src(coordinator)
    ok = 0 < full < 1 and d2.state.displacement == 0.0 and "tank_levels(ctx._thermal_params.combi_tank_active, dhw, buffer" in s
    return ok, f"mix fraction {full:.3f} of demand; without pump-side temp {d2.state.displacement}; source: pump side = buffer (combi: DHW too)"


@probe
def wood_pct_and_packing():
    a = wf.useful_kwh_m3("mixed", "packed", 75)
    r = {k: v["loose"] / v["packed"] for k, v in wf.WOOD_KWH_M3.items()}
    ok = math.isclose(a, 1700 * .75) and all(math.isclose(x, .6) for x in r.values()) and fields("building", WOOD)["wood_furnace_efficiency"][1].config["unit_of_measurement"] == "%"
    return ok, f"useful {a} at 75 %; loose/packed {r}"


@probe
def wood_lead():
    t = datetime(2026, 1, 1, 12, tzinfo=timezone.utc)
    a = wf.lighting_window(t, t - timedelta(hours=5), 45)
    b = src(wf._attach_windows)
    bs = src(__import__("heatpump_optimizer.binary_sensor", fromlist=["x"]).WoodCheaperBinarySensor)
    name = label("entity.binary_sensor.wood_cheaper.name")
    return a == (t - timedelta(minutes=45), t) and "lighting_start" in bs and name == "Ved: billigere enn varmepumpe", f"lead 45 -> {a[0].time()}; sensor '{name}' publishes lighting_start"


@probe
def wood_off_hides():
    on = set(fields("building", {C.CONF_WOOD_FURNACE_ENABLED: True}))
    off = set(fields("building", {C.CONF_WOOD_FURNACE_ENABLED: False, C.CONF_WOOD_TANK_TOP_ENTITY: "sensor.a"}))
    gone = on - off
    lone = wf.wood_furnace_on({C.CONF_WOOD_TANK_VOLUME: 500})
    kept = cf._clear_absent({C.CONF_WOOD_FURNACE_ENABLED: False}, "building", {C.CONF_WOOD_FURNACE_ENABLED: False, C.CONF_WOOD_TANK_TOP_ENTITY: "sensor.a"})
    ok = {"wood_tank_top_entity", "external_heat_detection_enabled", "wood_price_sek_m3"} <= gone and C.CONF_WOOD_TANK_TOP_ENTITY not in kept and not lone
    return ok, f"hidden {len(gone)} fields; stored probe not nulled {C.CONF_WOOD_TANK_TOP_ENTITY not in kept}; lone volume on={lone}"


@probe
def wood_price():
    base = {C.CONF_WOOD_TANK_TOP_ENTITY: "sensor.t", C.CONF_EXTERNAL_HEAT_ENABLED: True, C.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.o", C.CONF_WOOD_FURNACE_ENABLED: True, C.CONF_WOOD_TYPE: "mixed", C.CONF_WOOD_PACKING: "packed", C.CONF_WOOD_FURNACE_EFFICIENCY: 75}
    none = wf.wood_fuel_sek_per_kwh(base)
    some = wf.wood_fuel_sek_per_kwh({**base, C.CONF_WOOD_PRICE_SEK_M3: 1000})
    return none is None and some is not None and math.isclose(some, 1000 / (1700 * .75), rel_tol=1e-3), f"empty -> {none}; 1000/m3 -> {some}"


@probe
def wood_volume_bounds():
    t = datetime(2026, 1, 1, tzinfo=timezone.utc)
    r = []
    for v in (100.0, 1000.0):
        d = _det(wood_tank_volume_l=v)
        d.update(_obs(t, 40, override=True, hp_tank_temp=30.0, wood_top=70.0, wood_bottom=60.0, outlet_temp=60.0, space_demand_kw=8.0))
        r.append(sum(d.forecast_free_heat(48, .25)) * .25)
    return r[0] < r[1], f"forecast free kWh with 100 L {r[0]:.2f} vs 1000 L {r[1]:.2f}"


@probe
def wood_type_default():
    return C.DEFAULT_WOOD_TYPE == "mixed" and label("selector.wood_type.options.mixed") == "Blandet", C.DEFAULT_WOOD_TYPE


# -- hybrid ----------------------------------------------------------------------
HY = {C.CONF_HYBRID_SOURCE_ENABLED: True, C.CONF_BUFFER_TANK_VOLUME: 200, **VALVE}


@probe
def hybrid_layout():
    ok_cfg = hy.refusal(HY)
    no_valve = hy.refusal({**HY, C.CONF_MIXING_VALVE_MODE: "none"})
    wood = hy.refusal({**HY, C.CONF_WOOD_FURNACE_ENABLED: True})
    two = hy.refusal({**HY, C.CONF_WOOD_FURNACE_ENABLED: True, C.CONF_WOOD_TANK_TOP_ENTITY: "sensor.a"})
    return ok_cfg is None and bool(no_valve) and bool(wood) and bool(two), f"valve+1 tank {ok_cfg}; none {no_valve}; wood {wood}; two-tank {two}"


@probe
def hybrid_no_switching():
    s = src(hy)
    return "async_call" not in s and "services" not in s, "source: hybrid_source makes no service call"


@probe
def hybrid_reopen():
    off = set(fields("building", {}))
    on = set(fields("building", {C.CONF_HYBRID_SOURCE_ENABLED: True}))
    return "hybrid_source_cost" not in off and "hybrid_source_cost" in on, f"settings shown only once stored: {sorted(on - off)[:3]}"


@probe
def hybrid_cost():
    ok = lambda v: NS(ok=True, value=v)
    a = hy.cost_per_kwh({C.CONF_HYBRID_SOURCE_COST: 1.0}, ok(2.0))
    b = hy.cost_per_kwh({C.CONF_HYBRID_SOURCE_COST: 1.0}, NS(ok=False, value=2.0))
    c = hy.cost_per_kwh({C.CONF_HYBRID_SOURCE_COST: 1.0})
    return (a, b, c) == (2.0, 1.0, 1.0), f"fresh entity {a}, stale {b}, unset {c}"


@probe
def hybrid_availability():
    f = hy.HybridFlags()
    r = [hy.availability_reason(f, cooling=False, mapped=False, state=None, stale=False),
         hy.availability_reason(f, cooling=False, mapped=True, state=True, stale=False),
         hy.availability_reason(f, cooling=False, mapped=True, state=None, stale=False),
         hy.availability_reason(f, cooling=False, mapped=True, state=False, stale=False)]
    return r[0] is None and r[1] is None and r[2] and r[3], f"unmapped/on/unknown/off reasons {r}"


@probe
def hybrid_step_numbers():
    a = hy._available_step({C.CONF_HYBRID_SOURCE_CAPACITY_KW: 0, C.CONF_HYBRID_SOURCE_HOLD_TEMP: 0})
    d = default("building", "hybrid_source_design_spread", {C.CONF_HYBRID_SOURCE_ENABLED: True})
    return a.capacity_kw == math.inf and a.hold_temp_c is None and d == 5.0, f"cap 0 -> {a.capacity_kw}; hold 0 -> {a.hold_temp_c}; spread default {d}"


@probe
def hybrid_dhw():
    s = src(hy.freeze_fields)
    return '"hybrid_owns_dhw": reason is None and bool(config.get(CONF_HYBRID_SOURCE_OWNS_DHW))' in s, "source: owns_dhw acts only while available"


# -- circulation -----------------------------------------------------------------
def _sp(**kw):
    base = dict(plan_heat_now=False, plan_heat_next=False, curve_driven=False, zone_temps=[22.0], floor_temp=19.0, outdoor_temp=5.0)
    base.update(kw)
    return pump_schedule.space_pump_should_run(**base)[0]


@probe
def circulation_rails():
    r = (_sp(), _sp(plan_heat_now=True), _sp(outdoor_temp=-1.0), _sp(zone_temps=[19.1]))
    dom = cf.setup_slots.ASSIGNABLE_KEYS[C.CONF_SPACE_PUMP_ENTITY]
    return r == (False, True, True, True) and "switch" in dom, f"idle,planned,frost,near floor -> {r}; domains {list(dom)}"


@probe
def circulation_any_room():
    # A room of the room list (#3616) sitting at its floor must keep the pump running.
    s = src(coordinator.HeatPumpOptimizerCoordinator)
    seg = s[s.index("on, reason = pump_schedule.space_pump_should_run("):][:600]
    state = NS(room_temperature=22.0, upper_floor_temperature=18.0, lower_floor_temperature=18.0)
    z = pump_schedule.zone_temps(state, False)
    return "readings_of" in seg or "rooms." in seg, f"source: rails get zone_temps(state) = {z} only; the room list is not passed"


# -- room sources ----------------------------------------------------------------
@probe
def room_source_refusal():
    e = rs.refusal({"room_source_a_kind": "masonry"})
    ok = rs.refusal({"room_source_a_kind": "masonry", C.CONF_ROOM_SOURCE_A_SURFACE_ENTITY: "sensor.s"})
    return "room_source_needs_input" in e.values() and not ok, f"kind only {e}; with probe {ok}"


@probe
def room_source_zone():
    r = (rs._zone_weights("upper", True, .5), rs._zone_weights("lower", True, .5))
    return r == ((1, 0), (0, 1)), str(r)


@probe
def room_source_probes():
    a = rs.specs({"room_source_a_kind": "masonry", C.CONF_ROOM_SOURCE_A_SURFACE_ENTITY: "sensor.s", C.CONF_ROOM_SOURCE_A_POWER_ENTITY: "sensor.p", C.CONF_ROOM_SOURCE_A_FLAG_ENTITY: "switch.f"})
    b = rs.specs({"room_source_a_kind": "air-to-air", C.CONF_ROOM_SOURCE_A_SURFACE_ENTITY: "sensor.s", C.CONF_ROOM_SOURCE_A_POWER_ENTITY: "sensor.p"})
    two = rs.specs({"room_source_a_kind": "stove", "room_source_b_kind": "electric-panel"})
    ok = a[0].surface_entity and a[0].power_entity is None and a[0].flag_entity == "switch.f" and b[0].power_entity and b[0].surface_entity is None
    return bool(ok) and [s.slot for s in two] == ["a", "b"], "surface probe for stored kinds, power meter for instant, flag either; slots independent"


@probe
def room_source_numbers():
    sp = rs.specs({"room_source_a_kind": "masonry", C.CONF_ROOM_SOURCE_A_SURFACE_ENTITY: "sensor.s"})[0]
    t = datetime(2026, 1, 1, tzinfo=timezone.utc)
    st = rs._step_stored(sp, rs.SlotState(), NS(value=41.0), None, None, None, "estimated", 21.0, t, .25)
    ok = math.isclose(st.release_kw, sp.surface_coeff * 20)
    inst = rs.specs({"room_source_a_kind": "air-to-air", C.CONF_ROOM_SOURCE_A_POWER_ENTITY: "sensor.p"})[0]
    i = rs._step_instant(inst, NS(value=1.0), None, None, None, "measured", t, .25)
    ok &= i.release_kw == inst.factor == 3.0
    e, d, _ = rs._integrate_flag_stored(rs.replace(sp, decay_hours=1e6), 0.0, t, t, t + timedelta(hours=sp.burn_hours), sp.burn_hours)
    ok &= math.isclose(e, sp.firing_kwh, rel_tol=1e-3)
    e2, _, _ = rs._integrate_flag_stored(rs.replace(sp, decay_hours=4.0), 10.0, None, None, t, 4.0)
    ok &= math.isclose(e2, 10 * math.exp(-1))
    fill = cf._room_source_preset_fill({"room_source_a_kind": "stove"}, {})
    ok &= fill.get("room_source_a_surface_coeff") == 0.08 and fill.get("room_source_a_firing_kwh") == 8.0
    return ok, f"release coeff*excess {st.release_kw:.2f}; factor*power {i.release_kw}; burn stores {e:.1f} kWh; e-fold ok; fill {len(fill)} keys"


@probe
def room_source_rated_bound():
    sp = rs.specs({"room_source_a_kind": "masonry", C.CONF_ROOM_SOURCE_A_SURFACE_ENTITY: "sensor.s", "room_source_a_rated_kw": 0.5})[0]
    st = rs.SlotState(release_kw=3.0, stored_kwh=30.0)
    f = rs.slot_forecast(sp, st, 8, .25)
    return float(f.max()) <= 0.5 + 1e-9, f"rated 0.5 kW, stored 30 kWh releasing 3 kW: forecast peak {float(f.max()):.2f} kW"


@probe
def room_source_rated_flag():
    sp = rs.specs({"room_source_a_kind": "electric-panel", C.CONF_ROOM_SOURCE_A_FLAG_ENTITY: "switch.f", "room_source_a_rated_kw": 1.7})[0]
    st = rs._step_instant(sp, None, NS(flag=True), None, None, "estimated", datetime(2026, 1, 1, tzinfo=timezone.utc), .25)
    return st.release_kw == 1.7, f"flag only -> {st.release_kw} kW"


# -- tuning ------------------------------------------------------------------------
@probe
def tuning_labels():
    a = label("options.step.tuning.sections.weights.data.comfort_weight")
    return a == "Hvor strengt temperaturen skal holdes", a


@probe
def cycling_cost():
    s = src(om.HeatPumpOptimizer)
    return om.OptimizationConfig(cycling_cost=1.5).start_price == 1.5 and om.OptimizationConfig().start_price == 0 and C.DEFAULT_CYCLING_COST == 0.0, "start price = cycling cost 1.5; default 0"


@probe
def starts_sensor():
    from heatpump_optimizer import sensor
    d = sensor.CompressorStartsSensor._attr_entity_registry_enabled_default
    n = label("entity.sensor.compressor_starts.name")
    return d is False and n == "Kompressor: starter", f"{n} enabled_default={d}"


@probe
def wear_price():
    a, b = wear.wear_price_per_start(20000, 100000), wear.wear_price_per_start(0, 100000)
    order = list(fields("tuning"))
    ok = math.isclose(a, .2) and b == 0 and order.index("compressor_replacement_cost") < order.index("compressor_rated_starts")
    return ok, f"20000/100000={a}; cost 0 -> {b}; field order {order[order.index('compressor_cycling_cost'):][:3]}"


@probe
def wear_floor():
    c = coordinator.HeatPumpOptimizerCoordinator
    def eff(on, cost):
        o = NS(effective_config=NS(compressor_cycling_cost=cost), _config=NS(wear_autotune_enabled=on), _wear_price=lambda: 0.3)
        o._ctx = o
        return c._effective_cycling_cost(o)
    r = (eff(True, .1), eff(True, .5), eff(False, .1))
    return r == (.3, .5, .1), f"autotune floor: {r}"


def _margins(mae_trust, sigma):
    c = coordinator.HeatPumpOptimizerCoordinator
    o = NS(_config=NS(confidence_margins_enabled=True), _opt_config=NS(time_step_minutes=60),
           _accuracy=NS(trust=lambda: mae_trust, sigma=lambda lead: sigma))
    o._ctx = o
    return c._confidence_margins(o, 3)


@probe
def margins_history():
    s = src(accuracy)
    ok = "def sigma" in s and _margins(0.5, 0.0) is None and _margins(1.0, 0.6) is None
    return ok, "source: sigma(lead) from own history; none without history or with full trust"


@probe
def margins_exact_error():
    m = _margins(0.5, 0.6)
    cap = _margins(0.0, 3.0)
    return math.isclose(float(m[0]), 0.6) and math.isclose(float(cap[0]), 0.8), f"expected error 0.6 K, trust 0.5 -> margin {float(m[0]):.2f} K; cap {float(cap[0])}"


@probe
def price_shape_beyond():
    s = src(price_model.extend_price_series)
    return "model.predict(when, level)" in s and C.DEFAULT_PRICE_PRIOR_ENABLED, "source: unknown steps = learned shape (prior default on)"


@probe
def price_risk():
    s = src(om.HeatPumpOptimizer)
    return "risk = self.config.price_risk_lambda * _padded_nonneg(price_sigma" in s and "np.where(price_known, 0.0, risk)" in s and C.DEFAULT_PRICE_RISK_LAMBDA == 0.0, "source: lambda*sigma on unknown steps only; 0 adds nothing (default 0)"


@probe
def price_tiles_set():
    cfg = NS(**{k: 21.0 for k in ("target_temp", "comfort_temp_day", "comfort_temp_night")}, comfort_temp_day_weekend=None, comfort_temp_night_weekend=None, holiday_comfort_day=None, holiday_comfort_night=None)
    sp = price_tiles.specs(cfg, 4.0)
    s = src(coordinator.HeatPumpOptimizerCoordinator._maybe_refresh_price_tile)
    ok = [n for n, _ in sp] == ["target_minus_1", "target_plus_1", "power_cap_75"] and sp[0][1]["target_temp"] == 20 and sp[2][1]["power_cap_kw"] == 3.0
    return ok and price_tiles.HORIZON_DAYS == 30 and "price_tiles.take(" in s, f"{[n for n,_ in sp]}, averaged over {price_tiles.HORIZON_DAYS} days, one per solve"


@probe
def price_tiles_every_solve():
    specs = [("target_minus_1", {"a": 1}), ("target_plus_1", {"a": 2}), ("power_cap_75", {"power_cap_kw": 3.0})]
    turn = price_tiles.rotation(NS.__new__(type("O", (), {})))
    t = datetime(2026, 1, 1, tzinfo=timezone.utc)
    got = [price_tiles.take(turn, specs, t + timedelta(minutes=30 * i)) for i in range(6)]
    none = sum(g is None for g in got)
    return none == 0, f"6 solves 30 min apart: {none} priced no tile (cap tile held by its {price_tiles.STEADY_REFRESH_HOURS} h clock)"


@probe
def price_tiles_cost():
    s = src(coordinator.HeatPumpOptimizerCoordinator._maybe_refresh_price_tile)
    return C.DEFAULT_PRICE_TILES_ENABLED is False and 'steady="power_cap_kw" in overrides' in s and "three for the cap tile" in s, "source: default off; cap tile asks steady pair (1+2 solves)"


# -- heat curve ----------------------------------------------------------------
@probe
def curve_three_ways():
    r = [heat_curve.commanded(c) for c in ({C.CONF_ECL110_DISPLACE_SET_TOPIC: "a"}, {C.CONF_ECL110_COMMAND_TOPIC: "b"}, {C.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.x"}, {})]
    s = src(heat_curve.publish)
    d = src(om.HeatPumpOptimizer._power_to_displace_schedule)
    ok = r == [True, True, True, False] and "publish_ecl110_topics" in s and "write_persistent if persistent else write_displace" in s and "d_min + p_norm * (d_max - d_min)" in d
    return ok, f"sinks {r}; source: topics and entity both written; displace rises with planned power"


@probe
def curve_topics():
    calls = []

    class S:
        async def async_call(self, d, s, data, blocking=True):
            calls.append((data["topic"], data["payload"]))
    h = NS(services=S())
    asyncio.run(heat_curve.publish_ecl110_topics(h, "", "", 1, False, 3, {}))
    none = list(calls)
    asyncio.run(heat_curve.publish_ecl110_topics(h, "set", "cmd", 1, True, 3, {"a": 1}))
    s = src(coordinator.HeatPumpOptimizerCoordinator._async_setup_ecl110_state_subscription)
    return none == [] and calls[0] == ("set", "3") and json.loads(calls[1][1]) == {"a": 1} and "_ecl110_state_topic" in s, f"empty -> {none}; else {calls}"


@probe
def curve_clip():
    s = src(coordinator.HeatPumpOptimizerCoordinator.async_publish_ecl110_command)
    return "np.clip(displace_value, self._ecl110_displace_min, self._ecl110_displace_max)" in s and rng("heat_curve", "ecl110_displace_min")[1] == 0 and rng("heat_curve", "ecl110_displace_max")[0] == 0, "source: command clipped to [min,max]; min<=0<=max"


@probe
def curve_pid():
    r = []
    for tau in (0.5, 6.0):
        o = om.HeatPumpOptimizer(TM(TP(ecl110_pid_time_constant_hours=tau)), om.OptimizationConfig())
        r.append(o._power_to_displace_schedule(np.full(4, 5.0), np.full(4, 5.0))[0])
    return r[0] > r[1], f"first step displace tau .5 -> {r[0]}, tau 6 -> {r[1]}"


@probe
def curve_entity_kinds():
    cfg = NS(heat_curve_displace_entity="number.x", heat_curve_target_kind="offset")
    a = heat_curve._restorer(cfg)
    b = heat_curve._restorer(NS(heat_curve_displace_entity="number.x", heat_curve_target_kind="persistent"))
    s = src(__import__("heatpump_optimizer.off_restore", fromlist=["x"]))
    dom = cf.setup_slots if False else None
    return a.neutral == 0.0 and b.baseline_of is heat_curve._baseline_reading and "unload" in s, f"offset neutral {a.neutral}; persistent restores captured baseline"


@probe
def curve_persistent_band():
    s = src(heat_curve.write_persistent)
    ok = "heat_curve_persistent_band_k" in s and rng("heat_curve", "heat_curve_persistent_band_k", {C.CONF_HEAT_CURVE_TARGET_KIND: "persistent"}) == (.5, 5)
    return ok, "source: write_persistent bounds b +- band"


@probe
def curve_offset_band():
    R = inp.NumberReading
    sig = inspect.signature(R)
    r = R(**{k: {"value": 0.0, "unit": "K", "lo": -10.0, "hi": 10.0}.get(k) for k in sig.parameters})
    a = heat_curve.offset_target(r, 9.0, 3.0)[0]
    b = heat_curve.offset_target(r, -9.0, 3.0)[0]
    return (a, b) == (3.0, -3.0) and C.DEFAULT_HEAT_CURVE_OFFSET_BAND_K == 3.0 and C.DEFAULT_HEAT_CURVE_PERSISTENT_BAND_K == 3.0, f"±9 K clipped to {a},{b}; both defaults 3"


@probe
def curve_persistent_quota():
    s = src(heat_curve.write_persistent) + src(heat_curve)
    d = C.DEFAULT_HEAT_CURVE_PERSISTENT_WRITES_PER_DAY
    ok = d == 12 and 12 * 365 < 7000 and 19 * 366 <= 7000 and 20 * 365 > 7000
    return ok, f"default {d}; 19*365={19*365}, 20*365={20*365} against 7000"


@probe
def curve_persistent_writes():
    s = src(heat_curve.write_persistent)
    w = src(heat_curve._write_persistent_target)
    ok = "writes_today(state, now) + 2 > budget" in w and "heat_curve_persistent_writes_per_day" in w and "_record_write" in src(heat_curve._persistent_restored)
    return ok, "source: refuse when count+2 > budget (0,1 write nothing); restore counted"


@probe
def curve_dwell():
    s = src(heat_curve._write_persistent_target)
    return "heat_curve_persistent_min_dwell_minutes" in s and C.DEFAULT_HEAT_CURVE_PERSISTENT_MIN_DWELL_MINUTES == 60, "source: next write waits min dwell; default 60"


@probe
def curve_retain_qos():
    s = src(heat_curve.publish_ecl110_topics)
    return '"retain": bool(retain)' in s, "source: retain flag passed to mqtt.publish"


# -- thermal_model page -----------------------------------------------------------
@probe
def thermal_only_setup():
    page = set(fields("thermal_model")) - {"after_save"}
    setup = set()
    for fn in (cf.HeatPumpOptimizerConfigFlow.async_step_thermal, cf.HeatPumpOptimizerConfigFlow.async_step_building_extras):
        s = src(fn)
        for k in dir(C):
            if k.startswith("CONF_") and k + ":" in s:
                setup.add(getattr(C, k))
    setup |= {C.CONF_HEAT_PUMP_COP_NOMINAL, C.CONF_HEAT_PUMP_MAX_POWER, C.CONF_HEAT_PUMP_MIN_POWER}
    extra = sorted(page - setup)
    return not extra, f"page fields never asked at setup: {extra}"


@probe
def empty_not_saved():
    f = fields("thermal_model", {})
    bad = [k for k, (m, _w) in f.items() if k != "after_save" and callable(m.default) and k not in ("compressor_modulation", "heat_pump_cop_map", "heat_pump_cop_map_includes_defrost", "cop_learning_enabled")]
    out = cf._page_schema("thermal_model", {}, HASS)({})
    return not bad and not [k for k in out if k not in ("after_save",) and out[k] not in ({},)] or set(out) <= {"after_save"}, f"empty submit -> {out}; defaulted numeric rows {bad}"


@probe
def zone_value_arms_two_zone():
    vals = {}
    for k in ("upper_floor_heat_loss", "lower_floor_heat_loss", "upper_floor_thermal_mass", "lower_floor_thermal_mass", "inter_zone_heat_transfer"):
        sub = cf._flatten_section_input(cf._page_schema("thermal_model_zones", {}, HASS)({"zones": {k: 1.0}}))
        sub = cf._omit_unstored_defaults(sub, {})
        sub.pop("after_save", None)
        vals[k] = tm.two_zone_from_config(sub)
    return all(vals.values()), f"save one zone value in Automatic -> two-zone: {vals}"


@probe
def zone_mode_forces():
    z = {C.CONF_UPPER_FLOOR_THERMAL_MASS: 3}
    r = (tm.two_zone_from_config({**z, C.CONF_TWO_ZONE_MODE: "off"}), tm.two_zone_from_config({C.CONF_TWO_ZONE_MODE: "on"}),
         TP.from_config({C.CONF_TWO_ZONE_MODE: "on"}).upper_floor_thermal_mass)
    return r == (False, True, C.DEFAULT_UPPER_FLOOR_THERMAL_MASS), str(r)


@probe
def two_zone_page():
    f = set(fields("thermal_model_zones"))
    need = {"two_zone_mode", "upper_floor_thermal_mass", "radiator_power_fraction", "inter_zone_heat_transfer", "solar_orientation_factor"}
    a = set(fields("thermal_model", {C.CONF_TWO_ZONE_MODE: "on"}))
    b = set(fields("thermal_model", {}))
    return need <= f and label("options.step.thermal_model_zones.title") == "Tosonemodell" and "house_thermal_mass" not in a and "house_thermal_mass" in b, "zone page has split/transfer/solar; house mass offered only on one zone"


@probe
def outlet_ceiling():
    r = []
    for ceil in (None, 55.0):
        m = TM(TP(pump_max_outlet_c=ceil) if ceil else TP())
        t = 50.0
        for _ in range(12):
            t = m.simulate_dhw_step(t, 8.0, 3.0, .25, draw_power=0.0)
        r.append(t)
    return r[1] <= 55.0 + 1e-6 and r[0] > 55.0, f"charge without/with 55 ceiling -> {r[0]:.1f}/{r[1]:.1f}"


@probe
def modulation():
    on = tm.levels_clamped({C.CONF_COMPRESSOR_MODULATION: "on_off"})
    mod = tm.levels_clamped({C.CONF_COMPRESSOR_MODULATION: "modulating"})
    sw = {C.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.a", C.CONF_HEAT_PUMP_SETPOINT_ENTITY: "number.b"} if hasattr(C, "CONF_HEAT_PUMP_SETPOINT_ENTITY") else {C.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.a", C.CONF_SPACE_SETPOINT_ENTITY: "number.b"}
    auto = tm.levels_clamped(sw)
    freq = tm.levels_clamped({**sw, C.CONF_COMPRESSOR_FREQ_ENTITY: "number.f"})
    nothing = tm.levels_clamped({})
    return (on, mod, auto, freq, nothing) == (True, False, True, False, False), f"clamped: on_off {on}, modulating {mod}, auto switch+setpoint {auto}, +freq {freq}, none {nothing}"


@probe
def modulation_average():
    from heatpump_optimizer import optimizer
    s = src(om.HeatPumpOptimizer)
    return "clamp_planned_levels" in src(om) and "duty" in src(om).lower(), "source: unclamped plans keep sub-minimum levels as averages; clamped project to {0} U [min,max]"


@probe
def min_power_label():
    a = label("options.step.thermal_model.data.heat_pump_min_power")
    return a == "Varmepumpens min effekt (kW)", a


@probe
def derate():
    def cop(d, p):
        m = TM(TP(cop_partload_derate=d, min_electrical_power=1, max_electrical_power=5))
        return m.compute_cop(0.0) * 1.0, m
    src_t = src(tm)
    lim = tm.partload_derate_limit(1.0, 5.0)
    p = TP(cop_partload_derate=0.1, min_electrical_power=1, max_electrical_power=5)
    m = TM(p)
    q_min = m.thermal_from_electric(1.0, 0.0) if hasattr(m, "thermal_from_electric") else None
    ok = math.isclose(lim, 4 / 9) and rng("thermal_model", "heat_pump_cop_partload_derate")[0] == 0
    a = cf._partload_errors({C.CONF_HEAT_PUMP_COP_PARTLOAD_DERATE: 0.45, C.CONF_HEAT_PUMP_MIN_POWER: 1, C.CONF_HEAT_PUMP_MAX_POWER: 5}, {})
    b = cf._partload_errors({C.CONF_HEAT_PUMP_COP_PARTLOAD_DERATE: 0.4, C.CONF_HEAT_PUMP_MIN_POWER: 1, C.CONF_HEAT_PUMP_MAX_POWER: 5}, {})
    return ok and bool(a) and not b, f"limit band/(band+max)={lim:.3f}; 0.45 refused {a}; 0.4 ok"


@probe
def derate_fraction():
    s = src(tm)
    i = s.find("def _partload_derate")
    f = [n for n in vars(tm) if "partload" in n.lower()]
    t = [l.strip() for l in s.splitlines() if "cop_partload_derate *" in l or "- derate *" in l or "derate * " in l]
    return bool(t), f"source: {t[:2]}"


@probe
def derate_no_meter():
    p = TP.from_config({C.CONF_HEAT_PUMP_COP_PARTLOAD_DERATE: 0.1})
    return p.cop_partload_derate == 0.1, f"applied with no heat meter configured: {p.cop_partload_derate}"


MAP = "-15 0 7\n35 2.2 3.1 4.0\n55;1.6\t2.3 3.0"


@probe
def cop_map_format():
    m = cop_law.parse_map(MAP)
    none = cop_law.parse_map("")
    base = TM(TP()).compute_cop(0.0)
    mp = TM(TP(cop_map=m)).compute_cop(0.0)
    nom = TP.from_config({C.CONF_COP_MAP: ""}).cop_map
    return m is not None and none is None and nom is None and mp != base, f"parsed with space/tab/; -> {m is not None}; COP at 0 °C nominal {base:.2f} map {mp:.2f}; empty {nom}"


@probe
def cop_map_defrost():
    s = src(cop_law.priced)
    hits = [l.strip() for l in s.splitlines() if "includes_defrost" in l]
    return "params.defrost_derate is not None and not params.cop_map.includes_defrost" in s, f"source: {hits[:2]}"


@probe
def cop_map_restarts():
    m = cop_law.parse_map(MAP)
    m2 = cop_law.parse_map(MAP.replace("2.2", "2.4"))
    stored = {"cop_scale": 1.1, **cop_law.anchor_entry(m)}
    a = cop_law.scale_key(stored, m, "cop_scale")
    b = cop_law.scale_key(stored, m2, "cop_scale")
    return a == "cop_scale" and b is None, f"same map loads {a}; changed map -> {b}"


@probe
def cop_learning():
    ok = C.DEFAULT_COP_LEARNING_ENABLED is True and flow_meter.learns_cop({}) and not flow_meter.learns_cop({C.CONF_COP_LEARNING_ENABLED: False})
    s = src(coordinator.HeatPumpOptimizerCoordinator._load_scalar_learners)
    keys = src(flow_meter)
    ok &= "CONF_COP_ENTITY, const.CONF_POWER_ENTITY, const.CONF_HEAT_ENERGY_ENTITY" in keys and "learns_cop(" in s
    return ok, "source: default on; evidence from COP sensor/power/heat meter; off: stored scale not loaded, configured cop_scale stands"


# -- rooms ----------------------------------------------------------------------
@probe
def rooms_publish():
    R = rooms.RoomReading
    v = rooms.published([R("a", 19.0), R("b", 23.0)])["rooms"]
    dom = fields("rooms")["room_temperature_entities"][1].config
    e = asyncio.run(cf._room_list_errors(None, {C.CONF_ROOM_TEMPERATURE_ENTITIES: list(range(33))}, {}))
    ok = v["average"] == 21.0 and v["spread"] == 4.0 and rooms.ROOMS_MAX == 32 and bool(e)
    return ok, f"avg {v['average']} spread {v['spread']}; max {rooms.ROOMS_MAX}; 33 -> {e}; selector {dom.get('filter', dom.get('domain'))}"


@probe
def rooms_dropped():
    R = rooms.RoomReading
    v = rooms.published([R("a", 19.0), R("b", 23.0, problem="stale"), R("c", None, problem="unavailable")][:2])["rooms"]
    s = src(inp.read_room)
    return v["average"] == 19.0 and "b" in v["dropped"] and "ROOM_AIR_RANGE_C" in s, f"stale room left out: avg {v['average']}, dropped {v['dropped']}; source: range check, no InputHealth"


@probe
def rooms_lift():
    cfg = om.OptimizationConfig(target_temp=21, min_temp=19, max_temp=23, comfort_temp_day=21, comfort_temp_night=21)
    R = rooms.RoomReading
    t = datetime(2026, 1, 12, 12)
    h = rooms.resolve([R("a", 15.0, target_c=21.0, hvac_mode="heat")], None, None, cfg, 19.2, t)
    off = rooms.resolve([R("a", 15.0, target_c=21.0, hvac_mode="off")], None, None, cfg, 19.2, t)
    cool = rooms.resolve([R("a", 15.0, target_c=21.0, hvac_mode="cool")], None, None, cfg, 19.2, t)
    fl = rooms.floor_limits(h, None, cfg, t, 48)["min_temp_margins"]
    ok = h.lift_c == 1.0 and off.lift_c == 0 and cool.lift_c == 0 and fl.max() <= 2.0 and fl[0] < fl.max()
    return ok, f"lift {h.lift_c}, off {off.lift_c}, cool {cool.lift_c}; per step {fl[:3]} max {fl.max()} (band 2)"


@probe
def rooms_gates():
    base = dict(enabled=True, economy=False, open_window=False, away=False, manual_pin=False, two_zone=False)
    r = {k: rooms.gate(**{**base, k: True}) for k in ("economy", "open_window", "away", "manual_pin", "two_zone")}
    s = src(rooms.resolve)
    return all(r.values()) and '"holiday" if holiday' in s, str(r)


@probe
def rooms_sensor_attrs():
    from heatpump_optimizer import sensor
    s = src(sensor.RoomTemperatureSpreadSensor if hasattr(sensor, "RoomTemperatureSpreadSensor") else sensor)
    n = label("entity.sensor.room_temperature_spread.name")
    return "coldest_entity" in s and "lift" in s and n == "Rom: temperaturspredning", f"{n}: attrs coldest/warmest/lift"


if __name__ == "__main__":
    sys.exit(main())
