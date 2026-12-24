"""D6-s11 E: do the nb sentences on menus, grid fees, solar, learning, scenario and reset pages match the code.

Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/probes_e.py
Expected: every probe HOLDS except those of the rows marked false in rows/e.tsv; 0 errored.
Baseline 3b7bae2f. Machine: 4-CPU Linux container.
"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from probe_lib import probe, main
import asyncio, inspect, json, math
from datetime import datetime, timedelta, timezone
import numpy as np

from harness import FakeHass, FakeEntry, FakeState
from heatpump_optimizer import (const as c, config_flow as cf, settings_index as si, grid_fee as gf, tariff as tf,
    pv, pv_forecast as pvf, scenario_savings as ss, scenario_offer as so, coordinator as co, entry_config as ec,
    sysid as sx, pump_arbiter as pa, curve_learning as cl, comfort_learning as cm, fabric_learning as fl,
    price_model as pm, away, learning_freeze as lf, debugger as dbg, topology, button, sensor, snapshots as sn,
    replay_doc, inputs)
from heatpump_optimizer.entry_config import EntryConfig

NB = json.load(open("custom_components/heatpump_optimizer/translations/nb.json"))
run = asyncio.run
CO = co.HeatPumpOptimizerCoordinator
T0 = datetime(2026, 1, 14, 2, 0, tzinfo=timezone.utc)


def src(obj):
    return inspect.getsource(obj)


class NS:
    def __init__(self, **kw):
        self.__dict__.update(kw)


def options_flow(opts=None, data=None):
    hass = FakeHass()
    hass.config.language = "nb"
    entry = FakeEntry(data=data or {"name": "Hjemme"}, options=dict(opts or {}), entry_id="e1")
    hass.config_entries.entries.append(entry)
    f = cf.HeatPumpOptimizerConfigFlow.async_get_options_flow(entry)
    f.hass = hass
    return f, entry, hass


def cfg(**kw):
    return EntryConfig.from_mapping(kw)


def kids(menu):
    return list(si.menu_children(cf._MENU_NODES, menu))


def rows(step):
    return [r.key for r in cf._OPTION_FIELDS if r.step == step]


# -- menus, find, text, overview -------------------------------------------
@probe
def menus():
    want = {
        "menu_overview_setup": {"setup_overview", "quick_setup", "modbus_prefill", "all_settings"},
        "menu_comfort_hot_water": {"comfort", "away", "rooms", "hot_water", "menu_hot_water_hardware"},
        "menu_hot_water_hardware": {"hot_water_tank", "hot_water_pumps"},
        "menu_savings_energy": {"tuning", "menu_grid", "solar_pv"},
        "menu_grid": {"grid", "grid_fees", "grid_connection"},
        "menu_heating_building": {"building", "building_preset", "heat_curve"},
        "menu_thermal_model": {"thermal_model", "thermal_model_zones"},
        "menu_sensors": {"entities", "entities_metering", "entities_pump"},
        "menu_learning_system": {"learning", "learning_features", "factory_reset"},
    }
    miss = {m: sorted(w - set(kids(m))) for m, w in want.items() if w - set(kids(m))}
    return not miss, f"menu children missing: {miss}"


@probe
def find_and_text():
    f, entry, hass = options_flow()
    form = run(f.async_step_find_setting(None))
    labels = [o["label"] for o in next(iter(form["data_schema"].schema.values())).config["options"]]
    pages = {r.step for r in cf._OPTION_FIELDS}
    steps = {o["value"].split("/")[0] for o in next(iter(form["data_schema"].schema.values())).config["options"]}
    found = run(f.async_step_find_setting({"setting": "peak_tariff"}))
    empty = run(f.async_step_find_setting({"setting": ""}))
    one = found.get("menu_options", {})
    by_desc = si.matches([si.Setting("p", "Page", None, "k", "Label", "uniquedesc", "")], "uniquedesc")
    none = run(f.async_step_find_setting({"setting": "zzzzqq"}))
    ok = (found["type"] == "menu" and all(": " in v for v in one.values()) and empty.get("step_id") == "init"
          and pages - steps <= {"modbus_prefill"} and bool(by_desc) and none["type"] == "form")
    return ok, f"pages without hit {sorted(pages - steps)}; peak_tariff->{list(one)[:3]}; empty->{empty.get('step_id')}; n={len(labels)}"


@probe
def all_settings_text():
    opts = {c.CONF_TIBBER_TOKEN: "SECRETTOKEN123", c.CONF_AWAY_PRESENCE_ENTITY: "person.kari",
            c.CONF_HOLIDAY_CALENDAR_ENTITY: "calendar.ferie", c.CONF_PV_PEAK_KW: 7.5}
    f, entry, hass = options_flow(opts, {"name": "Hemmelighytta"})
    res = run(f.async_step_all_settings(None))
    text = res["description_placeholders"]["settings_text"]
    leaked = [s for s in ("SECRETTOKEN123", "person.kari", "calendar.ferie", "Hemmelighytta", "59.33", "18.07") if s in text]
    lines = [l for l in text.splitlines() if l and not l.startswith(("#", "`"))]
    heads = [l for l in text.splitlines() if l.startswith("# ")]
    one_per_line = all("[" in l and "]:" in l for l in lines)
    saved = dict(entry.options)
    back = run(f.async_step_all_settings({}))
    ok = not leaked and one_per_line and len(heads) > 5 and "7.5" in text and entry.options == saved and not hass.config_entries.updated
    return ok, f"leaked={leaked}; pages={len(heads)}; lines={len(lines)}; writes={hass.config_entries.updated}; submit->{back.get('step_id')}"


@probe
def overview():
    s = topology.describe_setup({}, "nb")
    text = topology.render_text_summary(s)
    empty = [x for x in s["slots"] if x["entity"] is None]
    shown = [x["label"] for x in empty if x["label"] in text]
    s2 = topology.describe_setup({c.CONF_DHW_ENABLED: False}, "nb")
    ok = bool(empty) and len(shown) == len(empty) and len(s2["slots"]) != 0
    return ok, f"empty slots={len(empty)} shown={len(shown)}"


# -- entry flow ------------------------------------------------------------
@probe
def finish_now():
    s = src(cf.HeatPumpOptimizerConfigFlow)
    f = cf.HeatPumpOptimizerConfigFlow(); f.hass = FakeHass()
    f._data.update({"name": "x"})
    menu = run(f.async_step_finish_setup(None))
    ov = run(f.async_step_finish_now(None))
    done = run(f.async_step_setup_overview({}))
    later = all(rows(p) for p in ("comfort", "building", "hot_water", "building_preset"))
    ok = ("finish_now" in menu["menu_options"] and ov["step_id"] == "setup_overview" and done["type"] == "create_entry"
          and s.count("async_create_entry(") == 1 and later)
    return ok, f"menu={list(menu['menu_options'])}; finish_now->{ov['step_id']}->{done['type']}; create_entry sites(source)={s.count('async_create_entry(')}"


@probe
def reauth():
    s = src(cf.HeatPumpOptimizerConfigFlow.async_step_reauth_confirm)
    cs = src(co)
    starts = [l.strip() for l in cs.splitlines() if "async_start_reauth" in l]
    ok = "async_update_entry" in s and "async_reload" in s and 'verdict == "ok"' in s and bool(starts) and ("401" in cs or "Auth" in cs)
    return ok, f"source: reauth_confirm stores token then reloads; coordinator starts reauth: {starts[:2]}"


# -- grid peak tariff ------------------------------------------------------
def tariff(**kw):
    base = dict(enabled=True, price_per_kw=45.0)
    base.update(kw)
    return tf.CapacityTariff(**base)


@probe
def peak_enabled():
    on, off = tariff(), tariff(enabled=False)
    return on.marginal_price_per_kw > 0 and off.marginal_price_per_kw == 0 and "_tariff_fields(tariff" in src(co), \
        f"marginal on={on.marginal_price_per_kw} off={off.marginal_price_per_kw}; source: solve gets _tariff_fields"


@probe
def peak_months():
    m = tf.peak_tariff_months("Nov-Mar")
    t = tariff(months=m)
    return (m == frozenset({11, 12, 1, 2, 3}) and tariff(months=tf.peak_tariff_months("")).sample_factor(datetime(2026, 7, 1)) == 1.0
            and t.sample_factor(datetime(2026, 7, 1, 12)) == 0.0), f"Nov-Mar={sorted(m)} july factor={t.sample_factor(datetime(2026,7,1,12))}"


@probe
def peak_hours():
    h = tf.peak_tariff_hours("07:00-19:00")
    t = tariff(peak_hours=h, offpeak_factor=0.3)
    empty = tariff(peak_hours=tf.peak_tariff_hours(""), offpeak_factor=0.3)
    a, b, e = t.sample_factor(datetime(2026, 1, 14, 12)), t.sample_factor(datetime(2026, 1, 14, 22)), empty.sample_factor(datetime(2026, 1, 14, 3))
    return (a, b, e) == (1.0, 0.3, 1.0), f"in={a} out={b} empty={e}"


@probe
def peak_weekdays():
    t = tariff(weekdays_only=True, offpeak_factor=0.5)
    v = [t.sample_factor(datetime(2026, 1, d, 12)) for d in (16, 17, 18)]
    one = tariff(weekdays_only=True, offpeak_factor=1.0, peak_hours=tf.peak_tariff_hours("07:00-19:00"))
    w = [one.sample_factor(datetime(2026, 1, 17, h)) for h in (3, 12)]
    return v == [1.0, 0.5, 0.5] and w == [1.0, 1.0], f"fri/sat/sun={v}; factor 1.0 weekend={w}"


@probe
def peak_offpeak_zero():
    def rec(f):
        t = tariff(peak_hours=tf.peak_tariff_hours("07:00-19:00"), offpeak_factor=f)
        p = tf.PeakTracker()
        for h, kw in ((2, 8.0), (3, 1.0)):
            p.observe(datetime(2026, 1, 14, h, tzinfo=timezone.utc), kw, t)
        return p.peaks
    half, zero = rec(0.5), rec(0.0)
    return half == [4.0] and zero == [], f"0.5 night 8kW->{half}; 0 ->{zero}"


@probe
def peak_distinct_off():
    def bill(dist):
        t = tariff(distinct_days=dist)
        p = tf.PeakTracker()
        for d, h, kw in ((1, 7, 9.0), (1, 8, 8.0), (1, 9, 7.0), (2, 7, 2.0), (3, 7, 1.0), (4, 7, 0.5)):
            p.observe(datetime(2026, 1, d, h, tzinfo=timezone.utc), kw, t)
        return round(p.billed_peak_kw(t), 2)
    return bill(False) == 8.0 and bill(True) == 4.0, f"off={bill(False)} on={bill(True)}"


@probe
def guards_page():
    keys = rows("grid_connection")
    return c.CONF_FUSE_GUARD_ENABLED in keys and c.CONF_PEAK_GUARD_ENABLED in keys and c.CONF_MAIN_FUSE_A in keys \
        and c.CONF_PEAK_TARIFF_PRICE in rows("grid") and c.CONF_GRID_FEE_RULES in rows("grid_fees"), f"{keys}"


# -- grid fees -------------------------------------------------------------
@probe
def dso_sweden():
    cat = gf.SWEDEN_CATALOG
    return all(("Ellevio" in r["label"] or "Göteborg" in r["label"]) and r.get("dated") for r in cat.values()), \
        f"{[(k, v['dated']) for k, v in cat.items()]}"


@probe
def dso_writes():
    pid = "ellevio_villa_effekt_2026"
    a = gf.apply_catalog(pid)
    ok = (a[c.CONF_GRID_FEE_MODE] == "rules" and a[c.CONF_PEAK_TARIFF_ENABLED] is True and a[c.CONF_GRID_FEE_RULES]
          and c.CONF_PEAK_TARIFF_PRICE in a)
    return bool(ok), f"writes {sorted(a)}"


@probe
def dso_edit_survives():
    """Select a product, then edit its rule on the same page and save: is the edit kept?"""
    pid = "ellevio_villa_effekt_2026"
    f, entry, hass = options_flow({c.CONF_DSO_PRODUCT: pid, c.CONF_GRID_FEE_MODE: "rules", c.CONF_GRID_FEE_RULES: "= 0.07"})
    run(f.async_step_grid_fees({c.CONF_DSO_PRODUCT: pid, c.CONF_GRID_FEE_MODE: "rules",
                                c.CONF_GRID_FEE_RULES: "= 0.11", c.CONF_GRID_FEE_FIXED: 0.0, c.CONF_CONTRACT_FIXED_PRICE: 0.0}))
    got = entry.options.get(c.CONF_GRID_FEE_RULES)
    return got == "= 0.11", f"submitted rules '= 0.11' with product still selected, stored {got!r}"


@probe
def dso_end_date():
    return "date" not in src(gf.apply_catalog).replace("dated", "") and gf.apply_catalog("ellevio_villa_effekt_2026") is not None \
        and datetime.now().date() > datetime(2026, 5, 31).date(), "row ended 2026-05-31 still applies (source: no date test)"


@probe
def dso_unknown():
    r = gf.apply_catalog("nope_2030")
    return r is None, f"unknown -> {r}"


@probe
def fee_modes():
    opts = NB["selector"]["grid_fee_mode"]["options"]
    w = datetime(2026, 1, 14, 12)
    r = gf.GridFeeSchedule.from_config({c.CONF_GRID_FEE_MODE: "rules", c.CONF_GRID_FEE_FIXED: 0.1, c.CONF_GRID_FEE_RULES: "Nov-Mar = 0.25\n= 0.05"})
    e = gf.GridFeeSchedule.from_config({c.CONF_GRID_FEE_MODE: "entity", c.CONF_GRID_FEE_FIXED: 0.1})
    n = gf.GridFeeSchedule.from_config({c.CONF_GRID_FEE_MODE: "none", c.CONF_GRID_FEE_FIXED: 0.1})
    v = (round(r.current_fee(w), 4), round(e.current_fee(w, 0.5), 4), n.current_fee(w))
    vec = e.fee_vector([w, w + timedelta(hours=30)], 0.5)
    ok = v == (0.4, 0.6, 0.0) and list(np.round(vec, 4)) == [0.6, 0.6] and opts["rules"] == "Tidsbaserte regler" \
        and opts["entity"] == "Direktesensor" and opts["none"] == "Ingen" \
        and NB["options"]["step"]["grid_fees"]["data"]["grid_fee_mode"] == "Nettleie" and "prices + self._fee_series" in src(co)
    return ok, f"rules/entity/none={v}; vector={list(vec)}; labels={opts}; source: prices + fee series"


@probe
def fee_rule_grammar():
    a = gf.parse_rules("Nov-Mar Mon-Fri 06:00-22:00 = 0.25")
    b = gf.parse_rules("= 0,25")
    d = gf.parse_rules("Jul = 0.1\nSat = 0.2\nJan = 0.3\n= 0.4")
    over = gf.GridFeeSchedule(mode="rules", rules=gf.parse_rules("= 0.1, Jan = 0.2")).current_fee(datetime(2026, 1, 1))
    ok = len(a) == 1 and a[0].rate == 0.25 and len(b) == 1 and b[0].rate == 0.25 and len(d) == 4 and abs(over - 0.3) < 1e-9
    return ok, f"example={a[0].rate}; '= 0,25'={[r.rate for r in b]}; optional parts n={len(d)}; overlap={over}"


@probe
def fee_one_per_line():
    """Two lines, the second opening with its time part (optional month/weekday left out)."""
    text = "Nov-Mar = 0.25\n06:00-22:00 = 0.10"
    verdict = gf.spec_problem(text)
    return verdict is None, f"{text!r} -> flow error {verdict}"


@probe
def fee_entity_units():
    h = FakeHass({"sensor.f": FakeState("0.3", unit="SEK/kWh")})
    v = co._grid_fee_entity_value(h, {c.CONF_GRID_FEE_ENTITY: "sensor.f"})
    return v == 0.3, f"entity value={v}"


def comparison(price):
    led = NS(metered_energy=lambda m: {"kwh": 100.0, "sek": 90.0}, line=lambda m, n: {"sek": 0.0},
             meta_mean=lambda m, n: 1.0)
    stub = NS(_ledger=led, _ctx=NS(_config=cfg(**{c.CONF_CONTRACT_FIXED_PRICE: price})))
    return CO._contract_comparison(stub, "2026-01")


@probe
def contract():
    a, z = comparison(1.2), comparison(0.0)
    name = NB["entity"]["sensor"]["cost_contract_comparison"]["name"]
    ok = a.get("fixed_sek") == 120.0 and "fixed_sek" not in z and "kontraktssammenligning" in name.lower()
    return ok, f"1.2 SEK/kWh -> {a.get('fixed_sek')}; 0 -> {'fixed_sek' in z}; sensor nb name {name!r}"


# -- scenario --------------------------------------------------------------
@probe
def scenario_templates():
    now = T0
    off = ss.resolve_live_price(cfg(), "SEK", 1.0, None, 1.25, 0.1, now)
    flat = ss.resolve_live_price(cfg(**{c.CONF_SCENARIO_SAVINGS_ENABLED: True, c.CONF_SCENARIO_TEMPLATE: "flat", c.CONF_SCENARIO_FLAT_PRICE: 0.7}), "SEK", 1.0, None, 1.0, 0.0, now)
    sc = ss.resolve_live_price(cfg(**{c.CONF_SCENARIO_SAVINGS_ENABLED: True, c.CONF_SCENARIO_TEMPLATE: "scaled", c.CONF_SCENARIO_SCALE: 2.0, c.CONF_SCENARIO_OFFSET: 0.1}), "SEK", 1.0, None, 1.0, 0.0, now)
    led = ss.MonthlyLedger()
    conf = cfg(**{c.CONF_SCENARIO_SAVINGS_ENABLED: True})
    ss.book_interval(led, now, conf, {"baseline_kw": 2.0, "scenario_price": 0.7, "grid_fee": 0.3}, 1.0, 1.0, True, utc_now=now)
    line = led.line(ss.month_key(now), ss.SCENARIO_BASELINE_LINE)
    ok = (off == (None, "ok") and flat[0] == 0.7 and abs(sc[0] - 2.1) < 1e-9 and abs(line["sek"] - 2.0) < 1e-9
          and c.DEFAULT_SCENARIO_SAVINGS_ENABLED is False and set(c.SCENARIO_SOURCES) == {"template", "external_integration"})
    return ok, f"off={off} flat={flat} scaled(1*2+0.1)={sc} booked baseline 2kWh*(0.7+0.3 fee)={line['sek']}"


@probe
def scenario_entity():
    start = T0.replace(minute=0)
    st = FakeState("1", attributes={"today": [{"startsAt": (start + timedelta(minutes=15 * i)).isoformat(), "total": 1.0 + i} for i in range(8)], "unit_of_measurement": "EUR/kWh"})
    conf = cfg(**{c.CONF_SCENARIO_SAVINGS_ENABLED: True, c.CONF_SCENARIO_TEMPLATE: "price_entity", c.CONF_SCENARIO_ENTITY: "sensor.p", c.CONF_SCENARIO_CURRENCY_FACTOR: 10.0})
    got = ss.resolve_live_price(conf, "SEK", 5.0, st, 1.0, 0.0, start + timedelta(minutes=16))
    conf1 = cfg(**{c.CONF_SCENARIO_SAVINGS_ENABLED: True, c.CONF_SCENARIO_TEMPLATE: "price_entity", c.CONF_SCENARIO_ENTITY: "sensor.p"})
    mism = ss.resolve_live_price(conf1, "SEK", 5.0, st, 1.0, 0.0, start)
    opts = NB["selector"]["scenario_template"]["options"]
    src_opt = NB["selector"]["scenario_source"]["options"]
    ok = got[0] == 20.0 and mism[1] == "currency_mismatch" and c.DEFAULT_SCENARIO_CURRENCY_FACTOR == 1.0 \
        and opts["flat"] == "Fastpris" and opts["scaled"] == "Skalert spotpris" and opts["price_entity"].startswith("Prissensor") \
        and src_opt["external_integration"].startswith("Ekstern integrasjon")
    return ok, f"2nd quarter total 2.0*factor10={got}; factor 1 EUR vs SEK={mism}; labels={opts}, {src_opt}"


# -- solar -----------------------------------------------------------------
@probe
def pv_surplus_economics():
    m = pv.import_margin(np.array([1.0]), 0.4)[0]
    blend = pv.blended_block_prices(np.array([1.0, 1.0]), np.array([0.0, 2.0]), 0.4, 2.0)
    return abs(m - 0.6) < 1e-9 and list(np.round(blend, 3)) == [1.0, 0.4], f"margin={m} block price no/full surplus={list(blend)}"


@probe
def pv_model_eff():
    conf = pv.PVConfig(enabled=True, peak_kw=10.0, system_efficiency=0.8)
    a = pv.forecast_production_kw(np.array([1000.0, 500.0, 2000.0]), conf)
    return list(a) == [8.0, 4.0, 10.0] and c.DEFAULT_PV_EFFICIENCY == 0.8, f"10kWp eff .8 -> {list(a)}; default {c.DEFAULT_PV_EFFICIENCY}"


@probe
def pv_export():
    h = FakeHass({"sensor.x": FakeState("0.9", unit="SEK/kWh")})
    stub = NS(hass=h, _ctx=NS(_config=cfg(**{c.CONF_PV_EXPORT_PRICE_ENTITY: "sensor.x"})), effective_config=cfg(**{c.CONF_PV_EXPORT_PRICE: 0.2}))
    a = CO._pv_export_price(stub)
    stub._ctx = NS(_config=cfg())
    b = CO._pv_export_price(stub)
    return a == 0.9 and b == 0.2, f"entity={a} static={b}"


@probe
def pv_live_step():
    conf = pv.PVConfig(enabled=True, peak_kw=5.0)
    s, _ = pv.merge_forecast(np.array([1.0, 1.0]), conf, np.array([0.5, 0.5]), 0.25, measured_kw=9.0)
    return list(s) == [4.5, 0.5], f"surplus {list(s)} (meter 9 capped to 5; later step modelled)"


@probe
def pv_forecast_sensors():
    names = {n for n, _ in replay_doc.PV_FORECAST_SPELLING}
    many = run(pvf.save_errors(None, [f"sensor.{i}" for i in range(9)]))
    eight = run(pvf.save_errors(None, [f"sensor.{i}" for i in range(8)]))
    conf = pv.PVConfig(enabled=True, peak_kw=20.0, system_efficiency=0.5, forecast_entities=("sensor.a",))
    s, _ = pv.merge_forecast(np.array([1.0, 1.0]), conf, np.zeros(2) + 0.1, 0.25, user_kw=np.array([3.0, 0.0]), covered=np.array([True, False]))
    ok = {"forecast", "detailedForecast", "detailedHourly", "watts"} <= names and many and not eight \
        and list(np.round(s, 2)) == [2.9, 0.9] and c.INPUT_MAX_AGE_MINUTES[c.CONF_PV_FORECAST_ENTITIES] == 1440 \
        and pvf.PLAN_STEP_MINUTES == 15
    return bool(ok), f"9 entities->{many}; 8->{eight}; covered step=user value, uncovered=model: {list(s)}; max age 1440 (scaled by staleness setting); step {pvf.PLAN_STEP_MINUTES}"


@probe
def pv_house_gain():
    s = src(co)
    return set(c.SOLAR_SOURCES) == {"weather", "open_meteo"} and "solar_array = np.array(solar_list" in s \
        and "pvf.read_forecast" not in src(CO._weather_series), f"solar sources={c.SOLAR_SOURCES}; source: _weather_series never reads PV forecast sensors"


# -- learning page ---------------------------------------------------------
@probe
def learning_defaults():
    d = {k: getattr(c, "DEFAULT_" + n) for k, n in (("stale", "STALENESS_ENABLED"), ("comfort", "COMFORT_LEARNING_ENABLED"),
         ("sysid", "SYSID_ENABLED"), ("prior", "PRICE_PRIOR_ENABLED"), ("debug", "DEBUG_COLLECT"))}
    flags = {r.key for r in cf._OPTION_FIELDS if r.step == "learning" and r.widget is bool}
    on = {k for k in flags if next(r for r in cf._OPTION_FIELDS if r.key == k).default}
    return on == {c.CONF_STALENESS_ENABLED, c.CONF_PRICE_PRIOR_ENABLED} and len(flags) == 5, f"{d}; on={sorted(on)}"


def read_old(enabled=True, scale=1.0, age_h=100):
    now = T0
    h = FakeHass({"sensor.t": FakeState("21", last_updated=now - timedelta(hours=age_h), unit="°C")})
    rd = inputs.InputReader(h, {c.CONF_INDOOR_TEMP_ENTITY: "sensor.t"}, now=lambda: now, enabled=enabled, scale=scale)
    return rd.read(c.CONF_INDOOR_TEMP_ENTITY)


@probe
def watchdog():
    on, off = read_old(), read_old(enabled=False)
    facts = "learners_frozen" in src(co)
    return (not on.ok) and on.problem == "stale" and off.ok and off.value == 21.0 and facts, \
        f"100h old value: watchdog on -> {on.problem}; off -> {off.value} accepted"


@probe
def watchdog_scale():
    a, b = read_old(age_h=8, scale=1.0), read_old(age_h=8, scale=2.0)
    return a.problem == "stale" and b.problem is None, f"8h old: scale1={a.problem} scale2={b.problem}"


@probe
def learners_persist():
    s = src(CO._thermal_learning_payload)
    return "house_heat_loss_scale" in src(CO) and '"solar_aperture"' in s and "async_save" in src(CO._async_save_thermal_learning), \
        "source: learned state written to stores, reloaded after restart"


@probe
def comfort():
    l = cm.ComfortLearner()
    for i in range(12):
        l.record_override(cm.OverrideEvent(T0 + timedelta(hours=i), 2.0, 20.0, 21.0, 1.0))
    moved = l.effective_weight - l.configured_weight
    from heatpump_optimizer import climate
    calls = "record_setpoint_override(float(temp))" in src(climate)
    has_sensor = "learning_comfort_weight" in src(sensor) and "learning_comfort_weight" in NB["entity"]["sensor"]
    has_btn = "learning_reset_comfort_weight" in NB["entity"]["button"]
    return bool(moved > 0 and calls and has_sensor and has_btn), f"12 up overrides move weight by {moved:.2f}; climate feeds it; sensor={has_sensor} button={has_btn}"


@probe
def sysid_buttons():
    import heatpump_optimizer as pkg
    pkgdir = os.path.dirname(pkg.__file__)
    callers = [f for f in os.listdir(pkgdir) if f.endswith(".py") and ".arm_system_identification(" in open(os.path.join(pkgdir, f)).read()]
    cfgs = sx.SysIdConfig()
    levels = len(sx.SWEEP_FRACTIONS)
    night = (cfgs.start_hour, cfgs.end_hour, cfgs.min_outdoor_temp, cfgs.max_outdoor_temp, cfgs.max_price_percentile)
    ok = callers == ["button.py"] and levels == 5 and night == (23, 5, -5.0, 10.0, 30.0)
    return ok, f"armed only from {callers}; sweep levels={levels}; night/outdoor/price={night}"


@probe
def sysid_duration():
    span = len(sx.SWEEP_FRACTIONS) * sx.CYCLE_HOURS
    lv = sx.sweep_levels_kw(1.0, 5.0)
    s = src(pa._experiment_duty)
    ok = span == 2.5 and sx.SysIdConfig().step_hours <= 2.5 and min(lv) == 1.0 and max(lv) == 5.0 and '"space"' in s
    return ok, f"sweep {span} h over {lv}; probe <= {sx.SysIdConfig().step_hours} h; duty space only (hot water only if sweep tank cold)"


@probe
def sysid_abort():
    res = []
    for kind in (sx.KIND_FIT, sx.KIND_PROBE, sx.KIND_SWEEP):
        e = sx.SystemIdentification()
        e.kind, e.phase, e.phase_started, e._baseline_temp = kind, sx.PHASE_STEP, T0, 21.0
        e.step(T0 + timedelta(minutes=30), 23.0, 0.0, 0.1, np.array([0.1]), 0, 5.0)
        res.append(e.phase)
    return res == [sx.PHASE_ABORTED] * 3, f"+2K drift: {res}; bound {sx.SysIdConfig().max_excursion_c} K"


@probe
def price_prior():
    known = [1.0, 2.0, 3.0]
    starts = [T0 + timedelta(minutes=15 * i) for i in range(8)]
    off, mask, _ = pm.extend_price_series(known, 8, starts, None)
    class M:
        def shape_for(self, w): return [1.0] * 24
        def confidence(self, w): return 1.0
        def predict(self, w, level): return level * 0.5
        def sigma(self, w, level): return 0.0
    on, mask2, _ = pm.extend_price_series(known, 8, starts, M())
    stub = NS(_ctx=NS(_config=cfg(**{c.CONF_PRICE_PRIOR_ENABLED: False})), _price_model=M())
    ok = list(off[3:]) == [3.0] * 5 and list(on[3:]) == [1.0] * 5 and list(mask2) == [True] * 3 + [False] * 5 and CO._price_prior(stub) is None
    return ok, f"off tail={list(off[3:])}; shape tail={list(on[3:])}; estimated mask={list(~mask2)[2:5]}"


@probe
def debug_records():
    ok = dbg.COLLECT_SPAN == timedelta(days=7) and dbg.SNAPSHOT_EVERY == timedelta(days=1) and dbg.TRACE_EVERY == timedelta(minutes=1)
    cols = dbg.trace_columns({c.CONF_INDOOR_TEMP_ENTITY: "sensor.t", c.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.p", c.CONF_AWAY_PRESENCE_ENTITY: "person.a"})
    return ok and set(cols) == {c.CONF_INDOOR_TEMP_ENTITY, c.CONF_HEAT_PUMP_SWITCH_ENTITY} and "self.rows.append(cycle_row(" in src(dbg.DebugCollector.record) \
        and "self.finalize" in src(dbg.DebugCollector.record), f"span={dbg.COLLECT_SPAN} snapshot={dbg.SNAPSHOT_EVERY} columns={sorted(cols)}"


@probe
def debug_names():
    cols = dbg.trace_columns({c.CONF_INDOOR_TEMP_ENTITY: "sensor.t"})
    a = (dbg.trace_cell("sensor.t", "21.456"), dbg.trace_cell("sensor.t", "hemmelig"), dbg.trace_cell("switch.p", "on"),
         dbg.trace_cell("select.m", "heat"), dbg.trace_cell("climate.x", "heat"))
    return list(cols) == [c.CONF_INDOOR_TEMP_ENTITY] and a == ("21.46", "~", "on", "heat", "~"), f"keys={list(cols)} cells={a} (unavailable/unknown words also kept)"


@probe
def debug_selftests():
    ok = dbg.SELF_TEST_BUDGET == timedelta(minutes=15)
    s = src(dbg.DebugCollector._async_finish) + src(dbg._solver_smoke)
    return ok and "async_call" not in s and "run_self_tests" in s, f"budget={dbg.SELF_TEST_BUDGET}; source: no service call in the self-tests"


@probe
def debug_download():
    b = src(dbg.DebugCollector.async_bundle)
    s = src(dbg.async_setup_debugger)
    return '"cycle_rows"' in b and '"self_tests"' in b and "async_remove()" in s and "not entry.options.get(CONF_DEBUG_COLLECT" in s, \
        "source: bundle carries rows and self_tests; option off removes the store"


# -- learning features -----------------------------------------------------
@probe
def features_off():
    keys = [r for r in cf._OPTION_FIELDS if r.step == "learning_features"]
    return bool(keys) and all(r.default is False for r in keys), f"{len(keys)} switches, all default False"


@probe
def open_window():
    facts_src = src(lf)
    relax = co.OPEN_WINDOW_RELAX_C
    op = NS(min_temp=20.0, max_temp=23.0, target_temp=21.0)
    stub = NS(_vent_cusum=NS(tripped=True), _mode="auto", _ctx=NS(_config=cfg(**{c.CONF_OPEN_WINDOW_RELAX_ENABLED: True})))
    w = CO._floor_widening(stub)
    stub._ctx = NS(_config=cfg())
    w0 = CO._floor_widening(stub)
    ok = relax == 1.0 and c.ECONOMY_ABSOLUTE_FLOOR == 15.0 and w == (1.0,) and w0 == () and "facts.ventilation" in facts_src \
        and "max(ECONOMY_ABSOLUTE_FLOOR" in src(away.solve_bands) and "open_window_relax_enabled" not in facts_src \
        and c.DEFAULT_OPEN_WINDOW_RELAX_ENABLED is False
    return ok, f"widening on={w} off={w0}; floor {c.ECONOMY_ABSOLUTE_FLOOR}; source: freeze on ventilation independent of flag"


@probe
def outage_first_kw():
    """With an outage window open and a month that already has peaks: is the term priced from 0 kW?"""
    s = src(co)
    line = "if self._outage_recovery_active(now) and not np.isfinite(threshold):"
    tr = tf.PeakTracker()
    t = tariff()
    for d in range(1, 5):
        tr.observe(datetime(2026, 1, d, 7, tzinfo=timezone.utc), 6.0, t)
    th = tr.threshold_kw(t)
    used = 0.0 if (line in s and not np.isfinite(th)) else th
    return used == 0.0, f"month with 6 kW peaks: threshold used during recovery = {used} kW (source: zeroed only when infinite)"


@probe
def outage_window():
    h = (c.OUTAGE_RECOVERY_HOURS, c.OUTAGE_DHW_DELAY_MINUTES)
    now = T0
    gap = co._outage_reading((now - timedelta(minutes=200)).isoformat(), now, False)
    short = co._outage_reading((now - timedelta(minutes=30)).isoformat(), now, False)
    stub = NS(_outage_dhw_until=now + timedelta(minutes=10), _ctx=NS(_thermal_params=NS(dhw_enabled=True, dhw_min_temp=45.0), _current_state=NS(dhw_temperature=50.0)))
    a = CO._outage_dhw_hold(stub, now)
    stub._ctx._current_state.dhw_temperature = 30.0
    b = CO._outage_dhw_hold(stub, now)
    return h == (2.0, 45.0) and bool(gap) and short is None and a and not b, f"h/min={h}; gap={gap}; hold ok tank={a} low tank={b}"


@probe
def snow_rain():
    r = co._liquid_fraction(np.array([1.0, 1.0]), np.array([0.0, 0.7]))
    s = src(co)
    ok = r[0] == 1.0 and abs(r[1]) < 1e-9 and "precip_type_enabled and np.any(snow_array > 0.0)" in s and "self._open_meteo.snowfall_for" in s \
        and s.count("snowfall[i] =") == 1
    return ok, f"liquid fraction rain={r[0]} snow={r[1]}; source: snowfall only from open-meteo"


@probe
def snow_roof():
    stub = NS(_ctx=NS(_config=cfg(**{c.CONF_SNOW_ROOF_FACTOR_ENABLED: True})), _snow_accum_cm=0.0, _snow_accum_last=T0 - timedelta(hours=3),
              _last_heavy_snow=None)
    a = CO._update_snow_memory(stub, T0, np.array([2.0]))
    stub._snow_accum_cm = 0.0
    b = CO._update_snow_memory(stub, T0 + timedelta(days=1, hours=23), np.array([0.0]))
    d = CO._update_snow_memory(stub, T0 + timedelta(days=2, hours=1), np.array([0.0]))
    return a and b and not d and c.SNOW_ROOF_DAMPING == 0.5 and c.SNOW_ROOF_DAYS == 2.0, f"damped at 0h={a} 47h={b} 49h={d}; factor {c.SNOW_ROOF_DAMPING}"


@probe
def capacity():
    class M:
        params = NS()
        def compute_cop(self, *a, **k): return 3.0
    stub = NS(_ctx=NS(_config=cfg(**{c.CONF_CAPACITY_CURVE_ENABLED: True}), _thermal_params=NS(max_electrical_power=5.0)),
              _capacity_envelope={0: [0.3, 50]}, _thermal_model=M())
    orig = co.power_for_heat_per_cop_kw
    co.power_for_heat_per_cop_kw = lambda p, x: x
    try:
        caps = CO._capacity_caps(stub, np.array([1.0, 30.0]))
    finally:
        co.power_for_heat_per_cop_kw = orig
    fold = src(CO._fold_capacity_envelope)
    return list(caps) == [3.0, 5.0] and "setdefault(bucket" in fold, f"weak bucket cap={list(caps)} of 5 kW (floor 60%)"


@probe
def curve():
    le = cl.CurveLearner()
    hist = []
    for d in range(120):
        now = T0 + timedelta(days=d)
        le.record_day(now, 1.0)
        hist.append(le.bias)
    worst = max(hist[i] - hist[i + 6] for i in range(len(hist) - 6))
    worst7 = max(hist[i] - hist[i + 7] for i in range(len(hist) - 7))
    le.bias = -2.0
    le.record_miss(-0.1)
    hi = cl.CurveLearner.from_dict({"bias": 3.0}).bias
    ok = worst <= 0.6 + 1e-9 and worst7 <= 0.6 + 1e-9 and le.bias == 0.0 and hi == 0.0 and cl.BIAS_MAX == 0.0
    return ok, f"max drop in 7 days={worst7:.2f} K; miss -> {le.bias}; positive stored bias -> {hi}"


@probe
def gains_tethered():
    """A profile hour far from the configured constant: does anything pull it back?"""
    p = co.ThermalParameters.from_config({})
    g0 = float(p.internal_gains)
    prof = [g0] * 24
    prof[2] = 3 * g0
    for _ in range(500):
        prof = fl.fold_internal_gains(prof, p, T0, 0.0, 0.5)
    low = [g0] * 24
    for _ in range(2000):
        low = fl.fold_internal_gains(low, p, T0, -0.5, 0.5)
    return abs(prof[2] - g0) < abs(3 * g0 - g0) - 1e-6, f"g0={g0}: after 500 zero-residual folds hour stays {prof[2]:.3f}; steady negative residual drives it to {low[2]:.3f}"


@probe
def gains_dark_hourly():
    p = co.ThermalParameters.from_config({})
    out = fl.fold_internal_gains(None, p, T0, 0.2, 0.5)
    changed = [i for i, g in enumerate(out) if g != float(p.internal_gains)]
    return changed == [2] and "is_sunlit_interval" in src(CO._fold_internal_gains), f"changed hours={changed}; source: sunlit intervals skipped"


@probe
def aperture():
    lo, hi = c.SOLAR_APERTURE_MIN, c.SOLAR_APERTURE_MAX
    return abs(lo - 1 / 3) < 1e-3 and hi == 2.0, f"clip range [{lo}, {hi}]; a third is 0.333"


@probe
def window_guess():
    keys = rows("building_preset")
    return c.CONF_WINDOW_AREA in keys and c.CONF_SOLAR_HEAT_GAIN_COEFF in keys, f"configured: window area, heat gain coeff"


@probe
def immersion():
    now = T0
    def margin(n, on=True):
        stub = NS(_ctx=NS(_config=cfg(**{c.CONF_IMMERSION_FEEDBACK_ENABLED: on})), _immersion_events=[(now - timedelta(days=1)).isoformat()] * n)
        return CO._immersion_dhw_margin(stub, now)
    from heatpump_optimizer import pump_signals as ps, payload
    return margin(3) == 2.0 and margin(2) == 0.0 and margin(3, False) == 0.0 and "LINE_IMMERSION" in src(ps.resistive_carve_out) \
        and "immersion_element=ctx._config.immersion_feedback_enabled" in src(co), f"3 events -> +{margin(3)} C; line {payload.LINE_IMMERSION}"


# -- factory reset ---------------------------------------------------------
def reset_inputs():
    data = {"name": "x"}
    opts = {c.CONF_TIBBER_TOKEN: "t", c.CONF_PRICE_SOURCE: "tibber", c.CONF_INDOOR_TEMP_ENTITY: "sensor.a", c.CONF_UPPER_EMITTER: "radiator",
            c.CONF_MAIN_FUSE_A: 25, c.CONF_MIXING_VALVE_MODE: "x", c.CONF_PEAK_TARIFF_PRICE: 99, c.CONF_PRICE_WEIGHT: 3,
            c.CONF_GRID_FEE_FIXED: 0.4, c.CONF_DHW_WOOD_COIL_ENABLED: True}
    return data, opts


@probe
def reset_settings():
    d, o = reset_inputs()
    nd, no = ec.factory_settings(d, o, two_zone=True, dhw=True, wood=False)
    all_ = {**nd, **no}
    dropped = [k for k in o if k not in all_]
    ok = set(dropped) == {c.CONF_PEAK_TARIFF_PRICE, c.CONF_PRICE_WEIGHT, c.CONF_GRID_FEE_FIXED} and all_[c.CONF_DHW_ENABLED] is True
    return ok, f"dropped={dropped}; kept={sorted(all_)}"


@probe
def reset_learned():
    void = dict(co._FACTORY_VOID)
    th = set(void["thermal_learning"])
    need = {"buffer_cooling_rate", "capacity_envelope", "solar_aperture", "internal_gains_profile", "curve_learner", "freq_map", "flow_bias", "vent_cusum"}
    ok = need <= th and void["dhw_profile"] is None and void["dhw_draws"] is None and void["price_model"] is None \
        and {"accuracy", "comfort", "defrost"} <= set(void["accuracy"]) and "async_reset_heat_loss_learners" in src(co.async_factory_reset)
    return ok, f"voided: {sorted(th)} + dhw, price, accuracy/comfort/defrost, heat-loss pair"


@probe
def reset_fresh_state():
    stores = [n for n, _ in co._FACTORY_VOID]
    acc = dict(co._FACTORY_VOID)["accuracy"]
    survive = [n for n in ("ledger", "energy") if n not in stores] + (["peaks"] if "peaks" not in acc else []) + (["mode"] if "mode" not in acc else [])
    return not survive, f"a full reset keeps the {survive} state (savings history, energy totals, billed peaks, operation mode)"


@probe
def reset_snapshot_undo():
    ring = sn.SnapshotRing()
    ring.take(T0, {}, {}, True, {"scope": "both"})
    u = ring.undo_target()
    due6, due8 = ring.due(T0 + timedelta(days=6)), ring.due(T0 + timedelta(days=8))
    ring.take(T0 + timedelta(days=8), {}, {"temperature_bias": 0.0}, True)
    u2 = ring.undo_target()
    d, o = reset_inputs()
    rec = ec.undo_point("both", d, o)
    nd, no = ec.factory_settings(d, o, two_zone=True, dhw=True, wood=False)
    no[c.CONF_INDOOR_TEMP_ENTITY] = "sensor.new"
    back = {k: v for part in ec.undone_settings(nd, no, rec) for k, v in part.items()}
    label = NB["services"]["restore_learned_snapshot"]["name"]
    order = src(co.async_factory_reset).index("_snapshot_ring.take") < src(co.async_factory_reset).index("_async_rewrite_entry")
    ok = "before_reset" in u and not due6 and due8 and "before_reset" not in (u2 or {}) and back[c.CONF_PEAK_TARIFF_PRICE] == 99 \
        and back[c.CONF_INDOOR_TEMP_ENTITY] == "sensor.new" and label == "Gjenopprett lært øyeblikksbilde" and order \
        and "async_setup(entry.entry_id)" in src(co._async_rewrite_entry) and sn.SNAPSHOT_INTERVAL_DAYS == 7.0
    return ok, f"snapshot before change; undo until next weekly; settings back with current sensors; action label {label!r}"


@probe
def reset_confirm():
    f, entry, hass = options_flow({c.CONF_PRICE_WEIGHT: 3})
    r = run(f.async_step_factory_reset({"scope": "both", "confirm": False}))
    scopes = c.FACTORY_RESET_SCOPES
    return r["type"] == "menu" and entry.options == {c.CONF_PRICE_WEIGHT: 3} and not hass.config_entries.unloaded and len(scopes) == 3, \
        f"unticked -> {r['type']} {r.get('step_id')}; scopes={scopes}"


if __name__ == "__main__":
    sys.exit(main())
