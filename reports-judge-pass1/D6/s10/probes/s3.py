"""D6-s10 s3: sentence-level claims of /root/work/s3.txt (fi.json options errors, selectors, repair notices)."""
import asyncio
import importlib.util
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace as NS
from unittest import mock

import numpy as np

import probelib
from probelib import check

HERE = Path(__file__).resolve().parent


def _load(name):
    """A sibling probe file's rigs, without registering its checks a second time."""
    n = len(probelib.CHECKS)
    spec = importlib.util.spec_from_file_location("s3_rig_" + name, HERE / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    got = probelib.CHECKS[n:]
    del probelib.CHECKS[n:]
    return mod, {(u, f): fn for u, f, _k, fn in got}


B4, C4 = _load("b4")
B5, C5 = _load("b5")

import profiles as PR  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    comfort_band, config_flow as cf, const as C, coordinator as CO, currency as CUR, dhw_schedule as DS,
    disinfection as DI, grid_fee as GF, heat_curve as HC, issues as I, legionella as LE, legionella_notices as LN,
    notifier as NO, optimizer as OPT, pump_mode as PM, pump_signals as PS, price_model as PMo, pv_forecast,
    running_cycle as RC, scenario_offer, setup_check, thermal_learning as TL, thermal_model as TM, zone_answers as ZA,
    zone_flow as ZF, assistant, assistant_flow as af, accuracy, snapshots as SN, emitters, hybrid_source as HY,
)
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402

run = asyncio.run
NOW = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
F = B4.F
TP = TM.ThermalParameters.from_config
issues_of = B4.issues_of


def U(h):
    return "translations/fi.json#" + h


def re4(unit, fact, src, sub="", table=C4):
    """Register a check of b4/b5 (found by unit path and fact prefix) under a sheet unit id."""
    hits = [fn for (u, f), fn in table.items() if u == src and f.startswith(sub)]
    assert hits, (src, sub)
    check(unit, fact, hits[0])


# ------------------------------------------------------------------ options errors
re4(U("105ed5ea82"), "unreadable peak hours are refused, 24h ranges accepted", "options/error/invalid_peak_hours")

PAIR = {"target_temperature": 21.0, "min_temperature": 17.0, "max_temperature": 23.0, "comfort_temp_day": 21.0,
        "comfort_temp_night": 19.0, "day_start_hour": 6, "day_end_hour": 22}
_codes = lambda night: {v.variant for v in comfort_band.violations({}, {**PAIR, "comfort_temp_night": night})}
check(U("1935d96a9c.1"), "night above day is flagged night_above_day, night below day is not",
      lambda: "night_above_day" in _codes(22.0) and "night_above_day" not in _codes(20.0))

re4(U("a8c22f16c8"), "a COP loss at or above the band's limit is refused, below it accepted",
    "options/error/partload_derate_above_limit")


def heat_falls():
    p = TP({C.CONF_HEAT_PUMP_MIN_POWER: 1.0, C.CONF_HEAT_PUMP_MAX_POWER: 5.0})
    lim = TM.partload_derate_limit(1.0, 5.0)

    def slope(d):
        p.cop_partload_derate = d
        heat = [x * float(TM.partload_factor(p, x)) for x in (4.9, 5.0)]
        return heat[1] - heat[0]

    return slope(lim * 1.2) < 0 < slope(lim * 0.8)


check(U("a8c22f16c8"), "above the limit delivered heat falls towards maximum power", heat_falls)


def widened():
    import homeassistant.helpers.selector as sel
    box = sel.NumberSelector(sel.NumberSelectorConfig(min=0, max=10, step=1))
    got = cf._widen_to_fit(box, [20.0])
    return got is not None and got.config["max"] >= 20 and got.config["min"] == 0 and cf._widen_to_fit(box, [5.0]) is None


check(U("00226830ae.1"), "a stored value outside the range widens the field so it can be saved", widened)


def flow_target():
    stored = {"tibber_token": "x"}
    flow_ = {C.CONF_MIXING_VALVE_WRITE_TARGET_KIND: "flow"}
    room = {C.CONF_MIXING_VALVE_WRITE_TARGET_KIND: "indoor"}
    key = "flow_target_needs_two_zone"
    return (B4.has("building", flow_, key, stored) and not B4.has("building", room, key, stored)
            and not B4.has("building", flow_, key, {**stored, C.CONF_TWO_ZONE_MODE: "on"}))


check(U("01a0b7cf8f.1"), "two-zone model or the indoor target clears the refusal", flow_target)


def valve_prices_lift():
    v = TM.ThermalModel(TP({C.CONF_MIXING_VALVE_MODE: "manual", C.CONF_FLOW_CURVE_COP_ENABLED: True}))
    return (v.params.cop_flow_carnot and not v.params.flow_curve_cop
            and v.compute_cop(0.0, flow_temp=55.0) < v.compute_cop(0.0, flow_temp=40.0))


check(U("3414a7c327"), "behind a valve COP already falls with tank temperature and curve lift is off", valve_prices_lift)


def valve_off_or_none():
    key, v = "flow_curve_needs_direct_plant", {"tibber_token": "x", C.CONF_MIXING_VALVE_MODE: "manual"}
    return (B4.has("building", {C.CONF_FLOW_CURVE_COP_ENABLED: True}, key, v)
            and not B4.has("building", {C.CONF_FLOW_CURVE_COP_ENABLED: True}, key, {**v, C.CONF_MIXING_VALVE_MODE: "none"})
            and not B4.has("building", {C.CONF_FLOW_CURVE_COP_ENABLED: False}, key, v))


check(U("fd83d7b36d"), "no valve, or the switch off, clears the refusal", valve_off_or_none)


def device_read(records, state=None):
    states = {"sensor.mypump_outdoor_temperature": state} if state else {}
    flow, entry = B4.flow_opts(states=states)
    run(flow.async_step_modbus_prefill(None))
    with mock.patch.object(cf, "_device_records", lambda h, d: records):
        r = run(flow.async_step_modbus_prefill({"prefill_device": "dev1", C.CONF_MODBUS_PREFILL_PREFIX: "hp"}))
    return r.get("errors") or {}


def _rec(name):
    return B4.device_prefill.EntityRecord(platform="unknown_brand", unique_id="u1", entity_id="sensor.mypump_outdoor_temperature",
                                          original_name=name, translation_key=None, device_class="temperature",
                                          unit="°C", state_class=None)


GOOD = {"state": "3", "attributes": {"unit_of_measurement": "°C", "device_class": "temperature", "friendly_name": "Outdoor temperature"}}
check(U("ce7fceb2d9.1"), "a device that yields nothing shows 'could not be read'",
      lambda: device_read([]) == {"base": "prefill_device_unreadable"} and not device_read([_rec("Outdoor temperature")], FakeState("3", attributes=GOOD["attributes"])))
check(U("df20c082f9.1"), "shown with no mapping, and with a mapped entity that has no state; not when it holds a value",
      lambda: device_read([]) == {"base": "prefill_device_unreadable"}
      and device_read([_rec("Outdoor temperature")]) == {"base": "prefill_device_unreadable"}
      and not device_read([_rec("Outdoor temperature")], FakeState("3", attributes=GOOD["attributes"])))


def empty_device_continues():
    flow = cf.HeatPumpOptimizerConfigFlow()
    flow.hass = FakeHass()
    flow._data = {C.CONF_TIBBER_TOKEN: "t"}
    flow.context = {}
    gone = []

    async def after():
        gone.append(1)
        return "next"

    flow._after_device_page = after
    return run(flow.async_step_device_prefill({})) == "next" and gone == [1]


check(U("c9bed2b05e.1"), "an empty device pick skips the pre-fill and continues setup", empty_device_continues)
STR = json.load(open("custom_components/heatpump_optimizer/strings.json"))


def prefix_on_options():
    flow, entry = B4.flow_opts()
    keys = {str(getattr(m, "schema", m)) for m in run(flow.async_step_modbus_prefill(None))["data_schema"].schema}
    return (C.CONF_MODBUS_PREFILL_PREFIX in keys and "prefill_device" in keys
            and STR["options"]["step"]["modbus_prefill"]["title"] == "Pre-fill from a heat pump device")


check(U("c9bed2b05e.1"), "the prefix route is on the options page Pre-fill from a heat pump device", prefix_on_options)
check(U("265bf7462f"), "the page offers both a prefix and a device pick", prefix_on_options)

FIELD_DAY = C.CONF_DHW_WINDOWS_DAY[0]
check(U("c7186db87e"), "selector refused per day, accepted in the ordinary windows field",
      lambda: cf._dhw_day_field_errors({FIELD_DAY: "weekdays 06:00-08:30"}) == {FIELD_DAY: "dhw_windows_day_selector"}
      and DS.spec_problem("weekdays 06:00-08:30") is None)
re4(U("90c3182852"), "an entity whose range excludes 0 is not accepted as offset entity", "options/error/heat_curve_not_offset")


def reports_again():
    return (B4.hc("unavailable", {"min": -5, "max": 5}, C.HEAT_CURVE_KIND_PERSISTENT) == "heat_curve_unreadable"
            and B4.hc("1", {"min": -5, "max": 5}, C.HEAT_CURVE_KIND_PERSISTENT) is None)


check(U("778a4946e8"), "an entity with no value is refused and accepted once it reports", reports_again)


def collision():
    e = {C.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.a", C.CONF_DHW_SETPOINT_ENTITY: "number.a"}
    return bool(cf._written_entity_collision(e)) and not cf._written_entity_collision({**e, C.CONF_DHW_SETPOINT_ENTITY: "number.b"})


check(U("6ae0ba8d03.1"), "a different entity for one of the two clears the refusal", collision)
re4(U("523580917e"), "direct slab layout refuses the second source", "options/error/hybrid_direct_slab")
VALVE = {C.CONF_MIXING_VALVE_MODE: "manual"}
WOODT = {C.CONF_TWO_ZONE_MODE: "on", C.CONF_WOOD_TANK_VOLUME: 500.0, C.CONF_WOOD_TANK_TOP_ENTITY: "sensor.w",
         C.CONF_WOOD_FURNACE_ENABLED: True, C.CONF_TOPOLOGY_LAYOUT: C.TOPOLOGY_TWO_TANK_4WAY}
check(U("86237f2be9.1"), "two-tank refused; single-tank valve or source off accepted",
      lambda: B4.hyb({**VALVE, **WOODT}) == "hybrid_two_tank" and B4.hyb(VALVE) is None
      and HY.refusal({**VALVE, **WOODT, C.CONF_HYBRID_SOURCE_ENABLED: False}) is None)
SHUNT = {**VALVE, C.CONF_TWO_ZONE_MODE: "on", C.CONF_TOPOLOGY_LAYOUT: C.TOPOLOGY_SLAB_SHUNT}
check(U("86237f2be9.2"), "slab shunt refused; single-tank valve or source off accepted",
      lambda: B4.hyb(SHUNT) == "hybrid_slab_shunt" and B4.hyb(VALVE) is None
      and HY.refusal({**SHUNT, C.CONF_HYBRID_SOURCE_ENABLED: False}) is None)
check(U("ae8bae288d"), "turning either wood or the second source off clears the refusal",
      lambda: B4.hyb({**VALVE, C.CONF_WOOD_FURNACE_ENABLED: True}) == "hybrid_with_wood" and B4.hyb(VALVE) is None
      and HY.refusal({**VALVE, C.CONF_WOOD_FURNACE_ENABLED: True}) is None)
SH = {"room_source_a_flag_entity": "switch.x", C.CONF_ROOM_SOURCE_B_KIND: "masonry"}
check(U("e9ad662a8b"), "a separate entity or the other slot off clears the shared-entity refusal",
      lambda: "room_source_entity_shared" in B4.room({**SH, "room_source_b_flag_entity": "switch.x"}).values()
      and not B4.room({**SH, "room_source_b_flag_entity": "switch.y"})
      and not B4.room({**SH, C.CONF_ROOM_SOURCE_B_KIND: "none", "room_source_b_flag_entity": "switch.x"}))


def list_offered():
    flow, entry = B4.flow_opts()
    r = run(flow.async_step_find_setting({"query": "zzzqqqxxx"}))
    r0 = run(flow.async_step_find_setting(None))
    key = next(str(getattr(m, "schema", m)) for m in r0["data_schema"].schema)
    r = run(flow.async_step_find_setting({key: "zzzqqqxxx"}))
    sel = next(iter(r["data_schema"].schema.values()))
    return "no_setting_found" in r["errors"].values() and len(sel.config["options"]) > 10 and sel.config["custom_value"]


check(U("e62a62fa5f"), "the refused search still offers a list and free text", list_offered)


def not_price():
    hass = FakeHass({"sensor.s": FakeState("1", attributes={"hypothetical": False})})
    got = scenario_offer.validate_entity_selection(hass, "sensor.s", C.SCENARIO_SOURCE_EXTERNAL, "SEK", 1.0, newly=False)
    hass2 = FakeHass({"sensor.s": FakeState("1", attributes={"hypothetical": True})})
    ok = scenario_offer.validate_entity_selection(hass2, "sensor.s", C.SCENARIO_SOURCE_EXTERNAL, "SEK", 1.0, newly=False)
    return got == {C.CONF_SCENARIO_ENTITY: "scenario_entity_not_price"} and ok == {}


check(U("8a2c1c7e78.1"), "an entity not offering hypothetical prices is refused", not_price)


def series(attr):
    t = datetime(2027, 1, 1, tzinfo=timezone.utc)
    rows = [{"period_start": t.isoformat(), "start": t.isoformat(), "datetime": t.isoformat(), "value": 1.0,
             "pv_estimate": 1.0, "end": (t + timedelta(hours=1)).isoformat(), "period_end": (t + timedelta(hours=1)).isoformat()}]
    a = {attr: {t.isoformat(): 100.0} if attr == "watts" else rows, "unit_of_measurement": "W"}
    return B4.pv(a)


def four_series():
    return B4.pv({}) == "pv_forecast_unreadable" and all(series(a) != "pv_forecast_unreadable" for a in ("forecast", "detailedForecast", "detailedHourly", "watts"))


check(U("c8cef5a4cb"), "forecast, detailedForecast, detailedHourly and watts are all read; none gives the error", four_series)
check(U("c594e120c5"), "either forecast_unit or unit_of_measurement cures the missing-unit refusal",
      lambda: B4.pv(B4.pv_row()) == "pv_forecast_no_unit" and B4.pv(B4.pv_row(forecast_unit="kW")) is None
      and B4.pv(B4.pv_row(unit_of_measurement="kW")) is None)


def parse(items=None, text=None):
    flow, entry = B4.flow_opts(stored={"tibber_token": "x", "weather_entity": "weather.home", "dhw_tank_volume": 200.0})
    r = run(flow.async_step_assistant({assistant.ANSWER_FIELD: text if text is not None else B4._reply(items)}))
    return (r.get("errors") or {})


check(U("d2c8700755.2"), "text that is no hpo-suggest/1 JSON object is refused",
      lambda: "assistant_bad_format" in parse(text="hello").values())
check(U("42aa32171e.2"), "13 items are refused as too many, 12 are not",
      lambda: "assistant_too_many" in parse([{"key": "x%d" % i, "value": 1} for i in range(13)]).values()
      and "assistant_too_many" not in parse([{"key": "x%d" % i, "value": 1} for i in range(12)]).values())
re4(U("68ca1c325c"), "a brief that cannot be built shows this error", "options/error/assistant_brief_failed", "a failed brief")


def no_ai_task():
    try:
        run(af.async_answer_from_ai_task(FakeHass(), "ai_task.x", "p", ()))
    except af.AssistantTransportError as e:
        return e.kind == "unavailable"
    return False


check(U("2a65fd80b9.2"), "with no capable AI Task entity the call fails as unavailable", no_ai_task)


def ans(label, rooms=(), **kw):
    return ZA.ZoneAnswer(label=label, rooms=tuple(rooms), **kw)


check(U("21ae20864c.1"), "a blank zone name is refused",
      lambda: ZA.answer_problem(ans(" "), ()) == ("label", "zone_label_needed") and ZA.answer_problem(ans("a", day_c=21.0), ()) is None)
check(U("5e0f6690d0.1"), "a name another zone has is refused",
      lambda: ZA.answer_problem(ans("Hall"), (ans("hall"),)) == ("label", "zone_label_taken"))


def length_rule():
    page = next(v for v in vars(ZF).values() if isinstance(v, type) and "group" in vars(v))
    seen = []
    stub = NS(draft=(), at=None, _one=lambda values, others, errors=None: seen.append(errors) or "form",
              overview=lambda *a: "menu")

    def go(n):
        seen.clear()
        stub.draft = ()
        page.group(stub, {ZF.FIELD_LABEL: "n" * n, ZF.FIELD_ROOMS: [], ZF.FIELD_DAY: 21.0})
        return seen[0] if seen else None

    return ZF.LABEL_MAX_CHARS == 40 and go(41) == {"zone_label": "zone_label_too_long"} and go(40) is None


check(U("dea11c5800.1"), "41 characters are refused, 40 accepted", length_rule)
check(U("673ac97f2a.1"), "a thermometer already in another zone is refused",
      lambda: ZA.answer_problem(ans("b", ["sensor.r"]), (ans("a", ["sensor.r"]),)) == ("rooms", "zone_room_taken"))


def refused_together():
    with mock.patch.object(ZF, "suggested_answers", lambda v, s: ()), \
         mock.patch.object(ZF, "build_groups", mock.Mock(side_effect=ValueError("x"))):
        got, _ = run(ZF.save_suggested(None, "assistant", {C.CONF_ZONE_GROUPS: [1]}, {}))
    return got == {"base": "zone_groups_refused"}


check(U("a25ead7574.1"), "zones the builder rejects are refused as a set", refused_together)
re4(U("ce2e0b6dfb"), "a size with no emitter kind is refused", "options/error/emitter_size_without_kind")
re4(U("24f9ab8162"), "a ceiling below the needed store temperature is refused with both figures",
    "options/error/combi_store_max_below_dhw")


def same_identity():
    hass = FakeHass()
    a = FakeEntry(data={C.CONF_TIBBER_TOKEN: "t", "weather_entity": "weather.a"}, options={}, entry_id="a")
    b = FakeEntry(data={C.CONF_TIBBER_TOKEN: "t", "weather_entity": "weather.b"}, options={}, entry_id="b")
    for e in (a, b):
        e.unique_id = cf.entry_identity(e.data)
    hass.config_entries.entries += [a, b]
    try:
        cf.identity_update(hass, a, data={**a.data, "weather_entity": "weather.b"})
        return False
    except cf.AbortFlow:
        pass
    return "unique_id" in cf.identity_update(hass, a, data={**a.data, "weather_entity": "weather.c"})


check(U("c39a715be0"), "the duplicate identity aborts; other entities are accepted", same_identity)


def undo_reset():
    hass, entry, coord = B4.seeded()
    entry.data = {**entry.data, C.CONF_MIN_TEMP: 19.0}
    done = run(CO.async_factory_reset(coord, "both"))
    gone = {**entry.data, **entry.options}.get(C.CONF_MIN_TEMP) is None
    run(coord.async_restore_learned_snapshot())
    return done and gone and {**entry.data, **entry.options}.get(C.CONF_MIN_TEMP) == 19.0


check(U("16ee76f9e0"), "the restore action brings back the settings a reset dropped", undo_reset)

# ------------------------------------------------------------------ selector options
check(U("135ad83d7e"), "the Ellevio product is dated until 2026-05-31",
      lambda: "until 2026-05-31" in GF.SWEDEN_CATALOG["ellevio_villa_effekt_2026"]["dated"], "value")
check(U("225a28529c"), "the Goteborg product is dated 2026",
      lambda: "2026" in GF.SWEDEN_CATALOG["goteborg_energi_effekt_2026"]["dated"], "value")


def offset_zero_volatile():
    r = HC._restorer(NS(heat_curve_target_kind="offset", heat_curve_displace_entity="number.o"))
    return r is not None and r.neutral == 0.0 and r.baseline_of is None


check(U("4bc9df6445"), "the offset kind restores to neutral 0 and keeps no stored baseline", offset_zero_volatile)


def p99():
    n = 2000
    kw = np.linspace(0.0, 10.0, n)
    on = np.ones(n, bool)
    e = NS(kw=kw, heater=None, heater_unseen=False, heater_metered=None, max_kw=5.0)
    with mock.patch.object(setup_check, "_running", lambda ev: on), mock.patch.object(setup_check, "_latest", lambda a, m: a[m]):
        v = next(setup_check.power(e))
    return bool(abs(v.value - np.percentile(kw, 99)) < 1e-9 and v.value < kw.max())


check(U("4fea14186d"), "the shown highest measured draw is the 99th percentile", p99)

# ------------------------------------------------------------------ price feed notices
for unit, key, cond in (
        ("bddc2f0bbb", "price_feed_stale", "unclassified failure shows its detail"),
        ("1028f83162", "price_feed_stale_http_status", "HTTP failure names the status"),
        ("b7bffdc682", "price_feed_stale_no_prices", "no usable prices"),
        ("46a279e434", "price_feed_stale_no_homes", "no home"),
        ("0ca6462077", "price_feed_stale_network", "network fault"),
        ("a1d992444f", "price_feed_stale_entity_empty", "empty price entity"),
        ("124b296ad9", "price_feed_stale_entity_no_series", "entity without series")):
    re4(U(unit), f"{cond} raises {key}", f"issues/{key}/D", "this failure class")


def cop_less_heat():
    iss, _, _ = B4.cop_issue(False)
    return iss["translation_key"] == "cop_degradation_no_cost" and iss["translation_placeholders"] == {"shortfall_percent": "20"}


check(U("a2c5acf11c"), "the notice states the shortfall of heat per kWh against baseline", cop_less_heat)


def same_conditions():
    seen = []
    cusum = NS(tripped=False, update=lambda t, s: seen.append(s) or False)
    stub = NS(_watch_lift=lambda d: (1.0, False), cop_baseline={}, cop_health_cusum=cusum,
              _ports=NS(state=lambda: NS(outdoor_temperature=stub.out), cop_watch=lambda b: None), out=0.0)
    for _ in range(TL.COP_BASELINE_MIN_SAMPLES):
        TL.ThermalLearning._observe_cop_health(stub, 3.0)
    stub.out = -12.0
    TL.ThermalLearning._observe_cop_health(stub, 1.0)
    other = list(seen)
    stub.out = 0.0
    TL.ThermalLearning._observe_cop_health(stub, 2.4)
    return other == [] and len(seen) == 1 and abs(seen[0] - 0.2) < 1e-6


check(U("a2c5acf11c"), "a sample is compared only with the baseline of the same outdoor band", same_conditions)


def drift(healthy):
    ring = SN.SnapshotRing()
    for d in range(SN.BIAS_TRIP_DAYS - 1):
        ring.observe_bias(datetime(2020, 1, 1 + d, tzinfo=timezone.utc), 1.0, healthy)
    ring.take(datetime(2020, 1, 1, tzinfo=timezone.utc) - timedelta(days=9), {"a": {}}, {"temperature_bias": 0.1}, True)
    applied = []
    hass = FakeHass()

    async def nothing(*a):
        return None

    stub = B4.Stub(_snapshots_loaded=True, _learned=NS(async_release_vent=nothing), _inputs_unhealthy=lambda: None if healthy else "x",
                   _snapshot_ring=ring, _learner_snapshot_payloads=lambda: {}, _async_save_snapshots=nothing,
                   _accuracy=NS(summary=lambda: {}, temperature_bias=lambda: 1.0), hass=hass, entry=NS(entry_id="e"),
                   _rollback_done_for_alarm=False, _apply_learner_payloads=applied.append)
    with mock.patch.object(CO, "_async_save_restored", nothing):
        run(CO.HeatPumpOptimizerCoordinator._async_watch_learning_drift(stub))
    return issues_of(hass)["accuracy_drift"]["translation_key"], applied


check(U("88bf2db427"), "under the plain drift text nothing was applied; a rollback uses the other text",
      lambda: drift(False) == ("accuracy_drift", []) and drift(True)[0] == "accuracy_drift_rolled_back" and bool(drift(True)[1]))


def advisor():
    return accuracy.REFIT_SETTLED_DAYS == 3 and accuracy.REFIT_BAND_PERCENT == 10 and drift(False)[1] == []


check(U("c05f522990"), "the refit needs three settled days, band 10 %, and the drift watch applies none", advisor)


def rearm():
    hass = FakeHass()
    I.set_issue(hass, "freq_watchdog", True, persistent=True, entry_id="e")
    log = []
    stub = B4.Stub(_ctx=NS(_config=NS(freq_control_mode="observe", compressor_freq_entity="number.f")), _freq_fallback=True,
                   _freq_watchdog=NS(reset=lambda: log.append(1)), hass=hass, entry=NS(entry_id="e"), _spawn=lambda c: None,
                   _learned=NS(async_save=lambda: None), _freq_entity_reading=lambda: (None, 0, 0, None))
    CO.HeatPumpOptimizerCoordinator._observe_frequency(stub)
    return stub._freq_fallback is False and log == [1] and "freq_watchdog" not in issues_of(hass)


check(U("a26a7e9578"), "switching the frequency mode to observe re-arms the watchdog and clears the notice", rearm)

# ------------------------------------------------------------------ solve notices


def failed_notice():
    hass = FakeHass()
    hub = NS(failures=0)

    def fail():
        hub.failures += 1
        return hub.failures

    coord = B4.Stub(hass=hass, entry=NS(entry_id="e"), _pipeline=NS(hub=NS(fail=fail)), _last_optimization=NOW)
    for i in range(CO.SOLVE_FAILURE_ISSUE_COUNT):
        coord._solve_failures = i + 1
        CO._note_solve_failure(coord, RuntimeError("x"))
    got = issues_of(hass)["solve_failures"]["translation_placeholders"]
    return got == {"count": str(CO.SOLVE_FAILURE_ISSUE_COUNT), "last_success": NOW.isoformat(sep=" ", timespec="minutes")}


check(U("1ef3b58967"), "the notice carries the failed count and the last success time", failed_notice)
re4(U("003db46d70"), "an unusable worker process solves in this interpreter", "issues/solve_worker_fallback/D")
re4(U("0b50daa05c"), "the notice carries the worker's cause", "issues/solve_worker_fallback/title")

# ------------------------------------------------------------------ floor return


def carried():
    p = TP({})
    stub = NS(_ports=NS(params=lambda: p, planned_value=lambda k: 27.5 if k == "slab_temp_trajectory" else None,
                        planned_slab=lambda: 27.5), _last_house_sample=None, _space_interval=lambda *a: None)
    got = run(TL.ThermalLearning._propagated_slab(stub, None, None, None, True))
    model, st = TM.ThermalModel(p), TM.ThermalState(slab_temperature=25.0)
    from heatpump_optimizer import slab_seed
    slab_seed.seed(model, st, None, None)
    return got.get("slab_temperature") == 27.5 and st.slab_temperature == 25.0


check(U("9aab954dfb"), "with no reading the slab comes from the plan's prediction, not a measurement", carried)
PROB = [{"input": C.CONF_FLOOR_RETURN_TEMP_ENTITY, "entity_id": "sensor.floor"}]


def silence(after):
    since, _ = NO.floor_return_silence(PROB, None, NOW)
    since, found = NO.floor_return_silence(PROB, since, NOW + timedelta(minutes=61))
    return found is not None and NO.floor_return_silence(after, since, NOW + timedelta(minutes=62))[1] is None


check(U("ff0eb02357"), "a cleared slot reports no input problem, so the notice goes", lambda: silence([]))
check(U("72dfc0adaa"), "the first usable reading clears the notice", lambda: silence([]))

# ------------------------------------------------------------------ pump mode
MODES = {"cool": ("c1ce471bb5", "4995c89c88", "c4556ad6eb", "41c08bac4f"), "heat": ("68f2ed6116",), "dhw": ("ab65bfe285",),
         "cooldhw": ("e0d045ab45",), "heatdhw": ("57309aac57",), "unknown": ("71c271ed19",)}
for mode, ids in MODES.items():
    def held(m=mode):
        got, cleared = B4.pump_notice(m)
        if got["translation_key"] != f"pump_mode_unreadable_{m}" or not cleared:
            return False
        cap = PM.FULL_CAPABILITY if m == "unknown" else next(v for k, v in PM.MODES.items() if k.lower() == m)
        from heatpump_optimizer.inputs import InputReader
        hass = FakeHass({"sensor.mode": FakeState("unavailable")})
        reader = InputReader(hass, {C.CONF_HEAT_PUMP_MODE_ENTITY: "sensor.mode"})
        return PS.read(reader, last_good=cap, last_good_age_minutes=100.0).mode == cap

    check(U(ids[0]), f"the notice names mode {mode}, which bound the plan until it expired", held)


for uid in ("4995c89c88", "4995c89c88.3"):
    check(U(uid), "after three hours unread the mode no longer suppresses anything", B4.pump_capability)


def as_before():
    from heatpump_optimizer.inputs import InputReader
    never = PS.read(InputReader(FakeHass(), {}), last_good=None, last_good_age_minutes=None)
    return never.mode == PM.FULL_CAPABILITY and B4.expired_read(200.0).mode == PM.FULL_CAPABILITY


check(U("c4556ad6eb"), "expired capability equals the unconfigured one: everything", as_before)
check(U("c4556ad6eb.3"), "expired capability equals the unconfigured one: everything", as_before)


def slot_cleared():
    from heatpump_optimizer.inputs import InputReader
    sig = PS.read(InputReader(FakeHass(), {}), last_good=PM.MODES[next(iter(PM.MODES))], last_good_age_minutes=200.0)
    return sig.mode_source != PS.MODE_SOURCE_EXPIRED


check(U("41c08bac4f"), "with the slot cleared the notice condition is gone", slot_cleared)
check(U("41c08bac4f.3"), "with the slot cleared the notice condition is gone", slot_cleared)

# ------------------------------------------------------------------ disinfection switch


def switch(calls, state="off", mode="control", fail=False):
    async def svc(domain, service, data, blocking=True):
        calls.append(service)
        if fail:
            raise RuntimeError("refused")

    s = DI.DisinfectionSwitch({C.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.a", C.CONF_DHW_DISINFECTION_MODE: mode}, svc, lambda e: state)
    return s


def only_own():
    calls = []
    s = switch(calls, state="on")
    s.observed = True
    run(s.turn_on(dhw_blocked=False))
    s._readings = {"switch.a": (True, None)}
    run(s.release(NOW))
    return calls == [] and s.owned == [] and "dhw_disinfection_switch_entity" in {
        r.key for r in cf._OPTION_FIELDS if r.step == "hot_water_tank"}


check(U("ca80be0d1a"), "a switch found already on is never turned off; it is set on the hot water tank page", only_own)


def refused_call():
    calls, hass = [], FakeHass()
    s = switch(calls, fail=True)
    run(s.turn_on(dhw_blocked=False))
    LN.write_failed(hass, "e", s, False)
    got = issues_of(hass).get("dhw_disinfection_write_failed")
    return bool(got) and got["translation_placeholders"] == {"entity_id": "switch.a"} and s.memo is not True


check(U("611635ea91"), "a refused call raises the notice naming the entity and the program is not on", refused_call)


def observe_writes_nothing():
    calls = []
    s = switch(calls, mode="observe", fail=True)
    run(s.turn_on(dhw_blocked=False))
    return calls == [] and not s.controlling


check(U("c626eef990"), "in observe mode the switch is not written", observe_writes_nothing)


def next_cycle():
    calls = []
    s = switch(calls)
    for _ in range(4):
        run(s.turn_on(dhw_blocked=False))
        s.memo = None
    n = len(calls)
    s.end_boost()
    run(s.turn_on(dhw_blocked=False))
    return len(calls) == n + 1


check(U("8f27b0403e"), "the next cycle tries the switch again", next_cycle)

# ------------------------------------------------------------------ legionella guard


def gd(**kw):
    g, p = B4.guard(**kw)

    class St:
        async def async_wait_for_read(self):
            pass

    async def save():
        return None

    g.store, g._config, g.async_save, g._publish = St(), {}, save, lambda **k: None
    g._seen, g.hold_minutes, g.hold_last, g.attempt_peak = None, 0.0, None, None
    g._has_probe = lambda: True
    g.counted_from = None
    return g, p


def mode_block_cleared(block=False, enabled=True):
    g, p = gd()
    g.due_in_hours = lambda: -50.0
    g.check_mode_block(True)
    raised = "dhw_legionella_mode_blocked" in issues_of(g.hass)
    if not enabled:
        g._params = lambda: TP({C.CONF_DHW_TANK_VOLUME: 200.0, C.CONF_DHW_LEGIONELLA_ENABLED: False})
    g.check_mode_block(block)
    return raised and "dhw_legionella_mode_blocked" not in issues_of(g.hass)


check(U("c043a39829"), "a hot-water mode, or the cycle off, takes the block notice down",
      lambda: mode_block_cleared() and mode_block_cleared(block=True, enabled=False))


def off_plan(free, off=True):
    """A real solve of an overdue cycle whose Off window leaves only the ``free`` 15-min steps."""
    from heatpump_optimizer.optimizer import HeatPumpOptimizer
    start = datetime(2026, 1, 12)
    cfg = PR.house(dhw_legionella_enabled=True, dhw_legionella_temperature=60.0, dhw_legionella_interval_days=7,
                   dhw_free_disinfection_enabled=True)
    o = HeatPumpOptimizer(TM.ThermalModel(TP(cfg)), OPT.OptimizationConfig(
        horizon_hours=24, time_step_minutes=15, target_temp=21.0, min_temp=17.0, max_temp=23.0))
    ot, wi, ra, so = PR.weather("winter_cold", start)
    mask = None
    if off:
        mask = np.ones(96, bool)
        mask[free] = False
    st = TM.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(ot[0]),
                         dhw_temperature=55.0, dhw_hours_since_legionella=200.0, buffer_tank_temperature=40.0)
    r = o.optimize(inputs=PR.solve_inputs(initial_state=st, prices=PR.prices("winter_typical", start), outdoor_temps=ot,
                                          wind_speeds=wi, precipitation=ra, solar_radiation=so, start_time=start, off_steps=mask))
    return [i for i, why in enumerate(r.dhw_reasons) if why == "legionella"]


def no_stretch_no_cycle():
    assert off_plan([], off=False), "control: an open day plans a cycle"
    return off_plan([20, 40, 60, 80]) == []


for uid in ("ab7c552638", "ab7c552638.1"):
    check(U(uid), "with only single 15-min gaps (hold 20 min) no cycle step is planned", no_stretch_no_cycle)


def blocked_not_planned():
    from heatpump_optimizer.optimizer import HeatPumpOptimizer
    start = datetime(2026, 1, 12)
    cfg = PR.house(dhw_legionella_enabled=True, dhw_legionella_temperature=60.0, dhw_legionella_interval_days=7)
    o = HeatPumpOptimizer(TM.ThermalModel(TP(cfg)), OPT.OptimizationConfig(
        horizon_hours=24, time_step_minutes=15, target_temp=21.0, min_temp=17.0, max_temp=23.0))
    ot, wi, ra, so = PR.weather("winter_cold", start)
    st = TM.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(ot[0]),
                         dhw_temperature=45.0, dhw_hours_since_legionella=200.0, buffer_tank_temperature=40.0)
    r = o.optimize(inputs=PR.solve_inputs(initial_state=st, prices=PR.prices("winter_typical", start), outdoor_temps=ot,
                                          wind_speeds=wi, precipitation=ra, solar_radiation=so, start_time=start, dhw_blocked=True))
    return "legionella" not in r.dhw_reasons and float(np.sum(r.dhw_power_schedule)) == 0.0


for uid, fact in (("afb53f9e0c", "overdue"), ("afb53f9e0c.1", "never confirmed")):
    check(U(uid), f"{fact}: a mode without hot water plans no cycle", blocked_not_planned)
check(U("3ea5f84482"), "hot water is never planned into a blocked mode; only a notice is raised", blocked_not_planned)
check(U("9a89866496"), "a blocked mode plans no cycle and refuses the switch",
      lambda: blocked_not_planned() and run(switch([]).turn_on(dhw_blocked=True)) is False)


def overdue_blocked():
    g, p = gd()
    g.due_in_hours = lambda: -50.0
    g.check_mode_block(True)
    ph = issues_of(g.hass)["dhw_legionella_mode_blocked"]["translation_placeholders"]
    return ph["overdue_days"] == "3" and blocked_not_planned()


check(U("f7cf551342"), "overdue days shown and the blocked mode gets no cycle", overdue_blocked)


def silent_probe_unconfirmed():
    v = RC.judge(peak=None, target=60.0, why=None, cause=None, unhonoured=False, probe=True, pending=False,
                 attempt_peak=None, margin_k=1.0)
    g, p = gd()
    g._read_tank = lambda: None
    run(g.async_sample())
    return v.notice is None and g.last_cycle is None


check(U("460b32e711"), "with no tank reading nothing confirms a cycle", silent_probe_unconfirmed)


def cleared_by_confirmation(cause, before_target=False):
    g, p = gd()
    g.off_step = NS(signature=None)
    g.disinfect = NS(entity_id="switch.a", controlling=False, memo=None)
    with mock.patch.object(LE, "_cycle_limits_c", lambda *a: (45.0, 50.0)):
        g.raise_unreachable_issue(50.0, 60.0, cause, None)
    up = "dhw_legionella_unreachable" in issues_of(g.hass)
    run(g.async_track(50.0))
    still = "dhw_legionella_unreachable" in issues_of(g.hass)
    run(g.async_track(60.0))
    return up and still and "dhw_legionella_unreachable" not in issues_of(g.hass)


for uid, cause in (("23c044d881", "unshown"), ("afeb8cf6f1.1", "stopped"), ("afeb8cf6f1.2", "moved"), ("afeb8cf6f1.3", "bound"),
                   ("afeb8cf6f1.4", "programme_off"), ("afeb8cf6f1.5", "max_outlet"), ("afeb8cf6f1.6", "store_max")):
    check(U(uid), f"the {cause} notice stays below target and clears on a confirmed cycle",
          lambda c=cause: cleared_by_confirmation(c))
re4(U("afeb8cf6f1"), "the overdue notice clears once a cycle is confirmed", "issues/dhw_legionella_overdue/D", "shows days")


def never_seen():
    g, p = gd()
    g.counted_from = B4.dt_util.now() - timedelta(days=9)
    g.check_overdue()
    got = issues_of(g.hass)["dhw_legionella_overdue"]
    return got["translation_key"] == "dhw_legionella_overdue_never" and got["translation_placeholders"] == {"days": "9", "interval_days": "7"}


check(U("d0c81a3818"), "with none ever confirmed, days since counting began and the interval are shown", never_seen)


def stalled_cycle():
    c = RC.RunningCycle(NOW, NOW, shown=True)
    t = NOW
    for i in range(1, 25):
        t = NOW + timedelta(minutes=15 * i)
        c.note_peak(50.0, t)
    cause = c.cause(None, c.given_up(t), t)
    g, p = gd()
    g.off_step = NS(signature=None)
    g.disinfect = NS(entity_id="switch.a", controlling=False, memo=None)
    with mock.patch.object(LE, "_cycle_limits_c", lambda *a: (None, None)), mock.patch.object(B4.dt_util, "now", lambda: t):
        g.raise_unreachable_issue(50.0, 60.0, cause, NOW)
    ph = issues_of(g.hass)["dhw_legionella_unreachable"]["translation_placeholders"]
    return c.given_up(t) and cause == "stopped" and ph["reached"] == "50.0" and ph["target"] == "60" and ph["hours"] == "6"


check(U("a02facae82"), "a tank that stops climbing ends the cycle, with hours, reached and target shown", stalled_cycle)


def unconfirmed(why, cause):
    v = RC.judge(peak=50.0, target=60.0, why=why, cause=cause, unhonoured=False, probe=True, pending=False,
                 attempt_peak=None, margin_k=1.0)
    g, p = gd()
    g.attempt_stalled = False
    g.off_step = NS(signature=None)
    g.disinfect = NS(entity_id="switch.a", controlling=False, memo=None)
    with mock.patch.object(LE, "_cycle_limits_c", lambda *a: (None, None)):
        g._carry_out(v, NOW, NOW)
    return v.notice == cause and g.last_cycle is None


for uid, why, cause in (("8becf05ab0", None, "stopped"), ("8becf05ab0.1", "cut_off", "moved"), ("8becf05ab0.2", None, "programme_off")):
    check(U(uid), f"a {cause} cycle short of target is not credited", lambda w=why, c=cause: unconfirmed(w, c))


def bound_cycle():
    c = RC.RunningCycle(NOW, NOW, shown=True)
    for i in range(1, 49):
        c.note_peak(40.0 + i * 0.4, NOW + timedelta(minutes=15 * i))
    t = NOW + timedelta(hours=12)
    return c.cause(None, True, t) == "bound" and LE.DHW_LEGIONELLA_BOOST_MAX_HOURS == 12


check(U("23048b3cee"), "a still-climbing tank at the 12 h limit is reported as the bound", bound_cycle)


def reached_of_target():
    g, p = gd()
    g.off_step = NS(signature=None)
    g.disinfect = NS(entity_id="switch.a", controlling=False, memo=None)
    with mock.patch.object(LE, "_cycle_limits_c", lambda *a: (None, None)):
        g.raise_unreachable_issue(57.4, 60.0, "bound", NOW)
    ph = issues_of(g.hass)["dhw_legionella_unreachable"]
    return (ph["translation_key"] == "dhw_legionella_unreachable_bound" and ph["translation_placeholders"]["reached"] == "57.4"
            and ph["translation_placeholders"]["target"] == "60" and unconfirmed(None, "bound"))


check(U("bc331c3df2"), "the bound notice shows reached and target and credits nothing", reached_of_target)


def retried_in_a_day(cause):
    v = RC.judge(peak=50.0, target=60.0, why=None, cause=cause, unhonoured=False, probe=True, pending=False,
                 attempt_peak=None, margin_k=1.0)
    g, p = gd(attempt_stalled=v.stalled)
    return g._retry_hours() == 24.0


check(U("5f7f27b716"), "after the bound the cycle is due again in 24 h", lambda: retried_in_a_day("bound"))
check(U("5f7f27b716.1"), "after a reverted program the cycle is due again in 24 h", lambda: retried_in_a_day("programme_off"))


def not_turned_on_again(went_off=True):
    calls = []
    g, p = gd()
    sw = switch(calls)
    sw._readings = {}
    g.disinfect, g.switch_latched, g._dhw_blocked = sw, False, lambda: False
    g.cycle = RC.RunningCycle(NOW, NOW, programme_on=True, programme_off=went_off)
    g._switch_saved, g.reverted_notice, g.write_failed_notice = ({}, False), False, False
    run(g._drive_switch(True))
    return "turn_on" not in calls


check(U("cd0fe8c5e8"), "a program that went off is not turned on again (one that did not is)",
      lambda: not_turned_on_again() and not not_turned_on_again(False))


def limit(outlet, store, peak=50.0):
    return RC.judge(peak=peak, target=60.0, why=None, cause="bound", unhonoured=False, probe=True, pending=False,
                    attempt_peak=None, margin_k=1.0, limits_c=(outlet, store))


def outlet_notice():
    g, p = gd()
    g.off_step = NS(signature=None)
    g.disinfect = NS(entity_id="switch.a", controlling=False, memo=None)
    with mock.patch.object(LE, "_cycle_limits_c", lambda *a: (55.0, None)):
        g.raise_unreachable_issue(54.0, 60.0, limit(55.0, None, 54.0).notice, NOW)
    ph = issues_of(g.hass)["dhw_legionella_unreachable"]["translation_placeholders"]
    return ph["max_outlet"] == "55" and ph["reached"] == "54.0" and ph["target"] == "60" and g.last_cycle is None


check(U("8929ca2518"), "short with an outlet limit below target: notice shows reached, target and limit", outlet_notice)
check(U("8c8e68d063"), "an outlet limit raised above the target is no longer blamed",
      lambda: limit(55.0, None).notice == "max_outlet" and limit(65.0, None).notice == "bound")
check(U("ec16074e5a"), "a higher store maximum, or a lower disinfection temperature, removes the store cause",
      lambda: limit(None, 55.0).notice == "store_max" and limit(None, 65.0).notice == "bound"
      and RC.judge(peak=50.0, target=54.0, why=None, cause="bound", unhonoured=False, probe=True, pending=False,
                   attempt_peak=None, margin_k=1.0, limits_c=(None, 55.0)).notice == "bound")


def whole_interval():
    v = limit(None, 55.0)
    g, p = gd(attempt_stalled=v.stalled)
    return v.stalled and g._retry_hours() == 7 * 24.0


check(U("cf8c30adbb.2"), "a store-capped cycle waits a whole interval", whole_interval)


def cw(target, step=5.0):
    from heatpump_optimizer import pump_arbiter as PA
    hass = FakeHass({"number.d": FakeState("50", attributes={"min": 20, "max": 75, "step": step, "unit_of_measurement": "°C"})})
    cfg = {C.CONF_DHW_SETPOINT_ENTITY: "number.d", C.CONF_DHW_ENABLED: True, C.CONF_DHW_LEGIONELLA_ENABLED: True,
           C.CONF_DHW_LEGIONELLA_TEMP: target, C.CONF_PUMP_DUTY_MODE: "control", C.CONF_DHW_TANK_VOLUME: 200.0}
    return hass, cfg, TP(cfg), PA.cycle_write(hass, cfg, TP(cfg))


def off_step(target):
    hass, cfg, params, write = cw(target)
    n = LN.OffStepNotice(hass, "e")
    n.check(params, cfg)
    return hass, n, params, cfg, write


def step_text():
    hass, n, params, cfg, write = off_step(58.0)
    ph = issues_of(hass)["dhw_legionella_off_step"]["translation_placeholders"]
    return ph["written"] == "55" and ph["step"] == "5" and ph["legionella_temp"] == "58" and write.written_c <= 58.0


check(U("0265fc37be"), "a 5 degree step writes 55 for 58: never above the chosen temperature", step_text)


def only_config():
    hass, n, params, cfg, write = off_step(60.0)
    return "dhw_legionella_off_step" not in issues_of(hass) and write.written_c == 60.0


check(U("35cc4b608e"), "the same pump and tank are fine once the temperature is on a step", only_config)


def clears_on_step():
    hass, n, params, cfg, write = off_step(58.0)
    up = "dhw_legionella_off_step" in issues_of(hass)
    n.check(TP({**cfg, C.CONF_DHW_LEGIONELLA_TEMP: 60.0}), cfg)
    return up and "dhw_legionella_off_step" not in issues_of(hass)


check(U("91500646da"), "the notice clears when the setting is on the step", clears_on_step)
re4(U("df4985b19c"), "no tank sensor: unverified notice, attempt only", "issues/dhw_legionella_unverified/D", table=C5)


def countdown_reset():
    v = RC.judge(peak=None, target=60.0, why=None, cause="unshown", unhonoured=False, probe=False, pending=False,
                 attempt_peak=None, margin_k=1.0)
    g, p = gd(last_cycle=None)
    g._has_probe = lambda: False
    g.attempt_stalled, g.off_step = False, NS(signature=None)
    g.counted_from = B4.dt_util.now() - timedelta(days=30)
    before = g.hours_since()
    g._carry_out(v, B4.dt_util.now(), B4.dt_util.now())
    return before > 700 and g.hours_since() < 1 and g.last_cycle is None


check(U("a4684cbef5"), "the countdown restarts as if run while no completion is recorded", countdown_reset)


def above_ph():
    hass = FakeHass()
    p = NS(dhw_legionella_temp=60.0, dhw_setpoint=52.0, dhw_legionella_interval_days=7.0, dhw_enabled=True, legionella_cycle_active=True)
    LN.ceiling(hass, "e", p, None)
    return issues_of(hass)["dhw_legionella_above_setpoint"]["translation_placeholders"] == {
        "legionella_temp": "60", "setpoint": "52", "interval_days": "7"}


check(U("28036bbb3f"), "raised with the cycle temperature above the chosen charge limit", above_ph)

# ------------------------------------------------------------------ money


def cur_hass(unit="EUR/kWh", conf="SEK"):
    h = FakeHass({"sensor.p": FakeState("1.0", attributes={"unit_of_measurement": unit})})
    h.config.currency = conf
    CO._audit_price_units(h, {C.CONF_PRICE_ENTITY: "sensor.p", "price_source": "entity"}, "e")
    return h


check(U("a8e47b8e16"), "the notice names entity, feed currency and HA currency",
      lambda: issues_of(cur_hass())["price_currency"]["translation_placeholders"] == {"entity": "sensor.p", "feed": "EUR", "configured": "SEK"})
check(U("fb7b295d4f"), "figures are published in the feed's currency",
      lambda: CUR.figure_currency(cur_hass(), "sensor.p") == "EUR")


def labelled():
    h = cur_hass()
    cur = {C.CONF_PRICE_ENTITY: "sensor.p", "price_source": "entity"}
    rows = {r.key: r for r in cf._OPTION_FIELDS}
    units = []
    for k in (C.CONF_GRID_FEE_FIXED, C.CONF_CONTRACT_FIXED_PRICE, C.CONF_WOOD_PRICE_SEK_M3):
        sel = rows[k].widget.of(h, cur)
        units.append(sel.config["unit_of_measurement"])
    return all(u.startswith("EUR") for u in units)


check(U("95da023514"), "grid fee, contract price and firewood fields are labelled in the feed currency", labelled)
check(U("5b136c9623"), "the unit notice names the entity and its unit",
      lambda: issues_of(cur_hass("bananas"))["price_unit_price"]["translation_placeholders"] == {"entity": "sensor.p", "unit": "bananas"})


def raw_kept():
    from heatpump_optimizer.inputs import price_per_kwh
    return price_per_kwh(7.0, "SEK/litre") == 7.0 and abs(price_per_kwh(700.0, "SEK/MWh") - 0.7) < 1e-9


check(U("4b60a0e7ca"), "an unrecognised unit keeps the raw number as whole units per kWh", raw_kept)


def unit_clears():
    h = cur_hass("bananas", "EUR")
    up = "price_unit_price" in issues_of(h)
    h.states.set("sensor.p", FakeState("1.0", attributes={"unit_of_measurement": "EUR/kWh"}))
    CO._audit_price_units(h, {C.CONF_PRICE_ENTITY: "sensor.p", "price_source": "entity"}, "e")
    return up and "price_unit_price" not in issues_of(h)


check(U("48746d4326"), "a recognised unit clears the notice on the next audit", unit_clears)
