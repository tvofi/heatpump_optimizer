"""Probes for chunk 4 (options.step.* building .. entities_metering)."""
import ast
import inspect
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np

from custom_components.heatpump_optimizer import (
    away, circulation, comfort_learning, config_flow as cf, const as C, cop_law, coordinator as co,
    debugger, flow_meter, grid_fee, heat_curve, heat_energy, inputs, optimizer as op, presets,
    price_model, price_tiles, pump_arbiter as pa, pump_schedule as ps, pv, pv_forecast, quick_setup,
    room_source as rs, sensor, button, sysid, tariff, thermal_model as tm, wear, whatif,
)

ROOT = Path(__file__).resolve().parents[7]
FI = json.loads((ROOT / "custom_components/heatpump_optimizer/translations/fi.json").read_text())
EN = json.loads((ROOT / "custom_components/heatpump_optimizer/translations/en.json").read_text())
TSV = {}
UTC = timezone.utc
NOW = datetime(2026, 1, 7, 12, 0, tzinfo=UTC)


def _src(obj):
    return inspect.getsource(obj)


def _get(d, path):
    for k in path.split("."):
        d = d[k]
    return d


def _walk(d, p=""):
    for k, v in d.items():
        q = f"{p}.{k}" if p else k
        if isinstance(v, dict):
            yield from _walk(v, q)
        else:
            yield q, v


def _rows(step, **cfg):
    return {(r.key, r.group) for r in cf._page_rows(step, cfg)}


def _row(key, step=None):
    return next(r for r in cf._OPTION_FIELDS if r.key == key and (step is None or r.step == step))


def _domains(key):
    return {d for f in _row(key).widget.config["filter"] for d in f["domain"]}


def c4_labels():
    """Every field label / section name of the chunk is a row (and section) of the built page."""
    cfgs = [
        {"room_source_a_kind": "masonry", "room_source_b_kind": "air-to-air"},
        {"room_source_a_kind": "air-to-air", "room_source_b_kind": "masonry"},
        {C.CONF_HEAT_CURVE_TARGET_KIND: "persistent"},
        {C.CONF_COP_ENTITY: "sensor.cop"},
        {"wood_furnace_enabled": True, "hybrid_source_enabled": True},
    ]
    have, groups = set(), set()
    for step in {r.step for r in cf._OPTION_FIELDS}:
        for cfg in cfgs:
            for key, group in _rows(step, **cfg):
                have.add((step, group, key))
                groups.add((step, group))
    q = set(cf._questionnaire_fields({}))
    for marker in q:
        have.add(("building_preset", "questionnaire", str(marker)))
    missing, n = [], 0
    for path, _v in _walk(EN["options"]["step"]):
        parts = path.split(".")
        step = parts[0]
        if step not in CHUNK_STEPS or path.endswith("after_save"):
            continue
        if len(parts) == 5 and parts[1] == "sections" and parts[3] == "data":
            n += 1
            if (step, parts[2], parts[4]) not in have:
                missing.append(path)
        elif len(parts) == 4 and parts[1] == "sections" and parts[3] == "name":
            n += 1
            if (step, parts[2]) not in groups:
                missing.append(path)
        elif len(parts) == 3 and parts[1] == "data":
            n += 1
            if (step, None, parts[2]) not in have:
                missing.append(path)
    return not missing and n > 40, f"{n} labels checked, missing={missing}"


CHUNK_STEPS = ("building", "tuning", "heat_curve", "building_preset", "thermal_model", "grid",
               "solar_pv", "away", "learning", "entities_metering")


def c4_circulation():
    base = dict(plan_heat_now=False, plan_heat_next=False, curve_driven=False, zone_temps=[22.0], floor_temp=20.0, outdoor_temp=5.0)
    off = ps.space_pump_should_run(**base)[0]
    ons = [ps.space_pump_should_run(**{**base, **d})[0] for d in (
        {"plan_heat_now": True}, {"plan_heat_next": True}, {"outdoor_temp": -1.0}, {"zone_temps": [22.0, 20.2]}, {"curve_driven": True}, {"outdoor_temp": None})]
    ent = circulation._ENTITY_OF[circulation.SPACE](NS(space_circulation_pump_entity="switch.p"))
    dom = _domains(C.CONF_SPACE_PUMP_ENTITY)
    return (not off) and all(ons) and ent == "switch.p" and "switch" in dom, f"idle+warm run={off}, rails={ons}, domains={sorted(dom)}"


def c4_rs_kinds():
    k = set(C.ROOM_SOURCE_KINDS)
    want = {"masonry", "stove", "fireplace", "air-to-air", "electric-panel"}
    stored = rs.kind_is_stored("masonry")
    return want <= k and stored, f"kinds={C.ROOM_SOURCE_KINDS}"


def c4_rs_needs_input():
    bare = rs.refusal({"room_source_a_kind": "stove"})
    flag = rs.refusal({"room_source_a_kind": "stove", "room_source_a_flag_entity": "switch.x"})
    return bare == {"room_source_a_kind": "room_source_needs_input"} and not flag, f"bare={bare} flag={flag}"


def c4_rs_probes():
    keys_s = rs.read_entity_keys({"room_source_a_kind": "masonry"})
    keys_i = rs.read_entity_keys({"room_source_a_kind": "air-to-air"})
    dom = [d for f in cf._flag_entity().config["filter"] for d in f["domain"]]
    ok = keys_s == {"room_source_a_flag_entity", "room_source_a_surface_entity"} and "room_source_a_power_entity" in keys_i
    return ok and {"switch", "binary_sensor"} <= set(dom), f"stored={sorted(keys_s)} instant={sorted(keys_i)} flag_domains={dom}"


def c4_rs_zone():
    up, lo = rs._zone_weights("upper", True, 0.5), rs._zone_weights("lower", True, 0.5)
    b = rs.specs({"room_source_b_kind": "stove", "room_source_b_zone": "upper", "room_source_b_flag_entity": "switch.x"})
    return up == (1.0, 0.0) and lo == (0.0, 1.0) and b[0].slot == "b" and b[0].zone == "upper", f"upper={up} lower={lo}"


def c4_rs_physics():
    spec = rs.specs({"room_source_a_kind": "masonry", "room_source_a_surface_entity": "sensor.s"})[0]
    st = rs._step_stored(spec, rs.SlotState(), NS(value=30.0, ok=True), None, None, None, "estimated", 20.0, NOW, 0.5)
    exp = spec.surface_coeff * 10.0
    e, _d, rel = rs._integrate_flag_stored(spec, 10.0, None, None, NOW, spec.decay_hours)
    cooled = abs(e - 10.0 / np.e) < 1e-6
    spec_f = rs.specs({"room_source_a_kind": "masonry", "room_source_a_flag_entity": "switch.x", "room_source_a_firing_kwh": 20.0, "room_source_a_burn_hours": 2.0})[0]
    e2, d2, _ = rs._integrate_flag_stored(spec_f, 0.0, NOW, NOW, NOW + timedelta(hours=2), 2.0)
    total = d2 + e2
    return abs(st.release_kw - exp) < 1e-9 and cooled and abs(total - 20.0) < 1e-6, f"release/10K={st.release_kw} (coeff {spec.surface_coeff}); E after tau={e:.3f}; batch kWh={total:.3f}"


def c4_rs_instant():
    spec = rs.specs({"room_source_a_kind": "air-to-air", "room_source_a_power_entity": "sensor.p"})[0]
    st = rs._step_instant(spec, NS(value=1.0, ok=True), None, None, None, "measured", NOW, 0.5)
    panel = rs.specs({"room_source_a_kind": "electric-panel", "room_source_a_power_entity": "sensor.p"})[0]
    return st.release_kw == 3.0 and panel.factor == 1.0, f"air-to-air 1 kW el -> {st.release_kw} kW; panel factor={panel.factor}"


def c4_rs_prefill():
    out = cf._room_source_preset_fill({"room_source_a_kind": "masonry"}, {})
    keys = {"room_source_a_surface_coeff", "room_source_a_firing_kwh", "room_source_a_burn_hours", "room_source_a_decay_hours"}
    return keys <= set(out), f"filled on kind change: {out}"


def c4_rs_second_slot():
    s = rs.specs({"room_source_b_kind": "stove"})
    return [x.slot for x in s] == ["b"] and C.DEFAULT_ROOM_LIFT_ENABLED is False, f"slot b alone -> {[x.slot for x in s]}"


def c4_fi_rs_kind_list():
    fi = _get(FI, "options.step.building.sections.room_source.data_description.room_source_a_kind")
    named = any(w in fi.lower() for w in ("takka", "kamiina", "uuni", "ilmalämpöpump"))
    return named, f"EN names masonry/wood stove/fireplace/air-to-air/electric heater; FI: {fi!r}"


def c4_fi_rs_prefilled():
    out = c4_rs_prefill()
    res = {k: "Esitäyt" in _get(FI, f"options.step.building.sections.room_source.data_description.room_source_a_{k}")
           for k in ("firing_kwh", "burn_hours", "decay_hours")}
    return all(res.values()), f"production pre-fills={out[0]}; FI mentions pre-fill: {res}"


def c4_fi_rs_factor():
    fi = _get(FI, "options.step.building.sections.room_source.data_description.room_source_a_factor")
    pre = {k: rs.preset_defaults(k)["factor"] for k in ("air-to-air", "electric-panel")}
    return "1,0" in fi and "3" in fi, f"production presets {pre}; FI {fi!r} carries neither figure"


def c4_rs_rated_bound():
    res = {}
    cfg = {"room_source_a_kind": "masonry", "room_source_a_flag_entity": "switch.x"}
    for rated in (0.0, 0.1, 50.0):
        spec = rs.specs({**cfg, "room_source_a_rated_kw": rated})[0]
        e, _d, rel = rs._integrate_flag_stored(spec, 0.0, NOW, NOW, NOW + timedelta(hours=1), 1.0)
        st = rs.SlotState(release_kw=rel, stored_kwh=e)
        res[rated] = (round(rel, 4), round(float(rs.slot_forecast(spec, st, 16, 0.5).sum()), 4))
    # text: rated output is used with only a flag, or bounds stored peaks
    return res[0.1] != res[50.0], f"masonry flag-only (release, forecast sum) by rated_kw: {res}; rated_kw changes neither"


def c4_weights():
    lab = _get(EN, "options.step.tuning.sections.weights.data.comfort_weight")
    fi = _get(FI, "options.step.tuning.sections.weights.data.comfort_weight")
    return lab == "How strictly to hold the temperature" and fi == "Kuinka tarkasti lämpötila pidetään" and _row(C.CONF_PRICE_WEIGHT) is not None, f"{lab!r} / {fi!r}"


def c4_cycling():
    d = C.DEFAULT_CYCLING_COST
    cls = sensor.CompressorStartsSensor if hasattr(sensor, "CompressorStartsSensor") else None
    cls = cls or next(v for v in vars(sensor).values() if isinstance(v, type) and getattr(v, "_key", None) == "compressor_starts")
    dis = cls._attr_entity_registry_enabled_default is False
    ctr = wear.StartCounter(queued=None)
    ctr.fold(NOW, True); ctr.fold(NOW, False); ctr.fold(NOW, True)
    return d == 0.0 and dis and ctr.lifetime == 2 and "cycling_cost" in _src(op), f"default={d} sensor_disabled={dis} starts={ctr.lifetime}"


def c4_wear_price():
    p = wear.wear_price_per_start(20000.0, 100000)
    z = wear.wear_price_per_start(0.0, 100000)
    booked = "_wear_price" in _src(co.HeatPumpOptimizerCoordinator._book_starts)
    return p == 0.2 and z == 0.0 and booked, f"20000/100000={p}, cost 0 -> {z}, starts booked at price={booked}"


def _eff(cost, flag, wp):
    f = NS(effective_config=NS(compressor_cycling_cost=cost), _config=NS(wear_autotune_enabled=flag), _wear_price=lambda: wp)
    f._ctx = f
    return co.HeatPumpOptimizerCoordinator._effective_cycling_cost(f)


def c4_wear_floor():
    a, b, c = _eff(0.1, True, 0.2), _eff(0.5, True, 0.2), _eff(0.1, False, 0.2)
    return (a, b, c) == (0.2, 0.5, 0.1), f"on:{a},{b} off:{c}"


def c4_risk():
    src = _src(op.HeatPumpOptimizer)
    lam = "risk = self.config.price_risk_lambda * _padded_nonneg(price_sigma, n_steps)" in src
    masked = "np.where(price_known, 0.0, risk)" in src
    gate = "self.config.price_risk_lambda > 0.0" in src
    return lam and masked and gate and C.DEFAULT_PRICE_PRIOR_ENABLED, f"premium=lambda*sigma on unknown steps only, 0 skips; prior default={C.DEFAULT_PRICE_PRIOR_ENABLED}"


def _margins(trust, sigma):
    f = NS(_config=NS(confidence_margins_enabled=True), _opt_config=NS(time_step_minutes=15),
           _accuracy=NS(trust=lambda: trust, sigma=lambda h: sigma))
    return co.HeatPumpOptimizerCoordinator._confidence_margins(f, 4)


def c4_margin_exact():
    m = _margins(0.5, 0.4)
    return float(m[0]) == 0.4, f"expected error sigma=0.4, trust 0.5 -> margin {float(m[0])} (sigma*(1-trust))"


def c4_margin_cap():
    hi, zero = _margins(0.0, 5.0), _margins(1.0, 5.0)
    return float(hi[0]) == 0.8 and zero is None and C.CONFIDENCE_MARGIN_CAP_C == 0.8, f"cap={hi[0]}, trust 1 -> {zero}"


def _specs():
    cfg = NS(target_temp=21.0, comfort_temp_day=21.0, comfort_temp_night=20.0, comfort_temp_day_weekend=None,
             comfort_temp_night_weekend=None, holiday_comfort_day=None, holiday_comfort_night=None)
    return price_tiles.specs(cfg, 4.0)


def c4_tiles_every_solve():
    specs = _specs()
    turn = price_tiles.Rotation()
    got = [price_tiles.take(turn, specs, NOW + timedelta(minutes=30 * i)) for i in range(6)]
    names = [g[0] if g else None for g in got]
    return all(n is not None for n in names), f"6 scheduled solves at 30 min -> tiles {names}"


def c4_tiles_shape():
    s = _specs()
    ok = [n for n, _ in s] == ["target_minus_1", "target_plus_1", "power_cap_75"]
    ok = ok and s[0][1]["target_temp"] == 20.0 and s[1][1]["target_temp"] == 22.0 and s[2][1]["power_cap_kw"] == 3.0
    return ok and price_tiles.HORIZON_DAYS == 30, f"{s[0][0]},{s[1][0]} cap={s[2][1]} days={price_tiles.HORIZON_DAYS}"


def c4_tiles_cost():
    src = _src(co.HeatPumpOptimizerCoordinator._maybe_refresh_price_tile)
    pair = _src(whatif.steady_pair)
    ok = 'steady="power_cap_kw" in overrides' in src and "live = await solve({})" in pair and "sim = await solve(overrides)" in pair
    return ok and C.DEFAULT_PRICE_TILES_ENABLED is False, "default off; degree 1 solve; cap: sim + held pair = up to 3"


def c4_curve_topics():
    calls = []

    class Svc:
        async def async_call(self, d, s, data, blocking=False):
            calls.append(data)

    import asyncio
    h = NS(services=Svc())
    body = heat_curve.ecl110_legacy_payload("r", True, 3, {})
    asyncio.run(heat_curve.publish_ecl110_topics(h, "a/set", "a/cmd", 0, True, 3, body))
    none = []
    calls2 = calls[:]
    calls.clear()
    asyncio.run(heat_curve.publish_ecl110_topics(h, "", "", 0, True, 3, body))
    ok = calls2[0]["topic"] == "a/set" and calls2[0]["payload"] == "3" and calls2[0]["retain"] is True and json.loads(calls2[1]["payload"])["command"]["displace"] == 3 and not calls
    return ok, f"set payload={calls2[0]['payload']} legacy=JSON retain={calls2[0]['retain']} empty->{len(calls)} publishes"


def c4_curve_sinks():
    off = heat_curve.commanded({})
    one = heat_curve.commanded({C.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.x"})
    pub = _src(heat_curve.publish)
    both = "publish_ecl110_topics" in pub and "write_displace" in pub
    sub = "if not self._ecl110_state_topic" in _src(co.HeatPumpOptimizerCoordinator._async_setup_ecl110_state_subscription)
    dom = _domains(C.CONF_HEAT_CURVE_DISPLACE_ENTITY)
    return (not off) and one and both and sub and set(dom) == {"number", "input_number"}, f"no sink={off}, both arms={both}, domains={dom}"


def c4_curve_direction():
    s = _src(op.HeatPumpOptimizer._power_to_displace_schedule)
    ok = "displace = d_min + p_norm * (d_max - d_min)" in s and "alpha = float(np.clip(self.config.dt_hours / tau, 0.0, 1.0))" in s
    lo, hi = _row(C.CONF_ECL110_DISPLACE_MIN).widget.config, _row(C.CONF_ECL110_DISPLACE_MAX).widget.config
    clip = "np.clip(displace_value, self._ecl110_displace_min, self._ecl110_displace_max)" in _src(co.HeatPumpOptimizerCoordinator.async_publish_ecl110_command)
    return ok and clip and lo["max"] == 0 and hi["min"] == 0, "displace grows with planned power, first-order lag dt/tau, clipped to [min,max]"


def c4_curve_offset():
    r = heat_curve._restorer(NS(heat_curve_displace_entity="number.x", heat_curve_target_kind="offset"))
    num = lambda v: heat_curve.NumberReading if False else NS(value=v, unit="K", lo=-10.0, hi=10.0)
    t = heat_curve.offset_target(num(0.0), 9.0, 3.0)[0]
    t2 = heat_curve.offset_target(num(0.0), -9.0, 3.0)[0]
    return r.neutral == 0.0 and t == 3.0 and t2 == -3.0, f"restore neutral={r.neutral}, band 3: {t2}..{t}"


def c4_curve_persistent():
    r = heat_curve._restorer(NS(heat_curve_displace_entity="number.x", heat_curve_target_kind="persistent"))
    reading = NS(value=30.0, lo=0.0, hi=60.0, unit="°C")
    hi = heat_curve.persistent_target(30.0, 9.0, 3.0, reading, 1.0, 0.5)[0]
    lo = heat_curve.persistent_target(30.0, -9.0, 3.0, reading, 1.0, 0.5)[0]
    return r.baseline_of is heat_curve._baseline_reading and (lo, hi) == (27.0, 33.0), f"baseline captured, band: {lo}..{hi}"


def c4_curve_budget():
    s = _src(heat_curve._write_persistent_target)
    budget = "writes_today(state, now) + 2 > budget" in s
    dwell = "_age_s(state, now) < 60.0 * float(config.heat_curve_persistent_min_dwell_minutes)" in s
    d = now = datetime(2026, 1, 7, 12, tzinfo=UTC)
    st = {}
    heat_curve._record_write(st, 1.0, now, 0.0)
    counted = "_record_write(state, value" in _src(heat_curve._persistent_restored)
    blocked = [0 + 2 > b for b in (0, 1, 2)]
    return budget and dwell and counted and blocked == [True, True, False], f"budget test: count+2>budget; restore counted={counted}; budget 0,1 refuse={blocked[:2]}"


def c4_curve_quota():
    r = (12 * 365, 19 * 365, 20 * 365)
    return r[0] < 7000 and r[1] < 7000 < r[2] and C.DEFAULT_HEAT_CURVE_PERSISTENT_WRITES_PER_DAY == 12, f"12,19,20 a day -> {r} a year vs 7000"


def c4_preset():
    f = [str(m) for m in cf._questionnaire_fields({})]
    want = {C.CONF_BUILDING_STRUCTURE, C.CONF_BUILDING_ERA, C.CONF_BUILDING_FOUNDATION, C.CONF_HEATED_AREA, C.CONF_UPPER_EMITTER, C.CONF_LOWER_EMITTER}
    d = cf._derive_preset({}, {})
    import asyncio
    on = asyncio.run(cf._preset_save(None, "building_preset", {C.CONF_BUILDING_PRESET_ENABLED: True}, {}))[1]
    off = asyncio.run(cf._preset_save(None, "building_preset", {C.CONF_BUILDING_PRESET_ENABLED: False}, {}))[1]
    ks = {"house_thermal_mass", "house_heat_loss_coefficient", "slab_thermal_mass", "slab_heat_transfer"}
    return want <= set(f) and ks <= set(on) and not (ks & set(off)), f"derived={sorted(d)}; off saves {sorted(off)}"


def c4_thermal_only_setup():
    keys = [r.key for r in cf._page_rows("thermal_model", {})]
    rows = [r for r in cf._OPTION_FIELDS if r.step == "thermal_model"]
    kept = all(r.default is cf._SUGGESTED or isinstance(r.default, cf._Suggested) for r in rows)
    wiz = "async_step_thermal" in vars(cf.HeatPumpOptimizerConfigFlow)
    cur = {C.CONF_HOUSE_THERMAL_MASS: 9.0}
    schema = cf._page_schema("thermal_model", cur, NS(config=NS(currency="SEK", language="en"), states=None), include_after_save=False)
    saved = schema({})
    return kept and wiz and saved == {}, f"empty submit -> {saved}; wizard asks={wiz}"


def c4_two_zone():
    f = tm.two_zone_from_config
    zone = {C.CONF_UPPER_FLOOR_THERMAL_MASS: 3.0}
    got = (f({}), f(zone), f({C.CONF_TWO_ZONE_MODE: "off", **zone}), f({C.CONF_TWO_ZONE_MODE: "on"}))
    return got == (False, True, False, True), f"auto none/zone={got[:2]}, off+zone={got[2]}, on={got[3]}"


def c4_single_zone_mass():
    w = _row(C.CONF_HOUSE_THERMAL_MASS).when
    one, two = w({}), w({C.CONF_TWO_ZONE_MODE: "on"})
    return one and not two, f"offered single={one} two-zone={two}"


def c4_max_outlet():
    p = tm.ThermalParameters.from_config({C.CONF_HEAT_PUMP_MAX_OUTLET_TEMP: 55})
    q = tm.ThermalParameters.from_config({})
    s = _src(tm.ThermalModel)
    return p.pump_max_outlet_c == 55.0 and q.pump_max_outlet_c is None and "min(dhw_power_thermal, max(ceiling - dhw_temp, 0.0)" in s, f"set={p.pump_max_outlet_c}, empty={q.pump_max_outlet_c}"


def c4_modulation_auto():
    swsp = {C.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.a", C.CONF_SPACE_SETPOINT_ENTITY: "number.s"}
    got = (tm.levels_clamped(swsp), tm.levels_clamped({C.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.a"}),
           tm.levels_clamped({**swsp, C.CONF_COMPRESSOR_FREQ_ENTITY: "number.f"}),
           tm.levels_clamped({C.CONF_COMPRESSOR_MODULATION: "on_off"}),
           tm.levels_clamped({**swsp, C.CONF_COMPRESSOR_MODULATION: "modulating"}))
    return got == (True, False, False, True, False), f"switch+setpoint,switch,+freq,on_off,modulating clamped={got}"


def c4_onoff_joint():
    s, d = op._realize_joint(True, np.array([0.5, 3.0, 2.0]), np.array([0.0, 2.0, 0.5]), 1.0, 4.0)
    tot = s + d
    ok = all(t == 0 or 1.0 - 1e-9 <= t <= 4.0 + 1e-9 for t in tot)
    return ok, f"space={s.tolist()} dhw={d.tolist()} total={tot.tolist()}"


def c4_modulating_runs():
    opt = NS(config=NS(start_price=0.5, clamp_planned_levels=False), model=NS(params=NS(min_electrical_power=1.0, max_electrical_power=4.0)))
    engaged = op._engaged(opt)
    out = op._projection(opt, np.array([0.4]), None, np.array([4.0]), np.array([False]))
    return (not engaged) or float(out[0]) < 1.0, f"modulating, cycling cost 0.5: runs committed={engaged}; 0.4 kW level (p_min 1) -> {out.tolist()}"


def c4_partload():
    lim = tm.partload_derate_limit(1.0, 4.0)
    p = tm.ThermalParameters.from_config({"heat_pump_cop_partload_derate": 0.1, "heat_pump_min_power": 1.0, "heat_pump_max_power": 4.0})
    f = tm.partload_factor(p, np.array([1.0, 4.0]))
    return abs(lim - 3.0 / 7.0) < 1e-9 and abs(float(f[1]) - 0.9) < 1e-9 and float(f[0]) == 1.0, f"limit={lim:.4f}=band/(band+max); factor={np.round(f,3).tolist()}"


def c4_cop_map():
    m = cop_law.parse_map("-7 7\n35;2.5\t4.0\n55 2.0 3.0")
    empty = cop_law.parse_map("")
    moved = cop_law.law_moved({}, m)
    d = _src(cop_law.priced)
    ok = m.supply_c == (35.0, 55.0) and m.outdoor_c == (-7.0, 7.0) and empty is None and moved and "not params.cop_map.includes_defrost" in d
    p = tm.ThermalParameters.from_config({C.CONF_COP_MAP: "-7 7\n35 2.5 4.0\n55 2.0 3.0"})
    return ok and p.cop_map is not None, f"rows outdoor={m.outdoor_c} supply={m.supply_c}; empty->{empty}; changed map restarts={moved}"


def c4_cop_learning():
    on = flow_meter.learns_cop({})
    off = flow_meter.learns_cop({C.CONF_COP_LEARNING_ENABLED: False})
    s = _src(co.HeatPumpOptimizerCoordinator._load_scalar_learners)
    return on and not off and "learns_cop" in s, f"default={on}, off -> {off}; stored scale not loaded when off"


def c4_tariff():
    m = tariff.peak_tariff_months("Nov-Mar")
    t = tariff.CapacityTariff(enabled=True, price_per_kw=45, months=m, peak_hours=tariff.peak_tariff_hours("07:00-19:00"), weekdays_only=True, offpeak_factor=0.0)
    wed, sat, night, summer = datetime(2026, 1, 7, 12), datetime(2026, 1, 10, 12), datetime(2026, 1, 7, 2), datetime(2026, 6, 3, 12)
    f = [t.sample_factor(x) for x in (wed, sat, night, summer)]
    empty = (tariff.peak_tariff_months(""), tariff.peak_tariff_hours(""))
    flat = tariff.CapacityTariff(offpeak_factor=1.0, weekdays_only=True).sample_factor(sat)
    ok = m == {11, 12, 1, 2, 3} and f == [1.0, 0.0, 0.0, 0.0] and empty == (frozenset(), ()) and flat == 1.0
    half = tariff.CapacityTariff(weekdays_only=True, offpeak_factor=0.5).sample_factor(sat)
    return ok and half == 0.5, f"months={sorted(m)} factors wkday/sat/night/june={f} empty={empty} 1.0->{flat}"


def c4_tariff_objective():
    s = _src(op.HeatPumpOptimizer)
    t = tariff.CapacityTariff(enabled=True, price_per_kw=45, peaks_averaged=3)
    return t.marginal_price_per_kw == 15.0 and "peak_cost" in s, f"marginal={t.marginal_price_per_kw}; peak cost in objective={'peak_cost' in s}"


def c4_tariff_window():
    return tuple(grid_fee.PEAK_WINDOW_OPTIONS) == ("15", "60") and C.DEFAULT_PEAK_TARIFF_WINDOW == 60, f"options={grid_fee.PEAK_WINDOW_OPTIONS}"


def c4_distinct_days():
    ranked = [(9.0, "d1"), (8.0, "d1"), (7.0, "d1"), (5.0, "d2")]
    one = tariff._one_per_day(ranked)
    s = _src(tariff.PeakTracker._keep_ranked)
    return C.DEFAULT_PEAK_TARIFF_DISTINCT_DAYS and sorted(one, reverse=True) == [(9.0, "d1"), (5.0, "d2")] and "distinct" in _src(tariff.PeakTracker), f"one per day={one}"


def c4_pv_margin():
    a = pv.import_margin(np.array([2.0]), 0.5)
    cfg = pv.PVConfig(enabled=True, peak_kw=10.0, system_efficiency=0.8)
    prod = pv.forecast_production_kw(np.array([1000.0, 500.0]), cfg)
    return float(a[0]) == 1.5 and prod.tolist() == [8.0, 4.0] and C.DEFAULT_PV_EFFICIENCY == 0.8, f"margin={a.tolist()} prod={prod.tolist()} default eff={C.DEFAULT_PV_EFFICIENCY}"


def c4_pv_export_entity():
    s = _src(co.HeatPumpOptimizerCoordinator._pv_export_price)
    return "live if live is not None" in s or "return live" in s, "entity price preferred over the static export price"


def c4_pv_meter():
    cfg = pv.PVConfig(enabled=True, peak_kw=5.0)
    out = pv._apply_meter_step0(np.array([1.0, 2.0]), 7.0, 5.0)
    return out.tolist() == [5.0, 2.0], f"step0 = min(meter 7, peak 5), later modelled: {out.tolist()}"


def c4_pv_forecast():
    names = [n for n, _ in __import__("custom_components.heatpump_optimizer.replay_doc", fromlist=["x"]).PV_FORECAST_SPELLING]
    age = C.INPUT_MAX_AGE_MINUTES[C.CONF_PV_FORECAST_ENTITIES]
    cfg = pv.PVConfig(enabled=True, peak_kw=10.0, system_efficiency=0.5)
    _s, summ = pv.merge_forecast(np.array([1.0, 1.0]), cfg, np.zeros(2), 0.25, user_kw=np.array([6.0, 0.0]), covered=np.array([True, False]))
    ok = pv_forecast.MAX_PV_FORECAST_ENTITIES == 8 and {"forecast", "detailedForecast", "detailedHourly", "watts"} <= set(names) and age == 1440.0 and summ["peak_production_kw"] == 6.0
    return ok, f"max=8 names={names} age={age} covered step unscaled={summ['peak_production_kw']}"


def c4_pv_house_solar():
    s = _src(pv_forecast)
    co_s = _src(co)
    ok = "solar_array = np.array(solar_list, dtype=float)" in co_s and "surplus = self._pv_surplus_series(solar_array" in co_s
    return ok and "solar" in s, "user sensors feed only _pv_forecast; solar_array for house gain is irradiance"


class _R:
    async def __call__(self, t):
        return 2.0


def c4_away_recovery_price():
    import asyncio
    cfg = away.AwayConfig(presence_entity="person.a")
    st = asyncio.run(away.resolve(cfg, now=NOW, presence_raw="not_home", presence_attributes={}, return_raw=(NOW + timedelta(hours=10)).isoformat(),
                                  comfort_temp=21.0, estimate_recovery=_R()))
    late = asyncio.run(away.resolve(cfg, now=NOW, presence_raw="not_home", presence_attributes={}, return_raw=(NOW + timedelta(hours=3)).isoformat(),
                                    comfort_temp=21.0, estimate_recovery=_R()))
    oc = NS(target_temp=21.0, min_temp=19.0, comfort_temp_day=21.0, comfort_temp_night=20.0, comfort_temp_day_weekend=None,
            comfort_temp_night_weekend=None, holiday_comfort_day=None, holiday_comfort_night=None)
    bands = away.solve_bands(oc, NS(dhw_min_temp=45.0, dhw_idle_min_temp=40.0), st)[0]
    src = _src(away._apply_return)
    price_blind = "price" not in src and "hours_left <= recovery_hours + RECOVERY_MARGIN_HOURS" in src
    return not price_blind and bands["min_temp"] > st.target_temperature, (
        f"10 h before return: recovery={st.recovery_active}, whole-horizon floor={bands['min_temp']} (setback, nothing after the return); "
        f"comfort restored only at recovery_hours+1 h (price-blind trigger): 3 h before -> {late.recovery_active}")


def c4_away_presence():
    f = away.interpret_presence
    dom = _domains(C.CONF_AWAY_PRESENCE_ENTITY)
    import asyncio
    cfg = away.AwayConfig(presence_entity="person.a")
    ov = asyncio.run(away.resolve(cfg, now=NOW, presence_raw="home", presence_attributes={}, return_raw=None, comfort_temp=21, estimate_recovery=_R(), override_active=True))
    no = asyncio.run(away.resolve(cfg, now=NOW, presence_raw="not_home", presence_attributes={}, return_raw=None, comfort_temp=21, estimate_recovery=_R()))
    ok = {"person", "device_tracker", "calendar", "binary_sensor"} <= set(dom) and ov.active and ov.source == "service" and no.active
    return ok and f("not_home", "person.a") is True, f"domains={dom}; toggle wins at home={ov.active}; not_home without toggle={no.active}"


def c4_away_holiday():
    attrs = {"start_time": "2026-01-07 00:00:00", "end_time": "2026-01-08 00:00:00"}
    days = away._holiday_days(NS(state="on", attributes=attrs), NOW)
    s = _src(op.OptimizationConfig._comfort_pair)
    w = _src(__import__("custom_components.heatpump_optimizer.dhw_schedule", fromlist=["x"]).windows_in_force)
    return [str(d) for d in days] == ["2026-01-07"] and "holiday_dates" in s and "holiday" in w, f"days={[str(d) for d in days]}"


def c4_away_bands():
    oc = NS(target_temp=21.0, min_temp=19.0, comfort_temp_day=21.0, comfort_temp_night=20.0, comfort_temp_day_weekend=None,
            comfort_temp_night_weekend=None, holiday_comfort_day=None, holiday_comfort_night=None)
    st = away.AwayState(active=True, target_temperature=16.0, dhw_min_temperature=20.0)
    cfg, dhw = away.solve_bands(oc, NS(dhw_min_temp=45.0, dhw_idle_min_temp=40.0), st)
    leg = "away" not in _src(__import__("custom_components.heatpump_optimizer.legionella", fromlist=["x"])).lower().replace("always", "")
    return cfg["target_temp"] == 16.0 and set(dhw) == {"dhw_min_temp", "dhw_idle_min_temp"} and dhw["dhw_min_temp"] == 20.0, f"held at {cfg['target_temp']}, dhw {dhw} (no legionella field)"


def c4_quick_setup():
    a = {str(k) for k in cf._quick_setup_schema({}, suggest_stored=True).schema}
    step = _src(cf.HeatPumpOptimizerOptionsFlow.async_step_quick_setup)
    ok = set(quick_setup.FIELD_QUESTIONS) <= a and "if untouched:" in step and "return self._save({})" in step and "quick_setup.derive(answers)" in step
    sch = str(a)
    return ok and "prefill_device" not in sch, "same schema as initial flow; untouched writes {}; no device pre-fill field"


def c4_learning_defaults():
    d = {r.key: r.default for r in cf._OPTION_FIELDS if r.step == "learning" and isinstance(r.default, bool)}
    on = sorted(k for k, v in d.items() if v)
    return on == sorted([C.CONF_STALENESS_ENABLED, C.CONF_PRICE_PRIOR_ENABLED]), f"defaults on={on} of {sorted(d)}"


def c4_staleness():
    s = _src(inputs)
    a = inputs.max_age_for(C.CONF_INDOOR_TEMP_ENTITY, 1.0)
    b = inputs.max_age_for(C.CONF_INDOOR_TEMP_ENTITY, 2.0)
    old = NS(state="21", attributes={}, last_reported=NOW - timedelta(days=3), last_updated=NOW - timedelta(days=3), last_changed=NOW - timedelta(days=3))
    class Hass:
        states = NS(get=lambda e: old)
    hass = Hass()
    r = inputs.InputReader(hass, {C.CONF_INDOOR_TEMP_ENTITY: "sensor.t"}, now=lambda: NOW, enabled=True, scale=1.0).read(C.CONF_INDOOR_TEMP_ENTITY)
    return (not r.ok) and b > a, f"3-day-old reading ok={r.ok} value={r.ok_value}; age limit {a} -> {b} at scale 2"


def c4_comfort_learning():
    lc = comfort_learning.ComfortLearner
    s = _src(co.HeatPumpOptimizerCoordinator.record_setpoint_override)
    w = sensor.ComfortWeightSensor._key
    return "record_override" in s and w == "comfort_weight" and "reset_comfort_weight" in _src(button), f"sensor={w}, reset button={'reset_comfort_weight' in _src(button)}"


def c4_sysid():
    c = sysid.SysIdConfig()
    ok = (c.start_hour, c.end_hour, c.max_price_percentile) == (23, 5, 30.0) and len(sysid.SWEEP_FRACTIONS) == 5
    ok = ok and C.DEFAULT_SYSID_ENABLED is False and "PowerResponseSweepButton" in vars(button)
    return ok and "room temperature drifted beyond the allowed excursion" in _src(sysid.SystemIdentification.step), (
        f"outdoor {c.min_outdoor_temp}..{c.max_outdoor_temp}, night {c.start_hour}-{c.end_hour}, cheapest {c.max_price_percentile}%, levels={len(sysid.SWEEP_FRACTIONS)}, settle/step {c.settle_hours}/{c.step_hours}")


def c4_sweep_dhw():
    inp = NS(action={"mode": "system_identification", "kind": sysid.KIND_SWEEP, "power": 3.0}, state=NS(dhw_temperature=35.0, dhw_start_hysteresis_k=5.0))
    orig = pa._dhw_start_below_c
    pa._dhw_start_below_c = lambda i: 45.0
    try:
        duty = pa._experiment_duty(inp, 3.0)
    finally:
        pa._dhw_start_below_c = orig
    return duty == "space", f"sweep pass with tank 35 below start 45 -> duty {duty!r} (hot water not paused)"


def c4_drift_abort():
    ex = sysid.SystemIdentification()
    ex._baseline_temp = 21.0
    return ex._over_excursion(22.0) and not ex._over_excursion(21.5), f"abort beyond {ex.config.max_excursion_c} C"


def c4_price_extend():
    steps = [NOW + timedelta(hours=i) for i in range(6)]
    p, known, _s = price_model.extend_price_series([1.0, 2.0, 3.0], 6, steps, None)
    return p.tolist()[3:] == [3.0] * 3 and known.tolist() == [True] * 3 + [False] * 3, f"prior off (no model): {p.tolist()} known={known.tolist()}"


def c4_debug():
    s = _src(debugger)
    ok = debugger.COLLECT_SPAN.days == 7 and debugger.TRACE_EVERY.seconds == 60 and debugger.SNAPSHOT_EVERY.days == 1
    ok = ok and debugger.SELF_TEST_BUDGET.total_seconds() == 900 and "async_simulate({}, limited=False)" in _src(debugger._solver_smoke) and "self.rows.append(cycle_row(" in _src(debugger.DebugCollector.record)
    cols = debugger.trace_columns({"indoor_temperature_entity": "sensor.kitchen"})
    text = (debugger.trace_cell("sensor.x", "kitchen"), debugger.trace_cell("switch.x", "on"), debugger.trace_cell("select.x", "heat"))
    ok = ok and cols == {"indoor_temperature_entity": "sensor.kitchen"} and text == ("~", "on", "heat")
    ok = ok and "await _store(hass, entry.entry_id).async_remove()" in s and 'collector.async_bundle' in _src(__import__("custom_components.heatpump_optimizer.diagnostics", fromlist=["x"]))
    return ok, f"span 7 d, trace 60 s, budget 15 min, column keys={list(cols)}, text cells={text}"


def c4_metering_page():
    keys = {r.key for r in cf._page_rows("entities_metering", {})}
    need = {C.CONF_POWER_ENTITY, C.CONF_SOLAR_RADIATION_ENTITY, C.CONF_COMPRESSOR_FREQ_SENSOR}
    return need <= keys, f"{len(keys)} fields incl. power, solar radiation, frequency"


def c4_energy_alone():
    with_e = tm.probe_install({C.CONF_ENERGY_ENTITY: "sensor.e"})
    base = tm.probe_install({})
    s = _src(co)
    uses = s.count("_measured_energy")
    ok = with_e.cop_electric() is False and with_e.measured_heat is False and uses == 4
    both = tm.probe_install({C.CONF_ENERGY_ENTITY: "sensor.e", C.CONF_HEAT_ENERGY_ENTITY: "sensor.h"})
    return ok and both.cop_electric() and "e.heat_kwh / e.hours" in _src(heat_energy.span_heat) and "e.elec_kwh / e.hours" in _src(heat_energy.span_heat), f"alone cop_electric={with_e.cop_electric()}, with heat counter={both.cop_electric()}; only read/publish uses={uses}"


def c4_heat_counter_priority():
    cfg = {C.CONF_HEAT_ENERGY_ENTITY: "sensor.h", C.CONF_THERMAL_POWER_ENTITY: "sensor.t"}
    a = flow_meter.thermal_output_kw
    s = _src(flow_meter)
    fn = next(v for v in vars(flow_meter).values() if inspect.isfunction(v) and "A configured heat counter answers alone" in (v.__doc__ or ""))
    got = fn(NS(), cfg)
    flow = tm.probe_install({C.CONF_HEAT_ENERGY_ENTITY: "sensor.h", **{k: "sensor.f" for k in tm.FLOW_HEAT_KEYS}}).flow_heat
    bounds = co.HOUSE_LOSS_SAMPLE_BOUNDS_H
    return got is None and not flow and bounds[1] <= 1.5, f"point heat with counter={got}, flow_heat={flow}, span bounds h={bounds}"


def c4_thermal_over_flow():
    flow = tm.probe_install({C.CONF_THERMAL_POWER_ENTITY: "sensor.t", **{k: "sensor.f" for k in tm.FLOW_HEAT_KEYS}}).flow_heat
    both = tm.probe_install({C.CONF_THERMAL_POWER_ENTITY: "sensor.t", C.CONF_POWER_ENTITY: "sensor.p"})
    return not flow and both.cop_measured(False), f"flow_heat with thermal entity={flow}; with power COP measured={both.cop_measured(False)}"


def c4_heat_counter_cop():
    b = tm.probe_install({C.CONF_HEAT_ENERGY_ENTITY: "sensor.h", C.CONF_ENERGY_ENTITY: "sensor.e"})
    return b.cop_measured(False), f"two counters: COP measured={b.cop_measured(False)}"


def c4_combi_split():
    shares = heat_energy.observed_duty(None, False)
    a = heat_energy.Attribution(1.0, 0.0, False)  # no mode entity: plan split says space
    unplanned = heat_energy.unplanned_charge(a, None)  # no tank thermometer
    kw = heat_energy.space_heat_kw(3.0, a, integrated=True)
    return unplanned or kw is None, f"no mode entity, no tank sensor, tank charged in a space-planned hour: unplanned={unplanned}, space heat read={kw}"


def c4_power_alone():
    p = tm.probe_install({C.CONF_POWER_ENTITY: "sensor.p"})
    return p.cop_measured(False), f"power meter alone: cop_measured={p.cop_measured(False)} reads_cop={p.reads_cop}"


def c4_power_commanded():
    p = tm.probe_install({})
    return p.measured_power is False and tm.probe_install({C.CONF_POWER_ENTITY: "s"}).measured_power, "without a power entity measured_power=False"


def c4_power_units():
    a, b = inputs.normalize_power_kw(1500, "W"), inputs.normalize_power_kw(1.5, "kW")
    return a == 1.5 and b == 1.5, f"W->{a} kW->{b}"


def c4_power_source():
    est = tm._estimated(None, "sensor.hp_estimated_power_draw")
    return est is True and tm._estimated("meter", "sensor.estimated") is False and C.ESTIMATE_ID_MARK in "estimated", f"'estimated' id -> {est}"


def c4_comfort_weight():
    s = _src(op.HeatPumpOptimizer)
    ok = "weight = self.config.comfort_weight" in s and "comfort_weight=cfg.comfort_weight" in _src(op.OptimizationConfig.from_mapping)
    return ok, "configured comfort_weight is the multiplier on the comfort penalty"


def c4_prior_fill():
    steps = [NOW + timedelta(hours=i) for i in range(4)]
    model = NS(shape_for=lambda t: [1.0] * 24, confidence=lambda t: 1.0, predict=lambda t, level: 9.0, sigma=lambda t, level: 0.3)
    p, known, sig = price_model.extend_price_series([1.0, 2.0], 4, steps, model)
    off = "return None" in _src(co.HeatPumpOptimizerCoordinator._price_prior)
    return p.tolist() == [1.0, 2.0, 9.0, 9.0] and known.tolist() == [True, True, False, False] and off, f"{p.tolist()} known={known.tolist()} sigma={sig.tolist()}"


def c4_heat_readers():
    a = "if heat_kw is None else heat_kw" in _src(co.HeatPumpOptimizerCoordinator._fold_capacity_envelope)
    b = "_interval_measured_heat_kw(coord)" in _src(co)
    return a and b, "measured heat feeds the capacity envelope and the fabric learners"


PROBES = {f.__name__: f for f in [c4_comfort_weight, c4_prior_fill, c4_heat_readers,
    c4_labels, c4_circulation, c4_rs_kinds, c4_rs_needs_input, c4_rs_probes, c4_rs_zone, c4_rs_physics, c4_rs_instant,
    c4_rs_prefill, c4_rs_second_slot, c4_fi_rs_kind_list, c4_fi_rs_prefilled, c4_fi_rs_factor, c4_rs_rated_bound,
    c4_weights, c4_cycling, c4_wear_price, c4_wear_floor, c4_risk, c4_margin_exact, c4_margin_cap, c4_tiles_every_solve,
    c4_tiles_shape, c4_tiles_cost, c4_curve_topics, c4_curve_sinks, c4_curve_direction, c4_curve_offset,
    c4_curve_persistent, c4_curve_budget, c4_curve_quota, c4_preset, c4_thermal_only_setup, c4_two_zone,
    c4_single_zone_mass, c4_max_outlet, c4_modulation_auto, c4_onoff_joint, c4_modulating_runs, c4_partload,
    c4_cop_map, c4_cop_learning, c4_tariff, c4_tariff_objective, c4_tariff_window, c4_distinct_days, c4_pv_margin,
    c4_pv_export_entity, c4_pv_meter, c4_pv_forecast, c4_pv_house_solar, c4_away_recovery_price, c4_away_presence,
    c4_away_holiday, c4_away_bands, c4_quick_setup, c4_learning_defaults, c4_staleness, c4_comfort_learning, c4_sysid,
    c4_sweep_dhw, c4_drift_abort, c4_price_extend, c4_debug, c4_metering_page, c4_energy_alone,
    c4_heat_counter_priority, c4_thermal_over_flow, c4_heat_counter_cop, c4_combi_split, c4_power_alone,
    c4_power_commanded, c4_power_units, c4_power_source]}
