"""D6-s10 probes, unit 5: hybrid/learning/narrative states, repair notices, action descriptions."""
import asyncio, dataclasses, logging, sys
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS

import numpy as np
from probelib import check

sys.path.insert(0, "dev/audit/harnesses")
import r12_d6_coordinator_claims as H  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState, ha_setup_entry  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
import heatpump_optimizer as pkg  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    comfort_band, const as c, draw_range, fault_hold, hybrid_source as hs, issues, legionella_notices as ln,
    legionella, manual_plan, mixing_valve, narrative, payload, plan_breach, quiet_windows, running_cycle,
    services as svc, setpoint_check, setup_check, store as store_mod, thermal_model, whatif, coordinator as co,
    boost, away as away_mode, supply_hold, assistant,
)
logging.disable(logging.CRITICAL)
NOW = H.NOW


def issue(hass, issue_id):
    for _d, i, kw in getattr(hass, "issues", []) or []:
        if i == issue_id or i.startswith(issue_id):
            return kw
    return None


def tkey(hass, issue_id):
    kw = issue(hass, issue_id)
    return None if kw is None else kw.get("translation_key", issue_id)


class Frozen:
    def __enter__(self):
        self.z = dt_util.DEFAULT_TIME_ZONE
        dt_util.DEFAULT_TIME_ZONE = timezone.utc
        dt_util.freeze(NOW)

    def __exit__(self, *a):
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = self.z


# ---------------- hybrid source ----------------
HY = {c.CONF_HYBRID_SOURCE_ENABLED: True, c.CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY: "binary_sensor.season"}
P = "entity/sensor/hybrid_source/state_attributes/freeze_reason/state/"
ON = NS(ok=True, flag=True, stale=False)
STALE = NS(ok=False, flag=True, stale=True)


_REFUSAL = hs.refusal


def view(cfg=HY, reading=ON, interval=(1.0, 0.0), ref=None, **fl):
    hs.refusal = lambda _cfg: ref
    try:
        return _view(cfg, reading, interval, **fl)
    finally:
        hs.refusal = _REFUSAL


def _view(cfg, reading, interval, **fl):
    return hs.view_from_parts(cfg, flags=hs.HybridFlags(**fl), observed_state=hs.Observed(reading=reading, interval=interval),
                              thermal_params=None, result=None)


check(P + "delivering", "frozen 'delivering' iff source kWh>0 in the interval",
      lambda: view()["freeze_reason"] == "delivering" and view(interval=(0.0, 0.0))["freeze_reason"] is None)
check(P + "manual", "manual on freezes with reason manual", lambda: view(manual=True)["freeze_reason"] == "manual" and view()["freeze_reason"] != "manual")
check(P + "stale", "stale availability reading gives reason stale", lambda: view(reading=STALE)["freeze_reason"] == "stale")
check(P + "unreplayed", "available source with no replayed interval gives unreplayed",
      lambda: view(interval=None)["freeze_reason"] == "unreplayed" and view(interval=None, enabled=False)["freeze_reason"] is None)
def _ref_view(reading=ON, interval=(1.0, 0.0), **fl):
    """Unpatched refusal: this minimal config's own layout is one the mode refuses."""
    assert _REFUSAL(HY) is not None
    return _view(HY, reading, interval, **fl)


check(P + "refused_unmodelled", "refused layout with source on+available reads refused_unmodelled",
      lambda: _ref_view()["freeze_reason"] == "refused_unmodelled")
check(P + "refused_unmodelled", "refused_unmodelled only while the source is available (stale reading: not)",
      lambda: _ref_view(reading=STALE)["freeze_reason"] != "refused_unmodelled")
check(P + "refused_unmodelled", "refused_unmodelled only while switch on (manual on: not)",
      lambda: _ref_view(manual=True)["freeze_reason"] != "refused_unmodelled")


def _layout_refusal(layout):
    class Fake:
        @staticmethod
        def from_config(cfg):
            return NS(topology_layout=layout)
    orig = hs.ThermalParameters
    hs.ThermalParameters = Fake
    try:
        return hs.refusal(HY)
    finally:
        hs.ThermalParameters = orig


R = "entity/sensor/hybrid_source/state_attributes/refusal/state/"
check(R + "hybrid_direct_slab", "valve-upper/direct-slab layout refused as hybrid_direct_slab",
      lambda: _layout_refusal(c.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB) == "hybrid_direct_slab")
check(R + "hybrid_two_tank", "two_tank_4way layout refused as hybrid_two_tank",
      lambda: _layout_refusal(c.TOPOLOGY_TWO_TANK_4WAY) == "hybrid_two_tank")


# ---------------- learning reasons ----------------
MX = "entity/sensor/learning_model_status/state_attributes/pump_max_power_reason/state/"
PARAMS = NS(min_electrical_power=1.0, max_electrical_power=5.0)


def band(samples=(), *, age_days=0.0, echo=False):
    d = draw_range.DrawRange()
    for kw in samples:
        d.observe_ceiling(kw, 1e9)
    return draw_range.solve_band(d, PARAMS, NS(plan_writes_power=lambda: echo), 1e9 + age_days * 86400)


N = draw_range.CEILING_MIN_SAMPLES
check(MX + "plan_writes_power", "frequency-writing plan stays configured with this reason",
      lambda: (lambda b: b.reason == "plan_writes_power" and b.max_kw == 5.0)(band([3.0] * N, echo=True)))
check(MX + "awaiting_probe", "fewer than the minimum samples: configured, awaiting_probe",
      lambda: band([3.0] * (N - 1)).reason == "awaiting_probe" and band([3.0] * N).reason != "awaiting_probe")
check(MX + "lapsed", "samples older than the lapse: lapsed",
      lambda: band([3.0] * N, age_days=draw_range.CEILING_LAPSE_DAYS + 1).reason == "lapsed" and band([3.0] * N).reason != "lapsed")
check(MX + "contradicted", "samples well above their median: configured, contradicted",
      lambda: (lambda b: b.reason == "contradicted" and b.max_kw == 5.0)(band([3.0] * N + [4.9, 4.9, 4.9])))
check(MX + "not_below_configured", "measured top within tolerance: configured",
      lambda: (lambda b: b.reason == "not_below_configured" and b.max_kw == 5.0)(band([4.8] * N)))
check(MX + "measured_below_configured", "clearly lower top is used",
      lambda: (lambda b: b.reason == "measured_below_configured" and b.max_kw == 3.0)(band([3.0] * N)))
MN = "entity/sensor/learning_model_status/state_attributes/pump_min_power_reason/state/"


def bottom(floor, low, applies):
    d = NS(config=(1.0, 5.0), floor_kw=floor)
    orig = draw_range.floor_evidence
    draw_range.floor_evidence = lambda _d: (low, 3)
    try:
        return draw_range._bottom_fields(d, 1.0, 5.0, False, applies)
    finally:
        draw_range.floor_evidence = orig


check(MN + "awaiting", "no floor evidence: awaiting", lambda: bottom(None, None, True)["min_reason"] == "awaiting")
check(MN + "unexceeded", "evidence but no learned floor: unexceeded", lambda: bottom(None, 1.05, True)["min_reason"] == "unexceeded")
check(MN + "cycled", "learned floor, plan cycles: configured, cycled",
      lambda: (lambda r: r["min_reason"] == "cycled" and r["min_source"] == "configured")(bottom(2.0, 2.0, False)))
check(MN + "measured", "learned floor applied: measured",
      lambda: (lambda r: r["min_reason"] == "measured" and r["min_source"] == "metered")(bottom(2.0, 2.0, True)))


def _update_floor_needs_clear():
    d = draw_range.DrawRange()
    d.config, d.floor_kw = (1.0, 5.0), None
    orig = draw_range.floor_evidence
    out = []
    for low in (1.0 * (1 + draw_range.AGREE_TOLERANCE) * 0.99, 2.0):
        d.floor_kw = None
        draw_range.floor_evidence = lambda _d, low=low: (low, 99)
        try:
            draw_range.update_floor(d)
        finally:
            draw_range.floor_evidence = orig
        out.append(d.floor_kw)
    return out[0] is None and out[1] is not None


check(MN + "unexceeded", "floor learned only when low end clearly exceeds configured minimum", _update_floor_needs_clear)

# ---------------- narrative reasons ----------------
NS_ = "entity/sensor/plan_narrative/state/"


def _dhw_codes(in_window, ready):
    from heatpump_optimizer import optimizer as o
    return o.classify_dhw_steps(np.array([1.0]), np.array([in_window]), np.array([ready]), None, 1)[0]


check(NS_ + "dhw_window", "heating step inside a hot-water window is dhw_window",
      lambda: _dhw_codes(True, 0.0) == "dhw_window" and _dhw_codes(False, 0.0) != "dhw_window")
check(NS_ + "dhw_preheat", "heating step outside any window is dhw_preheat", lambda: _dhw_codes(False, 0.0) == "dhw_preheat" and _dhw_codes(True, 0.0) != "dhw_preheat")


def _room_floor(temp):
    from heatpump_optimizer import comfort_floor as cf
    return cf.mark_room_floor([payload.REASON_COMFORT_FLOOR], np.array([temp, temp]), np.array([20.0]), np.array([1.0]))[0]


check(NS_ + "room_floor", "floor step that only the room lift holds is room_floor", lambda: _room_floor(20.0) == "room_floor" and _room_floor(19.0) == "comfort_floor")


def _later():
    from heatpump_optimizer import slot_drivers as sd
    why = NS(floor={"zone": "x"}, steps=[0])
    return sd.mark_later_floor([payload.REASON_SCHEDULED] * 2, why) == ["later_floor", payload.REASON_SCHEDULED]


check(NS_ + "later_floor", "run steps owed to a later minimum are later_floor", _later)

# ---------------- comfort band ----------------
BASE = {"target_temperature": 21.0, "min_temperature": 17.0, "max_temperature": 23.0, "comfort_temp_day": 21.0,
        "comfort_temp_night": 19.0, "day_start_hour": 6, "day_end_hour": 22}
CB = "issues/comfort_band_contradiction_"
for name, over in (
    ("min_above_target", {"min_temperature": 22.0, "comfort_temp_day": 22.5, "comfort_temp_night": 22.0}),
    ("max_below_target", {"max_temperature": 20.0, "comfort_temp_day": 19.5}),
    ("night_above_day", {"comfort_temp_night": 22.0}),
    ("night_below_limit", {"comfort_temp_night": 16.0}),
    ("day_window_empty", {"day_start_hour": 22, "day_end_hour": 22}),
    ("day_outside_band", {"comfort_temp_day": 24.0}),
    ("night_outside_band", {"comfort_temp_night": 24.0, "comfort_temp_day": 24.0}),
):
    def _cb(name=name, over=over):
        hass = FakeHass()
        notices = setpoint_check.ConfigNotices("e")
        cfg = {**BASE, **over}

        def run(cfg):
            stub = NS(_ctx=NS(_config=cfg, _thermal_params=NS(mixing_valve_target=0.0, comfort_ceiling=23.0)),
                      _config_notices=notices, hass=hass)
            co.HeatPumpOptimizerCoordinator._audit_comfort_band(stub)
        found = comfort_band.violations({}, cfg)
        variants = {v.variant for v in found}
        if name not in variants:
            return False
        first = found[0].variant
        run(cfg)
        raised = tkey(hass, "comfort_band_contradiction")
        cnt = issue(hass, "comfort_band_contradiction")["translation_placeholders"]["count"]
        run(BASE)
        return raised == f"comfort_band_contradiction_{first}" and cnt == str(len(found)) and issue(hass, "comfort_band_contradiction") is None
    check(CB + name + "/D", "variant raised with count; clears on the next check after correction", _cb)

# ---------------- legionella ----------------
L = "issues/dhw_legionella_"


def _params(**kw):
    d = dict(dhw_legionella_temp=60.0, dhw_setpoint=52.0, dhw_legionella_interval_days=7.0, dhw_enabled=True, legionella_cycle_active=True)
    return NS(**{**d, **kw})


def _above():
    h = FakeHass()
    ln.ceiling(h, "e", _params(), None)
    a = issue(h, "dhw_legionella_above_setpoint")
    h2 = FakeHass()
    ln.ceiling(h2, "e", _params(legionella_cycle_active=False), None)
    h3 = FakeHass()
    ln.ceiling(h3, "e", _params(dhw_setpoint=60.0), None)
    return a is not None and issue(h2, "dhw_legionella_above_setpoint") is None and issue(h3, "dhw_legionella_above_setpoint") is None


check(L + "above_setpoint/D", "raised only when disinfection temp is above the charge limit and the cycle is on", _above)


def _off_step(step_to, write):
    h = FakeHass()
    orig, ot = ln.cycle_write, ln.replace
    ln.cycle_write = lambda *a: NS(written_c=write, above_c=step_to, below_c=write, step=5.0)
    ln.replace = lambda p, **kw: NS(dhw_hard_max_temp=70.0)
    try:
        ln.OffStepNotice(h, "e").check(_params(dhw_legionella_temp=58.0), {})
    finally:
        ln.cycle_write, ln.replace = orig, ot
    return issue(h, "dhw_legionella_off_step")


check(L + "off_step/D", "raised when the on-step write is too far below the target, with below/above values",
      lambda: _off_step(60.0, 55.0)["translation_placeholders"]["above"] == "60" and _off_step(60.0, 57.5) is None)


def _retry(probe, stalled=False):
    g = NS(_params=lambda: _params(), _has_probe=lambda: probe, attempt_stalled=stalled)
    return legionella.LegionellaGuard._retry_hours(g)


check(L + "off_step/D", "uncredited attempt retried about a day later with a tank sensor, a whole interval without",
      lambda: 12 <= _retry(True) <= 36 and _retry(False) == 7 * 24)


def _overdue_never():
    h = FakeHass()
    g = NS(hass=h, entry_id="e")
    legionella.LegionellaGuard._interval_notice(g, "dhw_legionella_overdue", "days", 9, _params(), "dhw_legionella_overdue_never")
    a = tkey(h, "dhw_legionella_overdue")
    legionella.LegionellaGuard._interval_notice(g, "dhw_legionella_overdue", "days", None, _params(), None)
    return a == "dhw_legionella_overdue_never" and issue(h, "dhw_legionella_overdue") is None


check(L + "overdue_never/D", "notice raised with day count and clears when confirmed", _overdue_never)


def _judge(why, cause, probe=True, unhonoured=False, peak=50.0):
    return running_cycle.judge(peak=peak, target=60.0, why=why, cause=cause, unhonoured=unhonoured, probe=probe, pending=False,
                               attempt_peak=None, margin_k=1.0)


check(L + "unreachable_moved/D", "cycle ended by cut-off or plan moving on says 'moved' and confirms nothing",
      lambda: _judge("cut_off", None).notice == "moved" and _judge("fault", "moved").notice == "moved")
check(L + "unreachable_moved/D", "the moved-on cycle is tried again (no whole-interval stall)",
      lambda: not _judge("cut_off", None).stalled and not _judge("fault", "moved").stalled)
check(L + "unreachable_programme_off/D", "pump switch reverting to off gives programme_off, retried within a day",
      lambda: (lambda cyc: (cyc.note_programme(True), cyc.note_programme(False),
                            cyc.cause(None, False, NOW) == "programme_off" and not _judge(None, "programme_off").stalled)[-1])(
          running_cycle.RunningCycle(NOW, NOW)))


def _unverified():
    h = FakeHass()
    v = _judge(None, "unshown", probe=False)
    ln.unverified(h, "e", 60.0)
    return v.notice == "unverified" and v.stamp and issue(h, "dhw_legionella_unverified") is not None


check(L + "unverified/D", "no tank sensor: attempt stamped (countdown reset), unverified notice", _unverified)

# ---------------- set-point notices ----------------


class Grid:
    def __init__(self, hi):
        self.high_c = hi

    def on_step(self, v, rounding):
        return v

    def bounded(self, v, rounding, hi):
        return min(v, self.high_c, hi)


def _dhwmax(top, enabled=True):
    h = FakeHass()
    p = NS(dhw_disinfection_temp=60.0, dhw_min_temp=45.0, dhw_enabled=enabled)
    setpoint_check._dhw_maximum(h, p, "number.sp", Grid(top), "e")
    return issue(h, "dhw_setpoint_maximum_too_low")


check("issues/dhw_setpoint_maximum_too_low/D", "raised when entity max is below the needed temperature, clears when reachable",
      lambda: _dhwmax(55.0)["translation_placeholders"] == {"entity": "number.sp", "maximum": "55", "target": "60"} and _dhwmax(60.0) is None)


def _fix_writes():
    from heatpump_optimizer import repairs
    got = []

    async def w(hass, e, v):
        got.append((e, v))
    orig = repairs.write_setpoint
    repairs.write_setpoint = w
    try:
        f = repairs.DhwSetpointRepairFlow()
        f.hass, f.data = FakeHass(), {"entity_id": "number.sp", "target": 60.0, "value": 60.0}
        f.async_create_entry = lambda **k: {}
        asyncio.run(f.async_step_confirm({}))
    finally:
        repairs.write_setpoint = orig
    return got == [("number.sp", 60.0)]


check("issues/dhw_setpoint_below_disinfection/fix_flow/step/confirm/D", "submitting writes the target to the entity", _fix_writes)


def _below_dis():
    h = FakeHass({"number.sp": FakeState("50", attributes={"min": 30, "max": 55, "step": 5, "unit_of_measurement": "°C"})})
    p = NS(dhw_disinfection_temp=60.0, dhw_min_temp=45.0, dhw_enabled=True, dhw_hard_max_temp=70.0)
    setpoint_check._dhw(h, {c.CONF_DHW_SETPOINT_ENTITY: "number.sp"}, p, None, "e")
    kw = issue(h, "dhw_setpoint_below_disinfection")
    return kw is not None and kw["data"]["value"] == 55.0


check("issues/dhw_setpoint_below_disinfection/fix_flow/step/confirm/D", "the written value is held within the entity maximum and step", _below_dis)


def _space(state):
    h = FakeHass({"number.s": FakeState(state, attributes={"unit_of_measurement": "°C"})} if state else {})
    setpoint_check._space(h, {c.CONF_SPACE_SETPOINT_ENTITY: "number.s"}, "e")
    return issue(h, "space_setpoint_unreadable")


check("issues/space_setpoint_unreadable/D", "raised for missing/unavailable entity, cleared once it reports a temperature",
      lambda: _space(None) is not None and _space("unavailable") is not None and _space("35") is None)

# ---------------- simple coordinator notices ----------------


def _fee(cur, rate):
    from heatpump_optimizer import coordinator as cm
    h = FakeHass()
    o1, o2 = cm.grid_fee_max_abs_component, cm.grid_fee_min_component
    cm.grid_fee_max_abs_component = lambda s, e: (rate, "rules")
    cm.grid_fee_min_component = lambda s, e: (0.0, "rules")
    try:
        cm.HeatPumpOptimizerCoordinator._audit_grid_fee(
            NS(currency=cur, _config_notices=setpoint_check.ConfigNotices("e"), hass=h), None, None)
    finally:
        cm.grid_fee_max_abs_component, cm.grid_fee_min_component = o1, o2
    return issue(h, "grid_fee_magnitude")


check("issues/grid_fee_magnitude/D", "25 SEK/kWh raises, 0.25 does not", lambda: _fee("SEK", 25.0) is not None and _fee("SEK", 0.25) is None)
check("issues/grid_fee_magnitude/D", "tens of units are normal in HUF and JPY (30 not flagged)", lambda: _fee("HUF", 30.0) is None and _fee("JPY", 20.0) is None)


def _lower(two, sensor):
    h = FakeHass()
    co.HeatPumpOptimizerCoordinator._audit_lower_floor_sensor(
        NS(_ctx=NS(_thermal_params=NS(two_floors=two), _config=NS(lower_floor_temp_entity=sensor)),
           _config_notices=setpoint_check.ConfigNotices("e"), hass=h))
    return issue(h, "lower_floor_modelled")


check("issues/lower_floor_modelled/D", "raised only for two-zone without a lower thermometer",
      lambda: _lower(True, None) is not None and _lower(True, "sensor.l") is None and _lower(False, None) is None)


def _valve(t):
    h = FakeHass()
    mixing_valve.audit_target(setpoint_check.ConfigNotices("e"), h, NS(mixing_valve_target=t, comfort_ceiling=23.0))
    return issue(h, "valve_target_above_comfort")


check("issues/valve_target_above_comfort/D", "raised only above the comfort ceiling; 0 is silent",
      lambda: _valve(35.0) is not None and _valve(23.0) is None and _valve(0.0) is None)
check("issues/valve_target_above_comfort/D", "target 0 means the top of the comfort band",
      lambda: thermal_model.ThermalParameters.from_config({"mixing_valve_target": 0, "max_temperature": 23.0}).comfort_ceiling == 23.0)


def _currency(feed, conf, unit):
    h = FakeHass({"sensor.p": FakeState("1.0", attributes={"unit_of_measurement": unit})})
    h.config.currency = conf
    co._audit_price_units(h, {c.CONF_PRICE_ENTITY: "sensor.p", "price_source": "entity"}, "e")
    return h


check("issues/price_currency_mismatch/D", "mismatch raises with feed/configured; match clears",
      lambda: issue(_currency(None, "SEK", "EUR/kWh"), "price_currency")["translation_placeholders"]["feed"] == "EUR"
      and issue(_currency(None, "EUR", "EUR/kWh"), "price_currency") is None)


def _unit_unrec():
    h = _currency(None, "SEK", "bananas")
    from heatpump_optimizer.inputs import normalize_price_per_kwh as n
    return tkey(h, "price_unit_price") == "price_unit_unrecognised" and n(7.0, "bananas") is None and all(
        n(1.0, u) is not None for u in ("SEK/kWh", "öre/kWh", "EUR/MWh", "c/kWh", "EUR/Wh"))


check("issues/price_unit_unrecognised/D", "unknown unit raises; currency or hundredth per kWh/MWh/Wh parse", _unit_unrec)


def _emitter():
    from heatpump_optimizer import emitters
    got = emitters.unknown_kinds({c.CONF_ZONE_EMITTERS: {"house": [{"kind": "fancy"}]}})
    return "fancy" in got


check("issues/emitter_kind_unknown/D", "an unknown emitter kind is detected", _emitter)


# ---------------- fault hold ----------------
PF = "issues/pump_fault_hold/D"


def _stamped(mins):
    s = FakeState("on")
    s.last_changed = NOW - timedelta(minutes=mins)
    return s


def _fault(on_min):
    h = FakeHass({"binary_sensor.f": _stamped(on_min)})
    ent = FakeEntry(entry_id="f%d" % on_min)
    res = fault_hold.holding(ent, h, {c.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.f"}, off=False, now=NOW)
    return h, ent, res


def _fault_raise():
    h, ent, res = _fault(60)
    kw = issue(h, "pump_fault_hold")
    h.states.set("binary_sensor.f", FakeState("off"))
    fault_hold.holding(ent, h, {c.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.f"}, off=False, now=NOW)
    return res and kw is not None and issue(h, "pump_fault_hold") is None


check(PF, "long fault raises notice, clearing the fault removes it", _fault_raise)


def _gate():
    h, ent, _ = _fault(61)
    inp = NS(hass=h, config={c.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.f"}, mode="auto", entry_released=False)
    held = NS(supply_held=False)
    return fault_hold.gate(ent, held, inp, False) is None and fault_hold.gate(ent, held, inp, True) is True


check(PF, "does not switch the pump off while holding; an ON passes", _gate)

# ---------------- cooling ----------------
for tk, mode in (("cool", "cool"), ("cooldhw", "cooldhw")):
    def _cool(mode=mode, tk=tk, no_circuit=False):
        from heatpump_optimizer import pump_mode
        cap = next(cp for cp in (pump_mode.capability(s) for s in ("cooling", "cool", "cooling_dhw", "cool_dhw", "Cooling + DHW", "cooling_and_dhw")) if cp.cooling and cp.text_key == tk)
        h = FakeHass()
        orig = supply_hold.cooling_mode
        supply_hold.cooling_mode = lambda inp, s: cap
        held = NS(cooling_asked=False, return_unheld=False, cooling_returned=None)
        inp = NS(hass=h, config={}, entry_id="e")
        try:
            supply_hold.note_cooling(held, inp, None, asks_heat=True)
            k = tkey(h, "pump_mode_cooling")
            supply_hold.cooling_mode = lambda inp, s: None
            supply_hold.note_cooling(held, inp, None)
        finally:
            supply_hold.cooling_mode = orig
        return k == f"pump_mode_cooling_{tk}" and issue(h, "pump_mode_cooling") is None
    check(f"issues/pump_mode_cooling_{tk}/D", "raised when asked for heat while cooling; clears when mode leaves cooling", _cool)


def _return(states_key, interval_min):
    from heatpump_optimizer import pump_mode
    opts = ["cooling", "cooling_dhw", "heating", "heating_dhw", "Cooling", "Heating", "Cooling and hot water", "Heating and hot water"]
    h = FakeHass({"select.m": FakeState(states_key, attributes={"options": opts})})
    writes = []

    async def wm(hass, ent, key):
        writes.append(key)
        return True

    async def guarded(hass, entry, row, fn):
        return await fn()
    o = (pump_mode.write_mode, supply_hold.off_restore.guarded, supply_hold.fault_hold.consult)
    pump_mode.write_mode, supply_hold.off_restore.guarded, supply_hold.fault_hold.consult = wm, guarded, lambda *a: False
    held = NS(cooling_asked=False, return_unheld=False, cooling_returned=None)
    inp = NS(hass=h, config={c.CONF_HEAT_PUMP_MODE_ENTITY: "select.m", c.CONF_NO_COOLING_CIRCUIT: True}, entry_id="e", mode="auto", entry_released=False)
    try:
        for i in range(3):
            asyncio.run(supply_hold.return_heating(None, held, inp, NOW + timedelta(minutes=interval_min * i)))
        k = tkey(h, "pump_mode_cooling_kept")
    finally:
        pump_mode.write_mode, supply_hold.off_restore.guarded, supply_hold.fault_hold.consult = o
    return writes, k


for tk, st in (("cool", "cooling"), ("cooldhw", "cooling_dhw")):
    u = f"issues/pump_mode_cooling_kept_{tk}/D"
    check(u, "heating mode written, notice raised while still cooling", lambda st=st, tk=tk: (lambda w, k: bool(w) and k == f"pump_mode_cooling_kept_{tk}")(*_return(st, 30)))
    check(u, "written again at each planning cycle (default interval)", lambda st=st: len(_return(st, c.DEFAULT_OPTIMIZATION_INTERVAL)[0]) == 3)
    check(u, "re-write no sooner than 5 minutes", lambda st=st: len(_return(st, 2)[0]) == 1 and len(_return(st, 5)[0]) == 3)

# ---------------- store versions ----------------


def _store_ver(key, newer):
    h = FakeHass()
    s = object.__new__(store_mod.QuarantiningStore)
    s._store_key, s._issue_hass, s._major, s.hass = "heatpump_optimizer_e_x" + key, h, 2, h
    s.key = s._store_key
    old = 3 if newer else 1
    try:
        asyncio.run(s._async_migrate_func(old, 1, {}))
    except NotImplementedError:
        pass
    return h, s


def _sv():
    h, s = _store_ver("a", False)
    kw = issue(h, "store_version")
    return kw is not None and kw["translation_placeholders"]["stored"] == "1" and kw["translation_placeholders"]["reads"] == "2"


check("issues/store_version/D", "a version with no migration raises with stored/reads", _sv)


def _sv_newer():
    h, s = _store_ver("b", True)
    return s._store_key in store_mod._NEWER_ON_DISK


check("issues/store_version_newer/D", "newer-version data is latched so nothing is saved over it", _sv_newer)
check("issues/store_version/D", "newer-version data is latched so nothing is saved over it", _sv_newer)

# ---------------- quiet silent ----------------


def _quiet(ent, spec="22:00-06:00"):
    return quiet_windows.silent_unenforceable({c.CONF_QUIET_SILENT_WINDOWS: spec, c.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: ent}, lambda e: None)


check("issues/quiet_silent_not_enforced/D", "raised with a non-switch control, not with a switch or without silent rows",
      lambda: _quiet("number.x") and _quiet(None) and not _quiet("switch.x") and not _quiet("number.x", ""))

# ---------------- plan breaches ----------------


def _breach(kind, cause, short):
    h = FakeHass()
    data = {"mode": "auto", "predictive_info": {plan_breach._FIGURE[kind]: short, plan_breach._CAUSES[kind]: [cause]}}
    issues.note_plan_breaches(h, NS(entry_id="e", title="T"), data)
    i = plan_breach.ISSUES[kind] + "_e"
    k = tkey(h, i)
    issues.note_plan_breaches(h, NS(entry_id="e", title="T"), {"mode": "auto", "predictive_info": {}})
    return k, issue(h, i)


def _held(cap_reason):
    lim = plan_breach.Limits(np.array([1.0]), None if cap_reason is None else np.array([cap_reason], dtype=object), None, 5.0, None)
    return plan_breach._held_by(0, 1.0, lim)


for kind, stem in (("space", "plan_below_comfort_floor"), ("dhw", "plan_below_hot_water_floor")):
    for cause in ("idle_fuse", "idle_silent_mode", "idle_capacity", "quiet_off", "pump_mode"):
        check(f"issues/{stem}_{cause}/D", "single cause picks this text (>0.5 K); clears on recovery",
              lambda kind=kind, cause=cause, stem=stem: _breach(kind, cause, 1.0) == (f"{stem}_{cause}", None) and _breach(kind, cause, 0.4)[0] is None)
check("issues/plan_below_comfort_floor_idle_silent_mode/D", "silent-window and night-schedule caps carry idle_silent_mode",
      lambda: _held(payload.REASON_IDLE_SILENT_MODE) == "idle_silent_mode")
check("issues/plan_below_comfort_floor_quiet_off/D", "an Off window is the cause",
      lambda: plan_breach._held_by(0, 0.0, plan_breach.Limits(None, None, np.array([True]), 5.0, None)) == "quiet_off")
check("issues/plan_below_comfort_floor_pump_mode/D", "a mode block is the cause",
      lambda: plan_breach._binding(np.array([1.0]), np.array([0.0]), True, plan_breach.Limits(None, None, None, 5.0, None)) == ["pump_mode"])

# ---------------- scenario, combi ----------------
check("issues/scenario_external_offer/fix_flow/step/confirm/D", "offer raised by ha-nuclear-whatif domain",
      lambda: __import__("heatpump_optimizer.scenario_offer", fromlist=["x"]).EXTERNAL_INTEGRATION_DOMAIN == "ha-nuclear-whatif".replace("ha-", "").replace("-", "_"), kind="value")


def _combi_save():
    from heatpump_optimizer import repairs
    calls, cleared = [], []

    async def save(h, e, d):
        calls.append(d)
    o = (repairs._save_and_reload, repairs.clear_issue, repairs.scenario_offer.target_hpo_entry)
    repairs._save_and_reload = save
    repairs.clear_issue = lambda *a: cleared.append(a[1])
    repairs.scenario_offer.target_hpo_entry = lambda h, d: NS(entry_id="e")
    try:
        f = repairs.CombiStoreRepairFlow()
        f.hass, f.data = FakeHass(), {}
        f.async_create_entry = lambda **k: {}
        asyncio.run(f.async_step_confirm({c.CONF_COMBI_STORE: c.COMBI_STORE_LAYERED}))
    finally:
        repairs._save_and_reload, repairs.clear_issue, repairs.scenario_offer.target_hpo_entry = o
    return bool(calls) and len(cleared) == 1


check("issues/combi_store_layered/fix_flow/step/confirm/D", "answering saves (with reload) and clears the notice", _combi_save)
check("issues/combi_store_layered/fix_flow/step/confirm/D", "until answered the store is planned as layered",
      lambda: _combi_lower())


def _combi_lower():
    base = {c.CONF_DHW_TANK_VOLUME: 200.0, c.CONF_BUFFER_TANK_VOLUME: 500.0, c.CONF_DHW_SETPOINT: 55.0, c.CONF_MIXING_VALVE_MODE: c.VALVE_MODE_SMART_WRITE if hasattr(c, "VALVE_MODE_SMART_WRITE") else "smart_write"}
    f = lambda v: thermal_model.ThermalParameters.from_config({**base, c.CONF_COMBI_STORE: v})
    u, l, q = f(c.COMBI_STORE_UNIFORM), f(c.COMBI_STORE_LAYERED), f(c.COMBI_STORE_UNASKED)
    return q == l and l != u and l.one_store


# ---------------- set-up check ----------------
SC = "issues/setup_check_"


def _ev(**kw):
    d = dict(c={}, entity={})
    return setup_check.Evidence(**{**d, **kw})


N40 = 40


def _arr(v):
    return np.full(N40, float(v))


def _building(scale, answered=True):
    return next(setup_check.building(_ev(loss_scale=scale, loss_answered=answered))).state


check(SC + "building/D", "learned loss at the learner's limit asks; mid-range fits; typed heat loss is not judged",
      lambda: _building(c.HOUSE_HEAT_LOSS_SCALE_MIN) == "question" and _building(1.0) == "fits" and _building(c.HOUSE_HEAT_LOSS_SCALE_MIN, False) == "unchecked")


def _hw(role, jump):
    hw = np.array(([0] * 4 + [1] * 4) * 6, dtype=float)
    x = 30.0 + jump * hw
    e = _ev(c={role: x, "hot_water": np.full(len(hw), 50.0)}, entity={role: "s", "hot_water": "t"}, hot_water=hw, dhw=True,
            apart_supply=True, apart_return=True)
    return next(v for v in setup_check.hot_water_answer(e) if v.roles == (role,)).state


check(SC + "hot_water_answer/D", "pump sensor that does not move is asked; a loop behind a tank that moves is asked",
      lambda: _hw("pump_supply", 0) == "question" and _hw("pump_supply", 10) == "fits" and _hw("loop_return", 10) == "question" and _hw("loop_return", 0) == "fits")


def _loop(over, floor=True):
    return next(setup_check.loop_level(_ev(c={"loop_return": _arr(20 + over), "indoor": _arr(20)}, entity={}, floor_loop=floor))).state


check(SC + "loop_level/D", "floor loop far over room asks", lambda: _loop(setup_check.SLAB_SEED_MAX_ABOVE_ROOM_K + 2) == "question" and _loop(3) == "fits")


def _order(d):
    e = _ev(c={"pump_supply": _arr(35 + d), "pump_return": _arr(35), "indoor": _arr(20)}, entity={}, kw=_arr(2.0), cooling=_arr(0.0))
    return next(setup_check.order(e)).state


check(SC + "order/D", "supply cooler than return while heating asks", lambda: _order(-3) == "question" and _order(3) == "fits")


def _power(kw):
    return next(setup_check.power(_ev(kw=_arr(kw), max_kw=5.0, heater_unseen=False))).state


check(SC + "power/D", "draw clearly over entered max asks", lambda: _power(7) == "question" and _power(5) == "fits")


def _same_sensor():
    e = _ev(entity={"buffer": "s.a", "hot_water": "s.a"})
    return [v.state for v in setup_check.same_sensor(e)] == ["question"] and \
        [v.state for v in setup_check.same_sensor(_ev(entity={"buffer": "s.a", "hot_water": "s.a"}, one_tank=True))] == ["unchecked"]


check(SC + "same_sensor/D", "one sensor in two places holding different water asks", _same_sensor)


def _same_water(d):
    e = _ev(c={"loop_return": _arr(35), "pump_return": _arr(35 + d), "indoor": _arr(20)}, entity={"loop_return": "a", "pump_return": "b"},
            kw=_arr(2.0), cooling=_arr(0.0), apart_return=True)
    return next(setup_check.same_water(e)).state


check(SC + "same_water/D", "two sensors staying together across a tank ask", lambda: _same_water(0.3) == "question" and _same_water(5) == "fits")


def _tank(t):
    return next(setup_check.tank_level(_ev(c={"hot_water": _arr(t)}, entity={}, hot_water_min_c=45.0, tank_kept=np.ones(N40, bool)))).state


check(SC + "tank_level/D", "tank far under the minimum in asked hours asks", lambda: _tank(25) == "question" and _tank(44) == "fits")


def _outlet(entered):
    hw = np.array(([0] * 4 + [1] * 4) * 6 + [0], dtype=float)
    n = len(hw)
    e = _ev(c={"hot_water": np.full(n, 45.0), "pump_supply": np.full(n, 50.0)}, entity={}, hot_water=hw, dhw=True,
            set_point=np.full(n, 55.0), max_outlet_c=entered)
    return next(setup_check.outlet_limit(e)).state


check(SC + "outlet_limit/D", "runs ending under set-point at the same water temperature ask, unless already entered",
      lambda: _outlet(None) == "question" and _outlet(50.0) == "fits")

# ---------------- services ----------------


def svc_run(service, data, preset="minimal", over=None):
    r = H.inspect_or_call_services(service, data, preset, over)
    return r


def schema(name):
    hass = FakeHass()
    svc.async_register_services(hass)
    return hass.services._schemas[(c.DOMAIN, name)]


def valid(name, data):
    try:
        schema(name)(data)
        return True
    except Exception:
        return False


def handler_admin():
    hass = FakeHass()
    seen = []
    o = svc.async_register_admin_service
    svc.async_register_admin_service = lambda h, d, s, *a, **k: (seen.append(s), h.services.async_register(d, s, *a, **k))
    try:
        svc.async_register_services(hass)
    finally:
        svc.async_register_admin_service = o
    return set(seen)


S = "services/"
for name, unit in (("apply_schedule", "apply_schedule"), ("apply_topology", "apply_topology"), ("assign_entity", "assign_entity"),
                   ("debug_collect", "debug_collect"), ("export_tuning_brief", "export_tuning_brief"), ("factory_reset", "factory_reset"),
                   ("reset_heat_loss_learners", "reset_heat_loss_learners"), ("restore_learned_snapshot", "restore_learned_snapshot"),
                   ("suggest_settings", "suggest_settings")):
    check(S + unit + "/D", "only an administrator can run it", lambda name=name: name in handler_admin())

BOOL = S + "set_boost/extend/D"
check(BOOL, "15 to 480 minutes accepted bounds", lambda: boost.BOOST_MIN == timedelta(minutes=15) and boost.BOOST_MAX == timedelta(minutes=480)
      and boost.length_refused(timedelta(minutes=14)) and boost.length_refused(timedelta(minutes=481)) and not boost.length_refused(timedelta(minutes=480)), kind="value")


def _extend(active_first):
    st = boost.BoostState()
    t = NOW
    if active_first:
        st.set("dhw", True, t, duration=timedelta(minutes=60))
    st.extend("dhw", t + timedelta(minutes=10), timedelta(minutes=30))
    return st


def _ext_check():
    a, b = _extend(True), _extend(False)
    return a.started("dhw") == NOW and a.until["dhw"] == NOW + timedelta(minutes=90) and b.until["dhw"] == NOW + timedelta(minutes=40)


check(BOOL, "extend keeps start; on a stopped channel it is a boost of that length", _ext_check)
check(BOOL, "not together with a duration", lambda: not valid("set_boost", {"channel": "dhw", "duration": 30, "extend": 30}))
check(S + "set_boost/channel/D", "dhw/space accepted; all needs block true",
      lambda: valid("set_boost", {"channel": "dhw"}) and valid("set_boost", {"channel": "space"}) and
      svc_run("set_boost", {"channel": "all", "active": True}, "dhw")["translation_key"] == "boost_all_needs_block")


check(S + "run_optimization/D", "default horizon is 24 hours", lambda: _horizon() == 24, kind="value")


def _horizon():
    with Frozen():
        return H._seed_coordinator("minimal")[2]._opt_config.horizon_hours



def _run_fail():
    async def fake(coord):
        return "no_prices"
    o = svc.async_optimize_now
    svc.async_optimize_now = fake
    try:
        r = svc_run("run_optimization", {}, "minimal")
    finally:
        svc.async_optimize_now = o
    return r["status"] == "error" and r["translation_key"] == "run_optimization_no_prices"


check(S + "run_optimization/D", "a run that cannot happen raises an error", _run_fail)
def co_has(n):
    return co.ForecastArrays.has_min_prices(NS(price_known=[True] * n))


check(S + "run_optimization/D", "fewer than four price steps means no plan", lambda: not co_has(3) and co_has(4))

SA = S + "set_away/D"
check(SA, "at least one of active/return_time required", lambda: not valid("set_away", {}) and valid("set_away", {"active": True}) and valid("set_away", {"return_time": ""}))


def _away(calls):
    async def persist(*a):
        pass

    async def restored(*a):
        pass
    o = (away_mode.persist_override, boost.session_restored)
    away_mode.persist_override, boost.session_restored = persist, restored
    st = NS(_away_state=away_mode.AwayState(), async_request_refresh=None)
    try:
        with Frozen():
            for kw in calls:
                asyncio.run(co.HeatPumpOptimizerCoordinator.async_set_away(st, refresh=False, **kw))
    finally:
        away_mode.persist_override, boost.session_restored = o
    return st._away_state


T = (NOW + timedelta(days=2)).isoformat()
check(SA, "turning off clears the return time", lambda: _away([{"active": True, "return_time": T}, {"active": False}]).override_return_iso is None)
check(S + "set_away/return_time/D", "time set while off is stored without turning away on",
      lambda: (lambda s: s.override_return_iso is not None and not s.override_active)(_away([{"return_time": T}])))
check(S + "set_away/return_time/D", "empty clears; omitted keeps",
      lambda: _away([{"active": True, "return_time": T}, {"return_time": ""}]).override_return_iso is None
      and _away([{"active": True, "return_time": T}, {"active": True}]).override_return_iso is not None)

# set_thermal_parameters
TP = S + "set_thermal_parameters/"


def stp(data, preset="dhw", over=None):
    return svc_run("set_thermal_parameters", data, preset, over)


check(TP + "dhw_legionella_temperature/D", "55 to 70 accepted, outside refused",
      lambda: all(valid("set_thermal_parameters", {"dhw_legionella_temperature": v}) for v in (55, 70))
      and not any(valid("set_thermal_parameters", {"dhw_legionella_temperature": v}) for v in (54, 71)))
check(TP + "dhw_legionella_temperature/D", "70 is the cap on every hot-water cycle",
      lambda: thermal_model.ThermalParameters.from_config({"dhw_setpoint": 65, "dhw_legionella_temperature": 75}).dhw_hard_max_temp <= 70)
check(TP + "house_heat_loss_coefficient/D", "two-zone install refuses it",
      lambda: stp({"house_heat_loss_coefficient": 0.15}, "two_zone")["translation_key"] == "set_thermal_params_house_field_two_zone")
check(TP + "house_thermal_mass/D", "two-zone install refuses it",
      lambda: stp({"house_thermal_mass": 10}, "two_zone")["translation_key"] == "set_thermal_params_house_field_two_zone")


def _dhwmin(window_min):
    from heatpump_optimizer.dhw_schedule import parse_windows
    p = thermal_model.ThermalParameters.from_config({"dhw_min_temperature": window_min, "dhw_windows": "06:00-08:00", "dhw_tank_volume": 200})
    return p.dhw_min_temp == window_min


check(TP + "dhw_min_temperature/D", "value reaches the model as the window minimum", lambda: _dhwmin(47))
def _sched(v):
    p = thermal_model.ThermalParameters.from_config({"dhw_schedule_enabled": v, "dhw_windows": "06:00-08:00", "dhw_tank_volume": 200})
    return p.dhw_schedule_active


from heatpump_optimizer.dhw_schedule import parse_windows  # noqa: E402
check(TP + "dhw_windows/D", "frames may wrap midnight", lambda: len(parse_windows("22:00-02:00")) >= 1)
check(TP + "dhw_windows/D", "unparseable frames rejected by the action",
      lambda: stp({"dhw_windows": "garbage"})["translation_key"].startswith("windows_"))
check(TP + "dhw_windows/D", "empty derives from learned usage (accepted, no configured windows)", lambda: parse_windows("") == [])
check(TP + "quiet_off_windows/D", "off window overlapping a hot-water window is refused",
      lambda: stp({"quiet_off_windows": "07:00-07:30"})["translation_key"].startswith("quiet_windows_overlap"))
check(TP + "quiet_off_windows/D", "empty string accepted", lambda: stp({"quiet_off_windows": ""})["status"] == "ok")
check(TP + "quiet_silent_windows/D", "same grammar as hot water windows; empty removes", lambda: stp({"quiet_silent_windows": "22:00-06:00"})["status"] == "ok" and stp({"quiet_silent_windows": ""})["status"] == "ok")
check(TP + "wind_sensitivity_factor/D", "0.15 means 15% more loss per m/s",
      lambda: (lambda m: abs(m(1.0) / m(0.0) - 1.15) < 1e-9)(
          lambda w: _wind(w)))


def _wind(w):
    m = thermal_model.ThermalModel(thermal_model.ThermalParameters.from_config({"wind_sensitivity_factor": 0.15}))
    return m.effective_heat_loss_coefficient(1.0, w, 0.0)


def _buf():
    got = {}
    from heatpump_optimizer import thermal_learning as tl
    o = NS(_apply_buffer_rate=lambda r: got.__setitem__("r", r), buffer_cooling_samples=7)
    tl.ThermalLearning.reset_buffer(o, 5.0)
    return got["r"] == 5.0 and o.buffer_cooling_samples == 0


check(TP + "buffer_cooling_rate/D", "setting reseeds the learned rate and resets the sample count", _buf)
check(TP + "slab_heat_transfer/D", "radiator preset heat transfer per m2 is a fifth of floor slab",
      lambda: _slab_ratio(), kind="value")


def _slab_ratio():
    from heatpump_optimizer import emitters, presets
    return abs(presets._EMITTER_RADIATOR_TRANSFER_PER_M2 / emitters.SLAB_TRANSFER_PER_M2 - 0.2) < 1e-9


# simulate_plan
SP = S + "simulate_plan/"


def _sim_err():
    r = svc_run("simulate_plan", {}, "minimal")
    return r["status"] == "error" and r["translation_key"] == "simulate_plan_no_plan"


check(SP + "D", "no plan yet fails with an error", _sim_err)
check(SP + "D", "rate limited: repeat call returns previous answer",
      lambda: (lambda h: whatif.limited_answer(h, NOW)["a"] == 1)(whatif.WhatIfState(last_at=NOW, answer={"a": 1}))
      and whatif.limited_answer(whatif.WhatIfState(last_at=NOW - timedelta(seconds=60)), NOW) is None)


def _scratch(**ov):
    cfg = NS(comfort_temp_day=21.0, comfort_temp_night=19.0, day_start_hour=6, comfort_weight=5.0, min_temp=17.0, max_temp=23.0)
    p = NS(comfort_ceiling=23.0, dhw_min_temp=45.0, dhw_windows=["x"], dhw_weekly_windows=None, dhw_setpoint=55.0)
    return whatif.scratch_copies(cfg, p, ov) + (cfg, p)


for fld, val in (("comfort_temp_day", 22.0), ("comfort_temp_night", 18.0), ("day_start_hour", 7), ("comfort_weight", 9.0), ("min_temp", 16.0), ("max_temp", 25.0)):
    check(SP + fld + "/D", "override lands on the shadow copy only",
          lambda fld=fld, val=val: (lambda sc, sp, cfg, p: getattr(sc, fld) == val and getattr(cfg, fld) != val)(*_scratch(**{fld: val})))
check(SP + "dhw_min_temperature/D", "override reaches the shadow minimum", lambda: _scratch(dhw_min_temperature=40)[1].dhw_min_temp == 40)
check(SP + "dhw_windows/D", "empty simulates no configured windows", lambda: _scratch(dhw_windows="")[1].dhw_windows == [])


def _silent_bounds():
    return valid("simulate_plan", {"silent_mode_power_fraction": 0.6}) and valid("simulate_plan", {"silent_mode_power_fraction": 1.0}) \
        and not valid("simulate_plan", {"silent_mode_power_fraction": 0.59}) and not valid("simulate_plan", {"silent_mode_power_fraction": 1.01})


check(SP + "silent_mode_power_fraction/D", "0.6 to 1.0, lower refused", _silent_bounds)
check(S + "apply_schedule/silent_mode_power_fraction/D", "0.6 to 1.0, lower refused",
      lambda: valid("apply_schedule", {"silent_mode_power_fraction": 0.6}) and not valid("apply_schedule", {"silent_mode_power_fraction": 0.59}))


def _silent_measured():
    o = quiet_windows.measured_ceiling_kw
    out = []
    try:
        for measured in (None, 4.5):
            quiet_windows.measured_ceiling_kw = lambda *a, m=measured, **k: m
            out.append(quiet_windows.silent_cap_kw({"silent_mode_power_fraction": 0.7}, lambda e: None, 5.0))
    finally:
        quiet_windows.measured_ceiling_kw = o
    return abs(out[0] - 3.5) < 1e-9 and out[1] == 4.5


check(SP + "silent_mode_power_fraction/D", "a measured silent ceiling replaces the fraction", _silent_measured)
check(S + "apply_schedule/silent_mode_power_fraction/D", "a measured silent ceiling replaces the fraction", _silent_measured)
check(SP + "wood_type/D", "birch, pine, mixed accepted",
      lambda: all(valid("simulate_plan", {"wood_type": v}) for v in ("birch", "pine", "mixed")) and not valid("simulate_plan", {"wood_type": "oak"}))
check(SP + "wood_packing/D", "packed or loose accepted",
      lambda: all(valid("simulate_plan", {"wood_packing": v}) for v in ("packed", "loose")) and not valid("simulate_plan", {"wood_packing": "x"}))
check(SP + "wood_slots/D", "slots with start, end, volume accepted by the schema",
      lambda: valid("simulate_plan", {"wood_slots": [{"start": T, "end": T, "liters": 40}]}))

# apply_schedule


def aps(data, preset="dhw", over=None):
    return svc_run("apply_schedule", data, preset, over)


def _aps_dead():
    return aps({"dhw_min_temperature": 53})["translation_key"] == "apply_schedule_dhw_min_no_deadband" and aps({"dhw_min_temperature": 45})["status"] == "ok"


check(S + "apply_schedule/dhw_min_temperature/D", "minimum too near setpoint is rejected", _aps_dead)
check(S + "apply_schedule/dhw_windows/D", "empty string stores no windows",
      lambda: list(aps({"dhw_windows": ""})["response"]["updated"].values())[0]["dhw_windows"] == "")
check(S + "apply_schedule/D", "writes entry options",
      lambda: aps({"dhw_windows": "06:00-07:00"})["status"] == "ok")


def _silent_replace():
    u = svc._quiet_schedule_fields({"silent_mode_power_fraction": 1.0})
    return u.get("silent_mode_power_fraction") == 1.0 and "silent_mode_power_fraction" not in svc._quiet_schedule_fields({})


check(S + "apply_schedule/silent_mode_power_fraction/D", "1.0 replaces stored; omitted keeps", _silent_replace)

# apply_topology


def apt(data, preset="dhw"):
    return svc_run("apply_topology", data, preset)


check(S + "apply_topology/layout/D", "catalog keys accepted, others rejected",
      lambda: valid("apply_topology", {"layout": "two_tank_4way"}) and valid("apply_topology", {"layout": "valve_upper_direct_slab"}) and not valid("apply_topology", {"layout": "nope"}))
check(S + "apply_topology/D", "a layout this configuration cannot honor is rejected",
      lambda: apt({"layout": "two_tank_4way"})["translation_key"] == "apply_topology_unsupported")
check(S + "apply_topology/dhw/D", "true seeds a default volume when none stored",
      lambda: _apt_opts({"dhw": True}, "minimal").get(c.CONF_DHW_TANK_VOLUME) == c.DEFAULT_DHW_TANK_VOLUME)


def _apt_opts(data, preset):
    with Frozen():
        hass, entry, coord = H._seed_coordinator(preset)
        svc.async_register_services(hass)
        asyncio.run(hass.services.async_call(c.DOMAIN, "apply_topology", dict(data), blocking=True, return_response=True))
        return dict(entry.options)


check(S + "apply_topology/dhw/D", "omit leaves tank as is", lambda: c.CONF_DHW_ENABLED not in _apt_opts({"positions": {"heat_pump": [1, 2]}}, "dhw"))
check(S + "apply_topology/wood/D", "true/false written to the wood switch; omit leaves it",
      lambda: _apt_opts({"wood": True}, "dhw")[c.CONF_WOOD_FURNACE_ENABLED] is True and c.CONF_WOOD_FURNACE_ENABLED not in _apt_opts({"dhw": True}, "dhw"))
check(S + "apply_topology/positions/D", "positions stored as [x,y] floats", lambda: _apt_opts({"positions": {"heat_pump": [1, 2]}}, "dhw")[c.CONF_TOPOLOGY_POSITIONS] == {"heat_pump": [1.0, 2.0]})
check(S + "apply_topology/positions/D", "positions never affect the physics",
      lambda: thermal_model.ThermalParameters.from_config({}) == thermal_model.ThermalParameters.from_config({c.CONF_TOPOLOGY_POSITIONS: {"heat_pump": [1, 2]}}))
check(S + "apply_topology/pump_inlet/D", "buffer_bottom or joining_pipe; omit leaves",
      lambda: all(valid("apply_topology", {"pump_inlet": v}) for v in ("buffer_bottom", "joining_pipe")) and not valid("apply_topology", {"pump_inlet": "x"}))
check(S + "apply_topology/tank_coupling/D", "separate or joined; only for two_tank_4way",
      lambda: all(valid("apply_topology", {"tank_coupling": v}) for v in ("separate", "joined")) and apt({"tank_coupling": "joined"})["translation_key"] == "apply_topology_plumbing_layout")
check(S + "apply_topology/dhw_exchanger/D", "coil or jacket; only for a separate tank",
      lambda: all(valid("apply_topology", {"dhw_exchanger": v}) for v in ("coil", "jacket")) and apt({"dhw_exchanger": "coil"}, "minimal")["translation_key"] == "apply_topology_exchanger_tank")

# assign_entity


def ase(data, preset="minimal"):
    with Frozen():
        hass, entry, coord = H._seed_coordinator(preset, None, {"sensor.x": "20"})
        svc.async_register_services(hass)
        asyncio.run(hass.services.async_call(c.DOMAIN, "assign_entity", dict(data), blocking=True, return_response=True))
        return dict(entry.options)


check(S + "assign_entity/D", "assigns an optional sensor and clears it with empty",
      lambda: ase({"key": c.CONF_BUFFER_TANK_TEMP_ENTITY, "entity_id": "sensor.x"})[c.CONF_BUFFER_TANK_TEMP_ENTITY] == "sensor.x"
      and ase({"key": c.CONF_BUFFER_TANK_TEMP_ENTITY, "entity_id": ""})[c.CONF_BUFFER_TANK_TEMP_ENTITY] is None)
check(S + "assign_entity/manual_setpoint/D", "stored with the mixing-valve slot, ignored elsewhere",
      lambda: ase({"key": c.CONF_MIXING_VALVE_TARGET_ENTITY, "entity_id": "", "manual_setpoint": 21})[c.CONF_MIXING_VALVE_TARGET] == 21.0
      and c.CONF_MIXING_VALVE_TARGET not in ase({"key": c.CONF_BUFFER_TANK_TEMP_ENTITY, "entity_id": "sensor.x", "manual_setpoint": 21}))

# manual plan
AMP = S + "apply_manual_plan/"
check(AMP + "D", "window is 20 hours", lambda: c.MANUAL_PLAN_WINDOW_HOURS == 20, kind="value")


def _ov(**kw):
    return manual_plan.build_override(dhw_slots=kw.get("dhw"), space_slots=kw.get("space"), expires_at=NOW + timedelta(hours=20), now=NOW)


for ch, fld in (("space", "space_slots"), ("dhw", "dhw_slots")):
    check(AMP + fld + "/D", "empty list pins all steps off; omitted leaves automatic",
          lambda ch=ch: (lambda ts: set(_ov(**{ch: []}).channel_pins(ch, ts)) == {manual_plan.PIN_OFF} and _ov().channel_pins(ch, ts) is None)(
              [NOW + timedelta(minutes=15 * i) for i in range(4)]))
    check(AMP + fld + "/D", "ISO 8601 start/end objects accepted",
          lambda ch=ch: _ov(**{ch: [{"start": NOW.isoformat(), "end": (NOW + timedelta(hours=1)).isoformat()}]}) is not None)


def _judge_manual(room, floor, tank_low):
    o = manual_plan.build_override(dhw_slots=[], space_slots=[], expires_at=NOW + timedelta(hours=20), now=NOW)
    return o.judge_now(NOW, 0.25, [(room, floor)], tank_low)


check(AMP + "D", "comfort/boost: pins hold off unless a floor releases the step",
      lambda: (lambda a, b, d: a.space == manual_plan.PIN_OFF and a.dhw == manual_plan.PIN_OFF and b.space is None and d.dhw is None)(
          _judge_manual(21.0, 17.0, False), _judge_manual(16.0, 17.0, False), _judge_manual(21.0, 17.0, True)))
check(AMP + "D", "optimizer off reports no active override",
      lambda: _ov(space=[]).state_at(NOW, c.MODE_OFF) is None and _ov(space=[]).state_at(NOW, c.MODE_COMFORT)["active"])

# admin / other actions
check(S + "debug_collect/D", "start turns the collection option on",
      lambda: (lambda r: r[1][c.CONF_DEBUG_COLLECT] is True and r[0]["active"])(_dbg("start")))


def _dbg(action):
    from heatpump_optimizer import debugger
    hass, entry = FakeHass(), FakeEntry()
    hass.config_entries.entries.append(entry)
    o = debugger.collector_for
    debugger.collector_for = lambda c_: None
    entry.runtime_data = None
    try:
        r = debugger.async_command(hass, entry, action)
    finally:
        debugger.collector_for = o
    return r, dict(entry.options)


check(S + "debug_collect/D", "actions are start, stop, status", lambda: all(valid("debug_collect", {"action": a}) for a in ("start", "stop", "status")) and not valid("debug_collect", {"action": "x"}))
check(S + "suggest_settings/stage/D", "staged changes expire after five minutes", lambda: assistant.STAGING_TTL_SECONDS == 300, kind="value")
check(S + "suggest_settings/D", "staged changes held five minutes", lambda: assistant.STAGING_TTL_SECONDS == 300, kind="value")


def _reset_loss():
    from heatpump_optimizer import thermal_learning as tl
    return set(svc.HEAT_LOSS_LEARNERS) == {"house_heat_loss_scale", "lower_floor_loss_ratio"}


check(S + "reset_heat_loss_learners/D", "resets the house heat loss scale and lower floor ratio only", _reset_loss, kind="value")
check(S + "factory_reset/D", "scope is settings, learners or both", lambda: all(valid("factory_reset", {"entry_id": "e", "scope": v}) for v in ("settings", "learners", "both")), kind="drive")


def _fs_kept():
    keys = (c.CONF_INDOOR_TEMP_ENTITY, c.CONF_MAIN_FUSE_A, c.CONF_PRICE_SOURCE, c.CONF_MIXING_VALVE_MODE, c.CONF_SOLAR_FORECAST_SOURCE,
            c.CONF_ECL110_COMMAND_TOPIC, c.CONF_ZONE_EMITTERS, c.CONF_BUFFER_TANK_VOLUME, c.CONF_WOOD_FURNACE_ENABLED)
    data = {k: "x" for k in keys if k != c.CONF_WOOD_FURNACE_ENABLED}
    data[c.CONF_COMFORT_WEIGHT] = 7.0
    d, o = co.factory_settings(data, {}, two_zone=False, dhw=True, wood=True)
    m = {**d, **o}
    return all(m.get(k) == "x" for k in keys if k != c.CONF_WOOD_FURNACE_ENABLED) and m.get(c.CONF_WOOD_FURNACE_ENABLED) is True and c.CONF_COMFORT_WEIGHT not in m


check(S + "factory_reset/D", "assigned entities, price source, fuse and layout kept; tuned settings reset", _fs_kept)
check(S + "factory_reset/D", "billed peaks and operating mode are not among the voided learner keys",
      lambda: not any(k and ("peak" in x or "mode" in x) for _n, k in co._FACTORY_VOID if k for x in k), kind="value")


def _restore_none():
    async def no(self):
        return False
    o = co.HeatPumpOptimizerCoordinator.async_restore_learned_snapshot
    co.HeatPumpOptimizerCoordinator.async_restore_learned_snapshot = no
    try:
        r = svc_run("restore_learned_snapshot", {})
    finally:
        co.HeatPumpOptimizerCoordinator.async_restore_learned_snapshot = o
    return r["status"] == "error" and r["translation_key"] == "restore_learned_snapshot_no_snapshot"


check(S + "restore_learned_snapshot/D", "fails when no snapshot qualifies", _restore_none)
check(S + "diagnose_interval/D", "response and sensor report are offered",
      lambda: (lambda h: h.services.supports_response[(c.DOMAIN, "diagnose_interval")] is not None)(_reg()))


def _reg():
    h = FakeHass()
    svc.async_register_services(h)
    return h


check(S + "export_tuning_brief/D", "returns brief and prompt, writes nothing",
      lambda: _export())


def _export():
    with Frozen():
        hass, entry, coord = H._seed_coordinator("minimal")
        svc.async_register_services(hass)
        before = (dict(entry.data), dict(entry.options))
        r = asyncio.run(hass.services.async_call(c.DOMAIN, "export_tuning_brief", {}, blocking=True, return_response=True))
        return bool(r["brief"] and r["prompt"]) and before == (entry.data, entry.options)


check(SP + "wood_price_sek_m3/D", "price accepted as a number", lambda: valid("simulate_plan", {"wood_price_sek_m3": 900}))


def _stores():
    return thermal_model.ThermalParameters.from_config({"dhw_cooling_rate": 0.4, "dhw_tank_volume": 200}).dhw_cooling_rate == 0.4


check(TP + "dhw_cooling_rate/D", "setting overrides the tank cooling rate", _stores)


check(S + "apply_topology/layout/D", "omitted layout keeps the stored one", lambda: c.CONF_TOPOLOGY_LAYOUT not in _apt_opts({"dhw": True}, "dhw"))
check(S + "apply_schedule/D", "only an administrator can run it (apply_schedule writes options)", lambda: "apply_schedule" in handler_admin())


def _suggest_nowrite():
    with Frozen():
        hass, entry, coord = H._seed_coordinator("minimal")
        svc.async_register_services(hass)
        before = (dict(entry.data), dict(entry.options))
        answer = '{"format": "hpo-suggest/1", "items": []}'
        r = asyncio.run(hass.services.async_call(c.DOMAIN, "suggest_settings", {"answer": answer}, blocking=True, return_response=True))
        return "accepted" in r and before == (entry.data, entry.options)


check(S + "suggest_settings/D", "parses a reply without writing options", _suggest_nowrite)


def _sched_required():
    def active(v):
        return thermal_model.ThermalParameters.from_config({c.CONF_DHW_SCHEDULE_ENABLED: v, "dhw_windows": "06:00-08:00", "dhw_tank_volume": 200}).dhw_windows_active
    return active(True) is True and active(False) is False


check(TP + "dhw_schedule_enabled/D", "schedule binds the windows only when on; off leaves no window restriction", _sched_required)


def _slab_mass():
    from heatpump_optimizer import presets
    f = presets.derive(presets.BuildingPreset(lower_emitter=c.EMITTER_FLOOR))
    r = presets.derive(presets.BuildingPreset(lower_emitter=c.EMITTER_RADIATORS))
    return r["slab_thermal_mass"] < f["slab_thermal_mass"] / 5


check(TP + "slab_thermal_mass/D", "radiator circuit store is far smaller than a floor slab", _slab_mass)


def _pid(tau):
    p = thermal_model.ThermalParameters.from_config({"ecl110_pid_time_constant_hours": tau})
    m = thermal_model.ThermalModel(p)
    s = NS(ecl110_effective_displace=0.0, ecl110_displace_command=0.0)
    m.update_ecl110_displace_state(s, 10.0, 0.25)
    return s.ecl110_effective_displace


check(TP + "ecl110_pid_time_constant_hours/D", "lower time constant reacts faster", lambda: _pid(0.5) > _pid(4.0) > 0)
