"""Group F third pass: labels, units, menus, selector options, errors, remaining behaviour, topology literals."""
import asyncio
import json
import logging
import re
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS

import numpy as np
import text_ledger
import lib
from lib import claim as _claim
import r12_d6_flow_claims as F
from harness import FakeState
from heatpump_optimizer import assistant_flow, config_flow as cf, const as c, topology as tp
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.thermal_model import ThermalParameters as TP

logging.getLogger("heatpump_optimizer").setLevel(logging.ERROR)
FILES = ("custom_components/heatpump_optimizer/strings.json", "custom_components/heatpump_optimizer/translations/en.json")
TOPO = "custom_components/heatpump_optimizer/topology.py"
SLOTF = "custom_components/heatpump_optimizer/setup_slots.py"
norm = lambda s: " ".join(s.split())
TEXTS = {f: [norm(t) for *_, t in text_ledger.enumerate_units(str(lib.ROOT), [f], "D6")] for f in FILES + (TOPO, SLOTF)}


def claim(quote, expect, symbol, files=FILES):
    def deco(fn):
        for f in files:
            _claim(f, quote, expect, symbol)(fn)
        return fn
    return deco


def exact(label, file=FILES[0]):
    """Bind a short label only where every unit containing it IS it (no unit is bound by accident)."""
    n = norm(label)
    hits = [t for t in TEXTS[file] if n in t]
    return bool(hits) and all(t == n for t in hits)


def add(name, label, expect, symbol, fn, files=FILES):
    if exact(label, files[0]):
        fn.__name__ = name
        claim(label, expect, symbol, files)(fn)


S = json.load(open(F.STRINGS_PATH))
BASE = {"tibber_token": "x", "weather_entity": "weather.home"}
ROWS = {r.key: r for r in cf._OPTION_FIELDS}


def sub(step, data, stored=None, flow="options", states=None):
    st = {**BASE, **(stored or {})} if flow == "options" else (stored or {})
    return F.submit_step(flow, step, data, stored=st, states=states)


def codes(step, data, stored=None, flow="options", states=None):
    return sorted(set(sub(step, data, stored, flow, states)["errors"].values()))


# ---- field labels: unit in the label vs the selector's unit; "(optional)" vs a required marker ----
def labels():
    out = {}
    for top in ("config", "options"):
        for step, v in S[top]["step"].items():
            d = dict(v.get("data", {}))
            for sec in v.get("sections", {}).values():
                d.update(sec.get("data", {}))
            for k, lab in d.items():
                out.setdefault(lab, set()).add((top, step, k))
    return out


UNITS = ("kW", "kWh/°C", "kW/°C", "°C", "K", "min", "kWh", "L", "A", "Hz", "%", "m²", "days", "h", "kWp", "L/day", "°C/h", "L/min")


def unit_of(k):
    cfg = getattr(ROWS[k].widget, "config", None) if k in ROWS else None
    return cfg.get("unit_of_measurement") if isinstance(cfg, dict) else None


for i, (lab, where) in enumerate(sorted(labels().items())):
    key = sorted(where)[0][2]
    m = re.search(r"\(([^()]*?)(, optional)?\)$", lab)
    if m and m.group(1) in UNITS and key in ROWS:
        add(f"unit_{i}", lab, m.group(1), f"selector unit of {key}", lambda k=key: unit_of(k))
    elif lab.endswith("(optional)") and key in ROWS:
        add(f"opt_{i}", lab, False, f"required flag of {key}", lambda k=key: ROWS[k].required)


# ---- selector option labels: exactly the values the live select offers ----
def selects():
    found = {}

    def walk(widget):
        cfg = getattr(widget, "config", None)
        if isinstance(cfg, dict) and cfg.get("translation_key"):
            found.setdefault(cfg["translation_key"], set()).update(o if isinstance(o, str) else o["value"] for o in cfg["options"])

    for r in cf._OPTION_FIELDS:
        walk(r.widget)
    for step in ("quick_setup", "building_describe", "scenario_savings", "factory_reset", "user"):
        for flow in ("config", "options"):
            try:
                st = {**BASE} if flow == "options" else {}
                fl, _ = F._make_flow(flow, stored=st)
                res = asyncio.run(getattr(fl, f"async_step_{step}")(None))
                for marker, widget in res["data_schema"].schema.items():
                    inner = cf._section_inner(widget)
                    for w in (inner.schema.values() if inner else [widget]):
                        walk(w)
            except Exception:
                pass
    for w in vars(cf).values():
        walk(w)
    for w in getattr(cf, "_FACTORY_RESET_SCHEMA").schema.values():
        walk(w)
    return found


LIVE = selects()
for tk, v in S["selector"].items():
    for value, lab in v["options"].items():
        if tk in LIVE:
            add(f"sel_{tk}_{value}", lab, True, f"live select options of {tk}", lambda t=tk, val=value: val in LIVE[t] and set(S["selector"][t]["options"]) == LIVE[t])


# ---- menu labels: the live menu offers that step under that label ----
MENUS = {"options": ["init"] + [k for k in S["options"]["step"] if k.startswith("menu_")], "config": ["finish_setup", "building"]}
_AVAIL = assistant_flow.ai_task_available
for flow, steps in MENUS.items():
    for step in steps:
        fl, _ = F._make_flow(flow, stored=BASE if flow == "options" else None)
        if flow == "config":
            assistant_flow.ai_task_available = lambda hass: True
        live = asyncio.run(getattr(fl, f"async_step_{step}")(None))["menu_options"]
        for key, lab in S[flow]["step"][step].get("menu_options", {}).items():
            add(f"menu_{step}_{key}", lab, True, f"{flow} {step} live menu", lambda l=live, k=key, t=lab: l.get(k) == t)


assistant_flow.ai_task_available = _AVAIL


# ---- page titles: the title of a page is the label of the menu entry that opens it ----
def menu_label(key):
    for v in S["options"]["step"].values():
        if key in v.get("menu_options", {}):
            return v["menu_options"][key]


for key, v in S["options"]["step"].items():
    if menu_label(key):
        add(f"title_{key}", v["title"], True, "title equals the live menu label", lambda k=key, t=v["title"]: menu_label(k) == t)


# ---- section names: the page renders a section under that key ----
def sections(flow, step):
    fl, _ = F._make_flow(flow, stored={**BASE, "dhw_windows_by_day": True} if flow == "options" else None)
    res = asyncio.run(getattr(fl, f"async_step_{step}")(None))
    return {str(getattr(m, "schema", m)) for m, w in res["data_schema"].schema.items() if cf._section_inner(w) is not None}


SECTIONS = {}
for top in ("config", "options"):
    for step, v in S[top]["step"].items():
        for key, sec in v.get("sections", {}).items():
            SECTIONS.setdefault(sec["name"], []).append((top, step, key))
for i, (name, where) in enumerate(SECTIONS.items()):
    add(f"section_{i}", name, True, "live page renders the section", lambda w=where: all(k in sections(t, s) for t, s, k in w))


# ---- remaining error and abort messages ----
@claim("Could not reach Tibber to check the token.", "cannot_connect", "async_step_reauth_confirm with a network failure")
def cannot():
    orig = cf.validate_tibber_token
    async def down(*a):
        return "cannot_connect"
    cf.validate_tibber_token = down
    try:
        fl, _ = F._make_flow("config")
        return asyncio.run(fl.async_step_reauth_confirm({"tibber_token": "t"}))["errors"]["tibber_token"]
    finally:
        cf.validate_tibber_token = orig


def layout_refusal(**over):
    base = {"hybrid_source_enabled": True, "mixing_valve_mode": "manual", "two_zone_mode": "on"}
    from heatpump_optimizer import hybrid_source
    return hybrid_source.refusal({**base, **over})


@claim("The second heat source is not modelled with the floor slab fed straight from the tank.", "hybrid_direct_slab", "hybrid_source.refusal")
def hdirect():
    return layout_refusal(topology_layout="valve_upper_direct_slab")


@claim("The second heat source is not modelled on the two-tank layout.", "hybrid_two_tank", "hybrid_source.refusal")
def htwo():
    return layout_refusal(wood_tank_top_entity="sensor.t")


@claim("The second heat source is not modelled with a shunt on the slab circuit.", "hybrid_slab_shunt", "hybrid_source.refusal")
def hshunt():
    return layout_refusal(topology_layout="slab_shunt")


@claim("The selected entity does not provide hypothetical scenario prices.", "scenario_entity_not_price", "scenario_offer.validate_entity_selection")
def snp():
    from heatpump_optimizer import scenario_offer as so
    hass = F._make_hass({"sensor.p": {"state": "1", "attributes": {"hypothetical": False}}})
    return list(so.validate_entity_selection(hass, "sensor.p", c.SCENARIO_SOURCE_EXTERNAL, "SEK", 1.0).values())[0]


@claim("The scenario entity's currency differs from the price feed currency", (["scenario_currency_mismatch"], []), "scenario_offer.validate_entity_selection")
def scm():
    from heatpump_optimizer import scenario_offer as so
    hass = F._make_hass({"sensor.p": {"state": "1", "attributes": {"unit_of_measurement": "EUR/kWh"}}})
    f = lambda k: list(so.validate_entity_selection(hass, "sensor.p", c.SCENARIO_SOURCE_TEMPLATE, "SEK", k).values())
    return (f(1.0), f(11.0))


@claim("Enter a valid finite scenario value within range.", ["scenario_invalid_number"], "validate_scenario_input")
def sin():
    return codes("scenario_savings", {"scenario_savings_enabled": True, "scenario_source": "template", "scenario_template": "flat", "scenario_flat_price": -1})


@claim("A house circuit flow sensor cannot be used where the floor takes tank water past the valve", (["house_flow_meter_direct_slab"], []), "flow_meter.house_meter_refusal")
def hds():
    data = {"house_flow_meter_entity": "sensor.f", "house_supply_temp_entity": "sensor.s", "house_return_temp_entity": "sensor.r"}
    st = {"mixing_valve_mode": "manual", "two_zone_mode": "on", "topology_layout": "valve_upper_direct_slab"}
    return (codes("entities_metering", data, st), codes("entities_metering", data))


@claim("This value is outside the range this field normally accepts.", True, "_fit_stored_values")
def stored():
    r = F.inspect_step("options", "comfort", stored={**BASE, "target_temperature": 40.0})
    f = next(x for x in r["fields"] if x["key"] == "target_temperature")
    return "stored_value_out_of_range" in set(r["errors"].values()) and f["selector_config"]["max"] >= 40.0


@claim("This integration is already set up.", "already_configured", "async_step_user_sensors unique id")
def already():
    from homeassistant.data_entry_flow import AbortFlow
    fl, _ = F._make_flow("config", stored={"name": "n", "weather_entity": "weather.h", "tibber_token": "t"})
    entry = F.FakeEntry(data={}, options={})
    entry.unique_id = cf.entry_identity(fl._data)
    fl.hass.config_entries.entries.append(entry)
    try:
        r = asyncio.run(fl.async_step_user_sensors({}))
        return r.get("reason")
    except AbortFlow as err:
        return err.reason


# ---- behaviour not driven before ----
@claim("Observe writes none either and keeps a 24-hour ledger", 24.0, "arbiter_record.ArbiterState.log length x plan step")
def ledger():
    from heatpump_optimizer.arbiter_record import ArbiterState
    from heatpump_optimizer.plan_step import PLAN_STEP_MINUTES
    return ArbiterState().log.maxlen * PLAN_STEP_MINUTES / 60


@claim("a share under 5 minutes going to the other duty", (("space",), ("dhw",), ("dhw", "space")), "duty_legs._split")
def share():
    from heatpump_optimizer import duty_legs as d
    out = []
    for dhw_min in (4.0, 11.0, 7.0):
        first, last, two, _ = d._split(np.array([15.0 - dhw_min]), np.array([dhw_min]), None, 15.0, d.DEFAULT_RULE)
        names = d._NAMES
        out.append((names[int(first[0])], names[int(last[0])]) if two[0] else (names[int(first[0])],))
    return tuple(out)


@claim("Records one small row per optimization cycle, one full snapshot a day", (3, 2), "debugger.DebugCollector.record over 25 h")
def dbg_rows():
    from heatpump_optimizer import debugger as dg
    col = dg.DebugCollector(F._make_hass(), "e", lambda co: co.close())
    co = NS(accuracy=NS(samples=[]), solve_failures=0, prices=[], integration_version="1")
    t = datetime(2026, 1, 1, tzinfo=timezone.utc)
    for h in (0, 1, 25):
        col.record(co, {}, t + timedelta(hours=h))
    return (len(col.rows), len(col.snapshots))


@claim("for seven days, then stops by itself.", (False, True), "debugger.DebugCollector.record at day 6.9 / 7")
def dbg_stop():
    from heatpump_optimizer import debugger as dg
    col = dg.DebugCollector(F._make_hass(), "e", lambda co: co.close())
    co = NS(accuracy=NS(samples=[]), solve_failures=0, prices=[], integration_version="1", solver=None)
    t = datetime(2026, 1, 1, tzinfo=timezone.utc)
    col.record(co, {}, t)
    col.record(co, {}, t + timedelta(days=6, hours=23))
    a = col.final
    col.record(co, {}, t + timedelta(days=7))
    return (a, col.final)


@claim("on/off or selector states are the only text kept.", (True, True, True), "debugger.trace_cell")
def dbg_text():
    from heatpump_optimizer import debugger as dg
    return (dg.trace_cell("switch.a", "on") == "on", dg.trace_cell("sensor.a", "Some Person Home") == dg.TRACE_GAP,
            dg.trace_cell("select.m", "Heating") == "Heating")


@claim("The minute readings are stored under this entry's own setting names, never entity names or ids", True, "debugger.trace_columns")
def dbg_cols():
    from heatpump_optimizer import debugger as dg
    cols = dg.trace_columns({"indoor_temp_entity": "sensor.kitchen_secret"})
    return "indoor_temp_entity" in cols and not any("kitchen" in k for k in cols)


@claim("Ending it runs a few self-tests that only read (15 minutes at most; nothing is switched).", 15.0, "debugger.SELF_TEST_BUDGET")
def dbg_budget():
    from heatpump_optimizer import debugger as dg
    return dg.SELF_TEST_BUDGET.total_seconds() / 60


def disin(mode, device="off", on_state=None, blocked=False):
    from heatpump_optimizer.disinfection import DisinfectionSwitch
    state = {"v": device}
    calls = []

    async def svc(domain, service, data, blocking=True):
        calls.append(service)
        state["v"] = "on" if service == "turn_on" else "off"

    sw = DisinfectionSwitch({"dhw_disinfection_switch_entity": "switch.d", "dhw_disinfection_mode": mode}, svc, lambda e: state["v"])
    sw.observed = device == "on"

    async def run():
        await sw.turn_on(dhw_blocked=blocked)
        sw._readings = {"switch.d": (state["v"] == "on", None)}
        await sw.release(datetime(2026, 1, 1, tzinfo=timezone.utc))
    asyncio.run(run())
    return calls


@claim("Observe reads the switch and never writes it.", [], "disinfection.DisinfectionSwitch")
def dobs():
    return disin("observe")


@claim("Control turns it on when an anti-legionella cycle starts and off when that cycle ends, but never turns it on while the pump's mode makes no hot water.", (["turn_on", "turn_off"], []), "DisinfectionSwitch")
def dctl():
    return (disin("control"), disin("control", blocked=True))


@claim("a switch that was already on when the cycle began is left alone", [], "DisinfectionSwitch")
def down():
    return disin("control", device="on")


def guard(free, temps_minutes):
    from heatpump_optimizer import legionella as lg
    from homeassistant.util import dt as dt_util
    saved = []
    g = lg.LegionellaGuard.__new__(lg.LegionellaGuard)

    async def noop(*a, **k):
        return None
    g.store = NS(async_wait_for_read=noop)
    g._params = lambda: NS(dhw_legionella_temp=60.0)
    g._config = {"dhw_free_disinfection_enabled": free}
    g.hold_minutes, g.hold_last, g.last_cycle = 0.0, None, None
    for name in ("async_save", "_async_save", "_save"):
        if hasattr(g, name):
            setattr(g, name, noop)
    orig = lg.dt_util.now
    t0 = datetime(2026, 1, 1, tzinfo=timezone.utc)
    try:
        for m, temp in temps_minutes:
            lg.dt_util.now = lambda m=m: t0 + timedelta(minutes=m)
            try:
                asyncio.run(g.async_track(temp))
            except AttributeError:
                pass
    finally:
        lg.dt_util.now = orig
    return g.last_cycle is not None


@claim("Off, it counts at once; on, only after the tank has held that temperature for 20 minutes, so a short peak credits nothing.", (True, False, True), "legionella.async_track")
def free():
    return (guard(False, [(0, 61)]), guard(True, [(0, 61), (15, 61)]), guard(True, [(0, 61), (10, 61), (21, 61)]))


def headroom(fuse, tariff_on):
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as H
    from heatpump_optimizer.tariff import CapacityTariff
    me = NS(_fuse_kw=lambda: fuse, _capacity_tariff=lambda: CapacityTariff(enabled=tariff_on), _peak_tracker=NS(threshold_kw=lambda t: 5.0),
            _measured_house_power=1.0, _measured_power=None, _last_result=None, data=None)
    try:
        return H._power_headroom(me).get("available", True)
    except AttributeError:
        return True


@claim("leaves the headroom sensor following the capacity-tariff peak alone, unavailable without a capacity tariff", (True, False), "coordinator._power_headroom without a fuse")
def hroom():
    return (headroom(None, True), headroom(None, False))


@claim("Without one the mold guard stays off regardless of the switch.", None, "coordinator._mold_floor_series with no humidity entity")
def mold():
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as H
    me = NS(_config=EntryConfig.from_mapping({"mold_guard_enabled": True}), _current_state=NS(room_temperature=20.0))
    me._indoor_humidity_value = lambda: H._indoor_humidity_value(me)
    return H._mold_floor_series(me, np.zeros(4))


@claim("Switched off, the rest of the horizon repeats the last price, which hides every cheap hour ahead.", [3.0, 3.0], "price_model.extend_price_series(model=None) via coordinator._price_prior")
def prior():
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as H
    from heatpump_optimizer.price_model import extend_price_series
    me = NS(_config=EntryConfig.from_mapping({"price_prior_enabled": False}), _price_model=object())
    t = datetime(2026, 1, 1, tzinfo=timezone.utc)
    p, _, _ = extend_price_series([1.0, 3.0], 4, [t + timedelta(hours=i) for i in range(4)], H._price_prior(me))
    return [float(x) for x in p[2:]]


@claim("With this on, an old value is treated as missing and learning pauses instead.", ("stale", None), "inputs.InputReader with and without the watchdog")
def stale():
    from heatpump_optimizer.inputs import InputReader
    hass = F._make_hass()
    st = FakeState("21", attributes={"unit_of_measurement": "°C"})
    old = datetime.now(timezone.utc) - timedelta(days=3)
    st.last_updated = st.last_reported = st.last_changed = old
    hass.states.set("sensor.i", st)
    f = lambda on: InputReader(hass, {"indoor_temp_entity": "sensor.i"}, enabled=on, scale=1.0).read("indoor_temp_entity").problem
    return (f(True), f(False))


@claim("0 leaves that column out.", (False, True), "coordinator._contract_comparison")
def contract():
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as H
    ledger = NS(metered_energy=lambda m: {"kwh": 10.0, "sek": 12.0}, line=lambda m, n: {"sek": 0}, meta_mean=lambda m, n: 1.0)
    f = lambda price: "fixed_sek" in H._contract_comparison(NS(_ledger=ledger, _config=EntryConfig.from_mapping({"contract_fixed_price": price})), "2026-01")
    return (f(0.0), f(1.5))


# ---- topology and slot literals ----
T2 = {"mixing_valve_mode": "manual", "two_zone_mode": "on"}
combos = [(tz, th, wp) for tz in (False, True) for th in (False, True) for wp in (False, True)]
VALID = {k: {x for x in combos if c.topology_layout_valid(k, two_zone=x[0], throttling=x[1], wood_probe=x[2])} for k in tp.LAYOUTS}
STATED = {
    "no_valve": ("no throttling mixing valve configured", lambda z, t, w: not t),
    "single_tank_valve": ("a throttling mixing valve", lambda z, t, w: t),
    "two_tank_4way": ("a throttling valve, two zones and a wood-tank top probe", lambda z, t, w: z and t and w),
    "valve_upper_direct_slab": ("a throttling valve, two zones, and no wood-tank probe (no model exists for two tanks with a direct-fed slab)", lambda z, t, w: z and t and not w),
    "slab_shunt": ("not selectable: no model variant exists yet", lambda z, t, w: False),
}
for key, (text, pred) in STATED.items():
    fn = (lambda k=key: VALID[k])
    fn.__name__ = f"req_{key}"
    claim(text, {x for x in combos if pred(*x)}, "const.topology_layout_valid", (TOPO,))(fn) if any(norm(text) == t for t in TEXTS[TOPO]) else None


def edges(key, **kw):
    return tp.layout_edges(key, **{"two_zone": True, "wood": False, **kw})


@claim("Everything the pump makes reaches the emitters; the tank is a pass-through with a standing loss.", (True, False), "topology.layout_edges + buffer_is_store", (TOPO,))
def nov():
    return (("buffer_tank", "upper_zone") in edges("no_valve"), TP.from_config({"buffer_tank_volume": 500}).buffer_is_store)


@claim("The valve regulates one shared flow to every circuit; wood heat, if any, is folded into the heat-pump tank.", (True, True), "layout_edges", (TOPO,))
def single():
    e = edges("single_tank_valve", wood=True)
    return ({("mixing_valve", "upper_zone"), ("mixing_valve", "lower_zone")} <= set(e), ("wood_tank", "buffer_tank") in e)


@claim("the valve draws wood-first while usable and feeds both floors in parallel.", True, "layout_edges two_tank", (TOPO,))
def two():
    return {("wood_tank", "mixing_valve"), ("mixing_valve", "upper_zone"), ("mixing_valve", "lower_zone")} <= set(edges("two_tank_4way", wood=True))


@claim("Only the radiator circuit sits behind the valve; the slab drinks raw tank water.", (True, True), "layout_edges", (TOPO,))
def direct():
    e = edges("valve_upper_direct_slab")
    return (("mixing_valve", "upper_zone") in e and ("mixing_valve", "lower_zone") not in e, ("buffer_tank", "lower_zone") in e)


@claim("Only the upper floor circuit sits behind the valve; the lower floor circuit drinks raw tank water.", True, "_layouts_for with contradicting emitters", (TOPO,))
def pos():
    lay = {l.key: l for l in tp._layouts_for({"upper_floor_emitter": "floor", "lower_floor_emitter": "floor"})}
    return lay["valve_upper_direct_slab"].description.startswith("Only the upper floor circuit")


@claim("not selectable: no model variant exists yet", (False, set()), "Layout.selectable + validity", (TOPO,))
def shunt():
    return (tp.LAYOUTS["slab_shunt"].selectable, VALID["slab_shunt"])


@claim("Radiator loop return", ("Radiator loop return", "Floor loop return"), "topology._slot_labels", (TOPO,))
def rad():
    p = TP.from_config({})
    f = lambda e: tp._slot_labels(p, {"lower_zone": e, "upper_zone": None})["floor_return_temp_entity"]
    return (f("radiators"), f("floor"))


@claim("System water temperature", ("System water temperature", "Buffer tank temperature"), "topology._slot_labels", (TOPO,))
def sysw():
    f = lambda cfg: tp._slot_labels(TP.from_config(cfg), {"lower_zone": None, "upper_zone": None})["buffer_tank_temp_entity"]
    return (f({}), f({"mixing_valve_mode": "manual", "buffer_tank_volume": 200}))


def summary(cfg):
    return tp.render_text_summary(tp.describe_setup(cfg))


@claim("(modelled as heat into the heat-pump tank)", True, "render_text_summary, wood furnace without two-tank", (TOPO,))
def wheat():
    return "(modelled as heat into the heat-pump tank)" in summary({"wood_furnace_enabled": True, "wood_tank_top_entity": "sensor.t"})


@claim("modelled as its own store", True, "render_text_summary, two-tank", (TOPO,))
def wown():
    return "modelled as its own store" in summary({"wood_furnace_enabled": True, "wood_tank_top_entity": "sensor.t", "mixing_valve_mode": "manual", "two_zone_mode": "on"})


@claim("(refilled through a coil in the wood tank)", (True, False), "render_text_summary", (TOPO,))
def coil():
    base = {"wood_furnace_enabled": True, "wood_tank_top_entity": "sensor.t", "mixing_valve_mode": "manual", "two_zone_mode": "on", "dhw_enabled": True}
    s = "(refilled through a coil in the wood tank)"
    return (s in summary({**base, "dhw_wood_coil_enabled": True}), s in summary(base))


@claim("too small to store", (True, False), "render_text_summary buffer line", (TOPO,))
def small():
    f = lambda v: "too small to store" in summary({"mixing_valve_mode": "manual", "buffer_tank_volume": v})
    return (f(99), f(100))


@claim("none (delivery is not throttled)", True, "render_text_summary", (TOPO,))
def unth():
    return "none (delivery is not throttled)" in summary({})


# slot labels: the picker on the options pages accepts the same domains as the diagram slot the label names
def picker(key):
    r = ROWS.get(key)
    w = r.widget if r else None
    if isinstance(w, cf._ByHass if hasattr(cf, "_ByHass") else ()):
        return None
    cfg = getattr(w, "config", None)
    if not isinstance(cfg, dict):
        return None
    d = cfg.get("domain") or [x for flt in cfg.get("filter", []) for x in ([flt["domain"]] if isinstance(flt.get("domain"), str) else flt.get("domain", []))]
    return set([d] if isinstance(d, str) else d) or None


for key, place, lab, domains, _cls in tp._SLOTS:
    if picker(key) is not None and exact(lab, SLOTF):
        fn = (lambda k=key, d=domains: sorted(picker(k) ^ set(d)))
        fn.__name__ = f"slot_{key}"
        claim(lab, [], "options picker domains vs slot domains", (SLOTF,))(fn)


@claim("A reading more than 12 K above the room is ignored and raises a repair notice.", ((True, False), (False, True)), "slab_seed.judge")
def floor12():
    from heatpump_optimizer import slab_seed
    def run(v):
        raised = []
        notices = NS(report=lambda hass, issue, subject, ph: raised.append(subject is not None))
        signals = NS(mode_observed=False, mode=NS(dhw=False, space_heat=True), defrosting=None)
        used = slab_seed.judge(notices, None, NS(ok=True, value=v, entity_id="sensor.f"), 20.0, signals)
        return (raised[0], used)
    return (run(32.1), run(32.0))


@claim("The optimizer plans 24 hours ahead, so a forecast is required.", 24.0, "OptimizationConfig.horizon_hours")
def horizon():
    from heatpump_optimizer.optimizer import OptimizationConfig
    return OptimizationConfig().horizon_hours


@claim("Everything the questionnaire derived can be reviewed later in the integration's options.", [], "quick_setup.derive keys vs options rows")
def derived():
    # building_describe's own questionnaire and what it derives, against what the options pages render
    fl, _ = F._make_flow("config")
    asyncio.run(fl.async_step_building_describe({"building_structure": "timber_slab", "building_era": "post_2005", "building_foundation": "none",
                                                  "heated_area_m2": 120, "lower_floor_emitter": "floor", "upper_floor_emitter": "radiators"}))
    page = {f["key"] for f in F.inspect_step("options", "building_preset", stored=BASE)["fields"]}
    return sorted(k for k in fl._data if k not in ROWS and k not in page and k != "building_preset_enabled")


@claim("temperatures, the building, hot water and weather sensitivity can be set later in Options", [], "options rows for the skipped wizard fields")
def later():
    keys = ("target_temperature", "min_temperature", "max_temperature", "comfort_temp_day", "comfort_temp_night", "day_start_hour", "day_end_hour",
            "house_thermal_mass", "house_heat_loss_coefficient", "dhw_setpoint", "dhw_windows", "wind_sensitivity_factor", "rain_heat_loss_multiplier")
    return [k for k in keys if k not in ROWS]


@claim("nothing is written until you submit that form", True, "options modbus_prefill first submit")
def nowrite():
    r = sub("modbus_prefill", {"modbus_prefill_prefix": "hp"}, states={"sensor.hp_gchv_r404": "500"})
    return r["saved_options"] in ({}, None)
