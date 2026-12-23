"""D6-s11 list J: nb entity names, state texts and selector options against what production publishes.

Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/probes_j.py
Expected: every probe HOLDS except state_preheat_weather, state_solar_surplus, state_not_below_configured,
state_freeze_refused_unmodelled. Baseline 3b7bae2f, 4-CPU Linux container.
"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from probe_lib import probe, main
import ast, asyncio, datetime as dt, functools, importlib, inspect, json
from types import SimpleNamespace as NS
from unittest.mock import MagicMock, AsyncMock
import numpy as np

PKG = "custom_components/heatpump_optimizer"


def mod(name):
    return importlib.import_module("heatpump_optimizer." + name)


def nb():
    return json.load(open(PKG + "/translations/nb.json", encoding="utf-8"))


@functools.lru_cache(None)
def entities():
    """Every entity each platform's async_setup_entry adds, keyed (platform, translation_key)."""
    hs = mod("hybrid_source")
    co = MagicMock()
    co.currency = "SEK"
    co.effective_config = {"room_temperature_entities": ["sensor.a", "sensor.b"], "pump_duty_mode": "observe",
                           hs.CONF_HYBRID_SOURCE_ENABLED: True}
    co.thermal_params.mixing_valve_mode = "manual"
    entry = MagicMock()
    entry.runtime_data, entry.entry_id = co, "E"
    out = {}
    for p in ("sensor", "binary_sensor", "button", "switch", "datetime", "climate"):
        added = []
        asyncio.run(mod(p).async_setup_entry(MagicMock(), entry, lambda x: added.extend(x)))
        for x in added:
            out[(p, x._attr_translation_key)] = x
    return out, co


def ent(platform, key, data=None):
    out, co = entities()
    e = out[(platform, key)]
    co.data = data if data is not None else {}
    return e


def nest(path, value):
    for k in reversed(path):
        value = {k: value}
    return value


def path_names(table):
    """table: key -> (payload path, unit, device_class). Feed a sentinel at the path and read the state."""
    bad, seen = [], []
    for key, (path, unit, dc) in table.items():
        v = 7 if key == "compressor_starts" else 3.0
        e = ent("sensor", key, nest(path, v))
        got = (e.native_value, e.native_unit_of_measurement, str(getattr(e, "device_class", None) or None))
        got = (got[0], got[1], got[2].split(".")[-1].lower())
        want = (v, unit, str(dc).lower())
        (seen if got == want else bad).append((key, got))
    return not bad, f"{len(seen)} sensors publish the number at the named path with unit/class; mismatches={bad}"


def service_field(service, field):
    """Whether the registered schema of the service accepts the field."""
    import yaml
    fields = yaml.safe_load(open(PKG + "/services.yaml"))[service]["fields"]
    nested = {k for v in fields.values() if isinstance(v, dict) for k in v.get("fields", {})}
    return field in fields or field in nested


@probe
def names_money():
    return path_names({
        "cost_baseline": (("baseline_cost",), "SEK", None), "cost_predicted": (("predicted_cost",), "SEK", None),
        "cost_current_electricity_price": (("current_price",), "SEK/kWh", None),
        "cost_contract_comparison": (("contract_comparison", "load_profile_value_per_kwh"), "SEK/kWh", None),
        "cost_total_heating": (("total_cost",), "SEK", "monetary"), "dhw_cost": (("dhw_cost",), "SEK", "monetary"),
        "space_heating_cost": (("space_cost",), "SEK", "monetary"),
        "plan_predicted_savings": (("predicted_savings",), "SEK", None),
        "plan_savings_percentage": (("savings_percentage",), "%", None),
        "plan_optimization_score": (("insight", "scores", "overall"), None, None)})


@probe
def names_energy_power():
    return path_names({
        "dhw_energy": (("dhw_energy_kwh",), "kWh", "energy"), "total_energy": (("total_energy_kwh",), "kWh", "energy"),
        "space_heating_energy": (("space_energy_kwh",), "kWh", "energy"),
        "cost_monthly_peak_power": (("billed_peak_kw",), "kW", "power"),
        "cost_power_headroom": (("power_headroom", "headroom_kw"), "kW", "power"),
        "measured_power": (("measured_power",), "kW", "power"), "solar_heat_gain": (("solar_heat_gain",), "kW", "power"),
        "solar_irradiance": (("solar_radiation",), "W/m²", "irradiance"),
        "compressor_starts": (("insight", "compressor_starts", "lifetime"), None, None),
        "compressor_frequency_advisor": (("freq_control", "recommended_hz"), "Hz", "frequency"),
        "dhw_mixed_water": (("dhw_mixed", "litres_40c"), "L", "volume_storage"),
        "learning_comfort_weight": (("comfort_weight",), None, None),
        "learning_observed_cop": (("measured_cop",), None, None)})


@probe
def names_temperatures():
    return path_names({
        "indoor_temperature_optimizer": (("indoor_temperature",), "°C", "temperature"),
        "slab_temperature_estimated": (("slab_temperature",), "°C", "temperature"),
        "upper_floor_temperature": (("upper_floor_temperature",), "°C", "temperature"),
        "lower_floor_temperature": (("lower_floor_temperature",), "°C", "temperature"),
        "floor_heating_return_temperature": (("floor_return_temperature",), "°C", "temperature"),
        "buffer_tank_temperature_model": (("buffer_tank_temperature",), "°C", "temperature"),
        "dhw_temperature": (("dhw_temperature",), "°C", "temperature"),
        "dhw_setpoint_advisor": (("dhw_advisor", "recommended_setpoint"), "°C", "temperature"),
        "ecl110_displace": (("ecl110_displace",), "°C", "temperature_delta"),
        "ecl110_effective_displace": (("ecl110_effective_displace",), "°C", "temperature_delta"),
        "valve_target_recommendation": (("valve_target_recommendation", "target"), "°C", "temperature"),
        "room_average_temperature": (("rooms", "average"), "°C", "temperature"),
        "room_temperature_spread": (("rooms", "spread"), "K", None)})


@probe
def names_computed():
    """Sensors whose state is computed rather than a plain path."""
    s = mod("sensor")
    out = []
    t = dt.datetime(2026, 1, 1, tzinfo=dt.timezone.utc)
    out.append(("optimal_setpoint", ent("sensor", "optimal_setpoint", {"current_action": {"setpoint": 21.5}}).native_value == 21.5))
    out.append(("recommended_power", ent("sensor", "recommended_power", {"current_action": {"power": 2.5, "heat_pump_on": True}}).native_value == 2.5))
    out.append(("next", ent("sensor", "next_optimization", {"next_optimization": t}).native_value == t))
    out.append(("last", ent("sensor", "last_optimization", {"last_optimization": t}).native_value == t))
    out.append(("status", ent("sensor", "optimization_status", {"optimization_status": "ok"}).native_value == "ok"))
    out.append(("mode", ent("sensor", "optimization_mode", {"mode": "economy"}).native_value == "economy"))
    out.append(("action", ent("sensor", "heat_pump_action", {"current_action": {"mode": "eco"}}).native_value == "eco"))
    out.append(("schedule", ent("sensor", "optimization_schedule", {"schedule": [1, 2]}).native_value == "2 steps"))
    out.append(("steps", ent("sensor", "optimization_schedule_steps", {"schedule": [1, 2, 3]}).native_value == 3))
    out.append(("dhw_sched", ent("sensor", "dhw_heating_schedule", {"dhw_schedule": [1], "dhw_plan": {"slots": [1, 2]}}).native_value == "2 heating periods"))
    out.append(("outdoor", ent("sensor", "outdoor_temperature_optimizer", {"outdoor_temperature": -3.0, "reading_ok": {"outdoor_temperature": True}}).native_value == -3.0))
    out.append(("monthly_sav", ent("sensor", "plan_monthly_savings", {"savings_months": [{"estimated": True, "savings_sek": 12.0}]}).native_value == 12.0))
    out.append(("pv", ent("sensor", "solar_surplus_forecast", {"pv": {"forecast_surplus_kwh": 4.0}}).native_value == 4.0))
    out.append(("battery_pct", ent("sensor", "thermal_battery_charge", {"battery": {"state_of_charge_percent": 40}}).native_value == 40))
    out.append(("battery_kwh", ent("sensor", "thermal_battery_energy", {"battery": {"stored_energy_kwh": 5}}).native_value == 5))
    out.append(("heavy", ent("sensor", "dhw_heavy_day_demand", {"dhw_draw_stats": {"a": {"p90_kwh": 2.0}, "b": {"p90_kwh": 5.0}}}).native_value == 5.0))
    out.append(("restart", ent("sensor", "model_restart_advisor", {"house_heat_loss_scale": 1.2}).native_value == 1.2))
    out.append(("insight", ent("sensor", "predictive_optimization_insight", {"predictive_info": {"pre_heat_urgency": 0.9}}).native_value == "pre_heating"))
    est = ent("sensor", "learning_estimated_cop", {"outdoor_temperature": 2.0, "reading_ok": {"outdoor_temperature": True}})
    entities()[1].thermal_model.compute_cop = lambda o: 3.21
    out.append(("est_cop", est.native_value == 3.21))
    wood = ent("sensor", "wood_burn_advisor", {"wood_fuel": {"ready": True, "night_advice": {"text": "light"}}})
    out.append(("wood_advice", wood._waiting_for is None and wood.extra_state_attributes["action"] == "none" and "night_advice" in inspect.getsource(s.WoodBurnAdvisorSensor)))
    acc = ent("sensor", "prediction_accuracy", {"accuracy": {"temperature_mae": 0.4}})
    out.append(("accuracy", acc.native_value == 0.4 and acc.native_unit_of_measurement == "°C"))
    s.predicted_next_room_temp = lambda co: 21.234
    out.append(("predicted_indoor", ent("sensor", "indoor_temperature_predicted").native_value == 21.23))
    s.room_record.report_of = lambda co: {"rooms": {"a": {"code": "separable"}, "b": {"code": "x"}}}
    out.append(("separability", ent("sensor", "room_separability").native_value == 1))
    s.topology.rank_sensor_gaps = lambda cfg, **k: [{"key": "a", "empty": True, "sek_per_month": 9.0}]
    out.append(("gap", ent("sensor", "sensor_gap_advisor").native_value == 9.0))
    out.append(("narrative", ent("sensor", "plan_narrative", {"insight": {"narrative": {"items": [{"reason": "cheap_price"}]}}}).native_value == "cheap_price"))
    out.append(("duty", ("sensor", "duty_step") in entities()[0]))
    out.append(("model_status", ent("sensor", "learning_model_status", {"house_heat_loss_learned": True}).native_value == "learned"))
    out.append(("hybrid", ent("sensor", "hybrid_source", {"hybrid_source": {"status": "active"}}).native_value == "active"))
    bad = [n for n, ok in out if not ok]
    return not bad, f"{len(out)} computed states checked; wrong={bad}"


@probe
def names_plan_24h():
    opt = mod("optimizer")
    cfg = opt.OptimizationConfig()
    src = inspect.getsource(opt.OptimizationConfig.from_mapping)
    a = ent("sensor", "dhw_heating_cost", {"dhw_heating_cost": 4.0}).native_value
    keys = [("sensor", k) in entities()[0] for k in ("plan_space_heating", "plan_dhw_heating", "dhw_heating_cost")]
    ok = cfg.horizon_hours == 24.0 and "horizon" not in src and a == 4.0 and all(keys)
    return ok, f"horizon_hours={cfg.horizon_hours}, not set from config={'horizon' not in src}, cost={a}, entities={keys}"


@probe
def names_binary():
    b = lambda k, d: ent("binary_sensor", k, d).is_on
    r = [b("away_mode", {"away_active": True}), not b("away_mode", {}),
         b("external_heat_source", {"external_heat_active": True}), not b("external_heat_source", {}),
         b("input_problem", {"stale_inputs": ["x"]}), not b("input_problem", {}),
         b("open_window_detected", {"ventilation_active": True}), not b("open_window_detected", {}),
         b("wood_cheaper", {"wood_fuel": {"ready": True, "cheaper": True}}), not b("wood_cheaper", {"wood_fuel": {"ready": True}})]
    m = mod("binary_sensor").MoldFloorBreachBinarySensor
    r.append("shortfall >= self._margin_c()" in inspect.getsource(m.is_on.fget) and "floor - room" in inspect.getsource(m._floor))
    wc = mod("wood_fuel").cheaper_steps(1.0, [6.0, 1.0], [3.0, 3.0], [True, True])
    r.append(wc == [True, False])
    return all(r), f"binary on/off cases {r}"


@probe
def names_buttons():
    bm = mod("button")
    bm.off_the_action = lambda ent_, coro: coro.close()
    co = entities()[1]
    res = {}
    for m in ("async_reset_comfort_weight", "async_reset_heat_loss_learners", "async_diagnose_interval"):
        setattr(co, m, AsyncMock(return_value={"a": 1}))
    co.async_request_refresh = AsyncMock()
    co.arm_system_identification = MagicMock(return_value=None)
    for k in ("learning_reset_comfort_weight", "learning_reset_heat_loss", "diagnose_last_interval",
              "learning_run_system_identification", "learning_measure_power_response"):
        co.arm_system_identification.reset_mock()
        asyncio.run(ent("button", k).async_press())
        res[k] = co.arm_system_identification.call_args
    bm.async_optimize_now = AsyncMock(return_value=None)
    asyncio.run(ent("button", "optimize_now").async_press())
    ok = (co.async_reset_comfort_weight.await_count == 1 and co.async_reset_heat_loss_learners.await_count == 1
          and co.async_diagnose_interval.await_count == 1
          and res["learning_run_system_identification"].kwargs == {"sweep": False}
          and res["learning_measure_power_response"].kwargs == {"sweep": True}
          and bm.async_optimize_now.await_count == 1
          and "debugger" in inspect.getsource(bm.DebugFinalizeButton.async_press))
    return ok, f"press calls: comfort/heatloss/diagnose once, sweep flags {res['learning_run_system_identification']} {res['learning_measure_power_response']}, optimize_now 1"


@probe
def names_switches():
    sm = mod("switch")
    sm.publish_then_refresh = lambda *a, **k: None
    co = entities()[1]
    for m in ("async_set_away", "async_set_mode", "async_set_hybrid_source"):
        setattr(co, m, AsyncMock())
    calls = []
    async def press(c, coro, **k):
        coro.close()
    boost = sm.boost
    boost.set_block = lambda c, ch, a, **k: calls.append(("block", ch, a)) or asyncio.sleep(0)
    boost.set_channel = lambda c, ch, a, **k: calls.append(("boost", ch, a)) or asyncio.sleep(0)
    boost.press = press
    boost.set_extheat_block_ignored = AsyncMock()
    for k in ("away", "dhw_boost", "boost_space", "block_dhw", "block_space", "external_heat_ignore_block",
              "hybrid_source", "hybrid_manual"):
        asyncio.run(ent("switch", k).async_turn_on())
    co.mode = "off"
    asyncio.run(ent("switch", "optimizer_active").async_turn_on())
    ok = (co.async_set_away.await_args.kwargs["active"] is True
          and calls == [("boost", "dhw", True), ("boost", "space", True), ("block", "dhw", True), ("block", "space", True)]
          and boost.set_extheat_block_ignored.await_args.args[1] is True
          and [c.kwargs for c in co.async_set_hybrid_source.await_args_list] == [{"enabled": True, "refresh": False}, {"manual": True, "refresh": False}]
          and co.async_set_mode.await_args.args[0] == "auto")
    dtm = ent("switch", "away") and ("datetime", "away_return") in entities()[0]
    src = inspect.getsource(mod("datetime").AwayReturnDateTime.async_set_value)
    return ok and dtm and "return_time=value" in src and service_field("set_away", "active"), f"boost/block calls={calls}; away/hybrid/optimizer calls ok={ok}; return datetime writes return_time"


@probe
def climate_names():
    c = mod("climate")
    e = entities()[0][("climate", "heat_pump_optimizer")]
    ok = e._attr_preset_modes == ["auto", "comfort", "economy", "boost"] and c.PRESET_ECONOMY == mod("const").MODE_ECONOMY
    return ok, f"climate presets {e._attr_preset_modes}"


@probe
def state_modes():
    C = mod("const")
    ok = (C.OPTIMIZATION_MODE_STATES == ("auto", "comfort", "economy", "off", "boost", "unknown")
          or set(C.OPTIMIZATION_MODE_STATES) == {"auto", "comfort", "economy", "off", "boost", "unknown"})
    e = ent("sensor", "optimization_mode", None)
    entities()[1].data = None
    return ok and e.native_value == "unknown", f"states {C.OPTIMIZATION_MODE_STATES}, no data -> {e.native_value}"


@probe
def state_action():
    opt = mod("optimizer")
    saved = {n: getattr(opt, n) for n in ("plan_step_runs", "_power_fraction", "planned_draw_runs", "_settlement_at")}
    steps = opt.slot_drivers.step_reasons
    got = {}
    try:
        opt.slot_drivers.step_reasons = lambda r, i: {}
        opt._settlement_at = lambda r, i: {}
        now = dt.datetime(2026, 1, 1, tzinfo=dt.timezone.utc)
        for name, on, space, frac in (("off", False, True, 1), ("hot_water", True, False, 0), ("eco", True, True, 0.2),
                                      ("normal", True, True, 0.5), ("pre_heat", True, True, 0.8), ("boost", True, True, 0.95)):
            opt.plan_step_runs = lambda r, i: on
            opt.planned_draw_runs = lambda p: space
            opt._power_fraction = lambda p, pr: frac
            res = MagicMock(timestamps=[now], power_schedule=[1.0], optimal_setpoints=[21], prices=[1.0],
                            displace_schedule=[], valve_target_schedule=[], upper_setpoints=[], lower_setpoints=[],
                            solar_gain_trajectory=[], dhw_power_schedule=[], combi_dhw_fraction=None,
                            dhw_temp_trajectory=[], predictive_info={})
            got[name] = opt.HeatPumpOptimizer.get_current_action(NS(model=NS(params=None)), res, now)["mode"]
    finally:
        for n, v in saved.items():
            setattr(opt, n, v)
        opt.slot_drivers.step_reasons = steps
    idle = opt.HeatPumpOptimizer._idle_action(MagicMock())["mode"]
    src = inspect.getsource(mod("coordinator"))
    fixed = all(f'"mode": "{m}"' in src for m in ("comfort", "boost", "off"))
    sysid = "system_identification" in inspect.getsource(mod("coordinator").HeatPumpOptimizerCoordinator._run_system_identification)
    ok = all(k == v for k, v in got.items()) and idle == "idle" and fixed and sysid
    return ok, f"ladder {got}, idle={idle}, coordinator comfort/boost/off={fixed}, sysid={sysid}"


# ---- plan narrative reasons -------------------------------------------------

def space(power, prices, room, floor, hlf, surplus=None, other=None, caps=None, n=None):
    opt = mod("optimizer")
    n = n or len(power)
    return opt.classify_space_steps(np.array(power, float), np.array(prices, float), np.array(room, float),
                                    np.array(floor, float), np.array(hlf, float),
                                    None if surplus is None else np.array(surplus, float), n, 0.1,
                                    other=None if other is None else np.array(other, float),
                                    caps=None if caps is None else np.array(caps, float))


def base(n=20):
    return [2.0] * n, [float(i) for i in range(n)], [22.0] * (n + 1), [19.0] * n, [1.0] * n


@probe
def state_narrative_run_reasons():
    opt = mod("optimizer")
    p, pr, room, fl, h = base()
    cheap = space(p, pr, room, fl, h)
    floor = space(p, pr, [19.0] * 21, fl, h)
    dhw = opt.classify_dhw_steps(np.array([2.0] * 3 + [0, 2.0]), np.array([False, True, False, False, False]), np.array([0, 0, 50, 0, 0.0]), 4, 5, 0.1)
    pinned = opt._mark_manual_reasons(["cheap_price"], np.array([1.0]))
    nar = mod("narrative")
    untagged = nar.group_by_reason([1.0], [1.0], [], 0.25)
    ok = (cheap[0] == "cheap_price" and cheap[8] == "scheduled" and cheap[-1] == "terminal_value"
          and floor[0] == "comfort_floor" and dhw == ["dhw_preheat", "dhw_window", "dhw_ready", "idle", "legionella"])
    ok = ok and pinned == ["manual_plan"] and list(untagged) == ["untagged"]
    lifted = mod("comfort_floor").mark_room_floor(["comfort_floor", "comfort_floor"], np.array([20.0, 20.0, 19.0]),
                                                  np.array([20.0, 19.0]), np.array([1.0, 0.0]))
    lift = lifted == ["room_floor", "comfort_floor"]
    return ok and lift and service_field("set_thermal_parameters", "dhw_legionella_enabled"), f"space idx0={cheap[0]} idx8={cheap[8]} last={cheap[-1]} atfloor={floor[0]} dhw={dhw} pin={pinned} untagged={list(untagged)} room_lift relabel={lifted}"


@probe
def state_narrative_idle_reasons():
    opt, pl, q = mod("optimizer"), mod("payload"), mod("quiet_windows")
    z = [0.0] * 4
    coast = space([0] * 4, [1] * 4, [22] * 5, [19] * 4, [1] * 4)[0]
    dear = space([2, 0, 0, 0], [1, 9, 9, 9], [19] * 5, [19] * 4, [1] * 4)[1]
    solar = space([0, 0, 0, 2], [1] * 4, [19] * 5, [19] * 4, [1] * 4, surplus=[0, 0, 1, 1])[0]
    fuse = space(z, [1] * 4, [19] * 5, [19] * 4, [1] * 4, caps=z)[0]
    other = space(z, [1] * 4, [19] * 5, [19] * 4, [1] * 4, other=[2] * 4)[0]
    plain = space(z, [1] * 4, [19] * 5, [19] * 4, [1] * 4)[0]
    caps, rs = q.tighten_caps(None, None, np.zeros(2), pl.REASON_IDLE_SILENT_MODE)
    silent = pl.mark_cap_reasons(["idle_fuse"], rs)[0]
    caps, rs = q.tighten_caps(None, None, np.zeros(2), pl.REASON_IDLE_CAPACITY)
    capac = pl.mark_cap_reasons(["idle_fuse"], rs)[0]
    pm = opt._mark_blocked_reasons(["idle"], True)[0]
    got = (coast, dear, solar, fuse, other, plain, silent, capac, pm)
    want = ("idle_coasting", "idle_dearer", "idle_solar", "idle_fuse", "idle_other_channel", "idle",
            "idle_silent_mode", "idle_capacity", "pump_mode")
    e = ent("sensor", "plan_narrative", {"insight": {"narrative": {"items": [{"reason": "idle"}]}}}).native_value
    return got == want and e == "idle", f"{got}; all-idle state={e}"


@probe
def state_preheat_weather():
    """'Forvarmer før kaldere vær': the label must go on a step BEFORE colder weather."""
    opt = mod("optimizer")
    n = 20
    p, pr, room, fl, _ = base(n)
    pr = [5.0] * n
    hlf = [1.0] * n
    hlf[10] = 1.5
    r = space(p, pr, room, fl, hlf)
    src = inspect.getsource(opt._weather_loss_factors)
    temp = "outdoor" in src.split('"""')[-1] or "temp" in src.split('"""')[-1]
    before = r[9] == "preheat_weather"
    return before and temp, (f"only step 10 has 1.5x wind/rain loss: step9={r[9]} step10={r[10]}; "
                             f"loss factor reads temperature={temp} (wind/precip only, source: _weather_loss_factors)")


@probe
def state_solar_surplus():
    """'Dekket av solenergioverskudd': a step so labelled must be covered by the surplus."""
    p, pr, room, fl, h = base()
    r = space(p, [1.0] * 20, room, fl, h, surplus=[0.01] * 20)
    covered = 0.01 >= p[0]
    return not (r[0] == "solar_surplus" and not covered), f"draw {p[0]} kW, surplus 0.01 kW -> reason {r[0]}"


# ---- duty, model status, pump band ------------------------------------------

@probe
def state_duty():
    dl = mod("duty_ledger")
    t = dt.datetime(2026, 1, 1, tzinfo=dt.timezone.utc)
    def v(planned, measured=True, ran=True, dhw=False, read=True, t0=40.0, t1=40.0, **kw):
        row = {"start": t, "planned": planned, "tank": t0, "measured": measured, "ran": ran, "dhw_mode": dhw,
               "dhw_read": read, "dhw_echo": False, "start_below": kw.pop("start_below", None),
               "faulted": False, "frost": False}
        covered = kw.pop("covered", True)
        row.update(kw)
        return dl.step_verdict(row, t1, covered=covered)["verdict"]
    got = {"delivered": v("space"), "no-rise": v("dhw", dhw=True), "space-instead": v("dhw", t0=None, t1=None),
           "dhw-instead": v("space", dhw=True, t1=45.0), "idle-instead": v("space", ran=False),
           "not-startable": v("dhw", ran=False, t0=55.0, t1=55.0, start_below=50.0), "device-fault": v("space", faulted=True),
           "frost-hold": v("space", frost=True), "incomplete": v("space", covered=False),
           "unknown": v("space", measured=False), "baseline": v(None)}
    ok = all(k == val for k, val in got.items()) and set(got) == set(dl.VERDICTS)
    return ok, f"{got}"


@probe
def state_model_status():
    f = lambda d: ent("sensor", "learning_model_status", d).native_value
    got = (f({"house_heat_loss_learned": False}), f({"house_heat_loss_learned": True}), f({"cop_health": {"alarm": True}}))
    a = ent("sensor", "learning_model_status", {"pump_max_power": {"source": "ceiling_probe", "reason": "measured_below_configured",
            "min_source": "metered", "min_reason": "measured"}}).extra_state_attributes
    ok = got == ("learning", "learned", "attention") and a["pump_max_power_source"] == "ceiling_probe" and a["pump_min_power_reason"] == "measured"
    return ok, f"states {got}, attrs source={a['pump_max_power_source']} min_reason={a['pump_min_power_reason']}"


def band(learned, samples=0, writes=False, cfg=(1.0, 5.0), floor=None, low=None, applies=True):
    dr = mod("draw_range")
    draw = NS(ceiling=[0] * samples, ceiling_since=lambda: None, learned_max_kw=lambda now: learned,
              config=cfg, floor_kw=floor)
    saved = dr.floor_evidence, dr.solve_approach
    dr.floor_evidence = lambda d: (low, 9)
    dr.solve_approach = lambda *a: None
    try:
        return dr.solve_band(draw, NS(min_electrical_power=cfg[0], max_electrical_power=cfg[1]),
                             NS(plan_writes_power=lambda: writes), 0.0, applies_floor=applies)
    finally:
        dr.floor_evidence, dr.solve_approach = saved


@probe
def state_pump_reasons():
    dr = mod("draw_range")
    got = [band(None).reason, band(None, samples=dr.CEILING_MIN_SAMPLES).reason, band(3.0).reason, band(3.0).source,
           band(None, writes=True).reason, band(None, writes=True).min_reason, band(4.9).reason,
           band(None).source, band(None).min_reason, band(None, low=1.05).min_reason,
           band(None, floor=2.0).min_reason, band(None, floor=2.0).min_source,
           band(None, floor=2.0, applies=False).min_reason, band(None).min_source]
    want = ["awaiting_probe", "lapsed", "measured_below_configured", "ceiling_probe", "plan_writes_power",
            "plan_writes_power", "not_below_configured", "configured", "awaiting", "unexceeded", "measured",
            "metered", "cycled", "configured"]
    lm = inspect.getsource(dr.DrawRange.learned_max_kw)
    cuts = "CEILING_MIN_SAMPLES" in lm and "CEILING_LAPSE_DAYS" in lm
    u = inspect.getsource(dr.update_floor)
    return got == want and cuts and "AGREE_TOLERANCE" in u, f"{got}"


@probe
def state_not_below_configured():
    """'det målte maksimumet stemmer med den': the reason must imply agreement with the configured max."""
    b = band(8.0)
    agrees = abs(8.0 - 5.0) <= mod("draw_range").AGREE_TOLERANCE * 5.0
    return not (b.reason == "not_below_configured" and not agrees), f"configured 5 kW, measured 8 kW -> reason {b.reason} (agrees={agrees})"


# ---- hybrid -----------------------------------------------------------------

@probe
def state_hybrid():
    hs = mod("hybrid_source")
    st = [hs._view_status(None, None, 1.0, 2.0), hs._view_status(None, None, 1.0, 0.0), hs._view_status(None, None, None, 0.0),
          hs._view_status("x", None, 1.0, 1.0)]
    F = hs.HybridFlags
    a = [hs.availability_reason(F(enabled=False), cooling=False, mapped=True, state=True, stale=False),
         hs.availability_reason(F(manual=True), cooling=False, mapped=True, state=True, stale=False),
         hs.availability_reason(F(), cooling=True, mapped=True, state=True, stale=False),
         hs.availability_reason(F(), cooling=False, mapped=True, state=False, stale=False),
         hs.availability_reason(F(), cooling=False, mapped=True, state=None, stale=False),
         hs.availability_reason(F(), cooling=False, mapped=True, state=True, stale=True)]
    ok = st == ["active", "standby", "no_cost", "refused"] and a == ["disabled", "manual", "cooling", "off", "unknown", "stale"]
    return ok and service_field("set_boost", "active"), f"status {st}; availability {a}; set_boost.active exists"


@probe
def state_refusals():
    hs, C = mod("hybrid_source"), mod("const")
    keys = [hs._LAYOUT_REFUSALS[C.TOPOLOGY_NO_VALVE], hs._LAYOUT_REFUSALS[C.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB],
            hs._LAYOUT_REFUSALS[C.TOPOLOGY_TWO_TANK_4WAY], hs._LAYOUT_REFUSALS[C.TOPOLOGY_SLAB_SHUNT], hs.REFUSED_WITH_WOOD]
    on = {C.CONF_HYBRID_SOURCE_ENABLED: True}
    r = hs.refusal({**on, C.CONF_TOPOLOGY_LAYOUT: C.TOPOLOGY_SLAB_SHUNT})
    nv = hs.refusal({**on, C.CONF_MIXING_VALVE_MODE: "none"})
    src = inspect.getsource(hs.refusal)
    ok = keys == ["hybrid_needs_valve", "hybrid_direct_slab", "hybrid_two_tank", "hybrid_slab_shunt", "hybrid_with_wood"] \
        and r == "hybrid_slab_shunt" and nv == "hybrid_needs_valve" and "wood_furnace_on" in src
    return ok, f"keys {keys}; slab_shunt->{r}; no valve->{nv}"


@probe
def state_freeze():
    hs = mod("hybrid_source")
    got = [hs._freeze_reason(True, None, None, (1.0, 0.0)), hs._freeze_reason(True, None, None, None),
           hs._freeze_reason(True, None, "manual", None), hs._freeze_reason(True, None, "unknown", None),
           hs._freeze_reason(True, None, "stale", None), hs._freeze_reason(False, None, None, None)]
    nofr = hs.freeze_fields({hs.CONF_HYBRID_SOURCE_ENABLED: True}, hs.HybridFlags(), cooling=False, interval=(0.0, 0.0))
    ok = got == ["delivering", "unreplayed", "manual", "unknown", "stale", None] and nofr["hybrid_source"] is False
    return ok, f"{got}; zero delivery frozen={nofr['hybrid_source']}"


@probe
def state_freeze_refused_unmodelled():
    """'...mens bryteren er på og kilden tilgjengelig': refused_unmodelled must imply the source is available."""
    hs, C = mod("hybrid_source"), mod("const")
    cfg = {C.CONF_HYBRID_SOURCE_ENABLED: True, C.CONF_MIXING_VALVE_MODE: "none"}
    v = hs.view_from_parts(cfg, flags=hs.HybridFlags(manual=True), observed_state=hs.Observed(),
                           thermal_params=None, result=None)
    bad = v["freeze_reason"] == "refused_unmodelled" and v["availability_reason"] is not None
    return not bad, f"refused layout + manual control: freeze_reason={v['freeze_reason']}, availability_reason={v['availability_reason']}"


# ---- selectors --------------------------------------------------------------

@functools.lru_cache(None)
def selector_options():
    """translation_key -> option list, from every _select(...) call in config_flow and the repair flow."""
    cf = mod("config_flow")
    out = {}
    for n in ast.walk(ast.parse(open(PKG + "/config_flow.py").read())):
        if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "_select" and len(n.args) == 2 \
                and isinstance(n.args[1], ast.Constant):
            out[n.args[1].value] = list(eval(compile(ast.Expression(n.args[0]), "c", "eval"), vars(cf)))
    for n in ast.walk(ast.parse(open(PKG + "/repairs.py").read())):
        if isinstance(n, ast.keyword) and n.arg == "options" and isinstance(n.value, ast.List):
            out["scenario_offer_action"] = [c.value for c in n.value.elts]
    return out


@probe
def options_exist():
    t = nb()["selector"]
    o = selector_options()
    bad = {k: (sorted(v["options"]), o.get(k)) for k, v in t.items() if sorted(v["options"]) != sorted(o.get(k) or [])}
    return not bad, f"{len(t)} selectors, option sets equal what the flow offers; mismatches={bad}"


@probe
def options_building():
    p = mod("presets")
    L = p._ERA_LOSS_W_PER_M2K
    ok = list(L) == ["pre_1960", "1960_1980", "1980_2005", "post_2005", "low_energy"] and L["low_energy"] == min(L.values()) \
        and p._FOUNDATION_ADJUST["none"] == {"mass": 1.0, "loss": 1.0} and p._STRUCTURE_MASS["timber_slab"]["slow"] > p._STRUCTURE_MASS["timber_crawlspace"]["slow"] \
        and p._STRUCTURE_MASS["masonry"]["fast"] == max(v["fast"] for v in p._STRUCTURE_MASS.values()) \
        and p._FOUNDATION_ADJUST["heated_basement"]["loss"] > 1 and p._EMITTER_RESPONSE_HOURS["floor"] > p._EMITTER_RESPONSE_HOURS["radiators"]
    return ok, f"eras {L}; foundation none neutral {p._FOUNDATION_ADJUST['none']}"


@probe
def options_tariffs():
    g = mod("grid_fee")
    e = g.apply_catalog("ellevio_villa_effekt_2026")
    y = g.apply_catalog("goteborg_energi_effekt_2026")
    rows = g.SWEDEN_CATALOG
    ok = g.apply_catalog("none") is None and e and y and "2026-05-31" in rows["ellevio_villa_effekt_2026"]["dated"] \
        and rows["goteborg_energi_effekt_2026"]["dated"] == "2026" and list(g.PEAK_WINDOW_OPTIONS) == ["15", "60"] \
        and list(g.MODES) == ["none", "rules", "entity"] and "MODE_ENTITY" in inspect.getsource(g)
    return bool(ok), f"none writes nothing; Ellevio dated {rows['ellevio_villa_effekt_2026']['dated']}; windows {g.PEAK_WINDOW_OPTIONS}"


@probe
def options_meter_and_modes():
    tm = mod("thermal_model")
    C = mod("const")
    est = (tm._estimated("auto", "sensor.estimated_power_draw"), tm._estimated("auto", "sensor.power"),
           tm._estimated("meter", "sensor.estimated"), tm._estimated("estimate", "sensor.power"))
    md = (tm.declared_modulation({"compressor_modulation": "on_off"}), tm.declared_modulation({"compressor_modulation": "modulating"}),
          tm.declared_modulation({}))
    tz = (tm.two_zone_from_config({"two_zone_mode": "on"}), tm.two_zone_from_config({"two_zone_mode": "off", tm.TWO_ZONE_FIELDS[0]: 1}),
          tm.two_zone_from_config({tm.TWO_ZONE_FIELDS[0]: 1}), tm.two_zone_from_config({}))
    ok = est == (True, False, False, True) and md == (False, True, None) and tz == (True, False, True, False)
    return ok, f"estimate(auto id,auto plain,meter,estimate)={est}; modulation={md}; two_zone={tz}"


@probe
def options_control_modes():
    dis = inspect.getsource(mod("disinfection"))
    pa = inspect.getsource(mod("pump_arbiter"))
    fc = inspect.getsource(mod("freq_control"))
    ok = ('self.mode != FREQ_MODE_CONTROL' in dis and '"turn_on"' in dis and '"turn_off"' in dis
          and "mode != DUTY_CONTROL or _pump_off" in pa and "FREQ_MODE_CONTROL" in fc
          and list(mod("const").PUMP_DUTY_MODES) == ["off", "observe", "control"])
    return ok, "source: disinfection/pump_arbiter/freq_control write only when mode == control; duty off/observe/control"


@probe
def options_misc():
    C, w, r, hc = mod("const"), mod("wood_fuel"), mod("room_source"), mod("heat_curve")
    W = w.WOOD_KWH_M3
    taus = {k: r.PRESETS[k].tau_h for k in ("masonry", "stove", "fireplace")} if hasattr(r, "PRESETS") else None
    if taus is None:
        src = inspect.getsource(r)
        vals = {k: float(src.split(f'"{k}": _Preset(True, tau_h=')[1].split(",")[0]) for k in ("masonry", "stove", "fireplace")}
        taus = vals
    rs = inspect.getsource(hc._restorer)
    fr = inspect.getsource(mod("coordinator").async_factory_reset)
    after = inspect.getsource(mod("config_flow"))
    ok = (all(v["packed"] > v["loose"] for v in W.values()) and set(W) == {"birch", "pine", "mixed"}
          and taus["masonry"] > taus["stove"] > taus["fireplace"]
          and set(C.ROOM_SOURCE_INSTANT_KINDS) == {"air-to-air", "electric-panel", "other-instant"}
          and "neutral=0.0" in rs and "baseline_of" in rs
          and C.COMBI_TANK_PRESETS["external_station"].potable_volume_l == 0.0
          and "FACTORY_RESET_SCOPES[0]" in fr and "FACTORY_RESET_SCOPES[1]" in fr
          and "if choice == AFTER_SAVE_CLOSE:" in after)
    sc = mod("scenario_savings")
    ss = inspect.getsource(sc)
    ok = ok and "SCENARIO_TEMPLATE_SCALED" in ss and "scenario_flat_price" in ss and "async_mark_declined" in inspect.getsource(mod("repairs"))
    return ok, f"wood kWh/m3 {W}; tau {taus}"


if __name__ == "__main__":
    sys.exit(main())
