"""D5-s4-03/05/06/07/12/17: off_restore, payload, pump_signals, quiet_windows, setup_slots, valve_store."""
from h_lib import *
import asyncio, types, datetime as dt, typing
UTC = dt.timezone.utc
# ---- off_restore
def or1():
    """ast: every call of async_restore( in the package, by file/function"""
    c = [(f, fn) for f, fn, _ in calls("async_restore") if f != "off_restore.py"]
    return not any(f in ("coordinator.py", "__init__.py") for f, _ in c), f"async_restore callers outside off_restore: {c}"
def or2():
    """EXECUTE _restore_key with a baseline (dict) entry and no registered restorer: is the writer still invoked"""
    m = mod("off_restore"); body = src("off_restore.py", "_restore_key")
    bl = src("off_restore.py", "_restore_baseline")
    writes = "_restore_baseline" in body and "_WRITERS" in bl
    return writes, f"_restore_key dispatches a dict baseline to _restore_baseline, which uses _WRITERS: {writes}"
def or3():
    """ast of _arm_restorer: a None entry is armed for a neutral-less write_unread consumer; circulation registers write_unread=True"""
    b = src("off_restore.py", "_arm_restorer")
    wu = any("write_unread=True" in src(f) for f in ("circulation.py", "number_restore.py"))
    return "held.armed[key] = None if baseline is None" in b and wu, f"None armed when baseline None: {'None if baseline is None' in b}; write_unread consumer exists: {wu}"
run("D5-s4-03", "off_restore.py", [
    (1, "the coordinator and __init__ call async_restore and async_forget", or1),
    (368, "A consumer no longer configured is disarmed unwritten: its entity is no longer the optimizer's to write", or2, "text", "the module docstring (Rule R) states the baseline entry is restored through the registered writer, so the code is intended"),
    (189, "Consumer key -> None for a neutral consumer, else its baseline entry", or3)])
# ---- payload
def pl1():
    """import payload: TypedDicts with required keys; dict[str, object] fields absent from the docstring's named list"""
    m = mod("payload"); req = {n: sorted(v.__required_keys__) for n, v in vars(m).items() if typing.is_typeddict(v) and v.__required_keys__ and v.__module__ == m.__name__}
    doc = norm(ast.get_docstring(ast.parse(text("payload.py"))))
    un = []
    for c in ast.parse(text("payload.py")).body:
        if isinstance(c, ast.ClassDef):
            for s in c.body:
                if isinstance(s, ast.AnnAssign) and "dict[str, object]" in ast.unparse(s.annotation) and s.target.id not in doc:
                    un.append(f"{c.name}.{s.target.id}")
    return bool(req) and bool(un), f"{len(req)} total TypedDicts (e.g. {list(req)[:4]}); unnamed dict[str,object]: {un}"
def pl2():
    """ast: the fuse advisor's simulate call passes limited=False, so the stub's error is the what-if's own"""
    b = src("coordinator.py")
    return "'power_cap_kw': cap_kw}, limited=False" in b, "advisor calls async_simulate(limited=False); 'rate_limited' only as .get default"
def pl3():
    """search every def name in the package for the builder"""
    names = {n.name for f in prodfiles() for n in ast.walk(tree(f)) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    return "_ecl110_legacy_payload" not in names, f"_ecl110_legacy_payload defined: {'_ecl110_legacy_payload' in names}; ecl110_legacy_payload: {'ecl110_legacy_payload' in names}"
def pl4():
    """import IDLE_REASONS: members that are neither idle* nor the pump-mode block"""
    m = mod("payload"); o = [x for x in m.IDLE_REASONS if not x.startswith("idle") and x != m.REASON_PUMP_MODE]
    return bool(o), f"IDLE_REASONS members neither idle nor mode-blocked: {o}"
def pl5():
    """CALL learner_progress() with a frozen learner"""
    lp = mod("learner_progress")
    got = lp.learner_progress(lp.LearnerInputs(True, 0, None, None, None, None), ("ventilation", None))["waiting_for"]
    return got not in ("colder", "darker", "sunnier", "boost"), f"waiting_for={got!r}"
def pl6():
    """ast of as_dict plus KIND_* constants of sysid"""
    s = mod("sysid"); k = {n: getattr(s, n) for n in dir(s) if n.startswith("KIND_") and isinstance(getattr(s, n), str)}
    return len(set(k.values())) > 2, f"kinds {k}"
def pl7():
    """CALL keep_first_solve_marker on a marked old payload and a fresh one"""
    g = mod("solve_gate").keep_first_solve_marker({"first_solve_pending_since": 1, "first_solve_pending_bound_s": 2}, {})
    c = [(f, fn) for f, fn, _ in calls("keep_first_solve_marker")]
    return "first_solve_pending_since" in g and bool(c), f"marker copied onto new payload: {sorted(g)}; callers {c}"
run("D5-s4-05", "payload.py", [
    (1, "total=False throughout: a key is conditional", pl1, "text", "the sentence is about Payload's keys (all optional); nested row dicts are total"),
    (429, "Two code paths fill it: the rate-limited stub (error) and the answer", pl2),
    (592, "The legacy command body _ecl110_legacy_payload publishes", pl3),
    (134, "The codes that say the plan drew NOTHING on the channel at this step: #: idle and its sub-codes, and a channel the pump's mode blocked", pl4),
    (278, "\"colder\" | \"darker\" | \"sunnier\" | \"boost\"", pl5),
    (651, "the armed kind (\"fit\" or \"ceiling_probe\")", pl6),
    (840, "Only on the setup-time refresh's payload", pl7)])
# ---- pump_signals
class _St:
    def __init__(s, **k): s.__dict__.update(k)
def ps1():
    """CALL read() with a stale mode slot and a 10-minute-old last-good cooling capability"""
    pm = mod("pump_mode"); ps = mod("pump_signals")
    rd = _St(config={}, hass=_St(states=_St(get=lambda e: None)),
             read_state=lambda k, valid=None: _St(ok=False, problem="stale", entity_id="sensor.m", text="cooling"),
             read_bool=lambda k: _St(ok=False, flag=None, entity_id=None))
    s = ps.read(rd, last_good=pm.MODES[pm.MODE_COOL] if hasattr(pm, "MODE_COOL") else pm.MODES["cool"], last_good_age_minutes=10.0)
    return s.freeze_reason is not None, f"freeze_reason={s.freeze_reason} source={s.mode_source} observed={s.mode_observed}"
def ps2():
    """CALL pump_arbiter._disinfecting for a space step on a dhw_enabled=False install whose pump is charging"""
    pa = mod("pump_arbiter"); ps = mod("pump_signals"); old = ps.own_charge, pa._reader
    ps.own_charge = lambda r, en: not en; pa._reader = lambda h, c: None
    try:
        got = pa._disinfecting(_St(disinfecting=False, hass=None, config={}, params=_St(dhw_enabled=False)), "space")
    finally:
        ps.own_charge, pa._reader = old
    return got == "both", f"duty written for a space step = {got!r}"
def ps3():
    """CALL PumpSignals(mode=DHW, owned).space_heat vs space_blocked"""
    pm = mod("pump_mode"); s = mod("pump_signals").PumpSignals(mode=pm.MODES[pm.MODE_DHW], mode_observed=True, mode_owned=True)
    return (s.space_heat is False and s.space_blocked is False), f"space_heat={s.space_heat} space_blocked={s.space_blocked}"
def ps4():
    """count MODE_SOURCE_* constants assigned in read()"""
    ps = mod("pump_signals"); k = {n: getattr(ps, n) for n in dir(ps) if n.startswith("MODE_SOURCE_")}
    return len(k) > 3, f"{k}"
run("D5-s4-06", "pump_signals.py", [
    (1, "So an unconfigured slot, an unavailable entity, a word the mode table does not recognise and a reading past its horizon all resolve to *no evidence*", ps1, "text", "last-good hold is deliberate (180 min) and commented where coded"),
    (403, "the integration never writes a hot-water mode there, so a charge the pump runs itself changes nothing it writes", ps2, "text", "arbiter writes 'both' on purpose for an own charge"),
    (329, "Whether space heating may be planned", ps3),
    (285, ":data:MODE_SOURCE_LIVE, :data:MODE_SOURCE_LAST_GOOD or #: :data:MODE_SOURCE_ABSENT, for the diagnostics", ps4)])
# ---- quiet_windows
def qw1():
    """CALL _silent_plan_spec for a binary_sensor (GCHV) install with a fitting daily spec and ready schedule"""
    q = mod("quiet_windows"); old = q.gchv_schedule_ready; q.gchv_schedule_ready = lambda c, g: True
    try:
        got = q._silent_plan_spec({"heat_pump_capacity_limited_entity": "binary_sensor.x"}, lambda e: 1, dt.datetime(2026, 1, 7, tzinfo=UTC), "22:00-23:00")
    finally:
        q.gchv_schedule_ready = old
    return got == ("22:00-23:00", False), f"non-switch control still caps: {got}"
def qw2():
    """count attribute reads of silent_dropped outside its own class; repair issue source in setpoint_check"""
    reads = [(f, n.lineno) for f in prodfiles() for n in ast.walk(ast.parse(text(f))) if isinstance(n, ast.Attribute) and n.attr == "silent_dropped"]
    return not reads and "silent_unenforceable" in src("setpoint_check.py"), f"reads of .silent_dropped: {reads}; setpoint_check uses silent_unenforceable"
def qw3():
    """CALL next_gchv_window inside a started window ending 24:00 (two daily windows, Wed 21:00) and ending 23:00"""
    q = mod("quiet_windows"); now = dt.datetime(2026, 1, 7, 21, tzinfo=UTC)
    a = q.next_gchv_window(now, "10:00-11:00, 20:00-24:00"); b = q.next_gchv_window(now, "10:00-11:00, 20:00-23:00")
    hours = {q.next_gchv_window(dt.datetime(2026, 1, 7, h, 30, tzinfo=UTC), "10:00-11:00, 20:00-24:00") for h in range(24)}
    return a != (20.0, 24.0), f"Wed 21:00: ends-24 spec -> {a}, ends-23 control -> {b}; over all 24 hours of the day the 24:00 window is returned {sum(x == (20.0, 24.0) for x in hours)} times"
def qw4():
    """CALL _gchv_at(day, 24.0)"""
    g = mod("quiet_windows")._gchv_at(dt.date(2026, 1, 7), 24.0, None)
    return g == dt.datetime(2026, 1, 7), f"_gchv_at(07, 24.0) = {g}"
run("D5-s4-07", "quiet_windows.py", [
    (1, "A silent row needs a control the optimizer can hold, which today is the capacity-limited slot being a switch", qw1),
    (103, "the card's \"not enforced\" marker and the repair issue's trigger", qw2),
    (251, "A window that has already started and not yet ended is the next one -- the pump should already be holding it", qw3, "behaviour", "code wrong, comment states intent"),
    (336, "day at hour (hours past midnight) in tz", qw4, "behaviour", "same root as line 251")])
# ---- setup_slots
def ss1():
    """run render_text_summary with one extra slot at an unknown place: is its label printed; plus 'elsewhere' in card code"""
    t = mod("topology"); d = t.describe_setup({})
    d["slots"].append(dict(d["slots"][0], key="zz", label="ZZPROBE", place="nowhere", entity="sensor.zz", configured=True))
    out = t.render_text_summary(d)
    card = text("www/heatpump-optimizer-card.js")
    return "ZZPROBE" not in str(out) and "elsewhere\"" not in card, f"unknown place printed by text summary: {'ZZPROBE' in str(out)}; card has an elsewhere box: {chr(34)+'elsewhere'+chr(34) in card}"
def ss2():
    """import SLOTS: rows for the backup-heater/night-mode/booster keys"""
    s = mod("setup_slots"); k = {"heat_pump_backup_heater_entity", "heat_pump_capacity_limited_entity", "heat_pump_dhw_booster_entity"}
    have = sorted(k & {r[0] for r in s.SLOTS})
    return len(have) == 3, f"slot rows present: {have}"
def ss3():
    """space_setpoint_entity: options-flow picker vs SLOTS row"""
    s = mod("setup_slots"); keys = {r[0] for r in s.SLOTS}
    return "space_setpoint_entity" not in keys and "CONF_SPACE_SETPOINT_ENTITY" in src("config_flow.py"), "picker exists, no SLOTS row"
run("D5-s4-12", "setup_slots.py", [
    (61, "unknown places land in the \"elsewhere\" group rather than vanishing", ss1),
    (70, "which are options-only and so have no #: row here to read them from", ss2),
    (143, "every optional role the integration has a key # for is published", ss3, "text", "space setpoint is a write target, not a measured role")])
# ---- valve_store
def vs1():
    """CALL charging_outlet_c(70, offset 0, ceiling 60)"""
    f = mod("valve_store").charging_outlet_c
    return f(70.0, 0.0, 60.0) > 60.0, f"(70,0,60)={f(70.0,0.0,60.0)}; (50,5,52)={f(50.0,5.0,52.0)}"
def vs2():
    """ast: _valve_two_zone_delivery calls two_zone_uas instead of writing radiator_power_fraction out"""
    b = src("thermal_model.py", "_valve_two_zone_delivery")
    return "two_zone_uas(" in b and "radiator_power_fraction" not in b, "calls two_zone_uas; no inline expression"
def vs3():
    """CALL charge_offset_priors for an install with a supply probe"""
    got = mod("flow_lift").charge_offset_priors(True, False, None)
    thr = mod("valve_store").CHARGE_OFFSET_MIN_K
    return got[0] >= thr, f"priors with probe {got}, threshold {thr}"
run("D5-s4-17", "valve_store.py", [
    (42, "never above the pump's maximum outlet where one is configured", vs1, "text", "offset<0.5 K keeps the pre-law price of the store itself, as the branch comment says"),
    (578, "the expressions _valve_two_zone_delivery and the batch twin write out", vs2),
    (35, "a learner #: with no evidence, or an install with no supply probe, reads 0", vs3)])
