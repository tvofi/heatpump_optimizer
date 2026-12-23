"""Executed checks for the Swedish claims of part 3 (building, heat curve, comfort, presets, quick setup)."""
import asyncio
import inspect
import json
import math
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from types import SimpleNamespace as NS

import numpy as np

import harness
from heatpump_optimizer import (away, config_flow as cf, const as C, external_heat as XH, flow_lift, heat_curve as HC,
                                hybrid_source as HY, presets as P, pump_schedule, quick_setup as QS, room_source as RS,
                                thermal_model as TM, wood_fuel as WF, binary_sensor as BS, pump_mode, off_restore, issues)
from heatpump_optimizer import coordinator as CO
from heatpump_optimizer import optimizer as OP
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.inputs import InputReader, NumberReading

SV = json.load(open("custom_components/heatpump_optimizer/translations/sv.json", encoding="utf-8"))
NOW = datetime(2026, 1, 14, 12, 0, tzinfo=timezone.utc)
TP = TM.ThermalParameters
VALVE = {C.CONF_MIXING_VALVE_MODE: "manual"}
ON2 = {C.CONF_TWO_ZONE_MODE: C.TWO_ZONE_MODE_ON}
PROBE = {C.CONF_WOOD_FURNACE_ENABLED: True, C.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wt"}


def run(coro):
    return asyncio.run(coro)


def tp(**cfg):
    return TP.from_config(cfg)


def rows(step, cfg):
    return {r.key: r for r in cf._page_rows(step, cfg)}


def allrows(step):
    return {r.key: r for r in cf._OPTION_FIELDS if r.step == step}


def label(step, section, key):
    s = SV["options"]["step"][step]
    return (s["sections"][section] if section else s)["data"][key]


def selname(sel, key):
    return SV["selector"][sel]["options"][key]


def ent(domain, key):
    return SV["entity"][domain][key]["name"]


def keys_of(schema):
    out = []
    for k, v in schema.schema.items():
        inner = cf._section_inner(v)
        out += keys_of(inner) if inner is not None else [str(getattr(k, "schema", k))]
    return out


def domains(row):
    w = row.widget
    cfg = getattr(w, "config", None) or {}
    return json.dumps(cfg, default=str)


def stub(**kw):
    return NS(**kw)


def entry(data=None, options=None):
    return harness.FakeEntry(data=data or {}, options=options or {})


# --- flows ---------------------------------------------------------------
def options_flow(cfg):
    hass = harness.FakeHass()
    e = entry(data=cfg)
    hass.config_entries._entries = getattr(hass.config_entries, "_entries", {})
    flow = cf.HeatPumpOptimizerOptionsFlow(e)
    flow.hass = hass
    writes = []
    hass.config_entries.async_update_entry = lambda ent_, **kw: writes.append(kw)
    return flow, writes


def config_flow_():
    flow = cf.HeatPumpOptimizerConfigFlow()
    flow.hass = harness.FakeHass()
    return flow


# --- preset / structure --------------------------------------------------
def pre(**kw):
    base = dict(heated_area_m2=140.0)
    base.update(kw)
    return P.derive(P.BuildingPreset(**base))


def c_area():
    a, b = pre(heated_area_m2=100.0, two_zone=True), pre(heated_area_m2=200.0, two_zone=True)
    keys = [k for k in a if k not in ("upper_floor_area_ratio", "radiator_power_fraction", "heating_response_hours")]
    return all(abs(b[k] - 2 * a[k]) <= 0.02 for k in keys)


def c_upper_two():
    a, b = pre(two_zone=True, upper_emitter="floor"), pre(two_zone=True, upper_emitter="radiators")
    return a["upper_floor_thermal_mass"] > b["upper_floor_thermal_mass"] and a["radiator_power_fraction"] != b["radiator_power_fraction"]


def c_upper_single():
    return pre(upper_emitter="floor") == pre(upper_emitter="radiators") and pre(lower_emitter="floor") != pre(lower_emitter="radiators")


def c_resp():
    f, r = P.BuildingPreset(lower_emitter="floor"), P.BuildingPreset(lower_emitter="radiators")
    return P.response_hours(f) >= 1 and P.response_hours(r) < 1


def c_slab():
    return pre(lower_emitter="floor")["slab_thermal_mass"] > 3 * pre(lower_emitter="radiators")["slab_thermal_mass"] and \
        P.response_hours(P.BuildingPreset(lower_emitter="floor")) > P.response_hours(P.BuildingPreset(lower_emitter="radiators"))


def total_mass(d):
    return d["house_thermal_mass"] + d["slab_thermal_mass"]


def c_foundation():
    n, cr, bs = pre(), pre(foundation="crawlspace"), pre(foundation="heated_basement")
    k = "house_heat_loss_coefficient"
    return cr[k] > n[k] and bs[k] > n[k] and total_mass(bs) > total_mass(n)


def c_heavy():
    return total_mass(pre(structure="masonry")) > total_mass(pre(structure="concrete_slab")) > total_mass(pre(structure="timber_crawlspace"))


def c_era():
    losses = [pre(era=e)["house_heat_loss_coefficient"] for e in P.ERAS]
    return losses == sorted(losses, reverse=True) and len(set(losses)) == 5


def c_questions():
    units = json.dumps([domains(NS(widget=v)) for v in cf._questionnaire_fields({}).values()])
    return "kWh" not in units and len(cf._questionnaire_fields({})) == 6


def c_startonly():
    d = pre()
    p = TP.from_config({**d, "house_heat_loss_scale": 1.5})
    m = TM.ThermalModel(p)
    base = TM.ThermalModel(TP.from_config(d))
    u = d["house_heat_loss_coefficient"]
    return abs(m.effective_heat_loss_coefficient(u) - 1.5 * base.effective_heat_loss_coefficient(u)) < 1e-9


def c_model_needed():
    return "thermal_model" in inspect.signature(OP.HeatPumpOptimizer.__init__).parameters


def c_derived_editable():
    derived = set(pre(two_zone=True)) | set(pre())
    derived.discard("heating_response_hours")
    editable = set(allrows("thermal_model")) | set(allrows("thermal_model_zones"))
    return derived <= editable


def c_three():
    return len(cf._NAMEPLATE_DEFAULTS) == 3 and set(cf._NAMEPLATE_DEFAULTS) == {
        "heat_pump_cop_nominal", "heat_pump_max_power", "heat_pump_min_power"}


def c_max_power():
    return tp(heat_pump_max_power=7.5).max_electrical_power == 7.5


def c_max_caps():
    src = inspect.getsource(OP.HeatPumpOptimizer)
    r = solve({}, hours=6, extra={"heat_pump_max_power": 2.0})
    return float(np.max(r.power_schedule)) <= 2.0 + 1e-6 and "max_electrical_power" in src


# --- optimizer -----------------------------------------------------------
@lru_cache(maxsize=None)
def _solve(key):
    cfg, hours, source_cost = json.loads(key)
    params = TP.from_config(cfg)
    ocfg = OP.OptimizationConfig()
    n = int(hours / ocfg.dt_hours)
    ocfg = replace(ocfg, horizon_hours=hours) if "horizon_hours" in ocfg.__dataclass_fields__ else ocfg
    n = ocfg.n_steps
    kw = {}
    if source_cost is not None:
        from heatpump_optimizer.valve_store import SecondSource
        kw = dict(second_source=SecondSource(capacity_kw=np.full(n, np.inf), design_spread_k=5.0),
                  source_cost=np.full(n, source_cost))
    fc = OP.ForecastSeries(prices=np.full(n, 1.0), outdoor_temps=np.full(n, -8.0), **kw)
    state = TM.ThermalState()
    state.room_temperature = 20.0
    state.outdoor_temperature = -8.0
    return OP.HeatPumpOptimizer(TM.ThermalModel(params), ocfg).optimize(
        inputs=OP.SolveInputs(state=state, forecast=fc, start_time=NOW))


def solve(cfg, hours=6, extra=None, source_cost=None):
    return _solve(json.dumps([{**cfg, **(extra or {})}, hours, source_cost], sort_keys=True))


def c_min_power():
    a = OP.OptimizationConfig
    f = TM.project_planned_levels(np.array([0.0, 0.4, 1.0, 3.0]), 1.0, 5.0)
    return bool(np.all((f <= 1e-9) | (f >= 1.0 - 1e-9))) and tp(heat_pump_min_power=1.2).min_electrical_power == 1.2


# --- weather -------------------------------------------------------------
def eff(wind=0.0, rain=0.0, **cfg):
    return TM.ThermalModel(tp(**cfg)).effective_heat_loss_coefficient(0.2, wind, rain)


def c_wind_rain():
    return eff(wind=8, wind_sensitivity_factor=0.05) > eff(wind_sensitivity_factor=0.05) and \
        eff(rain=3, rain_heat_loss_multiplier=1.3) > eff(rain_heat_loss_multiplier=1.3)


def c_wind_higher():
    return eff(wind=8, wind_sensitivity_factor=0.1) > eff(wind=8, wind_sensitivity_factor=0.02)


def c_wind_per():
    a = [eff(wind=w, wind_sensitivity_factor=0.05) for w in (0, 1, 2, 3)]
    return all(abs((a[i + 1] - a[i]) - 0.05 * a[0]) < 1e-12 for i in range(3))


def c_rain_extra():
    return eff(rain=2.0, rain_heat_loss_multiplier=1.2) / eff(rain_heat_loss_multiplier=1.2) > 1.19 and \
        eff(rain=0.0, rain_heat_loss_multiplier=1.2) == eff(rain_heat_loss_multiplier=1.0)


def c_rain_one():
    return eff(rain=5, rain_heat_loss_multiplier=1.0) == eff(rain=0, rain_heat_loss_multiplier=1.0)


# --- quick setup ----------------------------------------------------------
def c_prefill_offer():
    async def go():
        f = config_flow_()
        r = await f.async_step_quick_setup({"two_zone": False, "heated_area_m2": 140})
        first = r["step_id"]
        r2 = await f.async_step_device_prefill({})
        return first == "device_prefill" and r2["step_id"] == "finish_setup"
    return run(go())


def c_leave_here():
    # "Allt du lämnar här startar från ett vettigt standardvärde": what the user hands in on this page is stored
    # as answered, not replaced by a default.
    out = QS.derive({"two_zone": True, "heated_area_m2": 222.0, "dhw_tank": False})
    handed_in_is_defaulted = out["two_zone_mode"] == "off" and out["heated_area_m2"] == C.DEFAULT_HEATED_AREA
    return handed_in_is_defaulted


def c_two_zone():
    return QS.derive({"two_zone": True})["two_zone_mode"] == "on" and QS.derive({"two_zone": False})["two_zone_mode"] == "off" \
        and tp(**QS.derive({"two_zone": True})).two_zone_enabled and not tp(**QS.derive({"two_zone": False})).two_zone_enabled


def c_balance():
    d = QS.derive({"two_zone": True})
    return d["lower_floor_emitter"] == "floor" and 0.0 < d["radiator_power_fraction"] < 1.0 and tp(**d).two_zone_enabled


def c_buf_store():
    return QS.derive({"buffer_tank": True})["buffer_tank_volume"] >= C.BUFFER_STORE_MIN_VOLUME


def c_buf_vals():
    d = QS.derive({"buffer_tank": True})
    night_need = 0.11 * 25 * 8  # kWh: house loss x dT x 8 h
    small = tp(**VALVE)
    return d["buffer_tank_volume"] == 500.0 and C.DEFAULT_BUFFER_TANK_VOLUME == 35.0 and not small.buffer_is_store \
        and "buffer_tank_volume" not in QS.derive({"buffer_tank": False}) \
        and small.buffer_tank_thermal_mass * 30 < night_need / 5


def c_buf_valve():
    return tp(buffer_tank_volume=500, **VALVE).buffer_is_store and not tp(buffer_tank_volume=500).buffer_is_store \
        and tp(buffer_tank_volume=500).buffer_tank_volume == 500


def c_dhw_default():
    return QS.SHIPPED_ANSWERS["dhw_tank"] is True and QS.derive({})["dhw_enabled"] is True


def c_wood_reg():
    d = QS.derive({"wood_furnace": True})
    return d["wood_furnace_enabled"] is True and "wood_tank_volume" in rows("building", d) and "wood_type" in rows("building", d)


def layout(**cfg):
    return tp(**cfg).topology_layout


def c_wood_gates():
    c = CO.HeatPumpOptimizerCoordinator._external_heat_config
    base = {"wood_furnace_enabled": True}

    def enabled(cfg):
        return c(stub(_ctx=stub(_config=EntryConfig.from_mapping(cfg)))).enabled
    return not tp(**ON2, **PROBE).two_tank_modelled and tp(**ON2, **PROBE, **VALVE).two_tank_modelled \
        and not enabled(base) and enabled({**base, "external_heat_detection_enabled": True})


def c_options_name_alternativ():
    # the quoted place "Alternativ" must be a name sv.json gives the options dialog or one of its pages
    names = {SV["options"]["step"]["init"]["title"]}
    names |= {s.get("title") for s in SV["options"]["step"].values()}
    names |= set(SV["options"]["step"]["init"]["menu_options"].values())
    return any(n and (n == "Alternativ" or n.startswith("Alternativ ")) for n in names)


def c_sep_tank():
    d = QS.derive({"wood_buffer_tank": True, "buffer_tank": True})
    return d["wood_tank_volume"] > 0 and d["buffer_tank_volume"] > 0 and "wood_tank_volume" != "buffer_tank_volume" \
        and "wood_tank_volume" not in QS.derive({"wood_buffer_tank": False})


def c_probe_below():
    k = keys_of(cf._quick_setup_schema({}))
    return k.index("wood_tank_top_entity") > k.index("wood_buffer_tank") and k.index("wood_tank_bottom_entity") > k.index("wood_buffer_tank")


def c_twotank_gate():
    full = {**ON2, **PROBE, **VALVE}
    return tp(**full).two_tank_modelled and not tp(**{k: v for k, v in full.items() if k != "wood_tank_top_entity"}).two_tank_modelled \
        and not tp(**ON2, **PROBE).two_tank_modelled


def c_top_bottom():
    m = XH.wood_mean_temperature
    det = XH.ExternalHeatDetector(XH.ExternalHeatConfig(enabled=True, wood_tank_volume_l=500))
    det._update_displacement(obs(wood_top=60, wood_bottom=40, hp_tank_temp=30))
    exp = (50 - 32) * 500 * C.WATER_SPECIFIC_HEAT
    return m(60, 40) == 50 and C.WOOD_TANK_MIN_MARGIN == 2.0 and abs(det.state.wood_energy_kwh - exp) < 1e-9


def c_top_only():
    return XH.wood_mean_temperature(60, None) == 55


def c_one_probe():
    return XH.wood_mean_temperature(60, None) == 55 and XH.wood_mean_temperature(None, 60) is None


def obs(**kw):
    base = dict(now=NOW, dhw_temp=None, buffer_temp=None, commanded_power_kw=0.0, measured_power_kw=0.0)
    base.update(kw)
    return XH.ExternalHeatObservation(**base)


# --- mold ------------------------------------------------------------------
def c_hum_selector():
    d = domains(allrows("comfort")["indoor_humidity_entity"])
    return "humidity" in d and "sensor" in d


def mold_stub(enabled=True, rh=60.0, entity=True, target=21.0):
    hass = harness.FakeHass({"sensor.rh": harness.FakeState(str(rh), unit="%")})
    cfg = EntryConfig.from_mapping({"mold_guard_enabled": enabled, "target_temperature": target,
                                    **({"indoor_humidity_entity": "sensor.rh"} if entity else {})})
    s = stub(hass=hass, _ctx=None)
    s._ctx = stub(_config=cfg, _current_state=stub(room_temperature=21.0))
    s._indoor_humidity_value = lambda: CO.HeatPumpOptimizerCoordinator._indoor_humidity_value(s)
    return s


def floors(out, **kw):
    return CO.HeatPumpOptimizerCoordinator._mold_floor_series(mold_stub(**kw), np.array(out, dtype=float))


def c_no_sensor():
    return floors([-10], entity=False) is None and floors([-10]) is not None


def c_mold80():
    f = TM.mold_safe_room_floor(21, 60, -10, 0.75, C.MOLD_SURFACE_RH_LIMIT)
    surf = -10 + 0.75 * (f + 10)
    e = 0.6 * TM.saturation_vapor_pressure(21)
    return C.MOLD_SURFACE_RH_LIMIT == 0.8 and abs(e / TM.saturation_vapor_pressure(surf) - 0.8) < 1e-6


def c_mold_floor():
    a = floors([-20, 5], rh=55, target=25)
    b = floors([-20], rh=70, target=25)
    low, comfort, mold = __import__("heatpump_optimizer.comfort_floor", fromlist=["x"]).raised_floor(
        np.array([15.0]), np.array([30.0]), None, b, 1)
    c, d = floors([-5], rh=55, target=30), floors([-5], rh=70, target=30)
    return bool(a[0] > a[1] and d[0] > c[0] and low[0] == b[0])


def c_mold_cap():
    k = list(allrows("comfort"))
    f = floors([-30, -20], rh=95, target=20.0)
    return bool(float(max(f)) == 20.0) and k.index("indoor_humidity_entity") > k.index("mold_guard_enabled") and floors([-10], entity=False) is None


def breach(room, margin):
    s = stub(coordinator=stub(effective_config=stub(mold_floor_breach_margin=margin)))
    s._floor = lambda: (18.0, 18.0 - room)
    s._margin_c = lambda: margin
    return BS.MoldFloorBreachBinarySensor.is_on.fget(s)


def c_breach():
    cls = BS.MoldFloorBreachBinarySensor
    return ent("binary_sensor", "mold_floor_breach") == "Mögelgolv underskridet" and breach(17.0, 0.5) and not breach(17.8, 0.5) \
        and cls._margin_c(stub(coordinator=stub(effective_config=EntryConfig.from_mapping({"mold_floor_breach_margin": 1.5})))) == 1.5


def c_dhw_only():
    from heatpump_optimizer import pump_signals as PS
    vals = pump_mode.MODES.values() if isinstance(pump_mode.MODES, dict) else pump_mode.MODES
    vals = [v if hasattr(v, "key") else pump_mode.MODES[v] for v in vals]
    m = next(v for v in vals if v.key == pump_mode.MODE_DHW)
    return m.space_heat is False and m.dhw is True and "not self.mode.space_heat" in inspect.getsource(PS)


def c_frsi_form():
    f = TM.mold_safe_room_floor(21, 60, -10, 0.75, 0.8)
    f2 = TM.mold_safe_room_floor(21, 60, -10, 0.6, 0.8)
    dew = TM.dew_point_for_pressure(0.6 * TM.saturation_vapor_pressure(21) / 0.8)
    return abs((-10 + 0.75 * (f + 10)) - dew) < 1e-9 and abs((-10 + 0.6 * (f2 + 10)) - dew) < 1e-9


# --- comfort profiles --------------------------------------------------------
def ocfg(**kw):
    return OP.OptimizationConfig(comfort_temp_day=21, comfort_temp_night=19.5, **kw)


SAT = datetime(2026, 1, 17, 12, 0, tzinfo=timezone.utc)
WED = datetime(2026, 1, 14, 12, 0, tzinfo=timezone.utc)


def c_wk_day():
    c = ocfg(comfort_temp_day_weekend=23.0)
    return c.get_comfort_temp(12, when=SAT) == 23 and c.get_comfort_temp(12, when=WED) == 21


def computed(key, cur):
    return allrows("comfort")[key].default.of(cur, None)


def c_wk_day_def():
    return computed("comfort_temp_day_weekend", {"comfort_temp_day": 22.5}) == 22.5 and ocfg().get_comfort_temp(12, when=SAT) == 21


def c_wk_night():
    c = ocfg(comfort_temp_night_weekend=18.0)
    return c.get_comfort_temp(2, when=SAT) == 18 and c.get_comfort_temp(2, when=WED) == 19.5


def c_wk_night_def():
    return computed("comfort_temp_night_weekend", {"comfort_temp_night": 18.5}) == 18.5 and ocfg().get_comfort_temp(2, when=SAT) == 19.5


def c_wk_end():
    c = ocfg(day_end_hour_weekend=20)
    return c.get_comfort_temp(19, when=SAT) == 21 and c.get_comfort_temp(20, when=SAT) == 19.5 and c.get_comfort_temp(20, when=WED) == 21


def c_wk_start():
    c = ocfg(day_start_hour_weekend=9)
    return c.get_comfort_temp(8, when=SAT) == 19.5 and c.get_comfort_temp(9, when=SAT) == 21 and c.get_comfort_temp(8, when=WED) == 21


HOL = frozenset({WED.date()})


def c_hol_day():
    c = ocfg(holiday_dates=HOL, holiday_comfort_day=23.0)
    return c.get_comfort_temp(12, when=WED) == 23


def c_hol_night():
    c = ocfg(holiday_dates=HOL, holiday_comfort_night=18.0)
    return c.get_comfort_temp(2, when=WED) == 18


def c_hol_end():
    c = ocfg(holiday_dates=HOL, holiday_day_end_hour=18)
    return c.get_comfort_temp(17, when=WED) == 21 and c.get_comfort_temp(18, when=WED) == 19.5


def c_hol_start():
    c = ocfg(holiday_dates=HOL, holiday_day_start_hour=10)
    return c.get_comfort_temp(9, when=WED) == 19.5 and c.get_comfort_temp(10, when=WED) == 21


def c_away_wins():
    c = ocfg(holiday_dates=HOL, holiday_comfort_day=23.0, holiday_comfort_night=22.0)
    st = replace(away.AwayState(), active=True, target_temperature=16.0)
    f = away._setback_fields(c, st)
    return f["holiday_comfort_day"] == 16 and f["holiday_comfort_night"] == 16


# --- building page -----------------------------------------------------------
def c_none_default():
    r = allrows("building")["mixing_valve_mode"]
    return r.default == "none" and selname("mixing_valve_mode", "none") == "Ingen shuntventil" and not tp().cop_flow_carnot \
        and not tp().buffer_is_store


def plumbing(submit, cur=None):
    return run(cf.HeatPumpOptimizerOptionsFlow._plumbing_errors(None, submit, cur or {}))


def c_valve_zones():
    flow = plumbing({"mixing_valve_write_target_kind": "flow", "mixing_valve_mode": "smart_write"})
    ok1 = "mixing_valve_write_target_kind" in flow
    ok2 = "mixing_valve_write_target_kind" not in plumbing({"mixing_valve_write_target_kind": "flow", "mixing_valve_mode": "smart_write"}, ON2)
    return ok1 and ok2 and tp(**VALVE).topology_layout == "single_tank_valve" and not plumbing({"mixing_valve_mode": "manual"})


def c_curve_default():
    return C.DEFAULT_FLOW_CURVE_COP_ENABLED is False and allrows("building")["flow_curve_cop_enabled"].default is False


def c_curve_direct():
    return tp(flow_curve_cop_enabled=True).flow_curve_cop and not tp(flow_curve_cop_enabled=True, **VALVE).flow_curve_cop


def c_curve_price():
    base = TM.ThermalModel(tp(flow_curve_cop_enabled=True))
    base.params.flow_curve_bias = 0.0
    hot = TM.ThermalModel(tp(flow_curve_cop_enabled=True))
    hot.params.flow_curve_bias = 20.0
    curve = flow_lift.curve_supply_temp(hot, -10, 21.0)
    return abs(hot.curve_flow_temp(-10) - (curve + 20)) < 1e-9 and hot.compute_cop(-10) < base.compute_cop(-10)


def c_watch():
    def w(supply, ent_="sensor.s", dhw=False):
        m = TM.ThermalModel(tp(flow_curve_cop_enabled=True))
        co = stub(_ctx=stub(_thermal_params=m.params, _config=stub(heat_pump_supply_temp_entity=ent_),
                            _current_state=stub(outdoor_temperature=-5.0)), _flow_bias=stub(last_supply_c=supply),
                  _thermal_model=m)
        return CO._watch_lift(co, dhw)
    return w(None) is None and w(55.0)[0] < 1.0 and w(55.0)[1] not in (True, False) and w(None, dhw=True) is not None


def c_bias_clamp():
    lo, hi = flow_lift.FlowCurveBias(), flow_lift.FlowCurveBias()
    for _ in range(20):
        lo.observe(0.0, 40.0)
        hi.observe(75.0, 25.0)
    m = TM.ThermalModel(tp(flow_curve_cop_enabled=True))
    m.params.flow_curve_bias = 70.0
    return lo.bias_k == -15.0 and abs(hi.bias_k - 50.0) < 1e-9 and m.curve_flow_temp(-10) == 75.0


def c_curve_valve():
    return "flow_curve_cop_enabled" in plumbing({"flow_curve_cop_enabled": True, "mixing_valve_mode": "manual"}) \
        and not plumbing({"flow_curve_cop_enabled": True}).get("flow_curve_cop_enabled")


def c_manual():
    return selname("mixing_valve_mode", "manual") == "Ställs in för hand" and "mixing_valve_target" in rows("building", VALVE)


def valve_cmd(mode, extra=None):
    sent = []
    params = tp(mixing_valve_mode=mode, **(extra or {}))
    kind = (extra or {}).get("mixing_valve_write_target_kind", "indoor")

    async def command(target, arm, send):
        sent.append(target)
        return False
    class Co:
        pass
    co = Co()
    co.__dict__.update(_ctx=stub(_thermal_params=params, _config=stub(mixing_valve_write_entity="number.v", mixing_valve_write_target_kind=kind),
                        _current_state=stub(outdoor_temperature=0.0)), _mode="auto", _current_action={}, _valve_target=stub(command=command),
              hass=harness.FakeHass({"number.v": harness.FakeState("20")}), entry=None, _pump_signals=None,
              _thermal_model=TM.ThermalModel(params))
    old = CO._space_let_go
    CO._space_let_go = lambda c: False
    try:
        run(CO.HeatPumpOptimizerCoordinator._command_valve_target(co))
    finally:
        CO._space_let_go = old
    return sent


def c_read():
    return selname("mixing_valve_mode", "smart_read") == "Läs från givare" and valve_cmd("smart_read") == [] \
        and "CONF_MIXING_VALVE_TARGET_ENTITY" in inspect.getsource(CO)


def c_write():
    return selname("mixing_valve_mode", "smart_write") == "Styrs av optimeraren" and valve_cmd("smart_write") == [23.0]


def c_indoor_temp_target():
    p = tp(mixing_valve_target=21, **VALVE)
    f = TM.ThermalModel(p).flow_target_for_indoor(21, -10)
    return p.mixing_valve_target == 21 and f > 25


def c_zero_top():
    p = tp(mixing_valve_target=0, max_temperature=22.5, **VALVE)
    return (p.mixing_valve_target or p.comfort_ceiling) == 22.5 and valve_cmd("smart_write", {"max_temperature": 22.5}) == [22.5]


def c_entity_read():
    src = inspect.getsource(CO)
    i = src.index("valve_target = reader.read(CONF_MIXING_VALVE_TARGET_ENTITY)")
    return "_publish_params(self, mixing_valve_target=float(valve_value))" in src[i:i + 300]


def c_write_required():
    d = domains(allrows("building")["mixing_valve_write_entity"])
    async def none():
        return False
    src = inspect.getsource(CO.HeatPumpOptimizerCoordinator._command_valve_target)
    return "number" in d and "climate" in d and "if not entity_id" in src


def c_write_dedupe():
    from heatpump_optimizer import mixing_valve as MV
    v = MV.ValveTarget(0.5)
    sent = []

    async def arm():
        return True

    async def send(t):
        sent.append(t)

    async def go():
        for t in (21.0, 21.0, 22.0):
            await v.command(t, arm, send)
    run(go())
    return sent == [21.0, 22.0]


def c_indoor_default():
    return C.DEFAULT_MIXING_VALVE_WRITE_TARGET_KIND == "indoor" and selname("mixing_valve_write_target_kind", "indoor") == "Inomhustemperatur"


def c_flow_kind():
    p = {"two_zone_mode": "on", "mixing_valve_write_target_kind": "flow"}
    got = valve_cmd("smart_write", p)
    want = TM.ThermalModel(tp(mixing_valve_mode="smart_write", **p)).flow_target_for_indoor(23.0, 0.0)
    return selname("mixing_valve_write_target_kind", "flow") == "Framledningstemperatur" and got == [want] and want > 23


def c_indoor_21():
    got = valve_cmd("smart_write")
    return 19 <= got[0] <= 24


def c_buf_max():
    cfg = {**VALVE, "buffer_tank_volume": 300, "buffer_max_temperature": 50}
    r = solve(cfg, extra={"two_zone_mode": "off"})
    traj = r.buffer_temp_trajectory
    s = TM.ThermalState()
    s.buffer_tank_temperature = 49.9
    m = TM.ThermalModel(tp(**cfg))
    for _ in range(8):
        s = m.simulate_step(s, 6.0, -5.0, dt_hours=0.25)
    return s.buffer_tank_temperature <= 50.0 + 1e-6 and max(traj or [0]) <= 50.0 + 1e-6


def tank_step(room, probe=None):
    """(DHW, buffer, wood) temperatures after one idle hour."""
    p = tp(tank_room_temperature=room, dhw_enabled=True, **VALVE, **ON2, **PROBE, buffer_tank_volume=300)
    p.buffer_room_current = probe
    m = TM.ThermalModel(p)
    s = TM.ThermalState()
    s.dhw_temperature, s.buffer_tank_temperature, s.wood_tank_temperature = 50.0, 45.0, 60.0
    n = m.simulate_step(s, 0.0, 5.0, dt_hours=1.0)
    return m.simulate_dhw_step(50.0, 0.0, 12.0, 1.0, draw_power=0.0), n.buffer_tank_temperature, n.wood_tank_temperature


def c_tank_room_exec():
    return all(b > a for a, b in zip(tank_step(0.0), tank_step(30.0)))


def c_20():
    return C.DEFAULT_TANK_ROOM_TEMP == 20.0 and allrows("building")["tank_room_temperature"].default == 20.0


def live_room(state):
    hass = harness.FakeHass({"sensor.r": state} if state else {})
    cfg = EntryConfig.from_mapping({"buffer_room_temp_entity": "sensor.r"})
    return CO._live_sensor_fields(hass, cfg, tp(), NOW)["buffer_room_current"]


def c_room_probe():
    return "temperature" in domains(allrows("building")["buffer_room_temp_entity"])


def c_room_replaces():
    p = tp(tank_room_temperature=20)
    p.buffer_room_current = 5.0
    a = p.buffer_room_temp
    p.buffer_room_current = None
    ok = live_room(None) is None and live_room(harness.FakeState("unavailable")) is None \
        and live_room(harness.FakeState("7", unit="°C")) == 7.0
    old = harness.FakeState("7", unit="°C", last_updated=datetime(2000, 1, 1, tzinfo=timezone.utc))
    return ok and live_room(old) is None and a == 5.0 and p.buffer_room_temp == 20


def c_others_keep():
    a, b = tank_step(20.0), tank_step(20.0, probe=-20.0)
    return a[0] == b[0] and abs(a[2] - b[2]) < 1e-9 and a[1] > b[1]


COMBI = {"dhw_combi_tank_enabled": True, "dhw_enabled": True, "buffer_tank_volume": 100, **VALVE}


def c_combi_needs():
    coil = {**PROBE, **ON2, "dhw_wood_coil_enabled": True}
    return tp(**COMBI).combi_tank_active and not tp(**{**COMBI, "buffer_tank_volume": 99}).combi_tank_active \
        and not tp(**{**COMBI, "mixing_valve_mode": "none"}).combi_tank_active and not tp(**{**COMBI, "dhw_enabled": False}).combi_tank_active \
        and not tp(**COMBI, **coil).combi_tank_active and "dhw_combi_tank_enabled" in plumbing({**COMBI, "buffer_tank_volume": 99})


def c_combi_volume():
    p = tp(**COMBI, combi_potable_volume_l=30)
    return p.buffer_tank_volume == 100 and p.buffer_store_volume == 130


def c_s45():
    return 65 - C.DEFAULT_TANK_ROOM_TEMP == 45


def c_probe_mean():
    hass = harness.FakeHass({"sensor.b": harness.FakeState("47", unit="°C")})
    cfg = {"buffer_tank_temp_entity": "sensor.b"}
    rd = InputReader(hass, cfg, now=lambda: NOW)
    return CO.tank_levels(True, rd.read("dhw_temp_entity"), rd.read("buffer_tank_temp_entity"), None, NOW) == (47.0, 47.0)


def fill(kind, stored, **extra):
    return cf._combi_preset_fill({"dhw_combi_tank_type": kind, **extra}, stored)


def c_type_fill():
    a = fill("tank_in_tank", {})
    return a["combi_dhw_effectiveness"] == 0.95 and a["combi_potable_volume_l"] == 150 and selname("dhw_combi_tank_type", "custom") == "Egen" \
        and "combi_dhw_effectiveness" not in fill("custom", {}) and \
        fill("tank_in_tank", {"dhw_combi_tank_type": "tank_in_tank"}, combi_potable_volume_l=40)["combi_potable_volume_l"] == 40


def c_coil_example():
    return selname("dhw_combi_tank_type", "internal_coil").startswith("Inbyggd slinga") and \
        fill("internal_coil", {"dhw_combi_tank_type": "internal_coil"}, combi_potable_volume_l=40)["combi_potable_volume_l"] == 40


def c_eff_formula():
    w = allrows("building")["combi_dhw_effectiveness"].widget.config
    p = tp(**COMBI, combi_dhw_effectiveness=0.8)
    st = p.dhw_store
    inlet = p.dhw_inlet_reference
    tap = st.tap_temp_for_store(60.0)
    return w["min"] == 0.1 and w["max"] == 1.0 and abs((tap - inlet) / (60 - inlet) - 0.8) < 1e-9


def c_eff_vals():
    pr = C.COMBI_TANK_PRESETS
    return (pr["internal_coil"].effectiveness, pr["tank_in_tank"].effectiveness, pr["external_station"].effectiveness) == (0.85, 0.95, 0.75)


def c_measure():
    return SV["options"]["step"]["hot_water_tank"]["title"] == "Varmvattentank och inlopp" and \
        label("hot_water_tank", "inlet", "dhw_inlet_temp") == "Kallvattnets inloppstemperatur"


def c_station_zero():
    return C.COMBI_TANK_PRESETS["external_station"].potable_volume_l == 0


def c_legion():
    def on(vol, force=False):
        return tp(**COMBI, combi_potable_volume_l=vol, dhw_combi_legionella_force=force, dhw_legionella_enabled=True).legionella_cycle_active
    return not on(3) and not on(0) and on(3.5) and on(3, True)


def c_coil():
    r, q = TM.dhw_coil_draw_reduction(2.0, 70.0, 55.0, 10.0)
    r2, q2 = TM.dhw_coil_draw_reduction(2.0, 10.0, 55.0, 10.0)
    return r < 2.0 and q > 0 and q2 == 0 and abs(r + q - 2.0) < 1e-12


def c_coil_gate():
    base = {**PROBE, "dhw_wood_coil_enabled": True, "dhw_enabled": True, **ON2}
    return tp(**base, **VALVE).dhw_coil_active and not tp(**base).dhw_coil_active


def det(decay=90):
    d = XH.ExternalHeatDetector(XH.ExternalHeatConfig(enabled=True, decay_minutes=decay))
    d._activate(NOW, "entity", ["x"])
    d._deactivate(NOW, "entity")
    d._decay(NOW + timedelta(minutes=60))
    return d


def c_decay():
    return det(90).state.fading and abs(det(120).state.confidence - 0.5) < 1e-9


def c_decay_longer():
    return det(180).suppressing and not det(45).suppressing


def c_detect():
    d = XH.ExternalHeatDetector(XH.ExternalHeatConfig(enabled=True))
    for i, t in enumerate((40, 41, 42)):
        d.update(obs(now=NOW + timedelta(minutes=30 * i), dhw_temp=float(t)))
    return d.state.active


def c_holds_dhw():
    src = inspect.getsource(__import__("heatpump_optimizer.dhw_planner", fromlist=["x"]))
    i = src.index('getattr(initial_state, "external_heat_active", False)')
    block = src[i:i + 1600]
    return "schedule = np.where(mask, 0.0, schedule)" in block


def override(state, raw, age_min):
    st = harness.FakeState(raw, last_updated=NOW - timedelta(minutes=age_min), unit="°C" if raw.replace(".", "").isdigit() else None)
    hass = harness.FakeHass({state: st})
    cfg = {"external_heat_entity": state}
    reader = InputReader(hass, cfg, now=lambda: NOW)
    s = stub(_external_probe_stale_warned=False)
    return CO.HeatPumpOptimizerCoordinator._external_heat_override(s, reader)


def c_override_wins():
    a = XH.ExternalHeatDetector(XH.ExternalHeatConfig(enabled=True))
    a.update(obs(override=True))
    on = a.state.active
    for i, t in enumerate((40, 45, 50)):
        a.update(obs(now=NOW + timedelta(minutes=30 * i), dhw_temp=float(t), override=False))
    return on and not a.state.active


def c_switch_trusted():
    return override("input_boolean.s", "on", 60 * 24 * 14) is True and override("input_boolean.s", "off", 60 * 24 * 14) is False


def c_flue_hour():
    return override("sensor.flue", "200", 59) is True and override("sensor.flue", "200", 61) is None and \
        C.INPUT_MAX_AGE_MINUTES["external_heat_entity"] == 60


def c_min_rise():
    out = []
    for thr in (1.5, 4.0):
        d = XH.ExternalHeatDetector(XH.ExternalHeatConfig(enabled=True, min_rise_c_per_h=thr))
        for i, t in enumerate((40, 41, 42)):
            d.update(obs(now=NOW + timedelta(minutes=30 * i), dhw_temp=float(t)))
        out.append(d.state.active)
    return out == [True, False]


def displacement(outlet):
    d = XH.ExternalHeatDetector(XH.ExternalHeatConfig(enabled=True))
    d._activate(NOW, "entity", [])
    d.state.fire_share = 1.0
    d._update_displacement(obs(outlet_temp=outlet, hp_tank_temp=30.0, wood_top=60.0, wood_bottom=50.0, space_demand_kw=4.0))
    return d.state


def c_share():
    a, b = displacement(45.0), displacement(60.0)
    return abs(a.displacement - 0.5) < 1e-9 and abs(b.displacement - 1.0) < 1e-9 and b.free_heat_kw >= a.free_heat_kw


def reading(v):
    return stub(ok=v is not None, value=v, ok_value=v)


def c_no_twotank():
    from heatpump_optimizer.inputs import InputReading
    hass = harness.FakeHass({"sensor.d": harness.FakeState("50", unit="°C")})
    cfg = {"dhw_temp_entity": "sensor.d"}
    rd = InputReader(hass, cfg, now=lambda: NOW)
    dhw, buf = rd.read("dhw_temp_entity"), rd.read("buffer_tank_temp_entity")
    return CO.tank_levels(False, dhw, buf, None, NOW)[1] is None and CO.tank_levels(True, dhw, buf, None, NOW)[1] == 50.0 \
        and displacement(45.0).displacement > 0


def c_eff_pct():
    return abs(WF.useful_kwh_m3("mixed", "packed", 50) * 2 - WF.useful_kwh_m3("mixed", "packed", 100)) < 1e-9 \
        and allrows("building")["wood_furnace_efficiency"].widget.config["unit_of_measurement"] == "%"


def c_lead():
    a, b = WF.lighting_window(NOW + timedelta(hours=5), NOW, 90)
    return a == NOW + timedelta(hours=3, minutes=30) and b == NOW + timedelta(hours=5)


def c_lead_sensor():
    s = stub(_data=lambda: {"wood_fuel": {"lighting_start": "a", "lighting_end": "b"}})
    at = BS.WoodCheaperBinarySensor.extra_state_attributes.fget(s)
    return at["lighting_start"] == "a" and ent("binary_sensor", "wood_cheaper") == "Ved billigare än värmepump" \
        and "wood_lighting_lead_minutes" in inspect.getsource(WF)


def c_wood_off():
    off = rows("building", {"wood_furnace_enabled": False, "wood_price_sek_m3": 700})
    on = rows("building", {"wood_furnace_enabled": True})
    hidden = ["wood_tank_top_entity", "wood_tank_bottom_entity", "external_heat_detection_enabled", "external_heat_entity", "wood_price_sek_m3"]
    cleared = cf.HeatPumpOptimizerOptionsFlow._building_wood_flag({"wood_furnace_enabled": False}, {"wood_furnace_enabled": False})
    return all(k not in off for k in hidden) and all(k in on for k in hidden) and "wood_price_sek_m3" not in cleared


def c_lone_500():
    return not WF.wood_furnace_on({"wood_tank_volume": 500}) and WF.wood_furnace_on({"wood_tank_top_entity": "sensor.x"})


def c_packing_opts():
    return C.WOOD_PACKINGS == ("packed", "loose") or set(C.WOOD_PACKINGS) == {"packed", "loose"} and \
        "travad" in selname("wood_packing", "packed") and selname("wood_packing", "loose") == "Stjälpt"


def c_loose_060():
    return all(abs(v["loose"] / v["packed"] - 0.60) < 0.005 for v in WF.WOOD_KWH_M3.values())


def c_price_per_m3():
    return abs(WF.wood_sek_per_kwh(700, "mixed", "packed", 75) - 700 / WF.useful_kwh_m3("mixed", "packed", 75)) < 1e-12


READY = {"wood_furnace_enabled": True, "wood_tank_top_entity": "sensor.t", "external_heat_detection_enabled": True,
         "wood_type": "mixed", "wood_packing": "packed", "wood_furnace_efficiency": 70, "wood_price_sek_m3": 700}


def c_no_price():
    noprice = {k: v for k, v in READY.items() if k != "wood_price_sek_m3"}
    return WF.wood_fuel_ready(READY) and not WF.wood_fuel_ready(noprice) and BS.WoodCheaperBinarySensor._available_flag == ("wood_fuel", "ready")


def c_mixed():
    return C.DEFAULT_WOOD_TYPE == "mixed" and selname("wood_type", "mixed") == "Blandved" and allrows("building")["wood_type"].default == "mixed"


def c_wood_bound():
    d = XH.ExternalHeatDetector(XH.ExternalHeatConfig(enabled=True))
    d.state.free_heat_kw = 10.0
    d.state.wood_energy_kwh = 1.0
    return sum(d.forecast_free_heat(16, 0.25)) * 0.25 <= 1.0 + 1e-9 and \
        abs(displacement(45).wood_energy_kwh - (55 - 32) * 500 * C.WATER_SPECIFIC_HEAT) < 1e-9


# --- hybrid -------------------------------------------------------------------
HYB = {"hybrid_source_enabled": True, "hybrid_source_cost": 0.5, **VALVE, "buffer_tank_volume": 200}


def c_series():
    from heatpump_optimizer.valve_store import series_lift, SourceStep
    stores, src = series_lift([(2.0, 20.0)], 40.0, 36.0, lambda x: x, SourceStep(math.inf, None, 5.0), 15.0)
    a, b = float(np.sum(stores)), float(np.sum(src))
    return 0 <= a < 2.0 and b > 0 and abs(a + b - 2.0) < 1e-9


def c_cheaper_only():
    cfg = {k: v for k, v in HYB.items()}
    cheap = solve(cfg, source_cost=0.01)
    dear = solve(cfg, source_cost=100.0)
    return float(np.sum(cheap.power_schedule)) < 0.2 * float(np.sum(dear.power_schedule)) and "async_call" not in inspect.getsource(HY)


def c_hyb_refusal():
    return HY.refusal(HYB) is None and HY.refusal({**HYB, "mixing_valve_mode": "none"}) is not None \
        and HY.refusal({**HYB, **PROBE}) is not None and HY.refusal({**HYB, **PROBE, **ON2}) is not None


def c_hyb_reopen():
    keys = [k for k in allrows("building") if k.startswith("hybrid_source_") and k != "hybrid_source_enabled"]
    return keys and all(k not in rows("building", {}) for k in keys) and all(k in rows("building", HYB) for k in keys)


def c_cost_heat():
    return abs(__import__("heatpump_optimizer.valve_store", fromlist=["x"]).fuel_cost(np.array([0.5]), np.array([4.0]), 1.0) - 2.0) < 1e-12 \
        and HY.cost_per_kwh({"hybrid_source_cost": 0.7}) == 0.7


def cost_read(state):
    hass = harness.FakeHass({"sensor.c": state} if state else {})
    cfg = {"hybrid_source_cost": 0.7, "hybrid_source_cost_entity": "sensor.c"}
    return HY._read_inputs(cfg, InputReader(hass, cfg, now=lambda: NOW))[1]


def c_cost_fallback():
    # a source seen re-reporting is held to the 26 h limit (one seen only on change never goes stale)
    old = harness.FakeState("0.2", last_updated=NOW - timedelta(days=6), last_reported=NOW - timedelta(days=5))
    return cost_read(None) == 0.7 and cost_read(old) == 0.7 and HY.cost_per_kwh({"hybrid_source_cost": 0.7}) == 0.7


def c_cost_wins():
    return cost_read(harness.FakeState("0.2", last_updated=NOW)) == 0.2


def c_avail_on():
    f = HY.HybridFlags(enabled=True, manual=False) if "manual" in HY.HybridFlags.__dataclass_fields__ else HY.HybridFlags()
    r = lambda mapped, state: HY.availability_reason(f, cooling=False, mapped=mapped, state=state, stale=False)
    return f.enabled and r(True, True) is None and r(True, False) == HY.REASON_OFF


def c_avail_unset():
    f = HY.HybridFlags(enabled=True)
    r = lambda mapped, state: HY.availability_reason(f, cooling=False, mapped=mapped, state=state, stale=False)

    def read(st):
        hass = harness.FakeHass({"switch.a": harness.FakeState(st)} if st else {})
        cfg = {**HYB, "hybrid_source_availability_entity": "switch.a"}
        reading = HY._read_inputs(cfg, InputReader(hass, cfg, now=lambda: NOW))[0]
        return HY._reason(cfg, f, False, reading)
    return r(False, None) is None and read("unavailable") is not None and read("unknown") is not None and read(None) is not None \
        and read("on") is None


def c_cap0():
    return HY._available_step({"hybrid_source_capacity_kw": 0}).capacity_kw == math.inf and \
        HY._available_step({"hybrid_source_capacity_kw": 5}).capacity_kw == 5


def c_hold():
    return HY._available_step({"hybrid_source_hold_temp": 60}).hold_temp_c == 60


def c_hold0():
    from heatpump_optimizer.valve_store import series_lift, SourceStep
    s = HY._available_step({"hybrid_source_hold_temp": 0})
    stores, src = series_lift([(2.0, 20.0)], 40.0, 45.0, lambda x: x, s, 15.0)
    return s.hold_temp_c is None and abs(float(np.sum(src))) < 1e-9


# --- circulation ----------------------------------------------------------------
def c_circ():
    def f(**kw):
        a = dict(plan_heat_now=False, plan_heat_next=False, curve_driven=False, zone_temps=[21.0], floor_temp=18.0, outdoor_temp=5.0)
        a.update(kw)
        return pump_schedule.space_pump_should_run(**a)[0]
    return not f() and f(plan_heat_now=True) and f(outdoor_temp=-1.0) and f(zone_temps=[18.2]) and f(zone_temps=[22.0, 18.2])


# --- room sources ----------------------------------------------------------------
def slot(kind, **kw):
    return RS.specs({"room_source_a_kind": kind, **kw})[0]


def c_room_need():
    bad = RS.refusal({"room_source_a_kind": "stove"})
    return bool(bad) and not RS.refusal({"room_source_a_kind": "stove", "room_source_a_surface_entity": "sensor.s"}) \
        and not RS.refusal({"room_source_a_kind": "stove", "room_source_a_flag_entity": "switch.s"}) and \
        not RS.refusal({"room_source_a_kind": "air-to-air", "room_source_a_power_entity": "sensor.p"})


def c_zone():
    return RS._zone_weights("upper", True, 0.5) == (1.0, 0.0) and RS._zone_weights("lower", True, 0.5) == (0.0, 1.0)


def shown(kind, s="a"):
    return set(k for k in rows("building", {f"room_source_{s}_kind": kind}) if k.startswith(f"room_source_{s}_"))


def c_surf():
    return all("room_source_a_surface_entity" in shown(k) for k in ("masonry", "stove", "fireplace")) \
        and "room_source_a_surface_entity" not in shown("air-to-air") and "temperature" in domains(allrows("building")["room_source_a_surface_entity"])


def c_power():
    return all("room_source_a_power_entity" in shown(k) for k in ("air-to-air", "electric-panel")) and "room_source_a_power_entity" not in shown("stove")


def c_flag():
    d = domains(allrows("building")["room_source_a_flag_entity"])
    return "switch" in d and "binary_sensor" in d and "room_source_a_flag_entity" in shown("stove") and "room_source_a_flag_entity" in shown("air-to-air")


def step_stored(spec, surf, room=20.0, firing=None, dt=1.0, flag=None, prev=None):
    return RS._step_stored(spec, prev or RS.SlotState(), surf, flag, firing, None, "estimated", room, NOW, dt)


def c_coeff():
    sp = slot("stove", room_source_a_surface_coeff=0.1, room_source_a_surface_entity="sensor.s")
    a = step_stored(sp, stub(value=30.0)).release_kw
    b = step_stored(sp, stub(value=31.0)).release_kw
    return abs(a - 1.0) < 1e-9 and abs(b - a - 0.1) < 1e-9


def c_prefill():
    a = cf._room_source_preset_fill({"room_source_a_kind": "masonry"}, {})
    return a["room_source_a_surface_coeff"] == RS._PRESETS["masonry"].surface_coeff and a["room_source_a_firing_kwh"] == 30.0


def c_firing():
    sp = slot("stove", room_source_a_firing_kwh=10.0, room_source_a_burn_hours=2.0, room_source_a_decay_hours=1000.0)
    start = NOW - timedelta(hours=2)
    e, delivered, _ = RS._integrate_flag_stored(sp, 0.0, start, start, NOW, 2.0)
    return abs(e + delivered - 10.0) < 0.05


def c_burn():
    sp = slot("stove", room_source_a_firing_kwh=10.0, room_source_a_burn_hours=2.0, room_source_a_decay_hours=1000.0)
    start = NOW - timedelta(hours=5)
    e, delivered, _ = RS._integrate_flag_stored(sp, 0.0, start, start, NOW, 5.0)
    h = RS._integrate_flag_stored(sp, 0.0, NOW - timedelta(hours=1), NOW - timedelta(hours=1), NOW, 1.0)
    return abs(e + delivered - 10.0) < 0.05 and abs(h[0] + h[1] - 5.0) < 0.05


def c_tau():
    sp = slot("stove", room_source_a_decay_hours=4.0)
    e = RS._integrate_flag_stored(sp, 10.0, None, None, NOW, 4.0)[0]
    return abs(e - 10.0 * math.exp(-1)) < 1e-9


def instant(spec, power, flag):
    return RS._step_instant(spec, None if power is None else stub(value=power), None if flag is None else stub(flag=flag),
                            None, None, "x", NOW, 1.0).release_kw


def c_factor():
    return instant(slot("air-to-air", room_source_a_factor=2.5), 2.0, None) == 5.0


def c_rated():
    # "Märkeffekt utan effektmätare OCH övre gräns för lagrad avgivning": does rated_kw ever cap a stored source?
    base = dict(room_source_a_surface_entity="sensor.s", room_source_a_decay_hours=2.0, room_source_a_surface_coeff=0.5)
    small, big = slot("stove", room_source_a_rated_kw=0.1, **base), slot("stove", room_source_a_rated_kw=50.0, **base)
    st_s = step_stored(small, stub(value=60.0))
    fc = RS.slot_forecast(small, st_s, 8, 0.5)
    unused = instant(slot("air-to-air", room_source_a_rated_kw=1.5), None, True) == 1.5
    capped = st_s.release_kw <= small.rated_kw + 1e-9 or float(np.max(fc)) <= small.rated_kw + 1e-9
    return unused and capped


def c_b_indep():
    s = RS.specs({"room_source_a_kind": "stove", "room_source_b_kind": "air-to-air"})
    return [x.slot for x in s] == ["a", "b"] and s[0].stored and not s[1].stored and \
        [x.slot for x in RS.specs({"room_source_b_kind": "stove"})] == ["b"]


def c_b_zone():
    sp = RS.specs({"room_source_b_kind": "stove", "room_source_b_zone": "lower"})[0]
    return sp.zone == "lower" and RS._zone_weights(sp.zone, True, 0.5) == (0.0, 1.0)


def bspec(kind, **kw):
    return RS.specs({"room_source_b_kind": kind, **{f"room_source_b_{k}": v for k, v in kw.items()}})[0]


def c_b_surf():
    return "room_source_b_surface_entity" in shown("stove", "b") and bspec("stove", surface_entity="sensor.b").surface_entity == "sensor.b"


def c_b_power():
    return "room_source_b_power_entity" in shown("air-to-air", "b") and bspec("air-to-air", power_entity="sensor.b").power_entity == "sensor.b"


def c_b_flag():
    return "room_source_b_flag_entity" in shown("stove", "b") and bspec("stove", flag_entity="switch.b").flag_entity == "switch.b"


def c_b_nums():
    s = bspec("stove", surface_coeff=0.2, firing_kwh=11.0, burn_hours=3.0, decay_hours=6.0)
    i = bspec("air-to-air", factor=2.2, rated_kw=3.3)
    return (s.surface_coeff, s.firing_kwh, s.burn_hours, s.decay_hours, i.factor, i.rated_kw) == (0.2, 11.0, 3.0, 6.0, 2.2, 3.3)


# --- heat curve ----------------------------------------------------------------
def displace(power, tau=1.5):
    p = tp(ecl110_pid_time_constant_hours=tau)
    o = OP.HeatPumpOptimizer(TM.ThermalModel(p), OP.OptimizationConfig())
    return o._power_to_displace_schedule(np.array(power, dtype=float), np.full(len(power), 5.0))


def curve_hass(**attrs):
    return harness.FakeHass({"number.o": harness.FakeState(attrs.pop("state", "0"), attributes=attrs)})


def c_three_ways():
    cmd = HC.commanded
    up = displace([6.0] * 40)[-1]
    down = displace([0.0] * 40)[-1]
    return up > 0 > down and cmd({"ecl110_displace_set_topic": "a/b"}) and cmd({"heat_curve_displace_entity": "number.o"}) \
        and set(C.HEAT_CURVE_TARGET_KINDS) == {"offset", "persistent"}


def publish(cfg, mode_off=False, displace_int=2):
    hass = harness.FakeHass({"number.o": harness.FakeState("0", attributes={"min": -10, "max": 10, "step": 1})})
    sent = []

    async def call(domain, service, data=None, **kw):
        sent.append((domain, service, data))
    hass.services.async_call = call
    e = harness.FakeEntry(entry_id=f"e{id(hass)}")
    config = EntryConfig.from_mapping(cfg)
    run(HC.publish(hass, e, config, displace_int, HC.ecl110_legacy_payload("r", True, displace_int, {}), mode_off=mode_off))
    return sent


def c_both():
    s = publish({"ecl110_displace_set_topic": "a/set", "heat_curve_displace_entity": "number.o"})
    return {x[0] for x in s} == {"mqtt", "number"}


def c_set_topic():
    s = publish({"ecl110_displace_set_topic": "a/set"})
    return s[0][2]["topic"] == "a/set" and s[0][2]["payload"] == "2"


def c_nothing():
    return publish({}) == [] and len(publish({"ecl110_command_topic": "a/cmd"})) == 1


def c_json():
    s = publish({"ecl110_command_topic": "a/cmd"})
    return json.loads(s[0][2]["payload"])["command"]["displace"] == 2


def c_state_topic():
    src = inspect.getsource(CO.HeatPumpOptimizerCoordinator._async_setup_ecl110_state_subscription)
    return "self._ecl110_state_topic" in src and "async_subscribe" in src and not HC.commanded({"ecl110_state_topic": "x"})


def c_retain():
    return publish({"ecl110_displace_set_topic": "a", "ecl110_mqtt_retain": True})[0][2]["retain"] is True and \
        publish({"ecl110_displace_set_topic": "a"})[0][2]["retain"] is False


def c_min():
    m = TM.ThermalModel(tp(ecl110_displace_min=-5, ecl110_displace_max=7))
    s = m.update_ecl110_displace_state(TM.ThermalState(), -30, 1.0)
    d = OP.HeatPumpOptimizer(TM.ThermalModel(tp(ecl110_displace_min=-5, ecl110_displace_max=7)), OP.OptimizationConfig())
    out = d._power_to_displace_schedule(np.zeros(60), np.full(60, 5.0))
    return s.ecl110_displace_command == -5 and min(out) >= -5 and min(out) < -4


def c_max():
    m = TM.ThermalModel(tp(ecl110_displace_min=-5, ecl110_displace_max=7))
    s = m.update_ecl110_displace_state(TM.ThermalState(), 30, 1.0)
    d = OP.HeatPumpOptimizer(TM.ThermalModel(tp(ecl110_displace_min=-5, ecl110_displace_max=7)), OP.OptimizationConfig())
    out = d._power_to_displace_schedule(np.full(60, 20.0), np.full(60, 5.0))
    return s.ecl110_displace_command == 7 and max(out) <= 7 and max(out) > 6


def c_pid():
    return displace([6.0], tau=6.0)[0] < displace([6.0], tau=0.5)[0]


def c_pid_time():
    return tp(ecl110_pid_time_constant_hours=2.0).ecl110_pid_tau_hours == 2.0 and c_pid()


def c_entity_shift():
    s = publish({"heat_curve_displace_entity": "number.o"})
    return s == [("number", "set_value", {"entity_id": "number.o", "value": 2})]


def c_offset_kind():
    r = HC._restorer(EntryConfig.from_mapping({"heat_curve_displace_entity": "number.o"}))
    return r.neutral == 0.0 and C.DEFAULT_HEAT_CURVE_TARGET_KIND == "offset" and selname("heat_curve_target_kind", "offset").startswith("Förskjutning")


def unload_writes(kind, before):
    """Arm, let the plan move the entity, unload: what the restore writes."""
    hass = curve_hass(state=before, min=-10, max=90, step=1)
    sent = []

    async def call(domain, service, data=None, **kw):
        sent.append(data["value"])
    hass.services.async_call = call
    cfg = EntryConfig.from_mapping({"heat_curve_displace_entity": "number.o", "heat_curve_target_kind": kind})
    e = harness.FakeEntry(entry_id=f"unload_{kind}")

    async def go():
        await off_restore.async_arm(hass, e, cfg, HC.CONSUMER)
        hass.states.set("number.o", harness.FakeState("7", attributes={"min": -10, "max": 90, "step": 1}))
        await off_restore.async_unload(hass, e, cfg, final=True)
    run(go())
    return sent


def c_offset_off():
    return unload_writes("offset", "3") == [0]


def c_persist_off():
    return unload_writes("persistent", "42") == [42] and selname("heat_curve_target_kind", "persistent").startswith("Beständig")


def c_offset_temp():
    nr = NumberReading(0.0, "%", -10, 10)
    return HC.offset_target(nr, 2.0, 3.0)[0] is None and HC.offset_target(NumberReading(0.0, "K", -10, 10), 2.0, 3.0)[0] == 2.0 \
        and HC.offset_target(NumberReading(20.0, "K", 10, 30), 2.0, 3.0)[0] is None


def c_persist_desc():
    t = HC.persistent_target(40.0, 2.0, 3.0, NumberReading(40.0, "°C", 20, 60), 1.0, 1.0)[0]
    return t == 42.0 and C.DEFAULT_HEAT_CURVE_PERSISTENT_WRITES_PER_DAY > 0


def c_off_band():
    f = lambda d: HC.offset_target(NumberReading(0.0, "K", -20, 20), d, 2.0)[0]
    return f(10) == 2.0 and f(-10) == -2.0 and EntryConfig.from_mapping({}).heat_curve_offset_band_k == 3.0


def c_pers_band():
    nr = NumberReading(45.0, "°C", 0, 90)
    f = lambda d: HC.persistent_target(40.0, d, 3.0, nr, 1.0, 1.0)[0]
    return f(10) == 43.0 and f(-10) == 37.0


def persist_write(budget, count, age_min=10000, dwell=60):
    hass = curve_hass(state="40", min=0, max=90, step=1)
    sent = []

    async def call(domain, service, data=None, **kw):
        sent.append(data["value"])
    hass.services.async_call = call
    cfg = EntryConfig.from_mapping({"heat_curve_displace_entity": "number.o", "heat_curve_target_kind": "persistent",
                                    "heat_curve_persistent_writes_per_day": budget,
                                    "heat_curve_persistent_min_dwell_minutes": dwell})
    now = HC.dt_util.utcnow()
    state = {"day": HC._local_day(now), "count": count, "written_at": (now - timedelta(minutes=age_min)).isoformat(),
             "written": 39.0, "entity_id": "number.o"}
    saved = (off_restore.async_arm, off_restore.async_save_state)

    async def yes(*a, **k):
        return True
    off_restore.async_arm, off_restore.async_save_state = yes, yes
    try:
        run(HC._write_persistent_target(hass, harness.FakeEntry(), cfg, state, 40.0, 42.0, "ours"))
    finally:
        off_restore.async_arm, off_restore.async_save_state = saved
    return sent


def c_reserve():
    return persist_write(4, 2) == [42] and persist_write(4, 3) == []


def c_zero_one():
    return persist_write(0, 0) == [] and persist_write(1, 0) == [] and persist_write(2, 0) == [42]


def c_19():
    return 19 * 365 <= 7000 < 20 * 365


def c_zero_one_and_19():
    return c_zero_one() and c_19()


def c_dwell():
    return persist_write(12, 0, age_min=59) == [] and persist_write(12, 0, age_min=61) == [42]


# --- presets page ----------------------------------------------------------------
def c_preset_desc():
    d = P.derive(P.preset_from_config({"building_structure": "masonry", "heated_area_m2": 100}, {}))
    return len(cf._questionnaire_fields({})) == 6 and "house_heat_loss_coefficient" in d


def c_preset_off():
    saved = run(cf._preset_save(None, "building_preset", {"building_preset_enabled": False, "heated_area_m2": 300}, {}))[1]
    return C.DEFAULT_BUILDING_PRESET_ENABLED is False and "house_thermal_mass" not in saved and \
        SV["options"]["step"]["thermal_model"]["title"] == "Termisk modell (expert)"


def c_preset_on():
    stored = {"house_thermal_mass": 99.0, "house_heat_loss_coefficient": 0.9, "slab_thermal_mass": 99.0, "slab_heat_transfer": 2.0}
    saved = run(cf._preset_save(None, "building_preset", {"building_preset_enabled": True}, stored))[1]
    return all(k in saved and saved[k] != v for k, v in stored.items()) and SV["options"]["step"]["thermal_model"]["title"] == "Termisk modell (expert)"


def c_quick_options():
    cur = {"heated_area_m2": 150.0}

    async def go():
        flow, writes = options_flow(cur)
        form = await flow.async_step_quick_setup()
        keys = set(keys_of(form["data_schema"]))
        await flow.async_step_quick_setup({})
        n0 = len(writes)
        flow2, writes2 = options_flow(cur)
        await flow2.async_step_quick_setup({"heated_area_m2": 200.0})
        derived = writes2 and writes2[-1]["options"].get("house_heat_loss_coefficient")
        questions = {"building_structure", "building_era", "heated_area_m2", "two_zone"} <= keys
        return questions and n0 == 0 and bool(derived)
    return run(go())


def c_quick_noprefill():
    async def go():
        flow, _ = options_flow({})
        r = await flow.async_step_quick_setup({"heated_area_m2": 200.0})
        return r.get("step_id") != "device_prefill"
    ok = run(go())
    titles = [s.get("title") for s in SV["options"]["step"].values()]
    return ok and "Förifyll från en värmepumpsenhet" in titles


# --- tables ------------------------------------------------------------------------
CHECKS = {
    "386f209d4e": (c_model_needed, "SRC: optimizer.HeatPumpOptimizer.__init__ requires a thermal_model"),
    "8e7bdcb7a8": (c_derived_editable, "presets.derive keys all editable on thermal_model/thermal_model_zones pages"),
    "bf3c645ca7": (c_questions, "_questionnaire_fields: 6 questions, none in kWh"),
    "04b6a3221f": (c_startonly, "ThermalModel.effective_heat_loss_coefficient applies learned house_heat_loss_scale on derived value"),
    "a5dce8d08e": (c_heavy, "presets.derive: masonry > concrete > timber crawlspace thermal mass"),
    "3db18f046e": (c_era, "presets.derive: loss falls monotonically with construction era (quality wording not checkable)"),
    "fb2c74a5bc": (c_foundation, "presets.derive foundation: more loss; basement more mass"),
    "080a161ab2": (c_area, "presets.derive: doubling area doubles every mass/loss/transfer"),
    "552dc89a0d": (c_resp, "presets.response_hours: radiators 0.3 h, floor 4 h"),
    "827b4516b2": (c_upper_two, "presets.derive two-zone: upper emitter sets upper mass and radiator fraction"),
    "2d085cf679": (c_upper_single, "presets.derive single zone ignores upper emitter"),
    "aab73040b6": (c_slab, "presets.derive slab_thermal_mass and response hours, floor vs radiators"),
    "1bc6161011": (c_three, "config_flow._NAMEPLATE_DEFAULTS has 3 fields"),
    "9c9aac5134": (c_derived_editable, "derived keys all present on options pages"),
    "7f5613f7d4": (c_max_power, "ThermalParameters.max_electrical_power = heat_pump_max_power"),
    "0f348eb783": (c_max_caps, "optimizer power_schedule never exceeds heat_pump_max_power"),
    "15bd56afe3": (c_min_power, "thermal_model.project_planned_levels: no planned level between 0 and min power"),
    "61fa3c4322": (c_wind_rain, "effective_heat_loss_coefficient rises with wind and rain"),
    "e1b74d9e2c": (c_wind_higher, "higher wind_sensitivity gives larger predicted loss (pre-heat driver)"),
    "a53e88d012": (c_wind_per, "linear +sensitivity (fraction) per m/s"),
    "2a1b1e992a": (c_wind_higher, "raising sensitivity raises predicted windy-day loss"),
    "64fa77f562": (c_rain_extra, "rain multiplier applies only when raining"),
    "5dd24b2c5c": (c_rain_one, "multiplier 1.0: rain changes nothing"),
    "c67341b69a": (c_prefill_offer, "quick_setup -> device_prefill; empty submit -> finish_setup"),
    "f6ba0ac58d": (c_leave_here, "FALSE: 'Allt du lämnar här' = all you hand in here; quick_setup.derive stores answers as given. "
                   "EN says anything LEFT OUT starts from a default (mistranslation; quick_setup.py derive)"),
    "8bb58de8c0": (c_two_zone, "quick_setup.derive two_zone_mode on/off"),
    "ec75d2c9e4": (c_balance, "quick_setup two-zone: floor lower, radiator upper split"),
    "9711887195": (c_buf_store, "quick_setup yes writes >= BUFFER_STORE_MIN_VOLUME"),
    "8ed7c5dbe3": (c_buf_vals, "500 L written; DEFAULT_BUFFER_TANK_VOLUME 35 L, not a store"),
    "6bd280241e": (c_buf_valve, "buffer_is_store needs throttling valve"),
    "7337769007": (c_dhw_default, "SHIPPED_ANSWERS dhw_tank True"),
    "3db9089ada": (c_wood_reg, "wood_furnace_enabled written; wood rows appear"),
    "0da3bbb6fc": (c_options_name_alternativ, "FALSE (page name): sv.json names no 'Alternativ'; the dialog is 'Inställningar för "
                   "Heat Pump Optimizer'. Valve gate and detection gate themselves hold (topology_layout, _external_heat_config)"),
    "718aa37934": (c_sep_tank, "wood_tank_volume separate from buffer_tank_volume"),
    "c5cf60edd9": (c_probe_below, "_quick_setup_schema probe fields follow the question"),
    "23e7c9cc91": (c_options_name_alternativ, "FALSE (page name): no 'Alternativ' in sv.json; dialog is 'Inställningar'. Gate "
                   "also needs two zones (thermal_model.topology_layout)"),
    "d60e196a4b": (c_top_bottom, "wood_mean_temperature; energy above buffer + 2.0 °C"),
    "4d0f4975ab": (c_top_only, "top-only mean = top - 5"),
    "b65782368a": (c_one_probe, "wood_mean_temperature: top alone yes, bottom alone None"),
    "8621d66603": (c_one_probe, "wood_mean_temperature: top alone yes, bottom alone None"),
    "c8f15e070b": (c_hum_selector, "selector: sensor, device_class humidity"),
    "f6e1a35468": (c_no_sensor, "_mold_floor_series None without humidity entity"),
    "56623bec80": (c_mold80, "MOLD_SURFACE_RH_LIMIT 0.8 inverted by mold_safe_room_floor"),
    "34ddce6529": (c_mold_floor, "_mold_floor_series rises with colder/damper; raised_floor applies it"),
    "9338356ab8": (c_mold_cap, "floor capped at target_temperature; humidity row below switch"),
    "9df60f5a0c": (c_breach, "MoldFloorBreachBinarySensor.is_on vs margin; entity name matches"),
    "7c92621d33": (c_dhw_only, "pump_mode DHW: space_heat False"),
    "f10b227495": (c_frsi_form, "surface = out + fRsi*(room-out) at the floor"),
    "3f8e32bde0": (c_wk_day, "_comfort_pair weekend day"),
    "0f51d010cd": (c_wk_day_def, "weekend day default = weekday day"),
    "d3fc050c62": (c_wk_night, "_comfort_pair weekend night"),
    "474881b55d": (c_wk_night_def, "weekend night default = weekday night"),
    "c64ec6da62": (c_wk_end, "day_end_hour_weekend switches to night"),
    "d656d3e360": (c_wk_start, "day_start_hour_weekend switches to day"),
    "4393697977": (c_hol_day, "holiday_comfort_day on holiday dates"),
    "76cb55a4fd": (c_away_wins, "away._setback_fields overrides holiday temps"),
    "32c9eab6da": (c_hol_night, "holiday night temperature"),
    "17d4f5afca": (c_hol_end, "holiday_day_end_hour"),
    "c57c969834": (c_hol_start, "holiday_day_start_hour"),
    "988fcd4f4c": (c_none_default, "default mode none; label matches; no throttling"),
    "ed870ba21c": (c_valve_zones, "_plumbing_errors: flow write target needs two zones; valve works single zone"),
    "52706f28c0": (c_curve_default, "DEFAULT_FLOW_CURVE_COP_ENABLED False"),
    "dde182dc78": (c_curve_direct, "flow_curve_cop only without valve"),
    "50a8f5be88": (c_curve_price, "curve_flow_temp = curve + bias, lowers COP"),
    "fbcb7caef3": (c_watch, "coordinator._watch_lift: normalised; None when supply stale; DHW still judged"),
    "fab484bb72": (c_bias_clamp, "bias >= -15 K, supply <= 75"),
    "3a2049375d": (c_curve_valve, "_plumbing_errors refuses with valve"),
    "19843e4168": (c_manual, "label and manual target row"),
    "c9588c5500": (c_read, "smart_read: no write in _command_valve_target"),
    "84a8a0fab8": (c_write, "smart_write writes target via write entity"),
    "7e2e159015": (c_indoor_temp_target, "target is room temperature; flow derived from it"),
    "b05bcc46db": (c_zero_top, "target 0 -> comfort_ceiling (max_temp)"),
    "659e63b0e4": (c_entity_read, "SRC: coordinator publishes read target over fixed value"),
    "8e453c687d": (c_write_required, "SRC: write entity domains number/climate; no entity no write"),
    "635b097831": (c_write_dedupe, "mixing_valve.ValveTarget.command dedupes"),
    "c6ca309792": (c_indoor_default, "default write kind indoor"),
    "2ba5ed84f3": (c_flow_kind, "flow kind writes flow_target_for_indoor"),
    "62d5b9ba60": (c_indoor_21, "indoor kind writes a room-level value (23 default), not a flow temp"),
    "92af9f2d36": (c_buf_max, "simulate_step and solve keep buffer <= buffer_max_temp"),
    "5f7db59291": (c_tank_room_exec, "DHW, buffer and wood tank losses follow tank_room_temperature"),
    "af8f11cff5": (c_20, "DEFAULT_TANK_ROOM_TEMP 20"),
    "ccb6e4a562": (c_room_probe, "selector: temperature sensor"),
    "14d60dacd9": (c_room_replaces, "_live_sensor_fields buffer_room_current; unavailable/stale -> number"),
    "e0473b6900": (c_others_keep, "simulate_step: DHW/wood unaffected by buffer room probe"),
    "12bf929e86": (c_combi_needs, "combi_tank_active: valve, >=100 L, DHW on, no coil"),
    "eb2b7b84fe": (c_combi_volume, "buffer_store_volume = buffer volume + potable"),
    "11db00e900": (c_s45, "65 - 20 = 45 K arithmetic only"),
    "55bb4fdc31": (c_probe_mean, "coordinator.tank_levels combi: one probe is the store level"),
    "22676cd0a7": (c_type_fill, "_combi_preset_fill on changed type; Egen keeps"),
    "6b1519a12b": (c_coil_example, "internal coil with 40 L kept"),
    "88122b1308": (c_eff_formula, "selector 0.1-1; DhwStore.tap_temp_for_store formula"),
    "02041dc5ec": (c_eff_vals, "COMBI_TANK_PRESETS 0.85/0.95/0.75"),
    "7f973297b3": (c_measure, "page title and field label match"),
    "cb94228f4d": (c_station_zero, "external_station potable 0"),
    "2607f6ab84": (c_legion, "legionella_cycle_active limit 3 L, force"),
    "f5fa67e54f": (c_coil, "dhw_coil_draw_reduction preheats refill"),
    "7b2e95c9db": (c_coil_gate, "dhw_coil_active needs two_tank_modelled"),
    "ac1a677a8d": (c_decay, "ExternalHeatDetector._decay"),
    "de5611dc53": (c_decay_longer, "longer decay keeps suppressing"),
    "04d0e59044": (c_detect, "detector: tank rise with compressor idle"),
    "c8761590a7": (c_holds_dhw, "SRC: dhw_planner zeroes near-term DHW steps under external_heat_active (only while coasting covers need)"),
    "a3c8392f36": (c_override_wins, "override beats inference both ways"),
    "900e0d944e": (c_switch_trusted, "_external_heat_override: helper trusted after 14 days"),
    "d9a516b277": (c_flue_hour, "flue probe stale after 60 min"),
    "f59f63a5c5": (c_min_rise, "higher min rise ignores slow rise"),
    "3a030ef929": (c_share, "outlet/tank mix fraction gives partial displacement"),
    "6b7257aa8d": (c_no_twotank, "tank_levels: buffer probe else none unless combi"),
    "512c77517e": (c_eff_pct, "useful_kwh_m3 efficiency/100"),
    "43287883a2": (c_lead, "wood_fuel.lighting_window"),
    "25f012cc7c": (c_lead_sensor, "lighting window on WoodCheaper sensor"),
    "41f0e832a3": (c_wood_off, "wood rows hidden when off; values kept"),
    "9fcc5af434": (c_lone_500, "wood_furnace_inferred ignores volume"),
    "9da302b0e5": (c_packing_opts, "options packed/loose (note: 'Tvad' is a typo for travad, same in selector label)"),
    "c7b492c923": (c_loose_060, "WOOD_KWH_M3 loose/packed 0.60"),
    "b05d238bcc": (c_price_per_m3, "wood_sek_per_kwh price per m3"),
    "1bd5c3e481": (c_no_price, "no price -> wood_fuel_ready False -> sensor unavailable"),
    "3c5868f38d": (c_mixed, "DEFAULT_WOOD_TYPE mixed"),
    "ab0096644c": (c_wood_bound, "tank energy bounds forecast_free_heat"),
    "b0c99ccc72": (c_series, "valve_store.series_lift: source covers the rest after the store"),
    "8130ebbb52": (c_cheaper_only, "solve: cheap source takes over pump, dear source leaves it; hybrid_source calls no service"),
    "bfa05f69af": (c_hyb_refusal, "hybrid_source.refusal: needs valve, no wood"),
    "9d70af9cbd": (c_hyb_reopen, "hybrid rows gated on stored enabled"),
    "c8d975121a": (c_cost_heat, "fuel_cost = cost x delivered kWh"),
    "eb817ce14e": (c_cost_fallback, "_read_inputs falls back when unset/stale"),
    "fbf12803a2": (c_cost_wins, "fresh entity wins"),
    "df00dfc7ca": (c_avail_on, "availability_reason: on available, off not"),
    "5714dd24a6": (c_avail_unset, "unset available; unavailable/unknown not"),
    "678c978302": (c_cap0, "_available_step 0 -> inf"),
    "0d76acc49a": (c_hold, "_available_step hold_temp_c"),
    "6445f8d606": (c_hold0, "hold 0: source only tops up to curve"),
    "4a3fab0217": (c_circ, "pump_schedule.space_pump_should_run rails"),
    "d9f0f04e61": (c_room_need, "room_source.refusal needs probe or flag"),
    "bcda647903": (c_zone, "_zone_weights"),
    "5bc07e1c57": (c_surf, "surface row for stored kinds"),
    "d33d79c6a2": (c_power, "power row for instant kinds"),
    "b401d687c4": (c_flag, "flag domains"),
    "8adddbd494": (c_coeff, "release = coeff x excess"),
    "9f356b1660": (c_prefill, "_room_source_preset_fill on save"),
    "738a624339": (c_firing, "integrated charge = firing_kwh"),
    "58f8fd499c": (c_burn, "charge spread over burn_hours"),
    "60ac175341": (c_tau, "exp(-t/tau)"),
    "4a76dbcb30": (c_factor, "release = power x factor"),
    "18408e2c9c": (c_rated, "FALSE: rated_kw is used for flag-only instant sources but never caps stored output "
                   "(room_source.slot_forecast step_cap=max(release, rated), line 649; _step_stored ignores it)"),
    "9afc15a860": (c_b_indep, "slot b independent of a"),
    "ce3d699ef5": (c_b_zone, "slot b zone"),
    "fb3520396c": (c_b_surf, "slot b surface probe"),
    "b061fd543a": (c_b_power, "slot b power meter"),
    "9b5ab441d8": (c_b_flag, "slot b flag"),
    "81dd297277": (c_b_nums, "slot b surface_coeff read"),
    "587cbcd87b": (c_b_nums, "slot b firing_kwh read"),
    "1bce9cd142": (c_b_nums, "slot b burn_hours read"),
    "97d7313e61": (c_b_nums, "slot b decay_hours read"),
    "0f56ecd33b": (c_b_nums, "slot b factor read"),
    "7a35a84257": (c_b_nums, "slot b rated_kw read"),
    "79adb981de": (c_three_ways, "displace +/-; MQTT, number offset, persistent kind"),
    "c4e6face5d": (c_both, "heat_curve.publish: both arms"),
    "bd52f22ee6": (c_set_topic, "offset published to set topic"),
    "c8a536eb25": (c_nothing, "nothing published without topics"),
    "9737c9d9ae": (c_json, "legacy topic gets JSON"),
    "2a1b48dce7": (c_state_topic, "SRC: state topic subscribed"),
    "906ae54577": (c_retain, "retain flag passed"),
    "8dd803bee4": (c_min, "displace clipped to min"),
    "7dcf7d6aa3": (c_max, "displace clipped to max"),
    "ad8c849685": (c_pid_time, "ecl110_pid_tau_hours"),
    "2966885f86": (c_pid, "_power_to_displace_schedule smooths with tau"),
    "4db34b4838": (c_entity_shift, "entity arm writes number.set_value"),
    "d4cf9a7706": (c_offset_off, "off_restore.async_unload writes 0 (restart forgetting and Luxtronik are hardware)"),
    "e9c7ed7e95": (c_persist_off, "off_restore.async_unload writes back the pre-write reading"),
    "6af6b4faec": (c_offset_temp, "offset needs temperature unit and range containing 0"),
    "c81f1bf0db": (c_persist_desc, "persistent_target baseline+delta, daily write cap (controller wear is hardware)"),
    "cd54074f56": (c_off_band, "offset_target band"),
    "50e0c79cf9": (c_pers_band, "persistent_target band"),
    "1ff5957d3c": (c_reserve, "_write_persistent_target keeps one for restore"),
    "0fcea2b256": (c_zero_one_and_19, "budget 0/1 writes nothing; 20x365 > 7000"),
    "c84a93bb66": (c_dwell, "min dwell enforced"),
    "174256c178": (c_preset_desc, "questionnaire -> presets.derive"),
    "ffad802140": (c_startonly, "learned scale corrects derived loss"),
    "006ccb4d79": (c_preset_off, "off: nothing derived; page title matches"),
    "5595ebc2b3": (c_preset_on, "_preset_save overwrites derived keys"),
    "d28a4676e5": (c_quick_options, "options quick_setup: untouched writes nothing, change re-derives"),
    "78b7ee8af3": (c_quick_noprefill, "no prefill step; page title matches"),
}

UNVERIFIABLE = {
    "be93d1e484": "definition of COP on a data sheet; physics definition, not a code behaviour",
    "93bc793d9c": "typical COP ranges of real heat pumps",
    "fd729c07ae": "attribution of 0.75 to Swedish building regulations is external (code default is 0.75; lower is a stricter guard)",
    "c75eef64c2": "station hardware behaviour and manufacturer recommendation",
    "e0fb2deabc": "typical inner-tank volumes of real hardware (100-250 L)",
    "5656899b81": "local legionella guidance",
    "b477c853d0": "relative real-world cost of a wrong detection",
    "562946c7a2": "typical design spreads of real floor/radiator circuits",
    "a72b5621d6": "advice on MQTT QoS for users (shipped default is 1)",
    "aa023f8e13": "external SG-Ready and Luxtronik figures behind the estimate",
    "ac0705f4ac": "external Daikin quota (12x365 < 7000 holds arithmetically)",
    "47215c74d0": "forum estimate of radiator response times",
}

NO_CLAIM = {
    "3734943439": "instruction",
    "193233308e": "greeting",
    "e1d6819b9d": "definition of the question",
    "8c492e8c0c": "definition of the question",
    "30a09302b5": "cross-reference",
    "370010d014": "heading",
    "901ef50829": "definition of the field",
    "335163342f": "recommendation",
    "0c1b4a01d0": "instruction",
    "78423dd63e": "instruction",
    "189f": "",
    "ddb2b4ad91": "instruction",
    "60310adede": "instruction",
    "477cddb5a2": "label",
    "76302bc3a1": "instruction",
    "d0ea8be582": "label",
    "279154df51": "definition",
}
del NO_CLAIM["189f"]
