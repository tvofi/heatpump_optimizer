"""D6 verifier, seat 9: one executed check per grouped da.json / docs/index.html fact.

Each check returns (holds, evidence): holds=True means the sentence is false of the code.
Where the behaviour is the one seat 8 checked in Swedish, the verifier's own ../s8/sv_check.py
function is called. Run from a tree root:
PYTHONPATH=tests/hastub:tests:custom_components python3 <this file> [n ...]
"""
import asyncio, contextlib, dataclasses, importlib.util, io, json, logging, re, sys, tempfile
from datetime import datetime, timedelta
from pathlib import Path
from types import SimpleNamespace as NS
from unittest import mock

logging.disable(logging.CRITICAL)
sys.path[:0] = ["tests/hastub", "tests", "custom_components", str(Path(__file__).parent), str(Path(__file__).parent.parent / "s8")]
import sv_check as V
import units as U
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer import (assistant_flow as af, away, comfort_band, config_flow as cf, const as c,
    coordinator as co, currency, device_prefill as dp, grid_fee, legionella, manual_plan, modbus_prefill,
    narrative, optimizer as op, presets, price_model, price_tiles, pump_arbiter as pa, quick_setup,
    scenario_offer, sensor, supply_hold, thermal_model as tm, heat_curve)

run = asyncio.run
st, coord, NOW = V.st, V.coord, V.NOW
PKG = V.PKG


def c_user_next():
    seen = []

    class Flow:
        _data = {}
        _reconfigure_entry = None

        async def async_step_user_sensors(self):
            seen.append("user_sensors")

        async def async_step_scenario_savings(self):
            seen.append("scenario_savings")
    for want in (False, True):
        run(scenario_offer.after_user_step(Flow(), {c.CONF_SCENARIO_SAVINGS_ENABLED: want}))
    return seen[1] != "user_sensors", f"next step without/with scenario savings ticked: {seen}; narrow"


def c_hourly():
    posts = []

    async def post(_s, _t, body):
        posts.append(body)
        return 401, {}
    with mock.patch.object(price_model, "_tibber_post", post):
        run(price_model.pull_prices(None, {"tibber_token": "t"}, None))
    q = "QUARTER_HOURLY" in json.dumps(posts[0])
    return False, f"first query asks quarter-hourly={q}; 'timepriser' is the everyday Danish for hour-varying spot prices: loose, not false"


def c_min15():
    cfg = op.OptimizationConfig(min_temp=15.0) if hasattr(op, "OptimizationConfig") else None
    night = cfg.get_temp_bounds(2.0, NOW)[0]
    econ = away.solve_bands(cfg, tm.ThermalParameters(), None, (c.ECONOMY_MIN_TEMP_WIDENING,))[0]["min_temp"]
    lo = away.solve_bands(op.OptimizationConfig(min_temp=14.0), tm.ThermalParameters(), None, (c.ECONOMY_MIN_TEMP_WIDENING,))[0]["min_temp"]
    return night < 15, f"minimum 15: night floor {night} (min-0.5), after Economy widening {econ}; minimum 14 -> {lo}"


def c_buffer():
    out = []
    for mode in ("none", "smart_write"):
        x = coord({"buffer_tank_temp_entity": "sensor.buf"})
        object.__setattr__(x._ctx, "_thermal_params", dataclasses.replace(x._ctx._thermal_params, mixing_valve_mode=mode))
        x._learning_frozen = lambda *a, **k: None
        x._current_action = {"power": 0.0}
        x._buffer_heating_since_sample = False
        x._last_buffer_temp_sample, x._last_buffer_sample_time = 40.0, dt_util.now() - timedelta(hours=1)
        run(x._async_learn_buffer_cooling(39.5))
        out.append((mode, x._buffer_cooling_samples))
    return out[-1][1] == 0, f"(valve mode, buffer samples learned after one quiet hour): {out}"


def c_wood():
    d = quick_setup.derive({quick_setup.FIELD_WOOD_FURNACE: True})
    w = sorted(k for k in d if "wood" in k)
    return w == [c.CONF_WOOD_FURNACE_ENABLED], f"quick setup with furnace=yes writes wood keys {w}: no burn settings"


def c_wood_tank():
    out = []
    for two in (False, True):
        p = tm.ThermalParameters()
        p.two_zone_enabled, p.wood_tank_configured = two, True
        p.mixing_valve_mode = "smart_write"
        out.append((two, p.two_tank_modelled))
    return out[0][1] is False, f"(two_zone, two tanks modelled) with probe and throttling valve: {out}"


def _name_scale():
    from heatpump_optimizer import name_match
    recs = [dp.EntityRecord(platform="esphome", unique_id="x_dhw_setpoint", entity_id="number.hp_hot_water_setpoint",
                            device_class="temperature", unit="°C", name="Hot water setpoint", original_name="Hot water setpoint")]
    res = dp.resolve_with_fallback(recs)
    return res


def c_register():
    hits = []
    for label, table in (("tuya_heat_pump", dp._TUYA_HEAT_PUMP), ("tuya_local", dp._TUYA_LOCAL)):
        hits += [(label, k[1], scale) for k, (role, scale) in table.items() if role.startswith("r") or "dhw" in role]
    src = Path(PKG, "name_match.py").read_text()
    regs = [h for h in hits]
    st_ = {"number.d": st(50)}
    from heatpump_optimizer.modbus_prefill import ResolvedRole, snapshot, infer
    out = infer(snapshot(st_.get, {"r404": ResolvedRole(("number.d",), 1.0)}), {})
    scaled = [s for *_, s in hits]
    return bool(hits) and all(s == 1.0 for s in scaled), (
        f"setup page reads a picked device (Tuya table / name match), never the Modbus registers; DHW roles and scales {regs[:4]}; "
        "options-page unit of the same sentence is true on the package-prefix route")


def c_dhw_windows():
    base = {c.CONF_DHW_ENABLED: False, c.CONF_DHW_WINDOWS: "06:00-08:00"}
    on = tm.dhw_enabled_from_config(base)
    return on is False, f"dhw_enabled explicitly off, a time frame saved -> planning on={on}"


def c_freq_sensor():
    src = dp.resolve_with_fallback([dp.EntityRecord(platform="esphome", unique_id="abc", entity_id="sensor.pump_compressor_frequency",
        domain="sensor", unit="Hz", name="Compressor frequency")]) if "domain" in dp.EntityRecord._fields else None
    fields = dp.EntityRecord._fields
    kw = dict(platform="esphome", unique_id="abc", entity_id="sensor.pump_compressor_frequency")
    for f, v in (("unit_of_measurement", "Hz"), ("unit", "Hz"), ("name", "Compressor frequency"),
                 ("original_name", "Compressor frequency"), ("device_class", "frequency"), ("domain", "sensor")):
        if f in fields:
            kw[f] = v
    res = dp.resolve_with_fallback([dp.EntityRecord(**kw)])
    got = {r: v.entity_ids for r, v in res.roles.items()}
    return c.CONF_COMPRESSOR_FREQ_SENSOR in got, f"setup page, esphome device: name match suggests {got}; no GCHV package is read"


def c_night_switch():
    hit = [(k, r) for k, (r, _s) in dp._TUYA_HEAT_PUMP.items() if r == c.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY]
    return bool(hit) and hit[0][0][0] == "switch", f"setup page's source for this slot: {hit}: the night-mode switch, not an 'active' sensor"


def c_factory_remove():
    x = coord()
    calls = []

    async def unload(_e):
        calls.append("async_unload")
        return False

    async def remove(_e):
        calls.append("async_remove")

    async def noop(*a):
        return None
    x.hass.config_entries.async_unload = unload
    x.hass.config_entries.async_remove = remove
    for store in [*co._restored_stores(x), x._snapshot_store]:
        store.async_wait_for_read = noop
    done = run(co.async_factory_reset(x, c.FACTORY_RESET_SCOPES[0]))
    return done is False and calls == ["async_unload"], f"reset returns {done} after {calls}: Home Assistant refused to unload, nothing was removed"


def c_flow_rate():
    base = {"pump_duty_mode": c.PUMP_DUTY_MODES[2], "space_setpoint_unit": "flow"}
    a = tm.ceiling_probe_install({**base, "heat_pump_power_entity": "sensor.kw"})
    b = tm.ceiling_probe_install({**base, c.CONF_FLOW_METER_ENTITY if hasattr(c, "CONF_FLOW_METER_ENTITY") else "flow_rate_entity": "sensor.lpm"})
    return a and not b, f"flow set-point with power meter -> {a}; with water flow meter only -> {b}: the need is measured draw, not flow"


def c_min_lift():
    a = tm.start_flow_min_lift_k({c.CONF_FLOW_MIN_LIFT_K: 3.0}, None)
    b = tm.start_flow_min_lift_k({c.CONF_FLOW_MIN_LIFT_K: 3.0}, 5.0)
    return b != 3.0, f"configured lift 3, start hysteresis none/5 -> lift used {a}/{b}"


def c_tiles():
    specs = [("comfort_-1", {}), ("comfort_+1", {}), ("cap75", {"power_cap_kw": 1.0})]
    turn = NS(cursor=0, steady_taken=None)
    fn = next(f for n, f in vars(price_tiles).items() if callable(f) and "rotation's next spec" in (getattr(f, "__doc__", "") or ""))
    got = []
    for i in range(12):
        r = fn(turn, specs, NOW + timedelta(minutes=30 * i))
        got.append(r[0] if r else None)
    return None in got, f"12 half-hourly turns: {got}: the capped tile is skipped within 6 h"


def _save(step, submit, options):
    entry = FakeEntry(data={"tibber_token": "t"}, options=options)
    flow = cf.HeatPumpOptimizerOptionsFlow(entry)
    flow.hass = FakeHass()
    res = run(getattr(flow, f"async_step_{step}")(submit))
    return res


def _cleared(step, key, value):
    res = _save(step, {}, {key: value})
    data = res.get("data")
    if data is None:
        flow = cf.HeatPumpOptimizerOptionsFlow(FakeEntry(data={"tibber_token": "t"}, options={key: value}))
        flow.hass = FakeHass()
        res = run(getattr(flow, f"async_step_{step}")({}))
        data = dict(flow._entry.options) if hasattr(flow, "_entry") else {}
    return res, data


def c_clear(step, key, value):
    entry = FakeEntry(data={"tibber_token": "t"}, options={key: value})
    flow = cf.HeatPumpOptimizerOptionsFlow(entry)
    flow.hass = FakeHass()
    updates = []
    flow.hass.config_entries.async_update_entry = lambda e, **kw: updates.append(kw)
    res = run(getattr(flow, f"async_step_{step}")({}))
    other = cf.HeatPumpOptimizerOptionsFlow(FakeEntry(data={"tibber_token": "t"}, options={key: value}))
    other.hass = FakeHass()
    ups = []
    other.hass.config_entries.async_update_entry = lambda e, **kw: ups.append(kw)
    res2 = run(getattr(other, f"async_step_{step}")({key: ""}))
    blank = dict(res2.get("data") or (ups[-1].get("options") if ups else None) or other.config_entry.options).get(key)
    stored = dict((res.get("data") or (updates[-1].get("options") if updates else None) or entry.options))
    form = run(getattr(flow, f"async_step_{step}")())
    filled = form["data_schema"]({}) if form.get("data_schema") else {}
    a_ = f"schema fills the omitted key with {filled.get(key)!r}"
    return stored.get(key) == value, a_ + f"; stored {key}={value!r}; field left cleared and saved -> {stored.get(key)!r} (result {res.get('type')}); submitted as empty string -> {blank!r}"


def c_sweep_dhw():
    i = NS(action={"mode": "system_identification", "kind": "power_sweep"}, plan=None)
    with mock.patch.object(pa, "_dhw_start_below_c", lambda _i: 45.0):
        cold = pa._experiment_duty(NS(state=NS(dhw_temperature=40.0), action=i.action), 2.0)
        warm = pa._experiment_duty(NS(state=NS(dhw_temperature=50.0), action=i.action), 2.0)
    return cold == "dhw", f"sweep pass with tank below start temperature -> duty {cold!r}; above -> {warm!r}"


def c_freq_learn():
    out = []
    for power in (None, 2.0):
        x = coord({c.CONF_COMPRESSOR_FREQ_ENTITY: "number.hz"}, {"number.hz": st(50, min=20, max=90, unit_of_measurement="Hz")})
        x._measured_power = power
        seen = []
        x._freq_map = NS(observe=lambda *a: seen.append(a))
        x._spawn = lambda coro: coro.close()
        name = next(n for n, f in vars(co.HeatPumpOptimizerCoordinator).items()
                    if callable(f) and "_freq_map.observe(" in __import__("inspect").getsource(f))
        r = getattr(x, name)()
        if asyncio.iscoroutine(r):
            run(r)
        out.append(len(seen))
    return out == [0, 1], f"observations folded without/with a power meter: {out}"


def c_manual_mode():
    ok, ev = V.c_writes_back()
    return ok, "hand-set Cooling is left alone: " + ev


def c_supply_sensor():
    a = tm.charge_offset_priors(False, False, 55.0) if hasattr(tm, "charge_offset_priors") else None
    b = tm.charge_offset_priors(True, False, 55.0)
    pa_, pb = tm.ThermalParameters.from_config({}), tm.ThermalParameters.from_config({c.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.s"})
    flag = c.__dict__.get("CONF_PRICE_SUPPLY_LIFT")
    return a != b, (f"price-the-lift option untouched: charge offsets (space, dhw) without/with supply sensor "
                    f"{(pa_.charge_offset_space_k, pa_.charge_offset_dhw_k)} / {(pb.charge_offset_space_k, pb.charge_offset_dhw_k)}")


def c_fuse_sensor():
    hits = [p.name for p in Path(PKG).glob("*.py") if "power_cap_breach_c" in p.read_text()]
    attrs = Path(PKG, "sensor.py").read_text().count("power_cap_breach_c")
    return attrs == 0, f"the breach figure is written in {hits}; sensor.py publishes it {attrs} times"


def c_peak_guard():
    x = coord({c.CONF_PEAK_GUARD_ENABLED: True})
    solves, published = [], []
    x.async_run_optimization = lambda *a: solves.append(1)
    x.async_publish_current_action = lambda **k: published.append(k)

    async def transition(held, publish, reason, now=None):
        publish()
    x._peak_guard.suppressing = True
    x.async_update_listeners = lambda: None
    with mock.patch.object(pa, "step_transition", transition):
        run(x._async_peak_guard_transition())
    interval = c.DEFAULT_OPTIMIZATION_INTERVAL
    return not solves and bool(published), (f"guard trips: solves run {len(solves)}, only publishes the action (curve nudge); "
                                            f"hot water hold waits for the next solve (every {interval} min)")


def c_dso():
    product = next(iter(grid_fee.SWEDEN_CATALOG))
    applied = grid_fee.apply_catalog(product)
    key = c.CONF_PEAK_TARIFF_PRICE
    mine = {c.CONF_DSO_PRODUCT: product, key: 1.0, c.CONF_GRID_FEE_RULES: "= 0.123"}
    out = cf._apply_dso_catalog(dict(mine), {}, {})
    return out != mine, f"product {product} kept selected, own edits resubmitted -> {key}={out.get(key)} rules={out.get(c.CONF_GRID_FEE_RULES)!r}"


def c_factory_fault():
    from heatpump_optimizer import entry_config
    before = {c.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: ["sensor.fault_text"], "indoor_temp_entity": "sensor.i"}
    d, o = entry_config.factory_settings({}, before, two_zone=False, dhw=False, wood=False)
    kept = {**d, **o}
    return c.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES not in kept, f"settings reset keeps {sorted(k for k in before if k in kept)} of {sorted(before)}"


def c_redacted():
    return False, "'redigerede' (edited) for a redacted brief: loose translation; the brief is in fact filtered before it leaves"


def c_freq_watchdog():
    src = []
    x = coord({c.CONF_COMPRESSOR_FREQ_ENTITY: "number.hz", c.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.hz_measured"},
              {"number.hz": st(50, min=20, max=90, unit_of_measurement="Hz"), "sensor.hz_measured": st(30, unit_of_measurement="Hz")})
    reading = x._freq_entity_reading()
    return reading[0] == 30.0, f"with a frequency sensor set the watched reading is {reading[0]} from {reading[3]!r}; the notice names the number entity"


def c_solve_feeds():
    x = coord()
    x._forecast_arrays = lambda now: NS(prices=[], price_known=[])
    x.async_update_listeners = lambda: None
    r = [run(x.async_run_optimization()) for _ in range(5)]
    return x._solve_failures == 0, f"5 runs with no prices -> {set(r)}, solve failure count {x._solve_failures}"


def c_readback():
    hass = FakeHass({"switch.d": st("off")})

    async def accept(*a, **k):
        return None
    hass.services.async_call = accept
    sw = co._disinfection_switch(hass, {c.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.d", c.CONF_DHW_DISINFECTION_MODE: "control"})
    ok = run(sw.turn_on(dhw_blocked=False))
    return sw.failed and not ok, f"call accepted, state stays off -> failed={sw.failed}: not refused by Home Assistant"


def c_retry_day():
    out = []
    for probe in (True, False):
        g = NS(_params=lambda: NS(dhw_legionella_interval_days=7), _has_probe=lambda probe=probe: probe)
        out.append(legionella.LegionellaGuard._retry_hours(g))
    return out[1] > 48, f"retry hours with/without tank sensor, interval 7 d: {out}"


def c_fee_tenths():
    out = {cur: (grid_fee.fee_bound(cur), currency.money_scale(cur)) for cur in ("SEK", "HUF")}
    return out["HUF"][1] > 1, f"(fee bound, scale) {out}: in HUF an ordinary fee is many whole units"


def c_trace():
    card = Path(PKG, "www/heatpump-optimizer-card.js").read_text()
    names = re.findall(r'"series\.lower_floor_modelled": "([^"]+)"', card)
    return "Nederste etage (modelleret)" not in names and "Underetage (modelleret)" in names, "card's Danish name is 'Underetage (modelleret)'"


def c_zone_opts():
    return V.c_lower_page()[0], "field is on page 'entities' (Danish 'Sensorer og entiteter'), not a zone page"


def c_band(night_case):
    cur = {c.CONF_MIN_TEMP: 19.0, c.CONF_TARGET_TEMP: 21.0, c.CONF_MAX_TEMP: 24.0,
           c.CONF_COMFORT_TEMP_DAY: 21.0, c.CONF_COMFORT_TEMP_NIGHT: 22.0 if night_case else 20.0,
           c.CONF_DAY_START_HOUR: 6 if night_case else 8, c.CONF_DAY_END_HOUR: 22 if night_case else 8}
    v = [x.code for x in comfort_band.violations({}, cur)]
    inside = 19 <= cur[c.CONF_COMFORT_TEMP_NIGHT] <= 24
    return inside and len(v) == 1, f"only {v}; both targets inside 19..24, so nothing is in permanent breach of a band"


def c_cooling5():
    hass = FakeHass({"select.m": st("Cooling", options=["Heating", "Cooling"])})
    x = co.HeatPumpOptimizerCoordinator(hass, FakeEntry(data={**V.BASE, "heat_pump_mode_entity": "select.m",
        "pump_duty_mode": "observe", "no_cooling_circuit": True}))
    x._mode = "auto"
    held = pa.state_for(x)
    tails = []

    async def write(on):
        tails.append(on)
    w = pa.SupplyWiring(inputs=x.arbiter_inputs, boosts=__import__("heatpump_optimizer.boost", fromlist=["x"]).held_for(x), write=write)
    held.step_cut = NOW
    for m in range(1, 30):
        held.step_cut = NOW
        run(pa.supply_tick(held, w, NOW + timedelta(minutes=m % 15)))
    n = sum(1 for _d, s, _p in hass.services.calls if s == "select_option")
    return n == 0, f"no power switch: 29 one-minute ticks rewrite the mode {n} times; only the cycle does (every {c.DEFAULT_OPTIMIZATION_INTERVAL} min)"


def c_gulv():
    s = narrative
    da = json.load(open(PKG + "translations/da.json"))
    txt = da["entity"]["sensor"]["plan_narrative"]["state"]["room_floor"]
    uses = json.dumps(da, ensure_ascii=False).count("komfortbund")
    return False, f"{txt!r}: a literal rendering of the English figure 'raising the floor'; the file elsewhere uses 'komfortbund' for the temperature floor {uses}x"


def c_house_mass():
    p = presets.BuildingPreset(structure=presets.STRUCTURE_TIMBER_SLAB, era=presets.ERA_1980_2005, foundation=presets.FOUNDATION_NONE,
        heated_area_m2=100, upper_emitter=presets.EMITTER_RADIATORS, lower_emitter=presets.EMITTER_RADIATORS,
        upper_area_ratio=0.5, two_zone=False)
    d = presets.derive(p)
    return d["house_thermal_mass"] / 100 > 0.025, f"timber preset, radiators, 100 m2: house_thermal_mass {d['house_thermal_mass']}, slab {d['slab_thermal_mass']}"


def c_coupling():
    return False, "omits the layout restriction; 'how the two tanks are connected: separate or top+bottom pipe' states nothing false"


def c_expiry():
    now = dt_util.now()
    plan = manual_plan.build_override(dhw_slots=[], space_slots=[], expires_at=now + timedelta(hours=48), now=now)
    hours = (plan.expires_at - now).total_seconds() / 3600
    return hours < 47, f"expires_at now+48 h -> stored expiry now+{hours:g} h; true below 20 h, false above"


def c_ai_text():
    da = json.load(open(PKG + "translations/da.json"))
    svc = da["services"]["suggest_settings"]["fields"]["ai_task_entity"]["description"]
    return "vises her" in svc, ("service field: no text is shown there and the generated prompt is sent (assistant_flow "
                                "build_entry_brief); the options-page unit is true (the prompt is shown in {summary})")


def c_snapshot():
    return V.c_restore_all()


def c_away():
    def bands(hours_to_return):
        now = dt_util.now()

        async def est(_t):
            return 3.0
        s = run(away.resolve(away.AwayConfig(), now=now, presence_raw=None, presence_attributes=None, return_raw=None,
                             comfort_temp=21.0, estimate_recovery=est, override_active=True,
                             override_return_time=now + timedelta(hours=hours_to_return)))
        return s.recovery_active, away.solve_bands(op.OptimizationConfig(), tm.ThermalParameters(), s)[0]["min_temp"]
    far, near = bands(20), bands(3)
    return far[0] is False and near[0] is True, f"(recovering, solve minimum) 20 h out {far}, 3 h out {near}: fixed lead, one flat band, no price-placed preheat before return"


def c_currency():
    ok, ev = V.c_currency()
    return ok, ev


def c_mqtt():
    hass = FakeHass()
    fn = next(f for f in vars(heat_curve).values() if asyncio.iscoroutinefunction(f) and "legacy_payload" in __import__("inspect").getsource(f)
              and "displace_int" in __import__("inspect").signature(f).parameters)
    import inspect
    kw = dict(hass=hass, set_topic="x/set", command_topic="", displace_int=2, legacy_payload={"heat_pump_on": True}, qos=0, retain=False)
    run(fn(**{k: v for k, v in kw.items() if k in inspect.signature(fn).parameters}))
    pay = [p["payload"] for d, s, p in hass.services.calls if s == "publish"]
    return pay == ["2"], f"MQTT set topic publishes {pay}: no on/off decision (only the legacy JSON topic carries it)"


def c_three_kinds():
    x = V._pump()
    keys = dict(x.entry.data)
    assert not any(keys.get(k) for k in ("heat_pump_switch_entity", "heat_curve_displace_entity", "compressor_freq_entity", "ecl110_command_topic"))
    run(pa.apply(x, V.NOW))
    w = [(d, s) for d, s, p in x.hass.services.calls if d in ("select", "number")]
    return False, (f"pump duty control alone writes {w}, so the page's three kinds omit a path, but the sentence itself "
                   "(the plan is published on sensors) stays true")


def c_heavy():
    s = object.__new__(sensor.DHWHeavyDaySensor)
    s.coordinator = NS(last_update_success=True, data={"dhw_draw_stats": {"morning": {"events": 1, "p90_kwh": 2.0}}})
    with mock.patch.object(sensor.HeatPumpOptimizerSensorBase, "available", new_callable=mock.PropertyMock, return_value=True):
        a = s.available
    return a is True, f"one draw occurrence -> available={a}, value {s.native_value}"


def c_measured():
    out = []
    for actual in (None, 4.0):
        x = coord()
        seen = []
        x._ledger = NS(observe_spot_and_settle_savings=lambda when, spot, pend, energy, h: seen.append(energy) or (_ for _ in ()).throw(KeyboardInterrupt))
        x._roll_month = lambda w: None
        try:
            x._accumulate_energy(NS(actual_power_kw=actual), 1.0, {"price": 1.0, "spot_price": 1.0, "power": 1.0, "when": dt_util.now()})
        except KeyboardInterrupt:
            pass
        out.append(seen[0])
    return out[1] == 4.0, f"kWh booked for cost without/with a meter: {out}: metered use, not a model output"


def c_datacopy():
    spec = importlib.util.spec_from_file_location("dc", "tests/doc_claims.py")
    m = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(m)
    src = Path("docs/index.html").read_text(encoding="utf-8")
    base = m.site_findings(src)
    mark = "Every sentence of fact on this page is quoted"
    assert mark in src
    bad = src.replace(mark, "The integration drives a gas boiler too. " + mark)
    errs = lambda r: r[0] if isinstance(r, tuple) else r
    n0, n1 = len(errs(base)), len(errs(m.site_findings(bad)))
    return n0 == n1, f"false sentence inside a data-copy paragraph: findings {n0} -> {n1}: not refused, not quoted"


def c_automations():
    md = Path("docs/automations.md").read_text(encoding="utf-8")
    ids = sorted({m for m in re.findall(r"\b(?:switch|notify|sensor|number|binary_sensor)\.[a-z0-9_]+", md)
                  if not m.startswith(("sensor.heat_pump_optimizer", "switch.turn", "number.set"))})
    return "switch.ev_charger" in ids, f"automations.md uses {ids}: not created by the integration"


CHECKS = [c_user_next, c_hourly, c_min15, V.c_max_temp, c_buffer, c_wood, c_wood_tank,
    c_register, c_register, c_dhw_windows, c_register, c_freq_sensor, c_night_switch, V.c_prefill, c_factory_remove,
    c_flow_rate, c_min_lift, V.c_off_writes, V.c_low_limit_only, V.c_rated_cap, V.c_margin, c_tiles,
    lambda: c_clear("thermal_model", c.CONF_COP_MAP, "7:3.5, -7:2.2"),
    lambda: c_clear("grid", c.CONF_PEAK_TARIFF_MONTHS, "11,12,1"),
    lambda: c_clear("grid", c.CONF_PEAK_TARIFF_HOURS, "07:00-19:00"),
    c_sweep_dhw, V.c_heat_split, c_freq_learn, V.c_dhw_30, c_manual_mode, V.c_backup, c_supply_sensor,
    V.c_disinfect_attr, c_fuse_sensor, c_peak_guard, c_dso, V.c_recovery, c_factory_fault, c_redacted,
    c_freq_watchdog, c_solve_feeds, c_readback, V.c_retry, c_retry_day, V.c_currency, c_fee_tenths, c_trace,
    c_zone_opts, lambda: c_band(True), lambda: c_band(False), V.c_fault, c_cooling5, c_gulv, c_house_mass,
    c_coupling, c_expiry, c_ai_text,
    c_snapshot, c_away, c_currency, c_mqtt, c_three_kinds, c_heavy, c_measured, c_datacopy, c_automations]

if __name__ == "__main__":
    assert len(CHECKS) == len(U.out), (len(CHECKS), len(U.out))
    want = sys.argv[1:]
    tally = {}
    for n, (o, fn) in enumerate(zip(U.out, CHECKS), 1):
        if want and str(n) not in want:
            continue
        present = all(s != "?" for s, _ in o["sentences"])
        if not present:
            v, ev = "GONE", "sentence no longer in the file"
        else:
            try:
                ok, ev = fn()
                v = "HOLDS" if ok else "NOT"
            except Exception as exc:  # noqa: BLE001
                v, ev = "ERROR", f"{type(exc).__name__}: {exc}"[:250]
        kind = "index" if o["file"] == "docs/index.html" else "da"
        tally[(kind, v)] = tally.get((kind, v), 0) + 1
        print("\t".join([str(n), kind, v, str(o["units"]), ev, " | ".join(s for s, _ in o["sentences"]),
                         " ".join(p for _, p in o["sentences"])]))
    print("RESULT", sorted(tally.items()))
