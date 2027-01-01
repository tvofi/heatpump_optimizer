"""D6-s10 s7: sentences of /root/work/s7.txt (rows earlier backed only by a default constant)."""
import asyncio, contextlib, json, logging, sys
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
from probelib import check

sys.path[:0] = ["dev/audit/harnesses", "tests"]
import r12_d6_coordinator_claims as H  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    away, boost, comfort_band, config_flow as cf, const as c, cop_law, debugger, dhw_schedule as ds, duty_switch,
    fault_hold, fault_log, grid_fee, legionella, legionella_notices, manual_plan, modbus_prefill, notifier,
    power_guard, pump_arbiter as pa, pump_mode, quiet_windows, running_cycle, services as svc, setpoint_check,
    silent_mode, solve_record, thermal_learning, thermal_model as tm, fuse_advisor, issues,
)
from heatpump_optimizer import coordinator as co  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig  # noqa: E402

logging.disable(logging.CRITICAL)
NOW = H.NOW
run = asyncio.run
F = "translations/fi.json#"
EN = json.loads((Path(c.__file__).parent / "translations" / "en.json").read_text())


@contextlib.contextmanager
def patched(obj, **kw):
    old = {k: getattr(obj, k) for k in kw}
    for k, v in kw.items():
        setattr(obj, k, v)
    try:
        yield
    finally:
        for k, v in old.items():
            setattr(obj, k, v)


@contextlib.contextmanager
def frozen(at=NOW):
    z = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(at)
    try:
        yield
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = z


def K(uid, fact, fn, kind="drive"):
    def wrapped(fn=fn):
        with frozen():
            return bool(fn())
    check(F + uid, fact, wrapped, kind=kind)


def seed(preset="dhw", over=None, states=None, solve=False):
    hass, entry, coord = H._seed_coordinator(preset, over)
    for eid, st in (states or {}).items():
        hass.states.set(eid, st)
    svc.async_register_services(hass)
    if solve:
        run(coord._update_current_state())
        coord.data = run(coord._async_update_data())
    return hass, entry, coord


def iss(hass):
    return {i: kw for _d, i, kw in getattr(hass, "issues", None) or ()}


# ---------------- debug collector ----------------
def _selftests():
    hass, entry, coord = seed(solve=True)
    col = debugger.DebugCollector(hass, entry.entry_id, lambda co_: None)
    col.started_at = NOW - timedelta(days=1)
    before = len(hass.services.calls)
    spent = []
    real = debugger.run_self_tests

    async def spy(checks, budget):
        spent.append((budget, [n for n, _ in checks]))
        return await real(checks, budget)

    async def read():
        return {}
    col._read = read
    col.final = True

    async def save():
        return None
    col.async_save = save
    with patched(debugger, run_self_tests=spy):
        run(col._async_finish(coord, col.started_at))

    async def slow():
        await asyncio.sleep(1)
    cut = run(real([("a", slow), ("b", lambda: 1)], 0.05))
    return (bool(col.self_tests) and spent[0][0] == 15 * 60 and len(hass.services.calls) == before
            and cut["a"].get("error") == "timeout" and cut["b"] == {"skipped": "budget"})


K("647d893fa2", "ending runs self-tests within 15 min that call no service", _selftests)


def _deleted(option):
    hass = FakeHass()
    entry = FakeEntry(options={c.CONF_DEBUG_COLLECT: option}, entry_id="dbg")
    gone = []

    class S:
        async def async_remove(self):
            gone.append(1)

    class Stop(Exception):
        pass

    def no_collect(*a, **k):
        raise Stop
    with patched(debugger, _store=lambda h, e: S(), DebugCollector=no_collect):
        try:
            run(debugger.async_setup_debugger(hass, entry, NS()))
        except Stop:
            pass
    return bool(gone)


K("940cc93257", "option off removes the collected store; on keeps it", lambda: _deleted(False) and not _deleted(True))


# ---------------- estimate marks ----------------
def _est(entity_key, source_key, attr):
    def go(eid, source=None):
        cfg = {entity_key: eid, **({source_key: source} if source else {})}
        return getattr(tm.probe_install(cfg), attr)
    return (go("sensor.hp_estimated_x") is True and go("sensor.hp_x") is False and go("sensor.Estimat") is True
            and go("sensor.hp_estimated_x", c.METER_SOURCE_METER) is False)


K("4f58a036cd", "auto: power id containing estimat is an estimate", lambda: _est(c.CONF_POWER_ENTITY, c.CONF_POWER_SOURCE, "cop_estimated"))
K("4f58a036cd.1", "auto: thermal-power id containing estimat is an estimate", lambda: _est(c.CONF_THERMAL_POWER_ENTITY, c.CONF_THERMAL_POWER_SOURCE, "heat_estimated"))
K("a0e69476a9", "auto: COP id containing estimat is an estimate", lambda: _est(c.CONF_COP_ENTITY, c.CONF_COP_SOURCE, "cop_estimated"))


# ---------------- pump duty rows ----------------
OPTS = ["Heating", "DHW (Hot Water)", "Heating + DHW"]
GCHV = ["Off", "Cool + DHW", "Heating + DHW"]
_N = iter(range(10 ** 6))


class Coord:
    def __init__(self, opts=OPTS, unit="flow", inlet=None, mode="auto", outdoor=2.0, room=21.0, kw=(2.0, 0.0), n=48,
                 sp_attr=None, cfg=None, tank=None, hyst=None, curve=34.2, action=None, mode_state="Heating"):
        self.hass = FakeHass({
            "number.sp": FakeState("35", attributes=sp_attr or {"min": 5, "max": 63, "step": 0.5}),
            "select.m": FakeState(mode_state, attributes={"options": list(opts)}),
            "number.d": FakeState("48", attributes={"min": 20, "max": 65, "step": 1}),
        })
        cfg_ = {"pump_duty_mode": "control", "space_setpoint_entity": "number.sp", "space_setpoint_unit": unit,
                "heat_pump_mode_entity": "select.m", "dhw_setpoint_entity": "number.d", **(cfg or {})}
        for key, value in (inlet or {}).items():
            self.hass.states.set("sensor." + key, FakeState(str(value), unit="°C"))
            cfg_[key] = "sensor." + key
        self.cfg = cfg_
        self.mode = mode
        self.action = {"mode": "eco", "power": 2.0} if action is None else action
        self.params = NS(dhw_setpoint=50.0, dhw_tank_setpoint=50.0, dhw_max_temp=50.0, dhw_cycle_temp=62.0,
                         dhw_hard_max_temp=65.0, min_electrical_power=1.0, max_electrical_power=4.0, dhw_enabled=True,
                         combi_heat_stop_c=None, one_store=False, combi_read_lower_probe=False)
        self.curve = curve
        self.plan = NS(timestamps=[NOW + timedelta(minutes=15 * i) for i in range(n)], power_schedule=[kw[0]] * n,
                       dhw_power_schedule=[kw[1]] * n, optimal_setpoints=[21.5] * n)
        self.state = NS(outdoor_temperature=outdoor, room_temperature=room, dhw_temperature=tank,
                        dhw_start_hysteresis_k=hyst, space_start_hysteresis_k=None)
        self.entry = FakeEntry(entry_id=f"s7{next(_N)}")
        pa.state_for(self).loaded = True

    def arbiter_inputs(self):
        return pa.ArbiterInputs(
            hass=self.hass, config=self.cfg, mode=self.mode, plan=self.plan, plan_stale=False, entry_released=False,
            state=self.state, thermal=NS(params=self.params, curve_flow_temp=lambda _o: self.curve),
            params=self.params, action=self.action, measured_power_kw=None, disinfecting=self.action.get("dhw_reason") == "legionella",
            entry=self.entry)

    def row(self, duty, now=NOW, **kw):
        return pa.desired(self, self.arbiter_inputs(), duty, now, **kw)


U = "75452f913d"
K(U, "hot-water-only step writes the hot-water mode", lambda: Coord().row("dhw").mode == pump_mode.MODE_DHW)
K(U, "space-only step writes heating", lambda: Coord().row("space").mode == pump_mode.MODE_HEAT)
K(U, "idle step leaves the mode", lambda: Coord().row("idle").mode is None)


def _blocked_idle(tank_on):
    co_ = Coord()
    co_.params.dhw_enabled = tank_on
    boost.held_for(co_).set("space", True, NOW, block=True)
    return co_.row("idle").mode


K(U, "idle with space blocked and a tank writes hot-water mode; no tank leaves it",
  lambda: _blocked_idle(True) == pump_mode.MODE_DHW and _blocked_idle(False) is None)


def _frost():
    co_ = Coord(mode_state="DHW (Hot Water)", kw=(0.0, 0.0))
    pa.state_for(co_).frost_holding = True
    served = pa._served(co_, co_.arbiter_inputs(), "idle", NOW)
    return co_.row(served, frost=True).mode == pump_mode.MODE_HEAT


K(U, "frost hold on an idle step writes heating", _frost)


NOMIN = {c.CONF_MODE_LEG_DHW_MIN_MINUTES: 0, c.CONF_MODE_LEG_HEAT_MIN_MINUTES: 0}


def _legs(space, dhw, cfg=NOMIN):
    co_ = Coord(kw=(space, dhw), n=8, cfg=cfg)
    return [pa._share(co_, co_.arbiter_inputs(), "both", NOW + timedelta(minutes=m)) for m in range(15)]


K(U, "both step: hot water for its power share of 15 min, then heating",
  lambda: _legs(2.0, 1.0) == ["dhw"] * 5 + ["space"] * 10)
K(U, "both step: a share under 5 minutes goes to the other duty",
  lambda: set(_legs(4.0, 1.0)) == {"space"} and set(_legs(1.0, 4.0)) == {"dhw"})


def _minimums():
    def rec(rule_dhw, rule_heat, leg, since, wanted, legs):
        r = NS(leg=None)
        rule = duty_switch.duty_legs.LegRule("dhw", None, heat_min=rule_heat, dhw_min=rule_dhw)
        with patched(duty_switch, _current_leg=lambda *_: (leg[0], NOW - timedelta(minutes=since), leg[1], False)):
            r = NS(observed_keep=None)
            return duty_switch._kept_leg(r, wanted, NOW, rule, legs, NOW)
    long_space = (((("space", 15.0),),) * 4)
    long_dhw = (((("dhw", 15.0),),) * 4)
    kept_dhw = rec(30, 30, ("dhw", "space"), 10, "space", long_space) == "dhw"
    left = rec(30, 30, ("dhw", "space"), 31, "space", long_space) == "space"
    kept_heat = rec(30, 30, ("space", pump_mode.MODE_DHW), 10, "dhw", long_dhw) == "space"
    short_plan = ((("space", 10.0), ("dhw", 5.0)), (("dhw", 15.0),)) + long_dhw
    not_entered = rec(30, 30, ("dhw", "space"), 40, "space", (((("space", 15.0),),) + long_dhw)) == "dhw"
    base = [2.0, 2.0, 2.0, 2.0]
    plain = _legs(2.0, 2.0)
    longer = _legs(2.0, 2.0, {**NOMIN, c.CONF_MODE_LEG_DHW_MIN_MINUTES: 10})
    return kept_dhw and left and kept_heat and not_entered and longer.count("dhw") > plain.count("dhw")


K(U, "minimum legs lengthen legs; a leg is not left early nor a too-short one entered", _minimums)


def _boost_both():
    co_ = Coord(kw=(2.0, 0.0))
    boost.held_for(co_).set("dhw", True, NOW)
    inp = co_.arbiter_inputs()
    duty = pa._planned_duty(co_, inp, NOW)
    served = pa._served(co_, inp, duty, NOW)
    return duty == "both" and co_.row(served).mode == pump_mode.MODE_HEAT_DHW


K(U, "boost calling for both duties writes Heating + DHW", _boost_both)


def _cycle_both():
    co_ = Coord(kw=(2.0, 2.0), action={"mode": "eco", "power": 2.0, "dhw_reason": "legionella"})
    served = pa._served(co_, co_.arbiter_inputs(), "both", NOW)
    return co_.row(served).mode == pump_mode.MODE_HEAT_DHW


K(U, "anti-legionella cycle calling for both writes Heating + DHW", _cycle_both)
K(U, "plan not in charge writes Heating + DHW", lambda: Coord().row(None).mode == pump_mode.MODE_HEAT_DHW)
K(U, "dhw set-point is the configured one, the legionella temperature in a cycle",
  lambda: Coord().row("dhw").dhw_setpoint == 50.0 and
  Coord(action={"mode": "eco", "dhw_reason": "legionella"}).row("dhw").dhw_setpoint == 62.0)
K(U, "flow: full power writes 55, or the configured ceiling",
  lambda: Coord(kw=(4.0, 0)).row("space").space_setpoint == 55.0 and
  Coord(kw=(4.0, 0), cfg={"flow_heat_c": 45}).row("space").space_setpoint == 45.0)
RUNGS = (c.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY, c.CONF_BUFFER_TANK_TEMP_ENTITY, c.CONF_FLOOR_RETURN_TEMP_ENTITY,
         c.CONF_VALVE_OUTLET_TEMP_ENTITY)
K(U, "modulation floor is 5 K above the first fresh of return, buffer, floor return, valve outlet",
  lambda: all(Coord(kw=(1.0, 0), inlet={k: 30.0 + i, **{j: 44.0 for j in RUNGS[i + 1:]}}).row("space").space_setpoint == 35.0 + i
              for i, k in enumerate(RUNGS)))
K(U, "modulation floor uses the Minimum lift option",
  lambda: Coord(kw=(1.0, 0), inlet={RUNGS[0]: 30.0}, cfg={c.CONF_FLOW_MIN_LIFT_K: 8}).row("space").space_setpoint == 38.0)
K(U, "modulation floor with nothing configured writes 35", lambda: Coord(kw=(1.0, 0)).row("space").space_setpoint == 35.0)
K(U, "between floor and full power the target follows the planned power",
  lambda: 35.0 < Coord(kw=(2.5, 0)).row("space").space_setpoint < 55.0)
LOW = {"min": 5, "max": 63, "step": 0.5}
K(U, "non-heating step writes 25 (flow), 20 (return), or the entity minimum if higher",
  lambda: Coord().row("idle").space_setpoint == 25.0 and Coord(unit="return").row("dhw").space_setpoint == 20.0 and
  Coord(sp_attr={"min": 28, "max": 63, "step": 0.5}).row("idle").space_setpoint == 28.0)
K(U, "not in charge: 35 or the weather curve, whichever higher (flow)",
  lambda: Coord(curve=30.0).row(None).space_setpoint == 35.0 and Coord(curve=41.0).row(None).space_setpoint == 41.0)
K(U, "not in charge: same 35 floor for a Return temperature set-point (sentence gives no 5 K shift there)",
  lambda: Coord(unit="return", curve=30.0).row(None).space_setpoint == 35.0)
K(U, "indoor set-point is the planned room temperature", lambda: Coord(unit="indoor").row("space").space_setpoint == 21.5)

U2 = "7be24ee29d"


def G(**kw):
    return Coord(opts=GCHV, mode_state="Heating + DHW", **kw)


K(U2, "no single option: space step lowers hot water to 30", lambda: G().row("space").dhw_setpoint == 30)
K(U2, "hot water gate is tank + start hysteresis when lower",
  lambda: G(tank=22.0, hyst=5.0).row("space").dhw_setpoint == 27 and G(tank=40.0, hyst=5.0).row("space").dhw_setpoint == 30)
K(U2, "dhw step lowers a flow set-point to 25, return to 20",
  lambda: G().row("dhw").space_setpoint == 25.0 and G(unit="return").row("dhw").space_setpoint == 20.0)
K(U2, "dhw step lowers an indoor set-point to 5", lambda: G(unit="indoor").row("dhw").space_setpoint == 5.0)


def _own_min():
    co_ = G(unit="indoor", sp_attr={"min": 12, "max": 30, "step": 0.5})
    co_.hass.states.set("number.d", FakeState("48", attributes={"min": 38, "max": 65, "step": 1}))
    return co_.row("dhw").space_setpoint == 12.0 and co_.row("space").dhw_setpoint == 38


K(U2, "never below the entity's own minimum", _own_min)


def _lease(outdoor, minutes, room):
    co_ = Coord(outdoor=outdoor, room=room)
    inp, held = co_.arbiter_inputs(), pa.state_for(co_)
    pa._leased(inp, held, "dhw", NOW)
    return pa._leased(inp, held, "dhw", NOW + timedelta(minutes=minutes))


K("132aa16201", "hot-water stretch capped at 90 min, 30 below -10, unless room at planned temperature",
  lambda: _lease(0, 89, 20) == "dhw" and _lease(0, 91, 20) is None and _lease(-11, 29, 20) == "dhw"
  and _lease(-11, 31, 20) is None and _lease(0, 500, 21.5) == "dhw" and _lease(-9, 31, 20) == "dhw")


def _not_held():
    co_ = Coord()
    co_.mode = "auto"
    held = pa.state_for(co_)
    held.written["dhw_setpoint"] = (50.0, NOW - timedelta(minutes=5))
    pa.hold(co_, NOW)
    first = "dhw_setpoint" not in held.written
    held.written["dhw_setpoint"] = (50.0, NOW)
    pa.hold(co_, NOW + timedelta(minutes=1))
    raised = pa.ISSUE_IGNORED in str(iss(co_.hass))
    return first and raised and held.retry["dhw_setpoint"] == NOW + timedelta(minutes=6) and pa.RETRY_MINUTES == 5


K("fc1c6b0403", "unheld value raises a warning, retry due in 5 minutes", _not_held)


# ---------------- fault text and hold ----------------
def _four():
    err = lambda n: run(cf._fault_text_errors(None, {c.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: ["sensor.a"] * n}, {}))
    return (not err(4) and bool(err(5)) and fault_log.code_text(["OK", "OK"]) is None
            and fault_log.code_text(["E5, P3"]) == "E5, P3" and fault_log.code_text(["OK", "E5", "P3"]) == "E5, P3")


K("8143fe1f75", "up to 4 entities; OK healthy; comma list of codes; several sensors joined", _four)


def _two_hundred():
    log = fault_log.Log(0)
    for i in range(205):
        fault_log.note(log, 10 * i + 1, f"E{i}")
        fault_log.note(log, 10 * i + 5, None)
    kept = log.episodes
    entry = FakeEntry(entry_id="fl")
    rec = NS(log=log)
    import inspect
    stored = fault_log.stored(log)
    back = fault_log.loaded(stored, 5000)
    return (len(kept) == 200 and kept[0][:3] == [51, 55, "E5"] and kept[-1][:3] == [2041, 2045, "E204"]
            and len(back.episodes) == 200)


K("6a307e7f12", "codes, start and end kept for the last 200 faults (store round trip)", _two_hundred)


def _diag():
    from heatpump_optimizer import diagnostics
    hass, entry, coord = seed("minimal")
    log = fault_log.Log(0, source="text")
    fault_log.note(log, 100, "E5")
    fault_log.note(log, 160, None)
    fault_log._RECORDS[entry] = NS(log=log, entities=["sensor.a"])
    try:
        out = run(diagnostics.async_get_config_entry_diagnostics(hass, entry))
    finally:
        fault_log._RECORDS.pop(entry, None)
    text = json.dumps(out, default=str)
    return "E5" in text and "1970-01-01T00:01:40" in text and "1970-01-01T00:02:40" in text


K("6a307e7f12", "they appear in Download diagnostics", _diag)

K("6404566e5a.1", "fault hold is on when nothing is stored",
  lambda: EntryConfig.from_mapping({}).fault_hold is True)


def _fault_latch(minutes, state="on"):
    hass = FakeHass({"binary_sensor.f": FakeState(state, last_updated=NOW - timedelta(minutes=minutes))})
    entry = FakeEntry(entry_id="fh")
    return fault_hold.holding(entry, hass, {c.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.f"}, off=False, now=NOW), hass, entry


def _after_ten():
    on, hass, entry = _fault_latch(10)
    early, h2, _e = _fault_latch(9)
    raised = fault_hold.ISSUE in str(iss(hass))
    hass.states.set("binary_sensor.f", FakeState("off", last_updated=NOW))
    cleared = fault_hold.holding(entry, hass, {c.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.f"}, off=False, now=NOW)
    return on and not early and raised and not cleared and fault_hold.ISSUE not in str(iss(hass))


K("2429faec31", "holds after 10 minutes with a repair; cleared with the alarm", _after_ten)


def _no_writes():
    co_ = Coord(cfg={c.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.f"})
    co_.hass.states.set("binary_sensor.f", FakeState("on", last_updated=NOW - timedelta(minutes=11)))
    run(pa.apply(co_, NOW))
    faulted = len(co_.hass.services.calls)
    co_.hass.states.set("binary_sensor.f", FakeState("off", last_updated=NOW))
    run(pa.apply(co_, NOW))
    healthy = len(co_.hass.services.calls)
    on, hass, entry = _fault_latch(11)
    off_left = fault_hold.gate(entry, NS(), NS(hass=hass, config={c.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.f"}, mode="auto", entry_released=False), False)
    return faulted == 0 and healthy > 0 and off_left is None


K("2429faec31", "no mode or set-point writes, OFF is withheld; writes resume", _no_writes)


def _no_freq_curve():
    from heatpump_optimizer import heat_curve
    hass, entry, coord = seed("minimal", {c.CONF_COMPRESSOR_FREQ_ENTITY: "number.f", c.CONF_FREQ_CONTROL_MODE: "control"},
                              {"number.f": FakeState("40", attributes={"min": 20, "max": 90})})
    sent = []

    async def topics(*a, **k):
        sent.append(1)
        return True
    cfg = EntryConfig.from_mapping({c.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.f", "ecl110_displace_set_topic": "t/set"})
    hass.states.set("binary_sensor.f", FakeState("on", last_updated=NOW - timedelta(minutes=11)))
    with patched(heat_curve, publish_ecl110_topics=topics):
        out = run(heat_curve.publish(hass, entry, cfg, 2, {}))
    before = len(hass.services.calls)
    coord._learned.freq_map.recommend = lambda *a: 60.0
    coord._freq_last_write = None  # startup rate limit
    with patched(fault_hold, held=lambda e: True):
        coord.adopt_action({"mode": "eco", "power": 2.0, "heat_pump_on": True})
        run(coord._command_frequency())
    held_ok = out is False and not sent and len(hass.services.calls) == before
    hass.states.set("binary_sensor.f", FakeState("off", last_updated=NOW))
    with patched(heat_curve, publish_ecl110_topics=topics):
        run(heat_curve.publish(hass, entry, cfg, 2, {}))
    run(coord._command_frequency())
    return held_ok and bool(sent) and len(hass.services.calls) > before


K("2429faec31", "compressor frequency and heat-curve offset are not written", _no_freq_curve)


def _still_plans():
    hass, entry, coord = seed("dhw", solve=False)
    with patched(fault_hold, held=lambda e: True, holding=lambda *a, **k: True, consult=lambda *a, **k: True):
        run(coord._update_current_state())
        run(coord._async_update_data())
    return coord._optimization_result is not None


K("2429faec31", "the plan keeps being made while held", _still_plans)


# ---------------- hot water tank, fuse, fees ----------------
def _season(amp):
    p = tm.ThermalParameters.from_config({c.CONF_DHW_INLET_SEASONAL_AMPLITUDE: amp})
    return {round(p.seasonal_inlet_temp(d), 6) for d in range(1, 366, 7)}


K("2144dbe62c", "amplitude 0 gives a constant inlet; 3 does not", lambda: len(_season(0)) == 1 and len(_season(3)) > 1)


def _grey():
    mk = lambda v: tm.ThermalParameters.from_config({c.CONF_GREYWATER_RECOVERY: v} if v is not None else {})
    return mk(0).dhw_draw_power == mk(None).dhw_draw_power and mk(0.4).dhw_draw_power < mk(0).dhw_draw_power and mk(0).greywater_recovery == 0


K("234d53e4c4", "0 recovers nothing, like an unconfigured unit", _grey)


def _disinfect(free, minutes, temp):
    stamps = []

    class Store:
        async def async_wait_for_read(self):
            return None

    async def save():
        return None
    g = NS(store=Store(), _params=lambda: NS(dhw_legionella_temp=60.0), _config={c.CONF_DHW_FREE_DISINFECTION_ENABLED: free},
           _seen=None, hold_minutes=0.0, hold_last=None, last_cycle=None, attempt=None, attempt_peak=None,
           clear_unreachable_issue=lambda: None, clear_unverified_issue=lambda: None, check_overdue=lambda: None, async_save=save)
    for m in range(0, minutes + 1, 2):
        with frozen(NOW + timedelta(minutes=m)):
            run(legionella.LegionellaGuard.async_track(g, temp))
    return g.last_cycle


K("82ac99773d", "off: counts at the first reading", lambda: _disinfect(False, 0, 60.0) is not None)
K("82ac99773d", "on: only after 20 minutes held; a short peak credits nothing",
  lambda: _disinfect(True, 16, 60.0) is None and _disinfect(True, 24, 60.0) is not None and _disinfect(True, 0, 60.0) is None)

U3 = "7764e7b384"


def _fuse_zero():
    hass, entry, coord = seed("minimal", {c.CONF_MAIN_FUSE_A: 0})
    asked = []

    async def review(*a, **k):
        asked.append(1)
    with patched(coord._fuse, review=review):
        run(coord._maybe_run_fuse_advisor(NS()))
    cfg = EntryConfig.from_mapping({c.CONF_MAIN_FUSE_A: 0, c.CONF_FUSE_GUARD_ENABLED: True})
    return coord._fuse_kw() is None and not asked and solve_record.fuse_caps(cfg, np.zeros(4)) is None


K(U3, "0 A: no fuse advisor and no fuse cap", _fuse_zero)


def _headroom():
    _h, _e, plain = seed("minimal", {c.CONF_MAIN_FUSE_A: 0})
    _h, _e, tariff = seed("minimal", {c.CONF_MAIN_FUSE_A: 0, c.CONF_PEAK_TARIFF_ENABLED: True, c.CONF_PEAK_TARIFF_PRICE: 50.0})
    t = tariff._power_headroom()
    return plain._power_headroom() == {"available": False} and t["available"] is True and t["limit_source"] != "main fuse"


K(U3, "headroom follows the capacity tariff alone; unavailable without one", _headroom)


def _prices(extra):
    _h, _e, coord = seed("minimal", extra)
    run(coord._update_current_state())
    return np.asarray(coord._forecast_arrays().prices, dtype=float), coord


def _rules():
    return grid_fee.parse_rules("nov-mar mon-fri 06:00-22:00 = 0.5, = 0.1")


K("2668e5a8ad", "month, weekday and time parts optional; overlapping rules add",
  lambda: all(grid_fee.spec_problem(s) is None for s in ("= 0.1", "nov-mar = 0.1", "mon-fri = 0.1", "06:00-22:00 = 0.1"))
  and grid_fee.GridFeeSchedule(mode="rules", rules=_rules()).current_fee(datetime(2026, 1, 15, 12, tzinfo=timezone.utc)) == 0.6
  and grid_fee.GridFeeSchedule(mode="rules", rules=_rules()).current_fee(datetime(2026, 7, 15, 12, tzinfo=timezone.utc)) == 0.1)
K("3dec90a498", "0,25 reads as 0.25 and does not split",
  lambda: [r.rate for r in grid_fee.parse_rules("= 0,25")] == [0.25] and [r.rate for r in grid_fee.parse_rules("06:00-22:00 = 0,25")] == [0.25])
K("56f32ebb6b", "an unreadable rule text gives this error; a readable one does not",
  lambda: grid_fee.spec_problem("nonsense") == "invalid_grid_fee_rules" and grid_fee.spec_problem("= 0.1") is None)
K("ac5698542d", "a negative rate is refused with this error", lambda: grid_fee.spec_problem("= -0.1") == "grid_fee_rules_negative")
K("34c5f9a26d", "a rate above the currency's bound is refused with this error",
  lambda: all(grid_fee.spec_problem(f"= {grid_fee.fee_bound(k) * 1.01}", k) == "grid_fee_rules_implausible"
              and grid_fee.spec_problem(f"= {grid_fee.fee_bound(k)}", k) is None for k in ("SEK", "HUF", "EUR")))


def _sign():
    base, _c = _prices({})
    neg, coord = _prices({c.CONF_GRID_FEE_MODE: "rules", c.CONF_GRID_FEE_RULES: "00:00-06:00 = -0.5"})
    d = neg - base
    return len(d) == len(base) and np.any(d < -0.49) and np.all((np.abs(d) < 1e-9) | (np.abs(d + 0.5) < 1e-9))


K("b487da4525", "a negative rate lowers the planning price in exactly its hours", _sign)

U4 = "414a1293f1"


def _map(outdoor, supply, cop=3.0):
    text = " ".join(map(str, outdoor)) + "\n" + "\n".join(f"{s} " + " ".join([str(cop)] * len(outdoor)) for s in supply)
    return cop_law.map_errors(text, "m").get("m")


def seq(n, start):
    return [start + i for i in range(n)]


K(U4, "2 to 16 points on each axis",
  lambda: _map(seq(2, -5), seq(2, 30)) is None and _map(seq(16, -8), seq(16, 30)) is None
  and _map(seq(1, 0), seq(2, 30)) == _map(seq(17, -8), seq(2, 30)) == _map(seq(2, 0), seq(1, 30)) == _map(seq(2, 0), seq(17, 30)) == "cop_map_points")
K("aed428d725", "outdoor -40..40", lambda: _map([-40, 40], [50, 60], 1.5) is None
  and _map([-41, 0], [50, 60], 1.5) == _map([0, 41], [50, 60], 1.5) == "cop_map_outdoor_range")
K("f01668d7c0", "supply 20..80", lambda: _map([-5, 0], [20, 80], 1.5) is None
  and _map([-5, 0], [19, 30]) == _map([-5, 0], [30, 81], 1.5) == "cop_map_supply_range")
K("6d74622251", "COP 1.0..10.0", lambda: _map([5, 7], [25, 30], 1.0) is None and _map([5, 7], [25, 30], 10.0) is None
  and _map([5, 7], [25, 30], 0.9) == _map([5, 7], [25, 30], 10.1) == "cop_map_cop_range")
K("76bcba79be", "lowest frequency at or above highest is refused",
  lambda: all(cf._freq_range_errors({c.CONF_COMPRESSOR_FREQ_MIN_HZ: a, c.CONF_COMPRESSOR_FREQ_MAX_HZ: 60}, {}) == {c.CONF_COMPRESSOR_FREQ_MIN_HZ: "freq_min_not_below_max"} for a in (60, 70))
  and cf._freq_range_errors({c.CONF_COMPRESSOR_FREQ_MIN_HZ: 59, c.CONF_COMPRESSOR_FREQ_MAX_HZ: 60}, {}) == {})


def _short():
    step = ds.MIN_WINDOW_MINUTES
    shown = cf._WINDOW_PLACEHOLDERS["min_window_minutes"] == str(step)
    bound = ds.binding_windows(ds.parse_windows("06:05-06:10"), step / 60.0)
    return shown and ds.spec_problem("06:05-06:10") == "dhw_window_too_short" and ds.spec_problem("06:00-06:15") is None \
        and ds.hour_in_windows(6.0, bound) and not ds.hour_in_windows(6.25, bound)


K("f02e1e9eb5.1", "a shorter frame binds a whole step, longer than typed", _short)


# ---------------- learning features ----------------
def _relax(relax_on, tripped, floor_temp):
    ocfg = co.OptimizationConfig.from_mapping({"min_temperature": floor_temp, "target_temperature": floor_temp + 2})
    stub = NS(_learned=NS(vent_cusum=NS(tripped=tripped)), _mode="auto",
              _ctx=NS(_config=EntryConfig.from_mapping({c.CONF_OPEN_WINDOW_RELAX_ENABLED: relax_on})))
    with patched(co, _ctx_of=lambda s: s._ctx):
        widen = co.HeatPumpOptimizerCoordinator._floor_widening(stub)
    cfg, _dhw = away.solve_bands(ocfg, tm.ThermalParameters.from_config({}), away.AwayState(), widen)
    return replace(ocfg, **cfg).min_temp


K("b8e7acc0e7", "open window lowers the floor 1 °C only when tripped, never below 15",
  lambda: _relax(True, True, 19.0) == 18.0 and _relax(True, False, 19.0) == 19.0 and _relax(True, True, 15.4) == 15.0)
K("149fc80016", "off when nothing stored: a tripped window changes nothing; on, the floor is cooler",
  lambda: EntryConfig.from_mapping({}).open_window_relax_enabled is False and _relax(False, True, 19.0) == 19.0
  and _relax(True, True, 19.0) < 19.0)


def _snow(days_after, temp_blind=True):
    stub = NS(_ctx=NS(_config=EntryConfig.from_mapping({c.CONF_SNOW_ROOF_FACTOR_ENABLED: True})),
              _snow_accum_last=NOW - timedelta(hours=3), _snow_accum_cm=0.0, _last_heavy_snow=None)
    U_ = co.HeatPumpOptimizerCoordinator._update_snow_memory
    U_(stub, NOW, np.array([2.0]))
    return U_(stub, NOW + timedelta(days=days_after), np.array([0.0]))


K("205137b334", "damped for two days after heavy snow, not after",
  lambda: _snow(0.1) and _snow(1.9) and not _snow(2.1) and co.SNOW_ROOF_DAMPING == 0.5)


def _crude():
    p = co.HeatPumpOptimizerCoordinator._update_snow_memory.__code__.co_varnames
    return _snow(1.9) and co.SNOW_ROOF_DAMPING == 0.5 and not any("temp" in v or "melt" in v for v in p)


K("ee5cd3cdaf", "constant factor and holding period; takes no temperature", _crude)


def _capacity():
    p = tm.ThermalParameters.from_config({c.CONF_HEAT_PUMP_MAX_POWER: 4.0, c.CONF_HEAT_PUMP_MIN_POWER: 1.0})
    stub = NS(_ctx=NS(_config=EntryConfig.from_mapping({c.CONF_CAPACITY_CURVE_ENABLED: True}), _thermal_params=p),
              _thermal_model=tm.ThermalModel(p), _learned=NS(capacity_envelope={0: [0.01, 10 ** 6]}))
    caps = co.HeatPumpOptimizerCoordinator._capacity_caps(stub, np.array([1.0]))
    stub._learned.capacity_envelope = {0: [1000.0, 10 ** 6]}
    high = co.HeatPumpOptimizerCoordinator._capacity_caps(stub, np.array([1.0]))
    return caps is not None and abs(caps[0] - 2.4) < 1e-9 and high is None


K("8a67c5c479", "cap never below 60% of nameplate and never raises it", _capacity)


def _aperture():
    p = tm.ThermalParameters.from_config({})
    model = tm.ThermalModel(p)
    st = tm.ThermalState()
    st.solar_radiation = 500.0

    def learn(residual):
        stub = NS(solar_aperture=thermal_learning._fresh_solar_aperture(),
                  _ports=NS(config=lambda: EntryConfig.from_mapping({c.CONF_SOLAR_APERTURE_LEARNING_ENABLED: True}),
                            params=lambda: p, model=lambda: model, frozen=lambda *a, **k: None))
        with patched(thermal_learning, replay_freeze=lambda *a: None):
            for i in range(400):
                st.solar_radiation = 200.0 + 100 * (i % 5)
                x = model.compute_solar_gain(st.solar_radiation)
                thermal_learning.ThermalLearning._fold_aperture(stub, st, residual * x / thermal_learning._zone_capacity(p), 1.0)
        return stub.solar_aperture["scale"]

    base = model.compute_solar_gain(500.0)
    scaled = tm.ThermalModel(replace(p, solar_aperture_scale=2.0)).compute_solar_gain(500.0)
    return learn(0.2) > 1.0 > learn(-0.2) and learn(50.0) == 2.0 and learn(-50.0) == 0.3 and abs(scaled - 2 * base) < 1e-9


K("d121ba8e0c", "sunny residual scales solar gain, clipped to 0.3..2.0 of configured", _aperture)


# ---------------- register prefill ----------------
def _snap(**reg):
    return {k: ("sensor." + k, v, 0.1) for k, v in reg.items()}


def _win(start_r, end_r, key, sched=None):
    reg = {start_r: 6 * 256 + 30, end_r: 8 * 256 + 5, **({"r711": sched} if sched is not None else {})}
    return modbus_prefill.infer(_snap(**reg), {}).get(key)


K("476acfded9", "02C8H/02C9H as hour*256+minute, only while a day is set",
  lambda: _win(f"r{0x2C8}", f"r{0x2C9}", c.CONF_DHW_WINDOWS, 1) == "06:30-08:05"
  and _win(f"r{0x2C8}", f"r{0x2C9}", c.CONF_DHW_WINDOWS, 0) is None)
K("26819795bf", "interval is 7 // days set in 02CAH",
  lambda: all(modbus_prefill.infer(_snap(**{f"r{0x2CA}": bits}), {}).get(c.CONF_DHW_LEGIONELLA_INTERVAL_DAYS) == want
              for bits, want in ((0b10, 7), (0b110, 3), (0b1110, 2), (0b11111110, 1))))
K("381eb4edc7", "night window from 0206H/0207H as hour*256+minute",
  lambda: _win(f"r{0x206}", f"r{0x207}", c.CONF_SILENT_MODE_WINDOWS) == "06:30-08:05")


# ---------------- issues ----------------
def _freq():
    hass, entry, coord = seed("minimal", {c.CONF_COMPRESSOR_FREQ_ENTITY: "number.f", c.CONF_FREQ_CONTROL_MODE: "control",
                                           c.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.hz"},
                              {"number.f": FakeState("70", unit="Hz", attributes={"min": 20, "max": 90}),
                               "sensor.hz": FakeState("25", unit="Hz")})
    coord._freq_watchdog.commanded = 70.0
    with patched(co.pump_arbiter, served_kw=lambda *a: 2.0), patched(coord, _commanded_split=lambda: (2.0, 0.0)):
        coord._measured_power = None
        for _ in range(5):
            coord._observe_frequency()
    before = len(hass.services.calls)
    coord._freq_last_write, coord._learned.freq_map.recommend = None, lambda *a: 60.0
    coord.adopt_action({"mode": "eco", "power": 2.0, "heat_pump_on": True})
    run(coord._command_frequency())
    i = iss(hass)
    return coord._freq_mode() == "observe" and len(hass.services.calls) == before and any("freq_watchdog" in k for k in i)


K("bde2106c9d", "diverging frequency drops to observe, no more writes, repair raised", _freq)


def _solve_clears():
    hass, entry, coord = seed("dhw")
    issues.set_issue(hass, "solve_failures", True, persistent=True, entry_id=entry.entry_id,
                     placeholders={"count": "3", "last_success": "x"})
    had = any("solve_failures" in k for k in iss(hass))
    run(coord._update_current_state())
    run(coord._async_update_data())
    return had and coord._optimization_result is not None and not any("solve_failures" in k for k in iss(hass))


K("fa2149e32e", "next successful optimization clears the notice", _solve_clears)


def _floor_silent():
    p = [{"input": c.CONF_FLOOR_RETURN_TEMP_ENTITY, "entity_id": "sensor.fr"}]
    a = notifier.floor_return_silence(p, NOW - timedelta(minutes=59), NOW)[1]
    b = notifier.floor_return_silence(p, NOW - timedelta(minutes=61), NOW)[1]
    return a is None and b == {"entity_id": "sensor.fr", "minutes": "60"}


K("8c2011a04a", "raised after over 60 minutes unusable, naming entity and minutes", _floor_silent)


def _verdict(cause="unshown", limits=(None, None), peak=55.0):
    return running_cycle.judge(peak=peak, target=60.0, why=None, cause=cause, unhonoured=False, probe=True, pending=False,
                               attempt_peak=None, margin_k=1.0, limits_c=limits)


def _mark(cause, **kw):
    hass = FakeHass()
    legionella_notices.mark_unreachable(hass, "e", True, 55.0, 60.0, cause, None, **kw)
    (kw_,) = iss(hass).values()
    return kw_["translation_key"], kw_["translation_placeholders"]


K("04645cfa44", "unshown cycle short of target raises this notice with reached and target",
  lambda: _verdict().notice == "unshown" and _mark("unshown")[0] == "dhw_legionella_unreachable"
  and _mark("unshown")[1]["reached"] == "55.0" and _mark("unshown")[1]["target"] == "60" and _disinfect(False, 0, 55.0) is None)


def _due_in(stalled):
    g = NS(anchor=NOW - timedelta(days=30), _params=lambda: NS(dhw_legionella_interval_days=7.0), attempt_stalled=stalled,
           _has_probe=lambda: True)
    g._pending_attempt = lambda: NOW
    g._retry_hours = lambda: legionella.LegionellaGuard._retry_hours(g)
    return 7 * 24 - legionella.LegionellaGuard.hours_since(g)


K("421e449655", "unshown shortfall is due again about 24 h later, not at once",
  lambda: _verdict().stalled is False and abs(_due_in(_verdict().stalled) - 24) < 1e-6)
K("cf8c30adbb", "stalled cycle is due again after a whole interval",
  lambda: _verdict("stopped").notice == "stopped" and abs(_due_in(_verdict("stopped").stalled) - 168) < 1e-6)
K("cf8c30adbb.1", "max-outlet shortfall is due again after a whole interval",
  lambda: _verdict("stopped", (55.0, None)).notice == "max_outlet"
  and abs(_due_in(_verdict("stopped", (55.0, None)).stalled) - 168) < 1e-6)
K("e845d0401b", "store maximum below the target gives this notice with reached, target, maximum; not confirmed",
  lambda: _verdict("stopped", (None, 55.0)).notice == "store_max"
  and _mark("store_max", store_max_c=55.0)[0] == "dhw_legionella_unreachable_store_max"
  and _mark("store_max", store_max_c=55.0)[1]["store_max"] == "55" and _disinfect(False, 0, 55.0) is None)


def _start():
    hass = FakeHass({"sensor.hy": FakeState("7", unit="K")})
    params = NS(dhw_setpoint=50.0, dhw_tank_setpoint=50.0, dhw_max_temp=50.0, dhw_hard_max_temp=65.0, dhw_cycle_temp=None,
                dhw_min_temp=45.0, dhw_enabled=True)
    setpoint_check._dhw_start(hass, {"dhw_hysteresis_entity": "sensor.hy"}, params, "e")
    (kw,) = iss(hass).values()
    return kw["translation_placeholders"] == {"floor": "45.0", "start": "43.0", "target": "50.0", "hysteresis": "7.0"}


K("379ab77c11", "notice when the minimum is above target less the start hysteresis, naming all four", _start)


# ---------------- services ----------------
def call(hass, name, data, **kw):
    return run(hass.services.async_call(c.DOMAIN, name, dict(data), blocking=True, return_response=True))


def _boost(data):
    got = []

    async def press(coord, write, **k):
        await write
    hass, entry, coord = seed("dhw")
    with patched(boost, press=press):
        for d in data:
            call(hass, "set_boost", d)
    st = boost.held_for(coord)
    return st


def _boost_desc():
    d = _boost([{"channel": "dhw", "duration": 45}]).until["dhw"] - NOW
    e = _boost([{"channel": "dhw", "duration": 45}, {"channel": "dhw", "extend": 30}]).until["dhw"] - NOW
    n = _boost([{"channel": "dhw"}]).until["dhw"] - NOW
    return d == timedelta(minutes=45) and e == timedelta(minutes=75) and n == timedelta(hours=2) and boost.BOOST_HOURS == 2


K("8ba047ec89", "duration sets length, extend adds, neither gives two hours", _boost_desc)


def _refused(data):
    try:
        _boost([data])
    except Exception:
        return True
    return False


K("8f1c0fb7e3", "minutes from now, 15 to 480 accepted, outside refused",
  lambda: all(_boost([{"channel": "space", "duration": m}]).until["space"] - NOW == timedelta(minutes=m) for m in (15, 480))
  and _refused({"channel": "space", "duration": 14}) and _refused({"channel": "space", "duration": 481}))


def _block():
    st = _boost([{"channel": "space", "block": True}])
    blocks = st.block_in_force("space", NOW) and not st.active("space", NOW)
    return blocks and boost.unblocked(st, "space", NOW) == "idle" and boost.unblocked(st, None, NOW) == "dhw"


K("7b1ed6b134", "block holds the channel out of the duty instead of boosting", _block)

U5 = "02161ad49c"


def _rain(mm):
    p = tm.ThermalParameters.from_config({"rain_heat_loss_multiplier": 1.15})
    m = tm.ThermalModel(p)
    f = m.effective_heat_loss_coefficient
    return f(1.0, 0.0, mm) / f(1.0, 0.0, 0.0)


K(U5, "1.15: +15% from 2 mm/h, proportional below, none at 0.1 or less",
  lambda: abs(_rain(2) - 1.15) < 1e-9 and abs(_rain(5) - 1.15) < 1e-9 and abs(_rain(1) - 1.075) < 1e-9
  and abs(_rain(0.5) - 1.0375) < 1e-9 and _rain(0.1) == 1.0)

U6 = "d7877e581f"


def _frac_service(v):
    hass, entry, coord = seed("dhw")
    try:
        call(hass, "set_thermal_parameters", {"silent_mode_power_fraction": v})
    except Exception:
        return False
    return True


def _silent_cap(measured_kw, schedule):
    cfg = {schedule: "00:00-23:45", c.CONF_SILENT_MODE_FRACTION: 0.8, c.CONF_HEAT_PUMP_MAX_POWER: 5.0,
           c.CONF_POWER_ENTITY: "sensor.p", c.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.q"}
    states = {"sensor.p": FakeState(str(measured_kw), unit="kW", attributes={"unit_of_measurement": "kW"}),
              "switch.q": FakeState("on")}
    out = quiet_windows.compose_with_silent(None, cfg, states.get, NOW, 4, 0.25, 5.0)
    return float(out.caps[0])


K(U6, "0.6..1.0 accepted, lower refused", lambda: _frac_service(0.6) and _frac_service(1.0) and not _frac_service(0.55))
K(U6, "without a measured figure the silent schedule caps at the fraction",
  lambda: abs(_silent_cap(0.0, c.CONF_SILENT_MODE_WINDOWS) - 4.0) < 1e-9)
K(U6, "a measured ceiling takes the fraction's place inside a quiet (card) silent window",
  lambda: abs(_silent_cap(3.2, c.CONF_QUIET_SILENT_WINDOWS) - 3.2) < 1e-9)
K(U6, "a measured ceiling takes the fraction's place inside the pump's silent schedule window",
  lambda: abs(_silent_cap(4.5, c.CONF_SILENT_MODE_WINDOWS) - 4.5) < 1e-9)


def _late2():
    o = manual_plan.build_override(dhw_slots=None, space_slots=[], expires_at=NOW + timedelta(hours=30), now=NOW)
    hass, entry, coord = seed("dhw")
    r = call(hass, "apply_manual_plan", {"space_slots": [], "expires_at": (NOW + timedelta(hours=30)).isoformat()})
    text = json.dumps(r, default=str)
    return '"requested_expires_at": "%s"' % (NOW + timedelta(hours=30)).isoformat() in text \
        and '"expires_at": "%s"' % (NOW + timedelta(hours=20)).isoformat() in text


K("adaaa0ff69", "later time cut to now+20 h; response carries requested_expires_at", _late2)
