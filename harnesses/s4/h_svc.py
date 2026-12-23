"""D5-s4-11/13/16: services, store, topology."""
from h_lib import *
import asyncio, types, datetime as dt, math
CARD = "www/heatpump-optimizer-card.js"
# ---- services
def s1():
    """line order: hot-water canonicalisation (format_windows/parse in apply handler) vs _canonical_quiet_spec"""
    q = node("services.py", "_canonical_quiet_spec").lineno
    h = [ln for f, fn, ln in calls("format_weekly_windows", ["services.py"]) if fn != "_canonical_quiet_spec"]
    return bool(h) and min(h) > q, f"quiet helper at {q}; hot-water weekly canonicalisation at {h}"
def s2():
    """CALL simulate schema with furnace efficiency 500 and wood price -5"""
    m = mod("services"); got = m.SERVICE_SCHEMA_SIMULATE_PLAN({"wood_furnace_efficiency": 500.0, "wood_price_sek_m3": -5.0})
    return got.get("wood_furnace_efficiency") == 500.0, f"accepted {got}; options flow range {mod('config_flow').option_range('wood_furnace_efficiency')}"
def s3():
    """source of card overrides(): keys sent unconditionally"""
    c = text(CARD); b = c[c.index("\n  overrides() {"):c.index("async run()", c.index("\n  overrides() {"))]
    keys = [k for k in ("target_temp:", "comfort_temp_day:", "day_start_hour:", "day_end_hour:") if k in b]
    return len(keys) == 4, f"always sent: {keys} plus hot water and quiet fields"
def s4():
    """ast count of config-entry writing calls (async_update_entry) over the package"""
    c = sorted({(f, fn) for f, fn, _ in calls("async_update_entry")})
    return len(c) > 2, f"{len(c)} functions write the entry: {c}"
def s5():
    """key sets of the two schemas"""
    m = mod("services"); a = {str(k) for k in m.SERVICE_SCHEMA_APPLY_SCHEDULE.schema}; b = {str(k) for k in m.SERVICE_SCHEMA_SET_THERMAL_PARAMS.schema}
    return "target_temperature" in a - b, f"apply-only keys {sorted(a - b)}"
def s6():
    """key sets of restore_snapshot vs clear_manual_plan schema"""
    m = mod("services"); a = {str(k) for k in m.SERVICE_SCHEMA_RESTORE_SNAPSHOT.schema}; b = {str(k) for k in m.SERVICE_SCHEMA_CLEAR_MANUAL_PLAN.schema}
    return a != b, f"restore {sorted(a)} vs clear {sorted(b)}"
def s7():
    """CALL the set-params schema with mass 0.01 then ThermalParameters.clamp()"""
    got = mod("services").SERVICE_SCHEMA_SET_THERMAL_PARAMS({"house_thermal_mass": 0.01})
    tm = mod("thermal_model"); p = tm.ThermalParameters(); p.room_thermal_mass = 0.01; p.slab_thermal_mass = 0.01; p.clamp()
    return p.slab_thermal_mass != 0.01, f"service admits {got}; clamp() floors a 0.01 mass to {p.slab_thermal_mass}"
def s8():
    """ast: run-time translation_key raisers that pass a hand f-string rather than _english"""
    got = [n for n in ("_refuse_quiet", "_simulate_refused") if "translation_key=f'" in src("services.py", n) and "_english(" not in src("services.py", n)]
    return bool(got), f"run-time keys with hand-written fallback: {got}"
def s9():
    """CALL coordinator._thermal_param_changes with a valid setpoint and unparseable windows; parse the old trap spec with both parsers"""
    ch = mod("coordinator")._thermal_param_changes({"dhw_setpoint": 50.0, "dhw_windows": "bad"})
    w = mod("dhw_schedule").parse_windows("Sa,Su 08:00-09:30")
    return len(ch) >= 1, f"changes kept with bad windows: {ch}; flat parse of 'Sa,Su 08:00-09:30' = {w}"
run("D5-s4-11", "services.py", [
    (399, "the same reason the hot-water canonicalisation above branches the way it does", s1),
    (133, "so a what-if prices exactly what its save would store. The card saves its what-if draft through apply_schedule; a field only the options flow writes takes that flow's own selector range", s2, "both", "what-if accepts out-of-range furnace efficiency/price; preview only, nothing stored"),
    (143, "the card sends only the # one the user is dragging", s3),
    (226, "One of two services that write to the config entry", s4),
    (300, "set_thermal_parameters writes the same keys", s5),
    (336, "Same shape, own name", s6),
    (382, "so the same \"not # zero\" line holds on every path a value can arrive by", s7, "both", "service accepts 0.01, model silently uses 0.1"),
    (463, "the untranslated fallback of #: a refusal whose key is chosen at run time is its catalogue message", s8),
    (939, "it # drops the whole write when either raises", s9)])
# ---- store
def t1():
    """count QuarantiningStore/LedgerStore constructions"""
    n = len(calls("QuarantiningStore")) + len(calls("LedgerStore"))
    return n > 14, f"{n} constructions vs '~11 reads'"
def t2():
    """search restore functions that try/except around async_load themselves and return nothing"""
    got = [(f, fn) for f, fn in (("room_record.py", "_load"), ("slab_keep.py", "SlabKeep.async_first_seed")) if "async_load()" in src(f, fn) and "except Exception" in src(f, fn) and "load_mapping" not in src(f, fn)]
    return bool(got), f"hand-rolled preludes: {got}; load_mapping callers {sorted({f for f, _, _ in calls('load_mapping')})}"
def t3():
    """construct the room-source store's lead and read the DOMAINS kinds"""
    m = mod("store"); d = m.DOMAINS["room_source"]
    inst = [k for k, v in d.items() if v.kind == "instant"]
    return "lead=None" in src("boost.py", "_room_source_store") and bool(inst), f"room_source lead=None; instant fields {inst}"
def t4():
    """CALL _unflag_numbers with the declared trie: a bool under a numeric field is nulled"""
    m = mod("store"); got = m._unflag_numbers({"buffer_cooling_rate": True}, m._tries()["thermal_learning"])
    return got == {"buffer_cooling_rate": None}, f"load-time enforcement from the table: {got}"
def t5():
    """CALL DhwLearner seeding: normalize_profile of a pattern with a 0.05 cell"""
    d = mod("dhw_learning")
    cls = next(v for v in vars(d).values() if isinstance(v, type) and "normalize_profile" in vars(v))
    out = cls.normalize_profile(None, [0.05] + [1.0] * 23) if cls.normalize_profile.__code__.co_varnames[0] == "self" else cls.normalize_profile([0.05] + [1.0] * 23)
    seeded = "self.hourly_profile: list[float] = self.normalize_profile(" in src("dhw_learning.py")
    return seeded and min(out) >= 0.19, f"seeded through normalize_profile={seeded}; min cell {min(out):.3f}; declared floor {mod('store')._DHW_INTENSITY.lo}"
def t6():
    """CALL PeakTracker.from_dict with one unreadable accumulator (window_sum None): which accumulators restart"""
    t = mod("tariff").PeakTracker
    p = t.from_dict({"window_key": "k", "window_sum": None, "window_samples": 3, "window_wsum": 5.0, "window_weight": 2.0, "window_factor": 0.5})
    return p._window_wsum == 5.0 and p._window_key == "k", f"sum={p._window_sum} samples={p._window_samples} wsum={p._window_wsum} weight={p._window_weight} factor={p._window_factor} key={p._window_key!r}"
run("D5-s4-13", "store.py", [
    (1, "Learned/live state is reconstituted by ~11 independent Store reads feeding ~18 hand-written loader seams", t1),
    (945, "The one prelude of every restore that starts from nothing on a bad read", t2),
    (1007, "None only for a store of user-set instants no system bound governs", t3, "text", "future-dated firing_since is not bounded by the boundary"),
    (274, "so this table only declares", t4),
    (305, "a fresh #: install stores the configured draw pattern verbatim (cells of 0.1) until #: the first fold", t5),
    (330, "PeakTracker.from_dict: the open window's accumulators restart together", t6, "text", "unreadable cell restarts only its group; only an out-of-domain value restarts the window")])
# ---- topology
def p1():
    """CALL describe_setup({}): are all SLOTS rows present when unassigned"""
    s = mod("setup_slots"); d = mod("topology").describe_setup({})
    keys = {x["key"] for x in d["slots"]}; gone = sorted(s.ASSIGNED_ONLY - keys)
    return bool(gone), f"{len(gone)} empty slots not shown, e.g. {gone[:4]}"
def p2():
    """does rank_sensor_gaps use _slot_labels"""
    b = src("topology.py", "rank_sensor_gaps"); return "_slot_labels" not in b and "'label'" in b, "rank_sensor_gaps builds labels from _SLOTS"
def p3():
    """CALL rank_sensor_gaps with the DHW sensor configured and absent"""
    t = mod("topology")
    a = t.rank_sensor_gaps({"dhw_temp_entity": "sensor.d"}, dhw_extra_kwh=2, dhw_price=1)[0]["sek_per_month"]
    b = t.rank_sensor_gaps({}, dhw_extra_kwh=2, dhw_price=1)[0]["sek_per_month"]
    return b > 0 and a == 0, f"sek/month configured={a} unconfigured={b}"
def p4():
    """CALL _tr with de/fi/nb/da"""
    t = mod("topology"); got = {l: t._tr("Outdoor temperature", l) for l in ("de", "fi", "nb", "da")}
    return any(v != "Outdoor temperature" for v in got.values()), str(got)
def p5():
    """CALL the card's LayoutEditor.evaluate in node on slab_shunt's edges minus one (see h_editor.mjs)"""
    import subprocess, json
    d = mod("topology").describe_setup({"mixing_valve_mode": "manual", "two_zone_enabled": True, "upper_floor_area": 80, "lower_floor_area": 80, "buffer_tank_volume": 500})
    r = subprocess.run(["node", f"{OUT}/h_editor.mjs", ROOT], input=json.dumps(d), capture_output=True, text=True, timeout=60)
    v = r.stdout.strip() or r.stderr[-200:]
    v = v.splitlines()[-1]
    return "Closest: Separate slab shunt" in v, v
def p6():
    """CALL layout_edges(slab_shunt, wood=True)"""
    f = mod("topology").layout_edges
    a = ("wood_tank", "buffer_tank") in f("slab_shunt", two_zone=True, wood=True); b = ("wood_tank", "buffer_tank") in f("no_valve", two_zone=True, wood=True)
    two = [k for k in mod("topology").LAYOUTS if ("wood_tank", "buffer_tank") not in f(k, two_zone=True, wood=True)]
    return "slab_shunt" in two, f"layouts without the wood chain: {two}"
def p7():
    """dhw_cooling_rate: ThermalParameters field with a published band, published by the DHW learner"""
    c = mod("const"); f = "dhw_cooling_rate" in mod("thermal_model").ThermalParameters.__dataclass_fields__
    pub = "dhw_cooling_rate=" in src("dhw_learning.py")
    return f and pub and c.DHW_COOLING_RATE_MIN < c.DHW_COOLING_RATE_MAX, f"field={f} published={pub} band=({c.DHW_COOLING_RATE_MIN},{c.DHW_COOLING_RATE_MAX})"
def p8():
    """compute 48*0.25 h vs each priced lane's learner maximum sample interval"""
    t = mod("topology"); w = t._ADVISOR_REPLAY_STEPS * 0.25
    mx = {"house": mod("const").HOUSE_LOSS_MAX_SAMPLE_HOURS, "buffer": mod("fabric_learning").BUFFER_COOLING_MAX_SAMPLE_HOURS}
    return all(w != 2 * v for v in mx.values()), f"window {w} h; 2x maxima {({k: 2 * v for k, v in mx.items()})}"
def p9():
    """ThermalState temperature fields minus _ADVISOR_SPREAD_FIELDS"""
    f = set(mod("thermal_model").ThermalState.__dataclass_fields__); got = sorted(x for x in f - set(mod("topology")._ADVISOR_SPREAD_FIELDS) if "temp" in x)
    return "wood_tank_temperature" in got, f"modelled temperatures not measured: {got}"
run("D5-s4-16", "topology.py", [
    (1, "**A slot that is empty is shown empty.**", p1),
    (912, "The one table each published row naming a slot reads", p2),
    (1615, "that prices what the absence of a CONFIGURED sensor costs per month", p3),
    (68, "or any other language, reads as it always did", p4),
    (795, "rejects it with an # explanation naming the nearest supported layout", p5, "both", "the 'nearest' pick has no selectable/valid filter"),
    (947, "Only # two_tank_4way replaces this chain", p6),
    (1527, "neither of # which is a ThermalParameters scalar with a published band", p7),
    (1532, "two of the learner's maximum sample intervals", p8),
    (1541, "every temperature the #: model predicts about this install", p9)])
