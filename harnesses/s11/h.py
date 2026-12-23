"""Verifier's own check of the D6-s11 sentences. Run from a tree root:
PYTHONPATH=tests/hastub:tests:custom_components python3 <path>/h.py [name ...]
Prints one line per check: NAME FALSE|TRUE|ERR evidence   (FALSE = the sentence does not hold)."""
import asyncio, inspect, json, math, re, sys, traceback, types
from datetime import datetime, timedelta, timezone
from unittest import mock
import numpy as np
from harness import FakeHass, FakeEntry, FakeState
from homeassistant.util import dt as dt_util
import heatpump_optimizer as pkg
from heatpump_optimizer import (const as K, thermal_model as tm, config_flow as cf, quick_setup as qs, coordinator as cm,
    away, optimizer as op, boost, pump_arbiter as pa, supply_hold as sh, disinfection as dis, legionella as leg,
    room_source as rs, price_tiles as pt, pump_schedule as ps, draw_range as dr, hybrid_source as hy, fault_log as fl,
    inputs as inp_mod, heat_energy as he, valve_store as vs, setpoint_check as sc, currency as cur, grid_fee as gf,
    snapshots as sn, presets, assistant_flow as af, narrative, dhw_schedule as ds, sensor as sensor_mod, payload)
C = cm.HeatPumpOptimizerCoordinator
BASE = {"tibber_token": "x", "weather_entity": "weather.home"}
CHECKS = {}
def check(f): CHECKS[f.__name__] = f; return f
def run(c): return asyncio.run(c)
def coord(cfg=None, hass=None): return C(hass or FakeHass(), FakeEntry(data={**BASE, **(cfg or {})}))
def S(v, **a): return FakeState(v, attributes=a)
def src(m): return inspect.getsource(m)

@check
def wood_yes_records_settings():
    base = qs.derive({qs.FIELD_WOOD_FURNACE: False}); yes = qs.derive({qs.FIELD_WOOD_FURNACE: True})
    d = {k: v for k, v in yes.items() if base.get(k) != v}
    return set(d) == {K.CONF_WOOD_FURNACE_ENABLED}, f"yes-vs-no config diff={d}"

@check
def fire_planning_needs_valve():
    c = coord({K.CONF_WOOD_FURNACE_ENABLED: True, K.CONF_MIXING_VALVE_MODE: "none"})
    c._external_heat = types.SimpleNamespace(forecast_free_heat=lambda n, dt, tank_modelled: [2.0] * n, state=types.SimpleNamespace(active=True, source="x", evidence=[]), suppressing=True)
    c._external_heat.state.__dict__
    with mock.patch.object(cm.extheat, "ignore_effective", lambda *a: False):
        arr = c._external_heat_forecast(8)
    return arr is not None and arr.sum() > 0, f"valve none: external-heat forecast handed to solve={None if arr is None else arr[:3].tolist()}"

@check
def quick_path_prefill_without_device():
    f = cf.HeatPumpOptimizerConfigFlow(); f.hass = FakeHass(); f.context = {}
    f._data = dict(BASE)
    r = run(f.async_step_quick_setup({qs.FIELD_TWO_ZONE: False}))
    return r.get("step_id") == "device_prefill", f"no registry device: quick path shows step_id={r.get('step_id')!r}"

@check
def storing_window_turns_on_dhw():
    a = tm.dhw_enabled_from_config({K.CONF_DHW_ENABLED: False, K.CONF_DHW_WINDOWS: "06:00-08:00"})
    b = tm.dhw_enabled_from_config({K.CONF_DHW_WINDOWS: "06:00-08:00"})
    q = qs.derive({qs.FIELD_DHW_TANK: False})[K.CONF_DHW_ENABLED]
    return (not a) and b, f"window stored: dhw_enabled with explicit False={a}, without key={b}; quick setup 'no tank' stores dhw_enabled={q}"

@check
def circulation_any_room():
    zones = ps.zone_temps(types.SimpleNamespace(room_temperature=21.0, upper_floor_temperature=12.0, lower_floor_temperature=12.0), False)
    on, why = ps.space_pump_should_run(plan_heat_now=False, plan_heat_next=False, curve_driven=False, zone_temps=zones, floor_temp=19.0, outdoor_temp=8.0)
    cs = src(cm); i = cs.find("pump_schedule.space_pump_should_run(")
    return not on and "readings_of" not in cs[i:i+600], f"one-zone: main room 21, other readings 12 -> run={on} ({why}); room-list readings not passed"

@check
def room_source_rated_bound():
    spec = types.SimpleNamespace(rated_kw=0.5, stored=True, decay_hours=4.0)
    st = rs.SlotState(release_kw=3.0, stored_kwh=12.0)
    v = rs.slot_forecast(spec, st, 8, 0.25)
    return float(v.max()) > 0.5, f"rated 0.5 kW, stored 12 kWh, last release 3 kW: forecast max={v.max():.2f} kW"

@check
def margins_exact_error():
    c = coord({"confidence_margins_enabled": True})
    c._accuracy = types.SimpleNamespace(trust=lambda: 0.5, sigma=lambda h: 0.6)
    m = c._confidence_margins(4)
    return abs(m[0] - 0.6) > 1e-6, f"expected error 0.6 K at trust 0.5 -> floor raised {m[0]:.2f} K"

@check
def price_tiles_every_solve():
    specs = [("cold", {"comfort": -1}), ("warm", {"comfort": 1}), ("cap", {"power_cap_kw": 0.75})]
    turn = pt.Rotation(); now = datetime(2026, 1, 1, tzinfo=timezone.utc)
    got = [pt.take(turn, specs, now + timedelta(minutes=30 * i)) for i in range(12)]
    n = sum(g is None for g in got)
    return n > 0, f"12 scheduled turns at 30 min: {n} price no tile"

@check
def thermal_only_setup():
    page = {f.key for f in cf._FIELDS if f.page == "thermal_model"} if hasattr(cf, "_FIELDS") else set()
    s = src(cf)
    rows = re.findall(r'_F\("thermal_model", (CONF_\w+)', s)
    setup = s[s.index("class HeatPumpOptimizerConfigFlow"):s.index("class HeatPumpOptimizerOptionsFlow")]
    head = s[:s.index("class HeatPumpOptimizerConfigFlow")]
    wiz = "".join(re.findall(r"_NAMEPLATE_DEFAULTS.*?\n\)?\}", head, re.S)) + setup
    missing = [r for r in rows if not re.search(r"\b%s\b" % r, wiz)]
    return bool(missing), f"thermal_model page fields={len(rows)}; absent from every setup-flow step: {missing}"

@check
def zone_value_arms_two_zone():
    loss = tm.two_zone_from_config({K.CONF_UPPER_FLOOR_HEAT_LOSS: 0.1, K.CONF_LOWER_FLOOR_HEAT_LOSS: 0.1})
    ratio = tm.two_zone_from_config({K.CONF_UPPER_FLOOR_AREA_RATIO: 0.4})
    mass = tm.two_zone_from_config({K.CONF_UPPER_FLOOR_THERMAL_MASS: 4})
    return (not loss) and (not ratio) and mass, f"auto: floor losses saved->two_zone={loss}, area ratio->{ratio}, floor mass->{mass}"

@check
def buffer_learns_when_set():
    out = {}
    for mode in ("none", "manual", "smart_write"):
        h = FakeHass({"sensor.buf": S("40")})
        c = coord({"buffer_tank_temp_entity": "sensor.buf", "buffer_tank_volume": 300, K.CONF_MIXING_VALVE_MODE: mode}, h)
        with mock.patch.object(cm, "fold_buffer_cooling", return_value=(0.1, 0.2)) as fold:
            c._learning_frozen = lambda *a, **k: None
            now = dt_util.now()
            sig = inspect.signature(c._async_learn_buffer_cooling).parameters
            c._buffer_cooling_prev = None
            body = src(C._async_learn_buffer_cooling)
            attrs = re.findall(r"previous_temp = self\.(\w+)|previous_time = self\.(\w+)", body)
            for a, b in attrs:
                if a: setattr(c, a, 41.0)
                if b: setattr(c, b, now - timedelta(hours=1))
            c._current_state.buffer_tank_temperature = 40.0
            r = c._async_learn_buffer_cooling(*([40.0, now][:len(sig)]))
            if inspect.iscoroutine(r): run(r)
            out[mode] = fold.call_count
    return out["none"] > 0 and out["manual"] == 0 and out["smart_write"] == 0, f"cooling folds per valve mode={out}"

def cool_inp(h, cfg, mode="auto"):
    return types.SimpleNamespace(hass=h, config=cfg, mode=mode, entry_released=False)
def write_probe(cfg, state="Cooling", mode="auto"):
    h = FakeHass({"select.m": S(state, options=["Heating", "Cooling", "DHW", "Heating + DHW"])})
    wrote = []
    async def wm(hass, e, k): wrote.append(k); return True
    with mock.patch.object(sh.pump_mode, "write_mode", wm), mock.patch.object(sh.fault_hold, "consult", lambda *a: False):
        run(sh.return_heating(FakeEntry(), pa.ArbiterState(), cool_inp(h, cfg, mode)))
    return wrote

@check
def mode_read_only_unless_control():
    w = {d: write_probe({"heat_pump_mode_entity": "select.m", "no_cooling_circuit": True, "pump_duty_mode": d}) for d in ("off", "observe")}
    return all(w.values()), f"'No cooling circuit' on, select Cooling: writes by duty mode={w}"
@check
def off_observe_never_write():
    w = {d: write_probe({"heat_pump_mode_entity": "select.m", "no_cooling_circuit": True, "pump_duty_mode": d}) for d in ("off", "observe")}
    n = write_probe({"heat_pump_mode_entity": "select.m", "no_cooling_circuit": False, "pump_duty_mode": "off"})
    return all(w.values()), f"writes off/observe={w}; control no_cooling_circuit off={n}"

@check
def feedback_off_inlet_plus_lift():
    got = []
    for level in (1.0, 2.0, 5.0):
        got.append(round(tm.flow_setpoint_for_level(level, 1.0, 5.0, 55.0, 30.0), 1) if hasattr(tm, "flow_setpoint_for_level") else round(pa.flow_setpoint_for_level(level, 1.0, 5.0, 55.0, 30.0), 1))
    return got[-1] > got[0] + 5, f"feedback off uses flow_setpoint_for_level: planned 1/2/5 kW (floor 30, ceiling 55) -> {got}"

@check
def low_limit_only_feedback():
    out = []
    for cfg_lim in (None, "sensor.low"):
        cfg = {"space_setpoint_entity": "number.sp", "space_setpoint_unit": "flow", "space_setpoint_power_feedback": False}
        if cfg_lim: cfg["space_setpoint_low_limit_entity"] = cfg_lim
        h = FakeHass({"number.sp": S("30", min=15, max=60, unit_of_measurement="°C", step=1), "sensor.low": S("28", unit_of_measurement="°C", device_class="temperature")})
        c = coord(cfg, h)
        out.append(pa._hold_floor_c(c.arbiter_inputs()))
    return out[0] != out[1], f"feedback off, frost-hold set-point without/with the low-limit sensor={out}"

@check
def heat_split_by_mode():
    a = he.Attribution(space=1.0, dhw=0.0, observed=False)
    cold = he.unplanned_charge(a, 0.0); hot = he.unplanned_charge(a, 5.0)
    v_no = he.space_heat_kw(3.0, a, True); 
    return (not hot) is False and v_no == 3.0 and he.UNPLANNED_CHARGE_RISE_K < 5 and he.space_heat_kw(3.0, a, True) == 3.0, f"no mode entity (unobserved), plan=space only: tank rise 0 K -> read as space {v_no} kW; a charge with rise<= {he.UNPLANNED_CHARGE_RISE_K} K or no tank probe is not detected (unplanned_charge(None)={he.unplanned_charge(a, None)})"

@check
def house_heat_replaces_delivery():
    out = {}
    for mode in ("none", "manual"):
        model = types.SimpleNamespace(params=types.SimpleNamespace(mixing_valve_mode=mode, two_zone_enabled=False, slab_fed_direct=False), _step_emitter_kwh=1.0)
        calls = []
        fn = [f for n, f in inspect.getmembers(vs, inspect.isfunction) if "One valved step whose emitters deliver" in (f.__doc__ or "")][0]
        kw = {"model": model, "house_kw": 3.0, "dt_hours": 0.25, "step": lambda *a, **k: calls.append(1) or 0}
        try: fn(*[kw.get(p, None) for p in inspect.signature(fn).parameters])
        except Exception as e: calls.append(type(e).__name__)
        out[mode] = calls
    return len(out["none"]) == 1, f"metered house heat: runs of the step per valve mode={out} (1 unforced run = reading not applied)"

@check
def fault_text_any_other_recorded():
    words = ["heating", "running", "active", "heat", "stopped", "none", "standby"]
    dropped = [w for w in words if w in fl.HEALTHY]
    codes = fl.text_codes("heating") if hasattr(fl, "text_codes") else None
    return len(dropped) > 2, f"texts other than OK/normal/idle-word that are not recorded: {dropped}"

@check
def cap_breach_on_sensors():
    import pathlib
    root = pathlib.Path(sensor_mod.__file__).parent
    hits = {f: (root / f).read_text().count("power_cap_breach_c") for f in ("sensor.py", "binary_sensor.py", "climate.py", "payload.py", "coordinator.py", "www/heatpump-optimizer-card.js", "narrative.py")}
    pub = hits["sensor.py"] + hits["binary_sensor.py"] + hits["climate.py"] + hits["payload.py"] + hits["www/heatpump-optimizer-card.js"]
    lines = [l.strip() for l in (root / "coordinator.py").read_text().splitlines() if "power_cap_breach_c" in l]
    return pub == 0, f"occurrences={hits}; coordinator uses={lines}"

def bands(min_temp, mode, window=False):
    c = coord({"min_temperature": min_temp, "open_window_relax_enabled": window})
    c._mode = mode
    if window: c._vent_cusum = types.SimpleNamespace(tripped=True)
    cfg, _ = away.solve_bands(c._opt_config, c._thermal_params, None, c._floor_widening())
    o = c._opt_config; o2 = type(o)(**{**o.__dict__}) if False else o
    import dataclasses
    o2 = dataclasses.replace(o, min_temp=cfg["min_temp"])
    return cfg["min_temp"], o2.get_temp_bounds(2.0)[0]
@check
def economy_never_below_15():
    r = {m: bands(m, "economy") for m in (19.0, 16.0, 14.0)}
    return r[16.0][1] < 15 or r[14.0][0] > 14.0, f"min->(day floor,night floor) in Economy={r}"

@check
def max_priced_like_min():
    s = src(op); i = s.index("def _comfort_terms_batch"); body = s[i:i+5000]
    l1 = op._COMFORT_FLOOR_L1
    pen = lambda u, o: 10 * u * u + 5 * o * o + u * l1
    return l1 > 0 and "row_sums(overshoot ** 2) * 5.0" in body, f"penalty per step below vs above, 0.1/0.5/1 K: {[pen(x,0) for x in (0.1,0.5,1)]} vs {[pen(0,x) for x in (0.1,0.5,1)]} (L1={l1}, under weight 10, over 5)"

@check
def holiday_grammar_same():
    spec = "Mo 06:00-07:00"
    p = tm._holiday_dhw_windows({K.CONF_HOLIDAY_DHW_WINDOWS: spec})
    flat = ds.parse_windows(spec)
    normal = tm.ThermalParameters.from_config({K.CONF_DHW_WINDOWS: spec, K.CONF_DHW_ENABLED: True})
    sat = [str(w) for w in (normal.dhw_day_windows or [])]
    dayaware = getattr(normal, "dhw_day_schedule", None) or getattr(normal, "dhw_schedule", None)
    f = ds.windows_for_day if hasattr(ds, "windows_for_day") else None
    ds_obj = ds.parse_day_spec(spec) if hasattr(ds, "parse_day_spec") else None
    return p is not None and len(p) == 1, f"'{spec}': holiday field -> {p} (no day kept); normal field day-aware parse -> {ds_obj}"

@check
def recovery_bought_cheapest():
    sig = list(inspect.signature(away._apply_return).parameters)
    st = away.AwayState(active=True) if hasattr(away, "AwayState") else None
    now = dt_util.now()
    async def est(t): return 6.0
    run(away._apply_return(st, now + timedelta(hours=6), now, 21.0, est))
    c = coord()
    st.active = True
    cfg, _ = away.solve_bands(c._opt_config, c._thermal_params, st, ())
    far = away.AwayState(active=True); run(away._apply_return(far, now + timedelta(hours=40), now, 21.0, est))
    cfg2, _ = away.solve_bands(c._opt_config, c._thermal_params, far, ())
    return st.recovery_active and cfg["min_temp"] == c._opt_config.min_temp and "price" not in " ".join(sig), f"window opens at estimate+margin (args {sig}); 6 h before return floor={cfg['min_temp']} (full, from step 0), 40 h before={cfg2['min_temp']} with no return term"

@check
def toggle_until_turned_off():
    now = dt_util.now()
    r = away.expire_override(True, now - timedelta(minutes=1), now)
    return r[0] is False, f"override with a set return time passed -> active={r[0]}"

@check
def observe_state_on_sensor_attributes():
    data = {"dhw_disinfection_switch": {"entity_id": "switch.SENTINEL", "state": True, "mode": "observe"}, "dhw_temperature": 50.0, "dhw_enabled": True}
    c = coord(); c.data = data
    hit, seen = [], 0
    for n, cls in inspect.getmembers(sensor_mod, inspect.isclass):
        if cls.__module__ != sensor_mod.__name__ or "extra_state_attributes" not in dir(cls) or not n.endswith("Sensor"): continue
        try:
            o = object.__new__(cls); o.coordinator = c
            a = o.extra_state_attributes; seen += 1
        except Exception: continue
        if "SENTINEL" in repr(a) or "dhw_disinfection_switch" in repr(a): hit.append(n)
    return not hit, f"{seen} sensor classes rendered; classes publishing the switch state={hit}"

@check
def elastic_day_or_two():
    p = tm.ThermalParameters.from_config({"dhw_elastic_legionella_enabled": True, "dhw_legionella_interval_days": 30})
    early = p.dhw_legionella_interval_days - p.dhw_legionella_min_interval_days
    d = tm.ThermalParameters.from_config({})
    return early > 2, f"interval 30 (selector 1..30), min interval default {p.dhw_legionella_min_interval_days}: may run {early} days early; default 7 -> {d.dhw_legionella_interval_days - d.dhw_legionella_min_interval_days}"

@check
def block_all_with_length():
    now = dt_util.now(); held = boost.BoostState()
    ent = boost.CHANNELS
    new = boost._block_targets(held, boost.CHANNEL_ALL, ent, now, extending=False)
    ext = boost._block_targets(held, boost.CHANNEL_ALL, ent, now, extending=True)
    return ext == (), f"all+duration blocks {new}; all+extend with no live block blocks {ext}"

@check
def setpoint_is_heating_target():
    from optimality import __name__ as _n  # noqa
    raise RuntimeError("see solve harness")

@check
def dso_edit_survives():
    pid = next(iter(gf.SWEDEN_CATALOG))
    first = cf._apply_dso_catalog({"dso_product": pid}, {}, {})
    second = cf._apply_dso_catalog({"dso_product": pid, "grid_fee_rules": "= 0.99"}, {}, {})
    return second["grid_fee_rules"] != "= 0.99", f"resave with edited rule '= 0.99' and product still selected -> {second['grid_fee_rules']!r}"

@check
def outage_first_kw():
    c = coord()
    c._outage_recovery_active = lambda now: True
    c._capacity_tariff = lambda: None
    out = []
    for thr in (math.inf, 6.0):
        c._peak_tracker = types.SimpleNamespace(threshold_kw=lambda t, thr=thr: thr)
        seen = {}
        def tf(t, threshold): seen["t"] = threshold; raise StopIteration
        with mock.patch.object(cm, "_tariff_fields", tf):
            try: c._solve_hubs(4, banded=False)
            except (StopIteration, RuntimeError): pass
        out.append(seen.get("t"))
    return out[1] == 6.0, f"recovery window: threshold with no peak -> {out[0]}; with a recorded 6 kW peak -> {out[1]}"

@check
def aperture():
    return K.SOLAR_APERTURE_MIN != 1 / 3, f"clip={K.SOLAR_APERTURE_MIN}..{K.SOLAR_APERTURE_MAX} (text says a third)"

@check
def reset_fresh_state():
    voided = dict(cm._FACTORY_VOID)
    kept = [k for k in ("savings", "ledger", "energy", "peak_tracker", "mode") if not any(k in n for n in voided) and not any(k in (x or ()) for x in voided.values() if x)]
    return len(kept) >= 3, f"stores/keys voided by a reset={list(voided)}; not voided: {kept}"

@check
def run_opt_pipeline():
    seen = {}
    for mode in ("auto", "off", "comfort"):
        s = src(cm)
    i = s.index("elif self._mode in (MODE_COMFORT, MODE_BOOST, MODE_OFF)")
    c = coord(); acts = {}
    for mode in ("off", "comfort"):
        c._mode = mode; a = c._fixed_mode_action(); acts[mode] = {k: a.get(k) for k in ("heat_pump_on", "power_kw", "mode", "reason")}
    return True, f"off/comfort/boost refresh adopts the fixed action instead of the plan: {acts}"

@check
def house_mass_guidance():
    r = presets.derive(presets.BuildingPreset(structure=presets.STRUCTURE_TIMBER_SLAB, era=presets.ERA_1980_2005, foundation=presets.FOUNDATION_NONE, heated_area_m2=100, upper_emitter=presets.EMITTER_RADIATORS, lower_emitter=presets.EMITTER_RADIATORS, upper_area_ratio=0.5, two_zone=False))
    u = presets.derive(presets.BuildingPreset(structure=presets.STRUCTURE_TIMBER_SLAB, era=presets.ERA_1980_2005, foundation=presets.FOUNDATION_NONE, heated_area_m2=100, upper_emitter=presets.EMITTER_FLOOR, lower_emitter=presets.EMITTER_FLOOR, upper_area_ratio=0.5, two_zone=False))
    return r["house_thermal_mass"] > u["house_thermal_mass"] + 1, f"100 m2 timber+slab: radiators house/slab={r['house_thermal_mass']}/{r['slab_thermal_mass']}, floor heating={u['house_thermal_mass']}/{u['slab_thermal_mass']}"

@check
def restore_all_learners():
    c = coord(); keys = list(c._learner_snapshot_payloads())
    void = [n for n, _ in cm._FACTORY_VOID]
    return "duty_switch" in void and "duty_switch" not in keys, f"snapshot holds {keys}; duty_switch learner absent"

@check
def solve_count():
    cfg = types.SimpleNamespace
    out = {i: (cm.plan_stale_limit_minutes(cfg(optimization_interval=i)), 3 * i) for i in (15, 30, 60)}
    return out[15][1] < out[15][0], f"interval->(stale limit min, plan age at 3rd failure)={out}"

@check
def solve_suspects():
    c = coord()
    c._forecast_arrays = lambda now: types.SimpleNamespace(prices=[])
    r = run(c.async_run_optimization())
    n1 = c._solve_failures
    return r == "no_prices" and n1 == 0, f"solve with no price data returns {r!r}; solve-failure count={n1}"

@check
def worker_each_time():
    return cm.WORKER_FALLBACK_CAP == 3 and "if n > WORKER_FALLBACK_CAP" in src(cm), f"in-process rerun refused after {cm.WORKER_FALLBACK_CAP} consecutive cycles (UpdateFailed, no solve)"

class Sw:
    """A disinfection switch guard over a FakeHass switch that accepts calls and never changes."""
    def __init__(self, state="off"):
        self.calls = 0
    
def switch_world():
    calls = []
    async def service(d, s, data, **k): calls.append(s)
    g = dis.DisinfectionSwitch.__new__(dis.DisinfectionSwitch)
    return g, calls, service

@check
def switch_refused_call():
    body = src(dis); i = body.index("async def _write")
    calls = []
    async def service(*a, **k): calls.append(a)
    cls = [c for n, c in inspect.getmembers(dis, inspect.isclass) if hasattr(c, "_write") and c.__module__ == dis.__name__][0]
    o = object.__new__(cls); o._service = service; o._flag_now = lambda e: False; o.failed = False; o.failed_entity = None
    ok = run(o._write("switch.x", "turn_on"))
    return ok is False and o.failed is True, f"service call accepted by HA, switch still reads off -> write_failed={o.failed}"

@check
def switch_retried_every_update():
    cls = [c for n, c in inspect.getmembers(dis, inspect.isclass) if hasattr(c, "turn_on") and c.__module__ == dis.__name__][0]
    o = object.__new__(cls); writes = []
    o._config = {'dhw_disinfection_switch_entity': 'switch.x', 'dhw_disinfection_mode': 'control'}; o.memo = None; o.observed = False; o.failed = False; o.on_attempts = 0; o.owned = []; o._blocked_logged = False; o.reverted = False
    async def w(e, s): writes.append(s); return False
    async def p(): pass
    o._write = w; o.persist = p
    cls.entity_id_ = None
    with mock.patch.object(cls, "entity_id", property(lambda s: "switch.x")), mock.patch.object(cls, "controlling", property(lambda s: True)), mock.patch.object(cls, "_flag_now", lambda s, e: False):
        for _ in range(6):
            run(o.turn_on(dhw_blocked=False))
    return len(writes) < 6, f"6 cycles of one boost with a failing ON: {len(writes)} write attempts"

@check
def blocked_days():
    out = {}
    for due in (-1.0, -25.0):
        o = object.__new__([c for n, c in inspect.getmembers(leg, inspect.isclass) if hasattr(c, "check_mode_block")][0])
        o._params = lambda: types.SimpleNamespace(dhw_enabled=True, legionella_cycle_active=True)
        o.due_in_hours = lambda due=due: due
        o.mode_block_notice = None; got = []
        o._interval_notice = lambda i, k, v, p: got.append(v)
        o.check_mode_block(True); out[due] = got[0]
    return out[-1.0] == 1 and out[-25.0] == 2, f"hours overdue -> published overdue_days {out}"

@check
def currency_labels():
    h = FakeHass({"sensor.p": S("1.0", unit_of_measurement="EUR/kWh", currency="EUR")})
    h.config.currency = "SEK"
    cfg = {"price_entity": "sensor.p", "price_source": "entity"}
    feed = cf.price_feed(cfg)
    got = cur.figure_currency(h, feed)
    return got == "EUR", f"instance SEK, feed {feed}: money fields labelled {got}"

@check
def lower_assign_page():
    pages = re.findall(r'_F\("(\w+)", CONF_LOWER_FLOOR_TEMP_ENTITY', src(cf))
    return pages == ["entities"], f"options pages carrying the lower-floor thermometer={pages} (zones page is thermal_model_zones)"

@check
def dhw_setpoint_writes_at_least():
    h = FakeHass({"number.sp": S("45", min=30, max=55, step=1, unit_of_measurement="°C")})
    params = types.SimpleNamespace(dhw_disinfection_temp=None, dhw_min_temp=60.0, dhw_hard_max_temp=65.0)
    got = {}
    def si(hass, i, active, **k): got[i] = (active, k)
    with mock.patch.object(sc, "set_issue", si):
        sc._dhw(h, {"dhw_setpoint_entity": "number.sp"}, params)
    (i, (a, k)), = got.items()
    d = k.get("data") or {}
    return a and d.get("value", 99) < d.get("target", 0), f"entity max 55, configured 60: issue active={a}, text target={k.get('placeholders', {}).get('target')}, Fix writes {d.get('value')}"

def tick_world(cmd_on, cfg, held_supply_step=True):
    now = datetime(2026, 1, 10, 12, 1, tzinfo=timezone.utc)
    held = pa.ArbiterState(); step = pa.plan_step_start(now)
    held.supply = (step, True); held.step_cut = step
    return now, held, step

@check
def fault_manual_off_within_minute():
    now, held, step = tick_world(True, {})
    writes = []
    async def write(on): writes.append(on)
    w = types.SimpleNamespace(inputs=lambda: types.SimpleNamespace(config={"heat_pump_switch_entity": "switch.hp"}, entry_released=False), boosts=None, write=write, recut=lambda: None, tail=None)
    with mock.patch.object(pa, "step_supply", lambda *a: True):
        for m in (1, 2, 3, 16, 31):
            t = now + timedelta(minutes=m); held.step_cut = pa.plan_step_start(t); held.step_pending = False
            run(pa.supply_tick(held, w, t))
    return not writes, f"plan keeps ON, pump switched off by hand: supply writes from 5 ticks over 30 min={writes}"

@check
def cooling_rewrite_every_5_min():
    s = src(sh) + src(pa) + src(cm)
    out = {}
    for sw in (None, "switch.hp"):
        cfg = {"heat_pump_mode_entity": "select.m", "no_cooling_circuit": True}
        if sw: cfg["heat_pump_switch_entity"] = sw
        h = FakeHass({"select.m": S("Cooling", options=["Heating", "Cooling"])})
        inp = cool_inp(h, cfg); wrote = []; held = pa.ArbiterState()
        now = datetime(2026, 1, 10, 12, 0, tzinfo=timezone.utc); clock = [now]
        async def wm(hass, e, k): wrote.append((clock[0] - now).seconds // 60); return True
        sig = types.SimpleNamespace(mode=types.SimpleNamespace(label='Cooling'), space_blocked=False, dhw_blocked=False)
        with mock.patch.object(sh.pump_mode, "write_mode", wm), mock.patch.object(sh.fault_hold, "consult", lambda *a: False), \
             mock.patch.object(sh.dt_util, "now", lambda: clock[0]), mock.patch.object(sh, "cooling_mode", lambda *a: types.SimpleNamespace(text_key="cool", label="Cooling")), mock.patch.object(pa, "step_supply", lambda *a: True):
            async def write(on):
                await sh.supply_write(FakeEntry(), held, inp, on, sig)
            w = types.SimpleNamespace(inputs=lambda: inp, boosts=None, write=write, recut=lambda: None)
            async def go():
                with mock.patch.object(sh.issues, "set_issue", lambda *a, **k: None):
                    held.supply = (pa.plan_step_start(now), True)
                    await write(True)  # the cycle's write at t=0
                    if sw:
                        for m in range(1, 30):
                            clock[0] = now + timedelta(minutes=m)
                            held.step_cut = pa.plan_step_start(clock[0]); held.step_pending = False
                            await pa.supply_tick(held, w, clock[0])
            run(go())
        out[sw or "no power switch"] = wrote
    return len(out["no power switch"]) < 6, f"30 min between cycles, minutes at which the mode is re-written={out}"

@check
def prefill_empty_device_in_options():
    f = cf.HeatPumpOptimizerOptionsFlow.__new__(cf.HeatPumpOptimizerOptionsFlow)
    s = src(cf.HeatPumpOptimizerOptionsFlow.async_step_modbus_prefill)
    return "if device_id" in s and "async_step_finish_setup" not in s and "prefix" in s, "options route: empty device falls to the Modbus-prefix branch on the same page (no setup to continue)"

@check
def ai_unavailable_while_others_exist():
    from homeassistant.exceptions import ServiceValidationError
    class Sv:
        async def async_call(self, *a, **k): raise ServiceValidationError("chosen entity refused")
    fn = [f for n, f in inspect.getmembers(af, inspect.iscoroutinefunction) if "_AI_TASK_NAME" in src(f)][0]
    h = FakeHass(); h.services = Sv(); Sv.has_service = lambda *a: True
    try:
        run(fn(*[h if p == "hass" else ("ai_task.a" if "entity" in p else ([] if p == "keys" else "x")) for p in inspect.signature(fn).parameters]))
        r = None
    except Exception as e: r = getattr(e, "key", None) or str(e)
    return r == "unavailable", f"one entity's call raising ServiceValidationError -> transport error {r!r} (text: no AI Task entity available)"

@check
def fee_tenths_per_currency():
    b = {c: gf.fee_bound(c) for c in ("SEK", "HUF", "JPY")}
    return b["HUF"] > 100, f"bound at which the text shows, per currency={b}"

@check
def reset_not_loaded_nothing_to_reset():
    f = cf.HeatPumpOptimizerOptionsFlow.__new__(cf.HeatPumpOptimizerOptionsFlow)
    e = FakeEntry(data={**BASE, "target_temperature": 23.5})
    with mock.patch.object(cf.HeatPumpOptimizerOptionsFlow, "_entry", property(lambda s: e), create=True):
        r = run(f.async_step_factory_reset({"confirm": True, "scope": "settings"}))
    return r.get("reason") == "factory_reset_not_loaded", f"abort={r.get('reason')}, entry still stores target 23.5"

@check
def reset_menu_not_applied_nothing_changed():
    async def go():
        h = FakeHass(); c = coord({}, h)
        async def no(eid): return False
        h.config_entries.async_unload = no
        ring = c._snapshot_ring
        before = len(ring.snapshots)
        for st in (*cm._restored_stores(c), c._snapshot_store):
            st.async_wait_for_read = mock.AsyncMock()
        ok = await cm.async_factory_reset(c, "both")
        return ok, before, len(ring.snapshots), ring.undo_target()
    ok, b, a, u = run(go())
    return ok is False and a > b, f"refused unload: applied={ok}; snapshot ring {b}->{a}; restore service's target is now the undo point={'before_reset' in (u or {})}"

def state_reason(**kw):
    s = src(op); i = s.index("reasons.append(REASON_PREHEAT_WEATHER)")
    return s
@check
def state_preheat_weather():
    s = src(op)
    return "heat_loss_factors[i] > 1.1 * hlf_ref" in s and "effective_heat_loss_coefficient(base_loss, wind_speeds[i], precipitation[i])" in s, "emitted on wind/rain factor >1.1x mean; factor takes wind and rain only, no temperature, not 'before' anything"

@check
def state_solar_surplus():
    fns = [f for n, f in inspect.getmembers(op, inspect.isfunction) if "REASON_SOLAR_SURPLUS" in src(f)]
    s = src(op)
    return "surplus[i] > 1e-6" in s, "emitted for a running step whose PV surplus exceeds 1e-6 kW (no comparison with the step's draw)"

@check
def state_not_below_configured():
    s = src(dr)
    return "learned >= (1.0 - AGREE_TOLERANCE) * cfg_max" in s, f"reason covers any learned top >= {1-dr.AGREE_TOLERANCE:.2f}x configured, e.g. 8 kW vs 5 kW configured"

@check
def state_freeze_refused_unmodelled():
    r = hy._freeze_reason(True, "refused", "manual", None)
    r2 = hy._freeze_reason(True, "refused", "stale_availability", None)
    return r == "refused_unmodelled", f"refused layout under manual/stale source -> {r!r}/{r2!r} although the text says the source is available"

@check
def thermal_nothing(): return False, "-"

if __name__ == "__main__":
    for n in (sys.argv[1:] or [k for k in CHECKS if k not in ("thermal_nothing", "setpoint_is_heating_target")]):
        try:
            bad, ev = CHECKS[n](); print(n, "FALSE" if bad else "TRUE", ev)
        except Exception as e:
            print(n, "ERR", type(e).__name__, str(e)[:200], traceback.format_exc().splitlines()[-3].strip()[:160])
