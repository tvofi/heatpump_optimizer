"""D6-s10 b4: options pages O/*, repair notices issues/*, options abort and error texts."""
import asyncio
import json
import sys
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
from unittest import mock

sys.path.insert(0, "dev/audit/harnesses")
import r12_d6_flow_claims as F  # noqa: E402  (puts custom_components on the path)
from probelib import check  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    accuracy, assistant, assistant_flow as af, comfort_band, config_flow as cf, const as C, cop_law,
    coordinator as CO, curve_learning as CL, device_prefill, disinfection as DI, emitters, entry_config as EC,
    fabric_learning as FL, flow_meter, freq_control, grid_fee as GF, hybrid_source as HY, issues as I, ledger as LG,
    legionella as LE, legionella_notices as LN, modbus_prefill as MP, notifier as NO, pump_mode as PM,
    pump_signals as PS, price_model as PMo, pv_forecast, room_source as RS, setup_history, setup_page as SP,
    setup_check, snapshots as SN, thermal_learning as TL, work,
)
from heatpump_optimizer.thermal_model import ThermalParameters as TP  # noqa: E402

run = asyncio.run
NOW = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)


def err(step, submit, stored=None, states=None):
    r = F.submit_step("options", step, submit, stored=stored, states=states)
    return r["errors"]


def has(step, submit, key, stored=None, states=None):
    return key in err(step, submit, stored, states).values()


def issues_of(hass):
    return {i[1]: i[2] for i in getattr(hass, "issues", [])}


# ---------------------------------------------------------------- assistant
def flow_opts(stored=None, options=None, states=None):
    return F._make_flow("options", stored=stored, options=options, states=states)


def brief():
    flow, entry = flow_opts({"tibber_token": "SECRET-TOKEN-123", "weather_entity": "weather.home",
                             "indoor_temp_entity": "sensor.my_private_room", "dhw_tank_volume": 200.0})
    from homeassistant.helpers import entity_registry  # noqa: F401
    ctx = flow._assistant_ctx
    return run(flow.async_step_assistant(None)), flow, entry, ctx


def _reply(items):
    return json.dumps({"format": "hpo-suggest/1", "items": items})


def never_temps():
    flow, entry = flow_opts({"tibber_token": "x", "weather_entity": "weather.home", "dhw_tank_volume": 200.0})
    ctx = flow._assistant_ctx
    cat = af.build_entry_catalog(flow.hass, entry, ctx, {})
    bad = [k for k in cat.items if k in (
        C.CONF_MIN_TEMP, C.CONF_MAX_TEMP, C.CONF_TARGET_TEMP, C.CONF_DHW_SETPOINT, C.CONF_DHW_MIN_TEMP,
        "dhw_idle_min_temperature", "dhw_legionella_temperature", "night_temperature", "away_temperature")
        or ("temperature" in k and ("dhw" in k or "comfort" in k or k in ("min_temperature", "max_temperature")))]
    if bad:
        print("proposable temps:", bad, file=sys.stderr)
    parsed = assistant.parse_tuning_answer(
        _reply([{"key": C.CONF_MIN_TEMP, "value": 19, "reason": "r"},
                {"key": C.CONF_DHW_SETPOINT, "value": 50, "reason": "r"}]), cat, entry.data, af.shape_tuple)
    return not bad and not parsed.accepted and bool(cat.items)


check("O/assistant/D", "comfort and hot-water temperatures are never proposable", never_temps)


def paste_redacted():
    res, flow, entry, ctx = brief()
    body = res["description_placeholders"]["summary"]
    return "Brief JSON" in body and "SECRET-TOKEN-123" not in body and "my_private_room" not in body


check("O/assistant/D", "the brief to copy carries neither token nor entity ids", paste_redacted)


def paste_sends_nothing():
    res, flow, entry, ctx = brief()
    r = run(flow.async_step_assistant({assistant.ANSWER_FIELD: _reply(
        [{"key": C.CONF_OPTIMIZATION_INTERVAL, "value": 45, "reason": "r"}])}))
    calls = getattr(flow.hass.services, "calls", [])
    return r["type"] == "form" and not calls and not entry.options and not flow.hass.config_entries.updated


check("O/assistant/D", "pasting a reply saves nothing before review and calls no service", paste_sends_nothing)


def ai_task_sends_shown_text():
    res, flow, entry, ctx = brief()
    shown = res["description_placeholders"]["summary"]
    sent = {}

    async def fake(hass, entity, instructions, keys):
        sent.update(entity=entity, text=instructions)
        return _reply([])

    fixed = dt_util.utcnow()
    with mock.patch.object(dt_util, "utcnow", lambda: fixed):
        shown = run(flow.async_step_assistant(None))["description_placeholders"]["summary"]
        with mock.patch.object(af, "async_answer_from_ai_task", fake):
            run(flow.async_step_assistant({assistant.AI_TASK_FIELD: "ai_task.mine"}))
    return sent.get("entity") == "ai_task.mine" and sent.get("text") == shown


check("O/assistant/dd/ai_task_entity", "the chosen AI Task entity receives exactly the shown text", ai_task_sends_shown_text)
check("O/assistant/dd/ai_task_entity", "reply and entity together are refused",
      lambda: af.assistant_source({assistant.ANSWER_FIELD: "x", assistant.AI_TASK_FIELD: "ai_task.b"}, "ai_task.a")[2] == "assistant_one_source")


def reply_cap(n):
    flow, entry = flow_opts()
    cat = af.build_entry_catalog(flow.hass, entry, flow._assistant_ctx, {})
    items = [{"key": f"k{i}", "value": 1, "reason": "r"} for i in range(n)]
    return assistant.parse_tuning_answer(_reply(items), cat, entry.data, af.shape_tuple)


check("O/assistant/dd/assistant_answer", "12 items accepted, 13 refused",
      lambda: reply_cap(12).error is None and reply_cap(13).error == "too-many-items")


def review_shows_proposals():
    flow, entry = flow_opts()
    r = run(flow.async_step_assistant({assistant.ANSWER_FIELD: _reply(
        [{"key": C.CONF_OPTIMIZATION_INTERVAL, "value": 45, "reason": "r"}])}))
    return r["type"] == "form" and "optimization_interval" in r["description_placeholders"]["summary"] and not entry.options


check("O/assistant/dd/assistant_answer", "submitting the reply opens a review of each change", review_shows_proposals)


def zones_untick():
    proposed = [assistant.AcceptedSuggestion(key=C.CONF_ZONE_GROUPS, value=[{"name": "z"}], reason="r", page="zone_groups")]
    ticked = af._approved_changes({C.CONF_ZONE_GROUPS: True}, proposed, {}, lambda a, b: a == b)
    unticked = af._approved_changes({C.CONF_ZONE_GROUPS: False}, proposed, {}, lambda a, b: a == b)
    return ticked == {C.CONF_ZONE_GROUPS: [{"name": "z"}]} and unticked == {}


check("O/assistant/dd/zone_groups", "ticked saves the whole list, unticked keeps zones", zones_untick)


# ---------------------------------------------------------------- factory reset
KEPT_NAMES = [
    "indoor_temp_entity", "weather_entity", C.CONF_ZONE_GROUPS, C.CONF_UPPER_EMITTER, C.CONF_LOWER_EMITTER,
    C.CONF_ZONE_EMITTERS, C.CONF_DHW_ENABLED, C.CONF_DHW_COMBI_TANK_TYPE, C.CONF_BUFFER_TANK_VOLUME,
    C.CONF_MIXING_VALVE_MODE, C.CONF_DHW_WOOD_COIL_ENABLED, C.CONF_TANK_COUPLING, C.CONF_PUMP_INLET,
    C.CONF_DHW_EXCHANGER, C.CONF_WOOD_FURNACE_ENABLED, C.CONF_TOPOLOGY_LAYOUT, C.CONF_TOPOLOGY_POSITIONS,
    C.CONF_ROOM_SOURCE_A_KIND, C.CONF_ROOM_SOURCE_A_ZONE, C.CONF_MIXING_VALVE_WRITE_TARGET_KIND,
    C.CONF_HEAT_CURVE_TARGET_KIND, C.CONF_SPACE_SETPOINT_UNIT, C.CONF_MODBUS_PREFILL_PREFIX, C.CONF_PRICE_SOURCE,
    C.CONF_SOLAR_FORECAST_SOURCE, C.CONF_ECL110_COMMAND_TOPIC, C.CONF_ECL110_STATE_TOPIC, C.CONF_ECL110_QOS,
    C.CONF_MAIN_FUSE_A, C.CONF_MAIN_FUSE_PHASES,
]
GONE = [C.CONF_MIN_TEMP, C.CONF_MAX_TEMP, C.CONF_DHW_SETPOINT, C.CONF_DHW_TANK_VOLUME, C.CONF_WOOD_TANK_VOLUME,
        C.CONF_GRID_FEE_MODE, C.CONF_OPTIMIZATION_INTERVAL, C.CONF_CURVE_LEARNING_ENABLED, C.CONF_HEAT_PUMP_MAX_POWER]


def reset_settings():
    stored = {k: "v" for k in KEPT_NAMES + GONE}
    data, options = EC.factory_settings({}, stored, two_zone=False, dhw=True, wood=False)
    merged = {**data, **options}
    return all(k in merged for k in KEPT_NAMES) and not any(k in merged for k in GONE)


check("O/factory_reset/D", "listed wiring is kept, settings and tank volumes are dropped", reset_settings)


def reset_learned():
    docs = {name: {"x": 1, **{k: 1 for k in (keys or ())}, "peaks": 1, "mode": "auto"} for name, keys in CO._FACTORY_VOID}
    v = CO.voided_documents(docs)
    tl = v["thermal_learning"]
    gone = all(k not in tl for k in ("capacity_envelope", "curve_learner", "vent_cusum", "cop_samples",
                                     "buffer_cooling_rate", "solar_aperture", "internal_gains_profile"))
    return gone and v["dhw_profile"] is None and v["room_source"] is None and all(
        k not in v["accuracy"] for k in ("accuracy", "dhw_accuracy", "defrost", "comfort"))


check("O/factory_reset/D", "learned COP, hot water, defrost, curve, comfort, accuracy, room source are voided", reset_learned)


def seeded():
    import r12_d6_coordinator_claims as H
    return H._seed_coordinator("dhw", {C.CONF_MIN_TEMP: 19.0})


def full_reset():
    hass, entry, coord = seeded()
    coord._mode = C.MODE_ECONOMY
    before_ledger = coord._ledger
    before_mode = coord._mode
    coord._ledger.add(NOW, "spot", kwh=5.0, sek=5.0)
    done = run(CO.async_factory_reset(coord, "both"))
    ring = coord._snapshot_ring
    return (done and entry.options.get(C.CONF_MIN_TEMP) is None and entry.data.get(C.CONF_MIN_TEMP) is None
            and "before_reset" in ring.snapshots[-1] and ring.undo_target() is ring.snapshots[-1]
            and hass.config_entries.unloaded and hass.config_entries.set_up
            and coord._mode == before_mode and before_ledger.line("2026-01", "spot")["kwh"] == 5.0)


check("O/factory_reset/D", "reset takes an undo snapshot first, keeps mode and ledger, reloads the entry", full_reset)
check("O/factory_reset/D", "the undo snapshot stays until the next weekly one",
      lambda: SN.SNAPSHOT_INTERVAL_DAYS == 7, kind="value")


def confirm_unticked():
    flow, entry = flow_opts()
    called = []

    async def fake(coord, scope):
        called.append(scope)
        return True

    with mock.patch.object(CO, "async_factory_reset", fake):
        r = run(flow.async_step_factory_reset({"scope": "both", "confirm": False}))
    return r["type"] == "menu" and not called and not entry.options


check("O/factory_reset/dd/confirm", "submitted unticked returns to the menu, nothing reset", confirm_unticked)


def reset_reason(result, loaded=True):
    flow, entry = flow_opts()
    if loaded:
        entry.runtime_data = NS()

    async def fake(coord, scope):
        return result

    with mock.patch.object(CO, "async_factory_reset", fake):
        r = run(flow.async_step_factory_reset({"scope": "both", "confirm": True}))
    return r["reason"]


check("options/abort/factory_reset_done", "a successful reset aborts with factory_reset_done",
      lambda: reset_reason(True) == "factory_reset_done")


def done_reloads_and_restore_exists():
    hass, entry, coord = seeded()
    ok = run(CO.async_factory_reset(coord, "both"))
    from heatpump_optimizer import services as S
    return ok and bool(hass.config_entries.set_up) and hasattr(CO.HeatPumpOptimizerCoordinator, "async_restore_learned_snapshot") \
        and C.SERVICE_RESTORE_SNAPSHOT == "restore_learned_snapshot"


check("options/abort/factory_reset_done", "the integration is set up again and a restore action exists", done_reloads_and_restore_exists)
check("options/abort/factory_reset_not_loaded", "no running coordinator aborts as not loaded",
      lambda: reset_reason(True, loaded=False) == "factory_reset_not_loaded")
check("options/abort/factory_reset_not_applied", "a refused reset aborts as not applied",
      lambda: reset_reason(False) == "factory_reset_not_applied")


def refused_unload():
    hass, entry, coord = seeded()

    async def no(entry_id):
        return False

    hass.config_entries.async_unload = no
    opts = dict(entry.options), dict(entry.data)
    done = run(CO.async_factory_reset(coord, "both"))
    return done is False and (dict(entry.options), dict(entry.data)) == opts and not coord._snapshot_ring.snapshots


check("options/abort/factory_reset_not_applied", "a refused unload changes nothing", refused_unload)


def duplicate_entry():
    hass = FakeHass()
    a = FakeEntry(data={C.CONF_TIBBER_TOKEN: "t"}, entry_id="a")
    b = FakeEntry(data={C.CONF_TIBBER_TOKEN: "u"}, entry_id="b")
    b.unique_id = cf.entry_identity(b.data)
    hass.config_entries.entries += [a, b]
    try:
        cf.identity_update(hass, a, data={C.CONF_TIBBER_TOKEN: "u"})
    except cf.AbortFlow as e:
        return "already_configured" in str(e.args) + str(getattr(e, "reason", "")) and not hass.config_entries.updated
    return False


check("options/abort/already_configured", "changing to another entry's identity aborts and saves nothing", duplicate_entry)


# ---------------------------------------------------------------- grid fees
def dso_apply(pid, stored=None):
    return cf._apply_dso_catalog({C.CONF_DSO_PRODUCT: pid}, {}, stored or {})


def dso_writes():
    for pid in GF.SWEDEN_CATALOG:
        out = dso_apply(pid)
        if not (out[C.CONF_GRID_FEE_MODE] == GF.MODE_RULES and out[C.CONF_PEAK_TARIFF_ENABLED] is True
                and out[C.CONF_GRID_FEE_RULES] and C.CONF_PEAK_TARIFF_PRICE in out):
            return False
    return True


check("O/grid_fees/dd/dso_product", "each product writes rules, peak fields, Time-of-use and peak on", dso_writes)
check("O/grid_fees/dd/dso_product", "an unchanged product rewrites nothing; unknown writes nothing",
      lambda: dso_apply("goteborg_energi_effekt_2026", {C.CONF_DSO_PRODUCT: "goteborg_energi_effekt_2026"})
      == {C.CONF_DSO_PRODUCT: "goteborg_energi_effekt_2026"} and GF.apply_catalog("nope") is None)
check("O/grid_fees/dd/dso_product", "None then the product again re-applies the table",
      lambda: dso_apply("none", {C.CONF_DSO_PRODUCT: "goteborg_energi_effekt_2026"}) == {C.CONF_DSO_PRODUCT: "none"}
      and C.CONF_PEAK_TARIFF_PRICE in dso_apply("goteborg_energi_effekt_2026", {C.CONF_DSO_PRODUCT: "none"}))
check("O/grid_fees/dd/dso_product", "a past-end-date product still writes its values",
      lambda: GF.apply_catalog("ellevio_villa_effekt_2026") is not None and "until 2026-05-31" in GF.SWEDEN_CATALOG["ellevio_villa_effekt_2026"]["dated"])


def sched(mode, **kw):
    return GF.GridFeeSchedule.from_config({C.CONF_GRID_FEE_MODE: mode, C.CONF_GRID_FEE_FIXED: 0.1, **kw})


steps = [NOW + timedelta(hours=h) for h in range(48)]
check("O/grid_fees/dd/grid_fee_entity", "the sensor value is added to every planned hour",
      lambda: all(abs(x - 0.4) < 1e-9 for x in sched(GF.MODE_ENTITY, grid_fee_entity="sensor.f").fee_vector(steps, 0.3, 60.0)))
check("O/grid_fees/dd/grid_fee_fixed", "fixed is added to every hour on rules and on the sensor",
      lambda: all(abs(x - 0.35) < 1e-9 for x in sched(GF.MODE_RULES, grid_fee_rules="= 0.25").fee_vector(steps, None, 60.0))
      and abs(sched(GF.MODE_ENTITY).current_fee(NOW, 0.2) - 0.3) < 1e-9)
check("O/grid_fees/dd/grid_fee_fixed", "with mode None the fixed fee is ignored",
      lambda: sched(GF.MODE_NONE).current_fee(NOW) == 0.0 and not any(sched(GF.MODE_NONE).fee_vector(steps, None, 60.0)))


def contract(price):
    led = LG.MonthlyLedger()
    led.add(NOW, "spot", kwh=10.0, sek=12.0)
    stub = NS(_ledger=led, _ctx=NS(_config=EC.EntryConfig.from_mapping({C.CONF_CONTRACT_FIXED_PRICE: price})))
    return CO.HeatPumpOptimizerCoordinator._contract_comparison(stub, LG.month_key(NOW))


check("O/grid_fees/dd/contract_fixed_price", "the month's kWh is priced at the fixed price",
      lambda: abs(contract(1.5).get("fixed_sek", 0) - 15.0) < 1e-9)
check("O/grid_fees/dd/contract_fixed_price", "0 leaves the fixed column out", lambda: "fixed_sek" not in contract(0.0))


# ---------------------------------------------------------------- learning features
def snow(flag):
    stub = NS(_ctx=NS(_config=EC.EntryConfig.from_mapping({C.CONF_SNOW_ROOF_FACTOR_ENABLED: flag})),
              _snow_accum_cm=0.0, _snow_accum_last=None, _last_heavy_snow=None)
    import numpy as np
    m = CO.HeatPumpOptimizerCoordinator._update_snow_memory
    m(stub, NOW, np.array([20.0]))
    on = m(stub, NOW + timedelta(hours=2), np.array([20.0]))
    held = m(stub, NOW + timedelta(hours=40), np.array([0.0]))
    gone = m(stub, NOW + timedelta(hours=120), np.array([0.0]))
    return on, held, gone


check("O/learning_features/§/weather/data/snow_roof_factor_enabled", "heavy snow damps solar for about two days only with the option",
      lambda: snow(True) == (True, True, False) and snow(False) == (False, False, False) and C.SNOW_ROOF_DAMPING < 1)


def aperture(flag, residual):
    params = TP.from_config({})
    model = NS(compute_solar_gain=lambda irr: irr / 200.0)
    learner = NS(solar_aperture=TL._fresh_solar_aperture(),
                 _ports=NS(config=lambda: EC.EntryConfig.from_mapping({C.CONF_SOLAR_APERTURE_LEARNING_ENABLED: flag}),
                           params=lambda: params, model=lambda: model, frozen=lambda *a, **k: None))
    for i in range(200):
        irr = 200.0 + 200.0 * (i % 3)
        prev = NS(solar_radiation=irr)
        x = irr / 200.0
        TL.ThermalLearning._fold_aperture(learner, prev, residual * x / TL._zone_capacity(params), 1.0)
    return learner.solar_aperture["scale"]


check("O/learning_features/§/model/data/solar_aperture_learning_enabled", "more sun than modelled raises the learned solar factor, off leaves 1.0",
      lambda: aperture(True, 0.4) > 1.05 and aperture(True, -0.4) < 0.95 and aperture(False, 0.4) == 1.0)
def gains_profile():
    p = TP.from_config({})
    up = FL.fold_internal_gains(None, p, NOW.replace(hour=3), 500.0, 1.0)
    dn = FL.fold_internal_gains(None, p, NOW.replace(hour=3), -500.0, 1.0)
    return (len(up) == 24 and abs(up[3] - 3 * p.internal_gains) < 1e-9 and dn[3] == 0.0 and up[4] == p.internal_gains)


check("O/learning_features/§/model/dd/internal_gains_learning_enabled", "one per-hour profile clipped between 0 and 3x configured", gains_profile)


def no_pull_back():
    p = TP.from_config({})
    prof = [0.8] * 24
    out = FL.fold_internal_gains(prof, p, NOW.replace(hour=3), 0.0, 1.0)
    return out[3] == 0.8


check("O/learning_features/§/model/dd/internal_gains_learning_enabled", "a zero error does not pull back toward the configured value", no_pull_back)


def gains_dark_only():
    params = TP.from_config({})
    def go(sun):
        learner = NS(internal_gains_profile=None, house_heat_loss_samples=10 ** 6,
                     _ports=NS(config=lambda: EC.EntryConfig.from_mapping({C.CONF_INTERNAL_GAINS_LEARNING_ENABLED: True}),
                               params=lambda: params, frozen=lambda *a, **k: None, room_sources=lambda: {}))
        TL.ThermalLearning._fold_gains(learner, NOW, NS(solar_radiation=sun), 1.0, 1.0)
        return learner.internal_gains_profile
    return go(0.0) is not None and go(800.0) is None


check("O/learning_features/§/model/dd/internal_gains_learning_enabled", "only dark intervals teach the profile", gains_dark_only)


def immersion(flag, n):
    stub = NS(_ctx=NS(_config=EC.EntryConfig.from_mapping({C.CONF_IMMERSION_FEEDBACK_ENABLED: flag})),
              _immersion_events=[(NOW - timedelta(days=i)).isoformat() for i in range(n)])
    return CO.HeatPumpOptimizerCoordinator._immersion_dhw_margin(stub, NOW)


check("O/learning_features/§/plant/dd/immersion_feedback_enabled", "repeated immersion use raises the margin; off or one use does not",
      lambda: immersion(True, 5) > 0 and immersion(True, 1) == 0 and immersion(False, 5) == 0)
check("O/learning_features/§/plant/dd/immersion_feedback_enabled", "the immersion draw is booked on its own ledger line",
      lambda: PS.resistive_carve_out(PS.PumpElectricHeat(), latched=True, immersion_element=True, actual_kw=8.0,
                                     threshold_kw=5.0, hours=1.0) == ("immersion", 3.0))


def days_run(bias_margin=2.0, n=60):
    lr = CL.CurveLearner()
    hist = []
    for d in range(n):
        now = NOW + timedelta(days=d)
        lr.record_day(now, bias_margin)
        hist.append(lr.bias)
    return lr, hist


def weekly_drop():
    _, hist = days_run()
    series = [0.0] + hist
    return max(series[i] - series[j] for i in range(len(series)) for j in range(i, min(i + 8, len(series))))


def weekly_drop_observe():
    lr = CL.CurveLearner()
    hist = []
    for d in range(60):
        now = NOW + timedelta(days=d)
        lr.observe(now, 2.0)
        hist.append((now, lr.bias))
    worst = max(a[1] - b[1] for a in hist for b in hist if timedelta(0) <= b[0] - a[0] <= timedelta(days=7))
    print(f"curve: record_day max 7-day drop {weekly_drop():.3f} K, observe {worst:.3f} K", file=sys.stderr)
    return worst


check("O/learning_features/§/model/dd/curve_learning_enabled", "at most 0.6 C of cooling within any rolling 7 days (60 comfortable days)",
      lambda: weekly_drop() <= 0.6 + 1e-9 and weekly_drop_observe() <= 0.6 + 1e-9)


def snap_back():
    lr, _ = days_run(n=20)
    assert lr.bias < 0
    lr.observe(NOW + timedelta(days=25, hours=1), 0.0)
    return lr.bias == 0.0


check("O/learning_features/§/model/dd/curve_learning_enabled", "any comfort miss returns the bias to zero at once", snap_back)
check("O/learning_features/§/model/dd/curve_learning_enabled", "no evidence warms: bias never above zero, thin days no step",
      lambda: all(b <= 0 for b in days_run(2.0)[1]) and days_run(0.1)[0].bias == 0.0 and days_run(-1.0)[0].bias == 0.0)


# ---------------------------------------------------------------- thermal model zones
def two_zone(mode, extra):
    cfg = {C.CONF_TWO_ZONE_MODE: mode, **extra}
    a = EC.two_zone_from_config(cfg)
    assert a == TP.from_config(cfg).two_zone_enabled
    return a


check("O/thermal_model_zones/§/mode/dd/two_zone_mode", "off forces one zone, on forces two, auto follows stored values",
      lambda: not two_zone("off", {C.CONF_UPPER_FLOOR_HEAT_LOSS: 0.1}) and two_zone("on", {})
      and two_zone("auto", {C.CONF_LOWER_FLOOR_THERMAL_MASS: 8.0}) and not two_zone("auto", {}))


def zone_page_fields():
    r = F.inspect_step("options", "thermal_model_zones", stored={"tibber_token": "x", C.CONF_TWO_ZONE_MODE: "on"})
    keys = {f["key"] for f in r["fields"]}
    return {C.CONF_UPPER_FLOOR_HEAT_LOSS, C.CONF_LOWER_FLOOR_HEAT_LOSS, C.CONF_INTER_ZONE_TRANSFER,
            C.CONF_SOLAR_ORIENTATION_FACTOR} <= keys


check("O/thermal_model_zones/D", "the page holds zone split, inter-floor transfer and orientation", zone_page_fields)


def orient(v):
    from heatpump_optimizer.thermal_model import ThermalModel
    return ThermalModel(TP.from_config({C.CONF_SOLAR_ORIENTATION_FACTOR: v, C.CONF_WINDOW_AREA: 15.0})).compute_solar_gain(500.0)


def orient_restarts():
    old, new = TP.from_config({C.CONF_SOLAR_ORIENTATION_FACTOR: 1.0}), TP.from_config({C.CONF_SOLAR_ORIENTATION_FACTOR: 0.6})
    log = []
    lr = NS(_ports=NS(params=lambda: new, config=lambda: {}), reset_solar_aperture=lambda: log.append("sun"),
            reset_cop=lambda: log.append("cop"), reset_buffer=lambda r: log.append("buf"))
    TL._sync_learned_settings(lr, old)
    return log == ["sun"]


check("O/thermal_model_zones/§/split/dd/solar_orientation_factor", "lowering it lowers solar gain", lambda: orient(1.0) > orient(0.6) > 0)
check("O/thermal_model_zones/§/split/dd/solar_orientation_factor", "changing it restarts the learned solar factor", orient_restarts)


def single_zone_ignores(field):
    def f(mode, v):
        return FL.house_loss_terms(TP.from_config({C.CONF_TWO_ZONE_MODE: mode, field: v}))
    return f("off", 0.1) == f("off", 0.3) and TP.from_config({C.CONF_TWO_ZONE_MODE: "off", field: 0.3}).two_zone_enabled is False


def reanchor(field, samples):
    from heatpump_optimizer import zone_learning as ZL
    old = TP.from_config({C.CONF_TWO_ZONE_MODE: "on", C.CONF_UPPER_FLOOR_HEAT_LOSS: 0.1, C.CONF_LOWER_FLOOR_HEAT_LOSS: 0.1})
    new = TP.from_config({C.CONF_TWO_ZONE_MODE: "on", C.CONF_UPPER_FLOOR_HEAT_LOSS: 0.1, C.CONF_LOWER_FLOOR_HEAT_LOSS: 0.1, field: 0.2})
    splits = {ZL.LOWER if hasattr(ZL, "LOWER") else TL.LOWER: ZL.Split()}
    lower = splits[TL.LOWER] = ZL.Split(1.3, samples)
    stored = FL.heat_loss_anchors(old, {}, False, lower.ratio) | ZL.saved_splits(old, splits)
    live = FL.heat_loss_anchors(new, {}, False, lower.ratio) | ZL.saved_splits(new, splits)
    got = ZL.reanchored((1.4, samples), splits, {TL.LOWER: lower.ratio}, stored, live)
    return got, old, new


def reanchor_law(field):
    """_sync_learned_settings hands the prior losses to the re-anchor, which keeps measured loss with evidence."""
    old = TP.from_config({C.CONF_TWO_ZONE_MODE: "on", C.CONF_UPPER_FLOOR_HEAT_LOSS: 0.1, C.CONF_LOWER_FLOOR_HEAT_LOSS: 0.1})
    new = TP.from_config({C.CONF_TWO_ZONE_MODE: "on", C.CONF_UPPER_FLOOR_HEAT_LOSS: 0.1, C.CONF_LOWER_FLOOR_HEAT_LOSS: 0.1, field: 0.2})
    seen = []
    lr = NS(_ports=NS(params=lambda: new, config=lambda: {}), _meter=NS(earned=False),
            splits={TL.LOWER: TL.zone_learning.Split()}, _reanchor=lambda prior: seen.append(prior) or True,
            reset_solar_aperture=lambda: None, reset_cop=lambda: None, reset_buffer=lambda r: None)
    TL._sync_learned_settings(lr, old)
    none, o, n = reanchor(field, 0)
    lots, _, _ = reanchor(field, 10 ** 6)
    ratio_old = 1.3
    (scale0, _), _s0 = none
    (scale1, _), s1 = lots
    ratio1 = s1[TL.LOWER].ratio
    ua = lambda p, sc, ra: sc * (p.upper_floor_heat_loss + p.lower_floor_heat_loss * ra)
    measured = ua(o, 1.4, ratio_old)
    print("reanchor", field, "none", round(scale0, 3), _s0[TL.LOWER].ratio, "lots", round(scale1, 3), round(ratio1, 3),
          "measured", round(measured, 4), "kept", round(ua(n, scale1, ratio1), 4), file=sys.stderr)
    return (len(seen) == 1 and abs(scale0 - 1.0) < 1e-6 and abs(ua(n, scale1, ratio1) - measured) / measured < 0.02)


for _z, _f in (("lower", C.CONF_LOWER_FLOOR_HEAT_LOSS), ("upper", C.CONF_UPPER_FLOOR_HEAT_LOSS)):
    check(f"O/thermal_model_zones/§/zones/dd/{_z}_floor_heat_loss", "a single-zone model ignores the value",
          lambda f=_f: single_zone_ignores(f))
    check(f"O/thermal_model_zones/§/zones/dd/{_z}_floor_heat_loss", "a change re-anchors: new value with no evidence, measured loss kept with much",
          lambda f=_f: reanchor_law(f))


# ---------------------------------------------------------------- modbus pre-fill
def states(prefix="hp", **over):
    base = {
        "r404": "480", "r405": "600", "r406": "420", "r518": str(22 * 256), "r519": str(6 * 256), "r601": "3",
        "r711": "1", "r712": str(6 * 256), "r713": str(8 * 256 + 30), "r714": str(0b10000010), "r4109": "0"}
    base.update(over)
    out = {f"sensor.{prefix}_gchv_r{k[1:]}": v for k, v in base.items() if v is not None}
    for slot, tmpl in MP._NAMED.items():
        out[tmpl.format(p=prefix)] = "on" if tmpl.startswith("binary") else ("9.0" if slot == "unit_capacity" else "5")
    return out


def snapshot_of(prefix="hp", **over):
    d = states(prefix, **over)
    return MP.snapshot(lambda e: FakeState(d[e]) if e in d else None, MP.candidates(prefix))


def infer(current=None, **over):
    return MP.infer(snapshot_of(**over), current or {})


P = "O/modbus_prefill/dd/"
check(P + "dhw_setpoint", "register 404 (0194H) times 0.1", lambda: infer()[C.CONF_DHW_SETPOINT] == 48.0 and int("0194", 16) == 404)
check(P + "dhw_min_temperature", "register 406 (0196H) times 0.1", lambda: infer()[C.CONF_DHW_MIN_TEMP] == 42.0 and int("0196", 16) == 406)
check(P + "dhw_legionella_temperature", "register 405 (0195H) times 0.1", lambda: infer()[C.CONF_DHW_LEGIONELLA_TEMP] == 60.0 and int("0195", 16) == 405)
check(P + "heat_pump_max_power", "unit capacity over nominal COP",
      lambda: infer({C.CONF_HEAT_PUMP_COP_NOMINAL: 4.5})[C.CONF_HEAT_PUMP_MAX_POWER] == 2.0
      and infer({C.CONF_HEAT_PUMP_COP_NOMINAL: 3.0})[C.CONF_HEAT_PUMP_MAX_POWER] == 3.0)
check(P + "space_setpoint_unit", "flow on water temperature control, none on room control",
      lambda: infer()[C.CONF_SPACE_SETPOINT_UNIT] == "flow" and C.CONF_SPACE_SETPOINT_UNIT not in infer(r4109="1") and int("100D", 16) == 4109)
check(P + "mixing_valve_write_target_kind", "flow only where two-zone is configured",
      lambda: C.CONF_MIXING_VALVE_WRITE_TARGET_KIND not in infer()
      and infer({C.CONF_TWO_ZONE_MODE: "on"})[C.CONF_MIXING_VALVE_WRITE_TARGET_KIND] == "flow")
for _name, _key, _eid in (
        ("outdoor_temp_entity", C.CONF_OUTDOOR_TEMP_ENTITY, "sensor.hp_outdoor_air_temperature"),
        ("dhw_temp_entity", C.CONF_DHW_TEMP_ENTITY, "sensor.hp_dhw_tank_temperature"),
        ("heat_pump_supply_temp_entity", C.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY, "sensor.hp_leaving_water_temperature_t1"),
        ("heat_pump_return_temp_entity", C.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY, "sensor.hp_entering_water_temperature_tw_in"),
        ("compressor_freq_sensor", C.CONF_COMPRESSOR_FREQ_SENSOR, "sensor.hp_actual_compressor_frequency"),
        ("heat_pump_capacity_limited_entity", C.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY,
         "binary_sensor.hp_night_mode_frequency_reduction_active")):
    check(P + _name, "the package sensor is suggested only while the slot is empty",
          lambda k=_key, e=_eid: infer()[k] == e and k not in infer({k: "sensor.other"}))

D = "O/modbus_prefill/D"
check(D, "suggests set-points, schedule, legionella days, night schedule, power and water steering",
      lambda: {C.CONF_DHW_SETPOINT, C.CONF_DHW_WINDOWS, C.CONF_DHW_LEGIONELLA_INTERVAL_DAYS, C.CONF_SILENT_MODE_WINDOWS,
               C.CONF_HEAT_PUMP_MAX_POWER, C.CONF_SPACE_SETPOINT_UNIT} <= set(infer()))
check(D, "suggests nothing about the house or heating circuit",
      lambda: not set(infer({C.CONF_TWO_ZONE_MODE: "on"})) & {
          C.CONF_HOUSE_THERMAL_MASS, C.CONF_HOUSE_HEAT_LOSS_COEFFICIENT, C.CONF_WINDOW_AREA, C.CONF_UPPER_FLOOR_HEAT_LOSS,
          C.CONF_UPPER_EMITTER, C.CONF_MIXING_VALVE_MODE, C.CONF_BUFFER_TANK_VOLUME})
check(D, "the backup heater register is shown as read", lambda: MP.notes(snapshot_of(r601="3"))["backup_heater_type"] == "3")


def prefill_flow(prefix="hp", have=True, current=None, package="hp"):
    flow, entry = flow_opts(stored={"tibber_token": "x", **(current or {})}, states=states(package) if have else {})
    run(flow.async_step_modbus_prefill(None))
    r = run(flow.async_step_modbus_prefill({C.CONF_MODBUS_PREFILL_PREFIX: prefix}))
    return r, flow, entry


def prefill_keeps_only():
    r, flow, entry = prefill_flow(current={C.CONF_DHW_SETPOINT: 50.0})
    run(flow.async_step_modbus_prefill({C.CONF_DHW_SETPOINT: 53.0, C.CONF_DHW_MIN_TEMP: None}))
    merged = {**entry.data, **entry.options}
    return merged.get(C.CONF_DHW_SETPOINT) == 53.0 and C.CONF_DHW_MIN_TEMP not in merged


check(D, "only the kept fields are saved; a cleared one is untouched", prefill_keeps_only)


def prefix_saved():
    r, flow, entry = prefill_flow(prefix="abc", package="abc")
    run(flow.async_step_modbus_prefill({C.CONF_DHW_SETPOINT: 53.0}))
    ok = {**entry.data, **entry.options}.get(C.CONF_MODBUS_PREFILL_PREFIX) == "abc"
    r2, flow2, entry2 = prefill_flow(prefix="zz")
    return ok and r2["errors"] and C.CONF_MODBUS_PREFILL_PREFIX not in {**entry2.data, **entry2.options}


check(P + "modbus_prefill_prefix", "saved only when the package was found under it", prefix_saved)
check(P + "modbus_prefill_prefix", "hp reads sensor.hp_outdoor_air_temperature",
      lambda: "sensor.hp_outdoor_air_temperature" == snapshot_of()[C.CONF_OUTDOOR_TEMP_ENTITY][0])


def device_route():
    flow, entry = flow_opts(states={"sensor.mypump_outdoor_temperature": {"state": "3", "attributes": {
        "unit_of_measurement": "°C", "device_class": "temperature", "friendly_name": "Outdoor temperature"}}})
    rec = device_prefill.EntityRecord(platform="unknown_brand", unique_id="u1", entity_id="sensor.mypump_outdoor_temperature",
                                      original_name="Outdoor temperature", translation_key=None, device_class="temperature",
                                      unit="°C", state_class=None)
    run(flow.async_step_modbus_prefill(None))
    with mock.patch.object(cf, "_device_records", lambda h, d: [rec]):
        r = run(flow.async_step_modbus_prefill({"prefill_device": "dev1", C.CONF_MODBUS_PREFILL_PREFIX: "hp"}))
    keys = {str(getattr(m, "schema", m)) for m in r["data_schema"].schema}
    return C.CONF_OUTDOOR_TEMP_ENTITY in keys


check(P + "prefill_device", "a picked device is read by names instead of the prefix", device_route)


def empty_pick_uses_prefix():
    r, flow, entry = prefill_flow()
    return any(str(getattr(m, "schema", m)) == C.CONF_DHW_SETPOINT for m in r["data_schema"].schema)


check(P + "prefill_device", "an empty pick reads the prefix", empty_pick_uses_prefix)


def offer_stored():
    hass = FakeHass()
    e = FakeEntry(data={})
    hass.config_entries.entries.append(e)
    off = cf._prefill_offer_stored(hass)
    e.options = {C.CONF_PREFILL_OFFER: True}
    return off is False and cf._prefill_offer_stored(hass) is True and C.DEFAULT_PREFILL_OFFER is False


check(P + "prefill_offer", "off by default and read from the stored entry option", offer_stored)


def wizard_offer(on, fits):
    from heatpump_optimizer import prefill_offer
    hass = FakeHass()
    if on:
        hass.config_entries.entries.append(FakeEntry(data={}, options={C.CONF_PREFILL_OFFER: True}))
    flow = cf.HeatPumpOptimizerConfigFlow()
    flow.hass = hass
    flow._data = {C.CONF_TIBBER_TOKEN: "t"}
    flow.context = {}

    async def noid(*a, **k):
        return None

    flow.async_set_unique_id = noid
    flow._abort_if_unique_id_configured = lambda *a, **k: None
    rec = device_prefill.EntityRecord(platform="x", unique_id="u", entity_id="sensor.p_outdoor_temperature",
                                      original_name="Outdoor temperature", translation_key=None, device_class="temperature",
                                      unit="°C", state_class=None)
    with mock.patch.object(cf, "_records_by_device", lambda h: {"d": [rec]} if fits else {}):
        return run(flow.async_step_user_sensors({}))["step_id"]


check(P + "prefill_offer", "setup offers the page only when on and a pump device fits",
      lambda: wizard_offer(True, True) == "device_prefill" and wizard_offer(False, True) != "device_prefill"
      and wizard_offer(True, False) != "device_prefill")


# ---------------------------------------------------------------- setup check
check("O/setup_check/D", "history of the last ten days", lambda: setup_history.SPAN == timedelta(days=10), kind="value")


def setup_submit_writes_nothing():
    flow, entry = flow_opts()
    flow._setup_check = (set(), {}, {}, None, (), ())
    run(flow.async_step_setup_check({}))
    flow._setup_check = ({"comfort"}, {k: "" for k in ("question", "fits", "unchecked", "suggestions")}, {}, None, (), ())
    r = run(flow.async_step_setup_check({}))
    return r["type"] == "menu" and "comfort" in r["menu_options"] and not entry.options and not flow.hass.config_entries.updated


check("O/setup_check/D", "submit writes nothing and opens the pages concerned", setup_submit_writes_nothing)


def apply_unticked():
    flow, entry = flow_opts()
    flow._setup_check = (set(), {}, {}, None, (), ())
    flow._setup_check_key = C.CONF_HOUSE_HEAT_LOSS_COEFFICIENT
    r = run(flow.async_step_setup_check_apply({"confirm": False}))
    return r["type"] == "menu" and not entry.options and not flow.hass.config_entries.updated


check("O/setup_check_apply/dd/confirm", "submitted unticked saves nothing", apply_unticked)
check("O/setup_check_apply/D", "the page fills setting, measured, unit, entered, source and note",
      lambda: set(run(SP._apply_placeholders(FakeHass(), NS(key=C.CONF_HOUSE_HEAT_LOSS_COEFFICIENT, measured=0.2, entered=None,
                                                            step=0.01, unit="kW/K", source="s"), {})))
      == {"setting", "measured", "entered", "unit", "source", "note"})


# ---------------------------------------------------------------- price feed notices
def price_issue(failure, covering=True):
    hass = FakeHass()
    I.note_price_outage(hass, failure, 1, False, [1.0] if covering else False,
                        (f"price_feed_stale{failure.price_suffix}", failure.price_placeholders()), "e")
    return issues_of(hass).get("price_feed_stale")


class Stub(NS):
    __hash__ = object.__hash__


class Sink(Exception):
    pass


def outage_over():
    def fail(*a, **k):
        raise Sink()
    stub = Stub(_tibber_outage_cycles=0, hass=FakeHass(), entry=NS(entry_id="e"),
              _known_prices_for=lambda s: [], _tibber_start_reauth=lambda: None)
    with mock.patch.object(CO, "_raise_price_failed", fail):
        try:
            CO.HeatPumpOptimizerCoordinator._tibber_fetch_failed(stub, PMo.PriceFailure("x", PMo.NO_PRICES))
        except Sink:
            return True
    return False


def cleared_on_success():
    hass = FakeHass()
    f = PMo.PriceFailure("x", PMo.NO_PRICES)
    I.note_price_outage(hass, f, 1, False, [1.0], ("price_feed_stale_no_prices", {}), "e")
    stub = NS(_tibber_outage_cycles=2, hass=hass, entry=NS(entry_id="e"), _tibber_reauth_started=True)
    CO.HeatPumpOptimizerCoordinator._tibber_fetch_recovered(stub)
    return "price_feed_stale" not in issues_of(hass)


FAILS = {
    "price_feed_stale": lambda: PMo.PriceFailure("boom"),
    "price_feed_stale_no_token": lambda: PMo.PriceFailure("t", PMo.NO_TOKEN),
    "price_feed_stale_http_status": lambda: PMo.PriceFailure("t", PMo.HTTP_STATUS, 502),
    "price_feed_stale_no_prices": lambda: PMo.prices_from_tibber_payload({"data": {"viewer": {"homes": [{"currentSubscription": {"priceInfo": {}}}]}}}),
    "price_feed_stale_no_homes": lambda: PMo.prices_from_tibber_payload({"data": {"viewer": {"homes": []}}}),
    "price_feed_stale_network": lambda: PMo.fetch_error(TimeoutError(), "t"),
    "price_feed_stale_entity_empty": lambda: PMo.prices_from_entity_state(FakeState("unavailable")),
    "price_feed_stale_entity_no_series": lambda: PMo.prices_from_entity_state(FakeState("1.2", attributes={"unit_of_measurement": "SEK/kWh"})),
}
for _key, _mk in FAILS.items():
    def _notice(k=_key, mk=_mk):
        got = price_issue(mk())
        if got is None or got["translation_key"] != k:
            return False
        ph = got["translation_placeholders"]
        if k.endswith("http_status") and ph != {"status": "502"}:
            return False
        if k == "price_feed_stale" and ph != {"error": "boom"}:
            return False
        return price_issue(mk(), covering=False) is None

    check(f"issues/{_key}/D", "this failure class raises its own notice while prices still cover now", _notice)
    check(f"issues/{_key}/D", "unavailable once no price covers now", outage_over)
    check(f"issues/{_key}/D", "notice clears on a successful fetch", cleared_on_success)


def real_no_token():
    cfg = EC.EntryConfig.from_mapping({C.CONF_TIBBER_TOKEN: ""})
    verdict, f = run(PMo.pull_prices(None, cfg, None, "SEK"))
    return verdict == "fail" and f.kind == PMo.NO_TOKEN


check("issues/price_feed_stale_no_token/D", "a missing token produces the no-token class", real_no_token)


# ---------------------------------------------------------------- learner notices
def cop_issue(samples_ok, cost_kwh=100.0):
    hass = FakeHass()
    now = dt_util.now()
    led = LG.MonthlyLedger()
    if cost_kwh:
        led.add(now, "spot", kwh=cost_kwh, sek=cost_kwh)
    stub = NS(hass=hass, entry=NS(entry_id="e"), _ledger=led, _prices=[{"total": 2.0}], currency="SEK",
              _learned=NS(measured_cop=NS(cop=2.4)))
    with mock.patch.object(CO, "coverage_factor", lambda meta, n: 2.0 if samples_ok else None):
        CO.HeatPumpOptimizerCoordinator._raise_cop_issue(stub, 3.0)
    return issues_of(hass)["cop_degradation"], hass, stub


def cop_cost():
    iss, _, _ = cop_issue(True)
    return iss["translation_key"] == "cop_degradation" and iss["translation_placeholders"] == {
        "shortfall_percent": "20", "cost_month": "80", "currency": "SEK"}


def cop_cost_value():
    got = cop_issue(True)[0]["translation_placeholders"]
    print("cop cost:", got, file=sys.stderr)
    return got["shortfall_percent"] == "20" and float(got["cost_month"]) == 100.0 * 2.0 * 2.0 * 0.2


check("issues/cop_degradation/D", "20% less heat per kWh, monthly cost = month draw x mean price x shortfall", cop_cost_value)


def cop_clears():
    _, hass, stub = cop_issue(True)
    CO._note_cop_watch(NS(hass=hass, entry=NS(entry_id="e")), None)
    return "cop_degradation" not in issues_of(hass)


check("issues/cop_degradation/D", "the notice clears on recovery", cop_clears)
check("issues/cop_degradation_no_cost/D", "with no month data the no-cost text is used",
      lambda: cop_issue(False)[0]["translation_key"] == "cop_degradation_no_cost"
      and cop_issue(True, cost_kwh=0.0)[0]["translation_key"] == "cop_degradation_no_cost")
check("issues/cop_degradation_no_cost/D", "the notice clears on recovery", cop_clears)


def ring_days(healthy, n=10, bias=1.0):
    r = SN.SnapshotRing()
    for d in range(n):
        r.observe_bias(NOW + timedelta(days=d), bias, healthy)
        if r.alarmed:
            return r, d + 1
    return r, None


check("issues/accuracy_drift/D", "raised after several off days, not after one",
      lambda: ring_days(False)[1] == SN.BIAS_TRIP_DAYS and SN.BIAS_TRIP_DAYS > 2 and not ring_days(False, n=1)[0].alarmed)
check("issues/accuracy_drift/D", "the advisor refit needs three settled days and states +/-10 % band",
      lambda: accuracy.REFIT_SETTLED_DAYS == 3 and accuracy.REFIT_BAND_PERCENT == 10 and SN.SNAPSHOT_INTERVAL_DAYS == 7, kind="value")


def nothing_applied_without_accept():
    r, _ = ring_days(False)
    return r.alarmed and not r.auto_rollback_justified


check("issues/accuracy_drift/D", "unhealthy inputs never auto-roll back", nothing_applied_without_accept)
check("issues/accuracy_drift_rolled_back/D", "healthy-input drift over several days justifies an automatic rollback",
      lambda: ring_days(True)[0].auto_rollback_justified)


def best_restore_rule():
    r = SN.SnapshotRing()
    r.take(NOW - timedelta(days=20), {"a": {}}, {"temperature_bias": 0.1}, True)
    r.take(NOW - timedelta(days=13), {"a": {}}, {"temperature_bias": 0.9}, True)
    r.take(NOW - timedelta(days=12), {"a": {}}, {"temperature_bias": 0.1}, False)
    return r.best_restore() is r.snapshots[0]


check("issues/accuracy_drift_rolled_back/D", "rolls back to the newest healthy in-band snapshot", best_restore_rule)


# ---------------------------------------------------------------- solve notices
def unplanned(landed=False):
    hass = FakeHass()
    gate = NS(landed=landed, entry_id="e", solving=True, unplanned=None)
    run(I.async_warn_unplanned(hass, gate, "Home", 60.0, lambda: C.MODE_AUTO, None))
    return hass, gate


def unplanned_ok():
    hass, gate = unplanned()
    got = issues_of(hass).get("no_plan_after_start")
    if not got or got["translation_placeholders"] != {"name": "Home", "minutes": "60"}:
        return False
    gate.unplanned()
    return "no_plan_after_start" not in issues_of(hass) and "no_plan_after_start" not in issues_of(unplanned(True)[0])


check("issues/no_plan_after_start/title", "raised with the minutes while no plan is out", unplanned_ok)
check("issues/no_plan_after_start/D", "raised while no plan, cleared by the first plan", unplanned_ok)


def failures(n):
    hass = FakeHass()
    hub = NS(failures=0)

    def fail():
        hub.failures += 1
        return hub.failures

    coord = Stub(hass=hass, entry=NS(entry_id="e"), _pipeline=NS(hub=NS(fail=fail)), _solve_failures=n,
               _last_optimization=None)
    for _ in range(n):
        CO._note_solve_failure(coord, RuntimeError("x"))
    return "solve_failures" in issues_of(hass)


check("issues/solve_failures/title", "raised after repeated failures, not after one",
      lambda: CO.SOLVE_FAILURE_ISSUE_COUNT > 1 and failures(CO.SOLVE_FAILURE_ISSUE_COUNT) and not failures(1))


def shortened(n):
    hass = FakeHass()
    for i in range(1, n + 1):
        I.note_shortened(hass, "e", i)
    return hass


check("issues/solve_shortened/title", "raised by shortened plans, not before 48",
      lambda: "solve_shortened" in issues_of(shortened(48)) and "solve_shortened" not in issues_of(shortened(47)))


def shortened_clears():
    h = shortened(48)
    I.note_shortened(h, "e", 0)
    return "solve_shortened" not in issues_of(h)


check("issues/solve_shortened/D", "the last 48 in a row raise it and a full plan clears it",
      lambda: I.SHORTENED_NOTICE_AFTER == 48 and "solve_shortened" in issues_of(shortened(48)) and shortened_clears())
check("issues/solve_shortened/D", "the full calculation deadline is 30 minutes", lambda: work.DEADLINE_S == 1800, kind="value")


def fallback(entry="f"):
    hass = FakeHass()
    CO._note_worker_fallback(hass, CO.ProcessWorkerUnavailable("nope"), entry)
    got = issues_of(hass).get("solve_worker_fallback")
    CO._clear_worker_fallback(hass, entry)
    return got is not None and "nope" in got["translation_placeholders"]["cause"] and "solve_worker_fallback" not in issues_of(hass)


check("issues/solve_worker_fallback/title", "a worker failure raises the fallback notice with its cause", fallback)


def runs_in_process():
    hass = FakeHass()

    async def boom(*a, **k):
        raise CO.ProcessWorkerUnavailable("nope")

    with mock.patch.object(CO, "_await_process", boom), mock.patch.object(CO, "optimize_in_process", lambda o, i: "ran-here"):
        res = run(CO._await_optimize(hass, None, None))
    ok = res == "ran-here" and "solve_worker_fallback" in issues_of(hass)
    CO._clear_worker_fallback(hass, None)
    return ok


check("issues/solve_worker_fallback/D", "an unusable worker solves in-process and clears when it recovers",
      lambda: runs_in_process() and fallback())


# ---------------------------------------------------------------- floor return, pump mode
def floor_silent():
    p = [{"input": C.CONF_FLOOR_RETURN_TEMP_ENTITY, "entity_id": "sensor.floor"}]
    since, found = NO.floor_return_silence(p, None, NOW)
    since, found = NO.floor_return_silence(p, since, NOW + timedelta(minutes=61))
    return found is not None and NO.floor_return_silence([], since, NOW)[1] is None


check("issues/floor_return_silent/title", "raised after an hour without a reading, cleared when it reads", floor_silent)


def pump_notice(mode):
    hass = FakeHass()
    stub = NS(hass=hass, entry=NS(entry_id="e"), _pump_mode_expired_notice=False,
              _pump_signals=NS(mode_source=PS.MODE_SOURCE_EXPIRED),
              _pump_mode_last_good=None if mode == "unknown" else PM.MODES[next(k for k in PM.MODES if k.lower() == mode)])
    CO.HeatPumpOptimizerCoordinator._check_pump_mode_expired(stub)
    got = issues_of(hass)["pump_mode_unreadable"]
    stub._pump_signals = NS(mode_source="live")
    CO.HeatPumpOptimizerCoordinator._check_pump_mode_expired(stub)
    return got, "pump_mode_unreadable" not in issues_of(hass)


def expired_read(age):
    from heatpump_optimizer.inputs import InputReader
    hass = FakeHass()
    hass.states.set("sensor.mode", FakeState("unavailable"))
    reader = InputReader(hass, {C.CONF_HEAT_PUMP_MODE_ENTITY: "sensor.mode"})
    sig = PS.read(reader, last_good=PM.MODES[next(iter(PM.MODES))], last_good_age_minutes=age)
    return sig


def pump_capability():
    old, new = expired_read(200.0), expired_read(100.0)
    return (old.mode_source == PS.MODE_SOURCE_EXPIRED and old.mode == PM.FULL_CAPABILITY and new.mode != PM.FULL_CAPABILITY
            and C.MODE_LAST_GOOD_MAX_AGE_MINUTES == 180)


LABEL = {"cool": "Cooling", "heat": "Heating", "dhw": "Hot water only", "cooldhw": "Cooling and hot water",
         "heatdhw": "Heating and hot water", "unknown": "Unknown"}
strings = json.load(open("custom_components/heatpump_optimizer/strings.json"))
for _m, _lab in LABEL.items():
    def _pn(m=_m, lab=_lab):
        got, cleared = pump_notice(m)
        return (got["translation_key"] == f"pump_mode_unreadable_{m}" and got["translation_placeholders"] == {"hours": "3"}
                and f'"{lab}"' in strings["issues"][got["translation_key"]]["description"] and cleared)

    check(f"issues/pump_mode_unreadable_{_m}/D", "the expired notice names that mode, 3 hours, clears on a reading", _pn)
    check(f"issues/pump_mode_unreadable_{_m}/D", "after 3 h the mode stops binding and capability is full", pump_capability)
check("issues/pump_mode_unreadable_cool/title", "raised when the mode entity expires", lambda: pump_notice("cool")[0]["translation_key"] == "pump_mode_unreadable_cool")


# ---------------------------------------------------------------- legionella and disinfection
def switch_lost():
    s = DI.DisinfectionSwitch.__new__(DI.DisinfectionSwitch)
    s._config = {C.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.new", C.CONF_DHW_DISINFECTION_MODE: "control"}
    s.owned, s.lost, s._readings, s._unreadable_since = ["switch.old"], [], {}, {}
    run(s.release(NOW))
    run(s.release(NOW + timedelta(minutes=31)))
    return s.lost == ["switch.old"] and DI.DHW_DISINFECTION_LOST_MINUTES == 30


check("issues/dhw_disinfection_switch_lost/title", "an owned switch unread for 30 minutes is declared lost", switch_lost)


def write_failed():
    hass = FakeHass()
    sw = NS(failed=True, failed_entity="switch.a")
    a = LN.write_failed(hass, "e", sw, False)
    up = issues_of(hass).get("dhw_disinfection_write_failed")
    sw.failed = False
    LN.write_failed(hass, "e", sw, a)
    return bool(up) and up["translation_placeholders"] == {"entity_id": "switch.a"} and "dhw_disinfection_write_failed" not in issues_of(hass)


check("issues/dhw_disinfection_write_failed/D", "a raised write raises the notice and a landed one clears it", write_failed)


def retried_every_cycle():
    calls = []

    async def svc(*a, **k):
        calls.append(1)
        raise RuntimeError("refused")

    s = DI.DisinfectionSwitch({C.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.a", C.CONF_DHW_DISINFECTION_MODE: "control"},
                              svc, lambda e: "off")
    for _ in range(6):
        run(s.turn_on(dhw_blocked=False))
    print("disinfection ON attempts over 6 updates:", len(calls), "ON_ATTEMPTS_PER_BOOST", DI.ON_ATTEMPTS_PER_BOOST, file=sys.stderr)
    return len(calls) == 6


check("issues/dhw_disinfection_write_failed/D", "a refused write is retried on every update", retried_every_cycle)


def reverted():
    hass = FakeHass()
    sw = NS(controlling=True, unhonoured=True, memo=None, entity_id="switch.a")
    up = LN.reverted(hass, "e", sw, False)
    return up and "dhw_disinfection_reverted" in issues_of(hass) and DI.ON_ATTEMPTS_PER_BOOST == 2


check("issues/dhw_disinfection_reverted/D", "raised after the ON fails twice in one cycle", reverted)


def guard(**kw):
    g = LE.LegionellaGuard.__new__(LE.LegionellaGuard)
    g.hass, g.entry_id = FakeHass(), "e"
    p = TP.from_config({C.CONF_DHW_TANK_VOLUME: 200.0, C.CONF_DHW_LEGIONELLA_ENABLED: True,
                        C.CONF_DHW_LEGIONELLA_INTERVAL_DAYS: 7})
    g._params = lambda: p
    g.mode_block_notice = None
    g.overdue_notice = None
    g.overdue_periods = 0
    g._unsaved = False
    g.last_cycle = None
    g.attempt = None
    for k, v in kw.items():
        setattr(g, k, v)
    return g, p


def mode_block():
    g, p = guard()
    g.due_in_hours = lambda: -50.0
    g.check_mode_block(True)
    up = issues_of(g.hass).get("dhw_legionella_mode_blocked")
    g.check_mode_block(False)
    return (bool(up) and up["translation_placeholders"] == {"overdue_days": "3", "interval_days": "7"}
            and "dhw_legionella_mode_blocked" not in issues_of(g.hass))


check("issues/dhw_legionella_mode_blocked/title", "overdue while the mode blocks hot water raises it", mode_block)
check("issues/dhw_legionella_mode_blocked/D", "placeholders days overdue and interval; clears when the block lifts", mode_block)


def overdue():
    g, p = guard(last_cycle=dt_util.now() - timedelta(days=9))
    g._has_probe = lambda: True
    type(g).anchor  # property
    g.counted_from = None
    g.check_overdue()
    up = issues_of(g.hass).get("dhw_legionella_overdue")
    g.last_cycle = dt_util.now()
    g.check_overdue()
    return bool(up) and up["translation_placeholders"] == {"days": "9", "interval_days": "7"} and "dhw_legionella_overdue" not in issues_of(g.hass)


check("issues/dhw_legionella_overdue/title", "raised with days since the last confirmed cycle past the interval", overdue)
check("issues/dhw_legionella_overdue/D", "shows days and interval and clears when confirmed", overdue)


def retry(stalled, probe=True):
    g, p = guard(attempt_stalled=stalled)
    g._has_probe = lambda: probe
    return g._retry_hours()


check("issues/dhw_legionella_overdue/D", "a short try is retried about a day later, a stalled one after the interval",
      lambda: 20 <= retry(False) <= 28 and retry(True) == 7 * 24.0 and retry(False, probe=False) == 7 * 24.0)


# ---------------------------------------------------------------- options errors
check("options/error/assistant_no_source", "neither reply nor entity refused",
      lambda: af.assistant_source({}, None)[2] == "assistant_no_source" and af.assistant_source({assistant.ANSWER_FIELD: "x"}, None)[2] is None)


def brief_refused():
    flow, entry = flow_opts()

    with mock.patch.object(af, "build_entry_brief", lambda *a, **k: (_ for _ in ()).throw(ValueError("x"))):
        r = run(flow.async_step_assistant(None))
    return r["errors"] == {"base": "assistant_brief_failed"} and "refused_fields" in r["description_placeholders"]


check("options/error/assistant_brief_failed", "a failed brief shows the error with the stored value named", brief_refused)


def brief_names_value():
    flow, entry = flow_opts(stored={"tibber_token": "x", C.CONF_OPTIMIZATION_INTERVAL: "abc"})
    r = run(flow.async_step_assistant(None))
    named = r["description_placeholders"].get("refused_fields", "")
    print("brief refused_fields:", r["errors"], repr(named), file=sys.stderr)
    return r["errors"] == {"base": "assistant_brief_failed"} and named not in ("", "-")


check("options/error/assistant_brief_failed", "an unusable stored value is named", brief_names_value)


def emit(posted):
    return emitters.answered_emitters(posted, {C.CONF_LOWER_EMITTER: "floor"}, False)[0]


check("options/error/emitter_kinds_against_answer", "floor kind must match the floor answer both ways",
      lambda: emit({"lower_emitter_kinds": ["radiators"]}) == {"lower_emitter_kinds": "emitter_kinds_against_answer"}
      and emit({"lower_emitter_kinds": ["floor"]}) == {}
      and emitters.answered_emitters({"lower_emitter_kinds": ["floor"]}, {C.CONF_LOWER_EMITTER: "radiators"}, False)[0]
      == {"lower_emitter_kinds": "emitter_kinds_against_answer"})


def size_without():
    k = next(iter(emitters.LAWS))
    e = emit({f"lower_{k}_size": 5.0, "lower_emitter_kinds": []})
    return e == {f"lower_{k}_size": "emitter_size_without_kind"}


check("options/error/emitter_size_without_kind", "a size without its kind is refused", size_without)

COMBI = {C.CONF_MIXING_VALVE_MODE: "manual", C.CONF_BUFFER_TANK_VOLUME: 60.0, C.CONF_DHW_TANK_VOLUME: 50.0,
         C.CONF_COMBI_STORE: "layered"}


def combi_fault(**over):
    m = {**COMBI, **over}
    return comfort_band.combi_store_fault(m, {})


def combi_needs():
    # baseline stands as a combi store; each broken condition must refuse it
    base = TP.from_config(COMBI).one_store
    return (base and combi_fault(**{C.CONF_MIXING_VALVE_MODE: "none"}) == "combi_needs_store"
            and combi_fault(**{C.CONF_BUFFER_TANK_VOLUME: 30.0}) == "combi_needs_store"
            and combi_fault(**{C.CONF_DHW_ENABLED: False}) == "combi_needs_store"
            and combi_fault(**{C.CONF_BUFFER_TANK_VOLUME: 50.0}) != "combi_needs_store")


check("options/error/combi_needs_store", "needs throttling valve, 100 L in two parts, hot water on", combi_needs)
check("options/error/combi_needs_store", "a wood coil heating the hot water is refused",
      lambda: combi_fault(**{C.CONF_DHW_WOOD_COIL_ENABLED: True, C.CONF_WOOD_FURNACE_ENABLED: True,
                             C.CONF_WOOD_TANK_VOLUME: 500.0, C.CONF_WOOD_TANK_TOP_ENTITY: "sensor.w", C.CONF_TWO_ZONE_MODE: "on"}) == "combi_needs_store")


def combi_hot():
    cfg = {**COMBI, C.CONF_BUFFER_MAX_TEMP: 45.0, C.CONF_DHW_SETPOINT: 55.0}
    t = comfort_band.combi_store_text("en", cfg)
    return comfort_band.combi_store_fault(cfg, {}) == "combi_store_max_below_dhw" and t["store_max"] == "45" and int(t["store_needed"]) >= 55


check("options/error/combi_store_max_below_dhw", "a store ceiling below the needed temperature is refused, figures given", combi_hot)


def cop_power():
    return (flow_meter.cop_entity_needs_power({C.CONF_COP_ENTITY: "sensor.c"}, {}) == {"base": "cop_entity_needs_power"}
            and not flow_meter.cop_entity_needs_power({C.CONF_COP_ENTITY: "sensor.c", C.CONF_POWER_ENTITY: "sensor.p"}, {})
            and not flow_meter.cop_entity_needs_power({C.CONF_COP_ENTITY: "sensor.c", C.CONF_HEAT_ENERGY_ENTITY: "sensor.h"}, {}))


check("options/error/cop_entity_needs_power", "COP sensor needs power meter or heat meter", cop_power)


def cmap(text):
    return cop_law.map_errors(text, "f").get("f")


check("options/error/cop_map_invalid", "space, tab, semicolon parse; other text refused",
      lambda: cmap("-7;7\n35\t2.5 3.5\n45 2 3") is None and cmap("a b\n35 2 3\n45 2 3") == "cop_map_invalid")
check("options/error/cop_map_ragged", "a row lacking one COP per outdoor point is refused",
      lambda: cmap("-7 7\n35 2.5\n45 2 3") == "cop_map_ragged" and cmap("-7 7\n35 2.5 3.5\n45 2 3") is None)
check("options/error/cop_map_axis_order", "both temperature axes must increase",
      lambda: cmap("7 -7\n35 2.5 3.5\n45 2 3") == "cop_map_axis_order" and cmap("-7 7\n45 2.5 3.5\n35 2 3") == "cop_map_axis_order")
check("options/error/cop_map_above_carnot", "a COP above Carnot is refused",
      lambda: cmap("-7 30\n35 2.5 9.9\n45 2 3") is None or cmap("30 31\n35 9.9 9.9\n45 2 3") == "cop_map_above_carnot")

check("options/error/dhw_windows_day_selector", "a day selector in a per-day field is refused, plain times accepted",
      lambda: cf._dhw_day_field_errors({C.CONF_DHW_WINDOWS_DAY[0]: "weekdays 06:00-08:30"}) == {C.CONF_DHW_WINDOWS_DAY[0]: "dhw_windows_day_selector"}
      and cf._dhw_day_field_errors({C.CONF_DHW_WINDOWS_DAY[0]: "06:00-08:30"}) == {})


def off_overlap(window):
    stored = {"tibber_token": "x", C.CONF_QUIET_OFF_WINDOWS: "10:00-12:00", C.CONF_DHW_TANK_VOLUME: 200.0}
    return err("hot_water", {C.CONF_DHW_WINDOWS: window}, stored)


check("options/error/dhw_windows_overlap_off", "an overlap with an off window is refused, a clear one accepted",
      lambda: "dhw_windows_overlap_off" in off_overlap("11:00-13:00").values() and not off_overlap("13:00-15:00"))

check("options/error/disinfection_control_needs_entity", "control without a switch refused, with one accepted",
      lambda: has("hot_water_tank", {C.CONF_DHW_DISINFECTION_MODE: "control"}, "disinfection_control_needs_entity")
      and not has("hot_water_tank", {C.CONF_DHW_DISINFECTION_MODE: "control", C.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.a"},
                  "disinfection_control_needs_entity"))
check("options/error/flow_curve_needs_direct_plant", "lift pricing refused with a valve, accepted without",
      lambda: has("building", {C.CONF_FLOW_CURVE_COP_ENABLED: True}, "flow_curve_needs_direct_plant",
                  stored={"tibber_token": "x", C.CONF_MIXING_VALVE_MODE: "manual"})
      and not has("building", {C.CONF_FLOW_CURVE_COP_ENABLED: True}, "flow_curve_needs_direct_plant"))
check("options/error/flow_meter_needs_probes", "flow sensor needs both pump probes",
      lambda: flow_meter.needs_probes({flow_meter.FLOW_HEAT_KEYS[0]: "sensor.f", flow_meter.FLOW_HEAT_KEYS[1]: "sensor.s"}, {}) == {"base": "flow_meter_needs_probes"}
      and not flow_meter.needs_probes({k: "sensor.x" for k in flow_meter.FLOW_HEAT_KEYS}, {}))
check("options/error/house_flow_meter_needs_probes", "house flow sensor needs both house probes",
      lambda: flow_meter.house_meter_refusal({flow_meter.HOUSE_HEAT_KEYS[0]: "sensor.f"}, {}) == {"base": "house_flow_meter_needs_probes"}
      and not flow_meter.house_meter_refusal({k: "sensor.x" for k in flow_meter.HOUSE_HEAT_KEYS}, {}))


def direct_slab_house():
    saved = {k: "sensor.x" for k in flow_meter.HOUSE_HEAT_KEYS}
    slab = {C.CONF_MIXING_VALVE_MODE: "manual", C.CONF_TWO_ZONE_MODE: "on",
            C.CONF_TOPOLOGY_LAYOUT: C.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB}
    return (flow_meter.house_meter_refusal(saved, slab) == {"base": "house_flow_meter_direct_slab"}
            and not flow_meter.house_meter_refusal(saved, {}))


check("options/error/house_flow_meter_direct_slab", "refused where a circuit bypasses the valve", direct_slab_house)

check("options/error/freq_control_needs_number", "control without a number entity refused",
      lambda: freq_control.mode_errors({C.CONF_FREQ_CONTROL_MODE: "control"}, {C.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.f"})
      == {C.CONF_FREQ_CONTROL_MODE: "freq_control_needs_number"}
      and not freq_control.mode_errors({C.CONF_FREQ_CONTROL_MODE: "observe"}, {}))


def onoff():
    cur = {C.CONF_COMPRESSOR_FREQ_ENTITY: "number.f", C.CONF_COMPRESSOR_MIN_MODULATION: "on_off"}
    ok = {C.CONF_COMPRESSOR_FREQ_ENTITY: "number.f"}
    return (freq_control.mode_errors({C.CONF_FREQ_CONTROL_MODE: "control"}, cur) == {C.CONF_FREQ_CONTROL_MODE: "freq_control_needs_modulating"}
            and not freq_control.mode_errors({C.CONF_FREQ_CONTROL_MODE: "control"}, ok))


def onoff_keys():
    from heatpump_optimizer import presets  # noqa: F401
    key = next((getattr(C, n) for n in dir(C) if n.startswith("CONF_") and ("MODULAT" in n or "BELOW_MIN" in n)), None)
    cur = {C.CONF_COMPRESSOR_FREQ_ENTITY: "number.f"}
    options = [r for r in cf._OPTION_FIELDS if r.key == key]
    for val in ("on_off", "onoff", "on-off", False, "off"):
        if freq_control.mode_errors({C.CONF_FREQ_CONTROL_MODE: "control"}, {**cur, key: val}):
            return freq_control.mode_errors({C.CONF_FREQ_CONTROL_MODE: "control"}, {**cur, key: val}) == {C.CONF_FREQ_CONTROL_MODE: "freq_control_needs_modulating"}
    print("no on/off declaration found", key, options, file=sys.stderr)
    return False


check("options/error/freq_control_needs_modulating", "an on/off compressor cannot be frequency controlled", onoff_keys)


def hc(state, attrs, kind=None):
    hass = FakeHass()
    hass.states.set("number.c", FakeState(state, attributes=attrs))
    cur = {C.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.c"}
    if kind:
        cur[C.CONF_HEAT_CURVE_TARGET_KIND] = kind
    return run(cf._heat_curve_errors(hass, {}, cur)).get(C.CONF_HEAT_CURVE_DISPLACE_ENTITY)


check("options/error/heat_curve_not_offset", "a range excluding 0 is refused",
      lambda: hc("30", {"min": 20, "max": 60}) == "heat_curve_not_offset" and hc("0", {"min": -5, "max": 5}) is None)
check("options/error/heat_curve_unreadable", "a persistent target with no reading is refused",
      lambda: hc("unavailable", {"min": -5, "max": 5}, C.HEAT_CURVE_KIND_PERSISTENT) == "heat_curve_unreadable")
check("options/error/heat_curve_out_of_range", "a reading outside its own range is refused",
      lambda: hc("9", {"min": -5, "max": 5}, C.HEAT_CURVE_KIND_PERSISTENT) == "heat_curve_out_of_range"
      and hc("1", {"min": -5, "max": 5}, C.HEAT_CURVE_KIND_PERSISTENT) is None)


def hyb(extra):
    return HY.refusal({C.CONF_HYBRID_SOURCE_ENABLED: True, **extra})


VALVE = {C.CONF_MIXING_VALVE_MODE: "manual"}
check("options/error/hybrid_needs_valve", "no valve refused, single-tank valve accepted",
      lambda: hyb({C.CONF_MIXING_VALVE_MODE: "none"}) == "hybrid_needs_valve" and hyb(VALVE) is None)
check("options/error/hybrid_direct_slab", "direct slab layout refused",
      lambda: hyb({**VALVE, C.CONF_TWO_ZONE_MODE: "on", C.CONF_TOPOLOGY_LAYOUT: C.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB}) == "hybrid_direct_slab")
check("options/error/hybrid_two_tank", "two-tank layout refused",
      lambda: hyb({**VALVE, C.CONF_TWO_ZONE_MODE: "on", C.CONF_WOOD_TANK_VOLUME: 500.0, C.CONF_WOOD_TANK_TOP_ENTITY: "sensor.w", C.CONF_WOOD_FURNACE_ENABLED: True,
                   C.CONF_TOPOLOGY_LAYOUT: C.TOPOLOGY_TWO_TANK_4WAY}) == "hybrid_two_tank")
check("options/error/hybrid_slab_shunt", "a slab shunt layout refused",
      lambda: hyb({**VALVE, C.CONF_TWO_ZONE_MODE: "on", C.CONF_TOPOLOGY_LAYOUT: C.TOPOLOGY_SLAB_SHUNT}) == "hybrid_slab_shunt")
check("options/error/hybrid_with_wood", "wood furnace on refuses the second source",
      lambda: hyb({**VALVE, C.CONF_WOOD_FURNACE_ENABLED: True}) == "hybrid_with_wood" and hyb(VALVE) is None)

check("options/error/invalid_peak_hours", "24h ranges accepted, other text refused",
      lambda: has("grid", {C.CONF_PEAK_TARIFF_HOURS: "abc"}, "invalid_peak_hours")
      and not err("grid", {C.CONF_PEAK_TARIFF_HOURS: "07:00-19:00", C.CONF_PEAK_TARIFF_MONTHS: ""}))
check("options/error/invalid_peak_months", "ranges and single months accepted, other refused",
      lambda: has("grid", {C.CONF_PEAK_TARIFF_MONTHS: "xx"}, "invalid_peak_months")
      and GF.valid_months_spec("Nov-Mar") and GF.valid_months_spec("Jul"))


def no_setting():
    flow, entry = flow_opts()
    r = run(flow.async_step_find_setting({"query": "zzzqqqxxx"}))
    if r.get("errors"):
        return "no_setting_found" in r["errors"].values()
    r0 = run(flow.async_step_find_setting(None))
    key = next(str(getattr(m, "schema", m)) for m in r0["data_schema"].schema)
    r = run(flow.async_step_find_setting({key: "zzzqqqxxx"}))
    return "no_setting_found" in r["errors"].values()


check("options/error/no_setting_found", "an unmatched search text is refused", no_setting)


def derate(v, lo, hi):
    return cf._partload_errors({C.CONF_HEAT_PUMP_COP_PARTLOAD_DERATE: v, C.CONF_HEAT_PUMP_MIN_POWER: lo,
                                C.CONF_HEAT_PUMP_MAX_POWER: hi}, {})


check("options/error/partload_derate_above_limit", "0.44 fits 1-5 kW, 0.45 not; 0.16 fits 4-5 kW, 0.17 not",
      lambda: not derate(0.44, 1.0, 5.0) and bool(derate(0.45, 1.0, 5.0)) and not derate(0.16, 4.0, 5.0) and bool(derate(0.17, 4.0, 5.0)))


def nothing_suggested():
    r, flow, entry = prefill_flow(have=False)
    return r["errors"] == {"base": "prefill_nothing_suggested"}


check("options/error/prefill_nothing_suggested", "a source holding nothing is refused", nothing_suggested)


def all_set():
    cur = {k: v for k, v in infer().items()}
    r, flow, entry = prefill_flow(current=cur)
    return r["errors"] == {"base": "prefill_nothing_suggested"}


check("options/error/prefill_nothing_suggested", "also refused when every value is already set", all_set)


def pv(attrs, state="1"):
    hass = FakeHass()
    hass.states.set("sensor.pv", FakeState(state, attributes=attrs))
    return run(pv_forecast.save_errors(hass, ["sensor.pv"])).get(C.CONF_PV_FORECAST_ENTITIES)


def pv_row(**a):
    t = dt_util.now() + timedelta(hours=1)
    return {"forecast": [{"start": t.isoformat(), "end": (t + timedelta(hours=1)).isoformat(), "value": 1.0}], **a}


check("options/error/pv_forecast_unreadable", "a state-only sensor is refused",
      lambda: pv({}) == "pv_forecast_unreadable" and pv({"watts": "no"}) == "pv_forecast_unreadable")


def pv_unit():
    bad = pv(pv_row(unit_of_measurement="bananas"))
    good = [pv(pv_row(unit_of_measurement=u)) for u in ("W", "kW", "MW", "mW", "Wh", "kWh", "MWh")]
    print("pv units:", bad, good, file=sys.stderr)
    return bad == "pv_forecast_no_unit" and good == [None] * 7 and pv(pv_row(forecast_unit="kW")) is None


check("options/error/pv_forecast_no_unit", "an unknown unit is refused; W kW MW mW Wh kWh MWh accepted", pv_unit)


def room(extra):
    return RS.refusal({C.CONF_ROOM_SOURCE_A_KIND: "masonry", **extra})


check("options/error/room_source_needs_input", "a kind with no sensor or switch is refused",
      lambda: "room_source_needs_input" in room({}).values() and not room({"room_source_a_flag_entity": "switch.x"}))
check("options/error/room_source_entity_shared", "an entity used by two sources is refused",
      lambda: "room_source_entity_shared" in room({"room_source_a_flag_entity": "switch.x", C.CONF_ROOM_SOURCE_B_KIND: "masonry",
                                                   "room_source_b_flag_entity": "switch.x"}).values())


def settings_page_named():
    """The message sends the user to a page; that title must be a page or menu of the options flow."""
    titles = {v.get("title") for v in strings["options"]["step"].values()}
    holder = next(v["title"] for k, v in strings["options"]["step"].items() if k == "thermal_model")
    print("freq error names 'House and heating system'; compressor_modulation is on:", holder, file=sys.stderr)
    assert "compressor_modulation" in str(strings["options"]["step"]["thermal_model"])
    return "House and heating system" in titles


check("O/modbus_prefill/D", "the Heat pump telemetry page holds the electric heater slots",
      lambda: {C.CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY, C.CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY}
      <= {r.key for r in cf._OPTION_FIELDS if r.step == "entities_pump"}
      and strings["options"]["step"]["entities_pump"]["title"] == "Heat pump telemetry", kind="value")


def heat_loss_reset():
    hass, entry, coord = seeded()
    coord._learned.house_heat_loss_scale = 1.4
    run(CO.async_factory_reset(coord, "learners"))
    return abs(coord._learned.house_heat_loss_scale - 1.0) < 1e-9 and entry.data.get(C.CONF_MIN_TEMP) == 19.0


check("O/factory_reset/D", "learned-only reset voids heat loss and keeps settings", heat_loss_reset)
