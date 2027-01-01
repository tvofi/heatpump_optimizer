"""D6-s10 sentence probes, sheet s4: fi.json repair-notice sentences."""
import asyncio, importlib.util, json, logging, sys
from datetime import timedelta
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import probelib
from probelib import check

# b5's rigs are reused; the checks it registers on import are dropped again.
_n = len(probelib.CHECKS)
_s = importlib.util.spec_from_file_location("s4_b5", Path(__file__).with_name("b5.py"))
B = importlib.util.module_from_spec(_s); _s.loader.exec_module(B)
del probelib.CHECKS[_n:]

from harness import FakeEntry, FakeHass, FakeState
from homeassistant.helpers import storage as ha_storage
from custom_components.heatpump_optimizer import (  # noqa: F401
    const as _c2)
from heatpump_optimizer import (
    const as c, comfort_band, coordinator as co, freq_control, grid_fee, inputs, issues, mixing_valve, optimizer,
    payload, plan_breach, presets, price_model, pump_arbiter, quiet_windows, repairs, scenario_offer, scenario_savings,
    setpoint_check, setup_check, setup_history, setup_page, solve_record, store as store_mod, supply_hold, switch as sw,
    thermal_model as tm,
)
from heatpump_optimizer.entry_config import EntryConfig
logging.disable(logging.CRITICAL)
NOW = B.NOW
run = asyncio.run
T = json.load(open("custom_components/heatpump_optimizer/translations/fi.json", encoding="utf-8"))
OPT = T["options"]["step"]


class Obj:
    hass = None


def U(s):
    return "translations/fi.json#" + s


def page(step):
    d = dict(OPT[step].get("data", {}))
    for sec in OPT[step].get("sections", {}).values():
        d.update(sec.get("data", {}))
    return d


# ---------------- grid fee ----------------
def fee(rate, low=0.0, cur="SEK", notices=None, hass=None):
    h = hass or FakeHass()
    o = co.grid_fee_max_abs_component, co.grid_fee_min_component
    co.grid_fee_max_abs_component = lambda s, e: (rate, "rules")
    co.grid_fee_min_component = lambda s, e: (low, "entity")
    try:
        co.HeatPumpOptimizerCoordinator._audit_grid_fee(
            NS(currency=cur, _config_notices=notices or setpoint_check.ConfigNotices("e"), hass=h), None, None)
    finally:
        co.grid_fee_max_abs_component, co.grid_fee_min_component = o
    return h


check(U("0f7380e3f9"), "a fee 100x a plausible one (25 for 0.25 SEK/kWh) raises; the plausible one does not",
      lambda: B.issue(fee(25.0), "grid_fee_magnitude") is not None and B.issue(fee(0.25), "grid_fee_magnitude") is None)
check(U("146c333078"), "notice carries the rate, currency and source",
      lambda: B.issue(fee(25.0), "grid_fee_magnitude")["translation_placeholders"] == {"rate": "25.00", "source": "rules", "currency": "SEK"})
check(U("146c333078.1"), "sign notice carries the rate, currency and source",
      lambda: B.issue(fee(0.1, -0.4), "grid_fee_sign")["translation_placeholders"] == {"rate": "-0.40", "source": "entity", "currency": "SEK"})


def priced(rate):
    sched = grid_fee.GridFeeSchedule.from_config({"grid_fee_mode": "rules", "grid_fee_fixed": rate})
    me = NS(_grid_fee_schedule=lambda: sched, _audit_grid_fee=lambda *a: None, _ctx=NS(_config={}), hass=FakeHass())
    return [float(x) for x in co.HeatPumpOptimizerCoordinator._fee_series(me, [NOW, NOW + timedelta(minutes=15)])]


check(U("42d2c63274"), "a flagged 25/kWh fee is priced into the plan unchanged", lambda: priced(25.0) == [25.0, 25.0])
check(U("42d2c63274.1"), "a flagged negative fee is priced into the plan unchanged", lambda: priced(-0.4) == [-0.4, -0.4])


def fee_clears(iid, bad, good):
    n = setpoint_check.ConfigNotices("e")
    h = fee(*bad, notices=n)
    had = B.issue(h, iid) is not None
    fee(*good, notices=n, hass=h)
    return had and B.issue(h, iid) is None


def fee_page():
    return OPT["grid_fees"]["title"] == "Siirtomaksut ja sopimus" and {"grid_fee_fixed", "grid_fee_rules", "grid_fee_entity"} <= set(page("grid_fees"))


check(U("2583a07cfd"), "named page holds the fee value and sensor; corrected fee clears on the next audit",
      lambda: fee_page() and fee_clears("grid_fee_magnitude", (25.0,), (0.25,)))
check(U("2583a07cfd.1"), "named page holds the fee value and sensor; corrected sign clears on the next audit",
      lambda: fee_page() and fee_clears("grid_fee_sign", (0.1, -0.4), (0.1, 0.0)))

# ---------------- lower floor ----------------
check(U("ec20b0a828"), "named field on 'Anturit ja entiteetit'; assigning the thermometer clears",
      lambda: OPT["entities"]["title"] == "Anturit ja entiteetit" and page("entities")["lower_floor_temp_entity"] == "Alakerran lämpötila-anturi"
      and B._lower(True, None) is not None and B._lower(True, "sensor.l") is None)


# ---------------- valve target ----------------
def valve_heat(target, room=23.0):
    m = tm.ThermalModel(tm.ThermalParameters.from_config({
        c.CONF_MIXING_VALVE_MODE: mixing_valve.MODE_MANUAL, c.CONF_BUFFER_TANK_VOLUME: 500.0,
        c.CONF_MIXING_VALVE_TARGET: target, "max_temperature": 23.0}))
    st = tm.ThermalState(room_temperature=room, slab_temperature=room, outdoor_temperature=-5.0, buffer_tank_temperature=45.0)
    for _ in range(48):
        st = m.simulate_step(st, 2.0, -5.0, 0.0, 0.0, 0.25)
    return st.room_temperature


check(U("e44e57cbce"), "a flow temperature (35) typed as target makes the model heat the room past a 21 target",
      lambda: valve_heat(35.0) > valve_heat(21.0) + 0.2)


def valve_untouched():
    p = NS(mixing_valve_target=35.0, comfort_ceiling=23.0)
    h = FakeHass()
    mixing_valve.audit_target(setpoint_check.ConfigNotices("e"), h, p)
    return p.mixing_valve_target == 35.0 and B.issue(h, "valve_target_above_comfort") is not None and not h.services.calls


check(U("bbaaff973a"), "notice raised, target left as entered, nothing written", valve_untouched)


def valve_clears(t):
    h, n = FakeHass(), setpoint_check.ConfigNotices("e")
    mixing_valve.audit_target(n, h, NS(mixing_valve_target=35.0, comfort_ceiling=23.0))
    mixing_valve.audit_target(n, h, NS(mixing_valve_target=t, comfort_ceiling=23.0))
    return B.issue(h, "valve_target_above_comfort") is None


check(U("5613e70f7b"), "room temperature or 0 clears; 0 means the comfort band top",
      lambda: valve_clears(21.0) and valve_clears(0.0) and tm.ThermalParameters.from_config({"mixing_valve_target": 0, "max_temperature": 23.0}).comfort_ceiling == 23.0)

# ---------------- comfort band ----------------
CASES = {
    "min_above_target": {"min_temperature": 22.0, "comfort_temp_day": 22.5, "comfort_temp_night": 22.0},
    "max_below_target": {"max_temperature": 20.0, "comfort_temp_day": 19.5},
    "night_above_day": {"comfort_temp_night": 22.0},
    "night_below_limit": {"comfort_temp_night": 14.0},
    "day_window_empty": {"day_start_hour": 22, "day_end_hour": 22},
    "day_outside_band": {"comfort_temp_day": 24.0},
    "night_outside_band": {"comfort_temp_night": 24.0, "comfort_temp_day": 24.0},
}


def audit(cfg, hass, notices):
    me = NS(_ctx=NS(_config=cfg, _thermal_params=NS(mixing_valve_target=0.0, comfort_ceiling=23.0)), _config_notices=notices, hass=hass)
    co.HeatPumpOptimizerCoordinator._audit_comfort_band(me)
    return B.issue(hass, "comfort_band_contradiction")


def cb(v):
    found = comfort_band.violations({}, {**B.BASE, **CASES[v]})
    # the notice names the first finding's variant; put the wanted one first
    return found, next(x for x in found if x.variant == v)


def cb_numbers(v, want):
    return cb(v)[1].numbers == want


def cb_count(v):
    cfg = {**B.BASE, **CASES[v]}
    found = comfort_band.violations({}, cfg)
    kw = audit(cfg, FakeHass(), setpoint_check.ConfigNotices("e"))
    return kw["translation_placeholders"]["count"] == str(len(found)) and kw["translation_key"] == "comfort_band_contradiction_" + found[0].variant


def cb_untouched(v):
    cfg = {**B.BASE, **CASES[v]}
    before, h = dict(cfg), FakeHass()
    return audit(cfg, h, setpoint_check.ConfigNotices("e")) is not None and cfg == before and not h.services.calls


def cb_clears():
    for v in CASES:
        h, n = FakeHass(), setpoint_check.ConfigNotices("e")
        if audit({**B.BASE, **CASES[v]}, h, n) is None or audit(B.BASE, h, n) is not None:
            return False
    fields = set(page("comfort"))
    return {"target_temperature", "min_temperature", "max_temperature", "comfort_temp_day", "comfort_temp_night", "day_start_hour"} <= fields


check(U("fd16566c65"), "a contradicting stored band raises the notice", lambda: audit({**B.BASE, **CASES["min_above_target"]}, FakeHass(), setpoint_check.ConfigNotices("e")) is not None
      and comfort_band.describe(comfort_band.violations({}, {**B.BASE, **CASES["min_above_target"]})) != "")
check(U("de720a2b44"), "stored numbers left as they are", lambda: cb_untouched("min_above_target"))
check(U("ff264c6eb7"), "fields are on the comfort page; corrected values clear on the next audit", cb_clears)
check(U("e7e1433d47.1"), "minimum above target reported with both numbers", lambda: cb_numbers("min_above_target", {"minimum": "22", "target": "21"}))
check(U("798f90e48c.1"), "maximum below target reported with both numbers", lambda: cb_numbers("max_below_target", {"maximum": "20", "target": "21"}))
check(U("809506adc5.1"), "night above day reported with both numbers", lambda: cb_numbers("night_above_day", {"night": "22", "day": "21"}))
check(U("7868c2df89.1"), "night below min minus night drop reported with that limit",
      lambda: cb_numbers("night_below_limit", {"night": "14", "limit": f"{17.0 - c.DEFAULT_NIGHT_MIN_OFFSET:g}"}))
check(U("7868c2df89.1"), "that limit is the plan's night floor",
      lambda: optimizer.OptimizationConfig(min_temp=17.0).get_temp_bounds(3.0)[0] == 17.0 - c.DEFAULT_NIGHT_MIN_OFFSET)
check(U("a46084f9e0.1"), "start >= end reported with both hours", lambda: cb_numbers("day_window_empty", {"start": "22", "end": "22"}))
check(U("a46084f9e0.1"), "with start = end no hour gets the day temperature",
      lambda: all(optimizer.OptimizationConfig(day_start_hour=22, day_end_hour=22, comfort_temp_day=21.0, comfort_temp_night=19.0).get_comfort_temp(h) == 19.0 for h in range(24)))
check(U("c4bb8fb573.1"), "day comfort outside the band reported with band", lambda: cb_numbers("day_outside_band", {"value": "24", "minimum": "17", "maximum": "23"}))
check(U("829b21855b.1"), "night comfort outside the band reported with band", lambda: cb_numbers("night_outside_band", {"value": "24", "minimum": "17", "maximum": "23"}))
for n_, v in enumerate(CASES):
    check(U(f"34970bfb14.{7 + n_}"), "count equals the number of findings", lambda v=v: cb_count(v))
for suffix, v in zip((".1", ".2", ".3", ".4", ".5", ".6", ".7"),
                     ("min_above_target", "max_below_target", "night_above_day", "night_below_limit", "day_window_empty", "day_outside_band", "night_outside_band")):
    check(U("de720a2b44" + suffix), "stored numbers left as they are", lambda v=v: cb_untouched(v))


# ---------------- set-points ----------------
def dhw(pump, attrs=None, **pkw):
    h = FakeHass({"number.sp": FakeState(str(pump), attributes={"min": 30, "max": 70, "step": 1, "unit_of_measurement": "°C", **(attrs or {})})})
    p = NS(**{"dhw_disinfection_temp": 60.0, "dhw_min_temp": 45.0, "dhw_enabled": True, "dhw_hard_max_temp": 70.0, **pkw})
    setpoint_check._dhw(h, {c.CONF_DHW_SETPOINT_ENTITY: "number.sp"}, p, None, "e")
    return h


def confirm_shows():
    f = repairs.DhwSetpointRepairFlow()
    f.hass, f.data = FakeHass(), {"entity_id": "number.sp", "target": 60.0, "value": 60.0}
    got = {}
    f.async_show_form = lambda **k: got.update(k) or k
    run(f.async_step_confirm(None))
    return got["description_placeholders"] == {"entity": "number.sp", "target": "60"}


check(U("708e5083ee"), "notice only while the set-point is below the target; confirm step shows entity and target",
      lambda: B.issue(dhw(50), "dhw_setpoint_below_disinfection") is not None and B.issue(dhw(60), "dhw_setpoint_below_disinfection") is None and confirm_shows())
check(U("fd2ca0f44e"), "entity max under disinfection or minimum temperature raises with both",
      lambda: B._dhwmax(55.0)["translation_placeholders"] == {"entity": "number.sp", "maximum": "55", "target": "60"} and B._dhwmax(60.0) is None)


def written(value, hi=55):
    h = FakeHass({"number.sp": FakeState("50", attributes={"min": 30, "max": hi, "step": 1, "unit_of_measurement": "°C"})})
    got = []

    async def call(domain, service, data, **kw):
        got.append(data["value"])
    h.services.async_call = call
    run(inputs.write_setpoint(h, "number.sp", value))
    return got


check(U("1efe86ef11"), "a write above the entity maximum is sent as the maximum", lambda: written(65.0) == [55])
check(U("704c831455"), "raising the maximum or lowering the temperature to it clears",
      lambda: B._dhwmax(60.0) is None and B.issue(dhw(50, {"max": 55}, dhw_disinfection_temp=55.0), "dhw_setpoint_maximum_too_low") is None)


def space(state):
    return B._space(state)


check(U("da48dac2b3"), "missing or unreadable entity raises, naming it",
      lambda: space(None)["translation_placeholders"] == {"entity": "number.s"} and space("unavailable") is not None and space("35") is None)
check(U("46d92ed6d0"), "any readable value, high or low, gets no notice; the unreadable one offers no fix",
      lambda: space("5") is None and space("70") is None and not space(None).get("is_fixable"))


def space_cleared():
    h = FakeHass()
    setpoint_check._space(h, {c.CONF_SPACE_SETPOINT_ENTITY: "number.s"}, "e")
    had = B.issue(h, "space_setpoint_unreadable") is not None
    setpoint_check._space(h, {}, "e")
    return had and B.issue(h, "space_setpoint_unreadable") is None


check(U("0e87a4a3af"), "emptying the slot clears the notice", space_cleared)


# ---------------- fault hold: switching by hand ----------------
def gate(age):
    st = FakeState("off")
    st.last_changed = NOW - age
    h = FakeHass({"switch.p": st})
    inp = NS(hass=h, config={c.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.p"}, mode="auto", action={}, cycle_duty=None, plan=None, plan_stale=True)
    held = pump_arbiter.ArbiterState()
    return supply_hold.hold_supply(held, lambda: inp, NS(active=lambda *a: False, full_block=lambda n: False), True, NOW)


def tick(last, same_step):
    step = supply_hold.plan_step_start(NOW)
    held = NS(supply=(step if same_step else step - timedelta(minutes=15), last), supply_held=False, cooling_asked=False, end_hold=lambda n: None)
    got = []

    async def w(on):
        got.append(on)
    o = pump_arbiter.step_supply
    pump_arbiter.step_supply = lambda *a: True
    try:
        run(pump_arbiter._supply_half(held, NS(inputs=lambda: NS(entry_released=False), boosts=None, write=w), step, NOW))
    finally:
        pump_arbiter.step_supply = o
    return got


def optimizer_off():
    got = []

    async def set_mode(mode, refresh=True):
        got.append(mode)
    me = NS(coordinator=NS(async_set_mode=set_mode))
    o = sw.publish_then_refresh
    sw.publish_then_refresh = lambda s: None
    try:
        run(sw.OptimizerEnableSwitch.async_turn_off(me))
    finally:
        sw.publish_then_refresh = o
    return got == [c.MODE_OFF] and pump_arbiter._controls(NS(mode=c.MODE_OFF, config={"pump_duty_mode": pump_arbiter.DUTY_CONTROL})) is False \
        and pump_arbiter._controls(NS(mode="auto", config={"pump_duty_mode": pump_arbiter.DUTY_CONTROL})) is True


U93 = U("93dca2dfb6")
check(U93, "turning Optimizer active off stops the arbiter's control", optimizer_off)
check(U93, "ON is held until the minimum pause passes, then written", lambda: gate(timedelta(minutes=1)) is None and gate(supply_hold.MIN_PAUSE) is True)
check(U93, "within a step waits for the cycle; a plan change from off to on is written by the tick",
      lambda: tick(True, True) == [] and tick(True, False) == [] and tick(False, False) == [True])
check(U("88df06fe2d"), "turning Optimizer active off stops the arbiter's control of the pump", optimizer_off)


# ---------------- cooling ----------------
def cooling_left(mode_state, no_circuit=False):
    """supply_write / arbiter row while the mode reads cooling."""
    h = FakeHass({"select.m": FakeState(mode_state)})
    inp = NS(hass=h, config={c.CONF_HEAT_PUMP_MODE_ENTITY: "select.m"}, entry_id="e", mode="auto", entry_released=False, plan=None)
    held = NS(cooling_asked=False, return_unheld=False, cooling_returned=None)
    sig = NS(space_blocked=False, dhw_blocked=False, mode=NS(cooling=True, label="x", known=True))
    on = run(supply_hold.supply_write(None, held, inp, True, sig))
    off = run(supply_hold.supply_write(None, held, inp, False, sig))
    o = pump_arbiter._dhw_write
    pump_arbiter._dhw_write = lambda i: 50.0
    try:
        row = pump_arbiter.desired(None, inp, "space", NOW)
    finally:
        pump_arbiter._dhw_write = o
    return on is None and off is None and row == pump_arbiter.PumpCommand(None, None, None)


def frequency_writes(mode_state):
    """The compressor-frequency writer, run with the pump's mode reading ``mode_state``."""
    hass = FakeHass({"select.m": FakeState(mode_state),
                     "number.hz": FakeState("40", attributes={"min": 20, "max": 90, "step": 1})})
    entry = FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home", c.CONF_HEAT_PUMP_MODE_ENTITY: "select.m",
                            c.CONF_COMPRESSOR_FREQ_ENTITY: "number.hz", c.CONF_FREQ_CONTROL_MODE: c.FREQ_MODE_CONTROL})
    k = co.HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = k
    got = []

    async def call(domain, service, data, **kw):
        got.append(data)
    hass.services.async_call = call
    k._mode = "auto"
    run(k._update_current_state())
    assert pump_arbiter.cooling_mode(k.arbiter_inputs(), k._pump_signals) is not None or mode_state.startswith("heat")
    k._learned.freq_map.recommend = lambda *a: 60.0
    k._in_step = lambda: True
    k._plan_is_stale, k._freq_last_write = (lambda: False), None
    got.clear()
    run(k._command_frequency())
    return [d for d in got if d.get("entity_id") == "number.hz"]


for uid, st in ((U("00fc6b8926"), "cooling"), (U("00fc6b8926.1"), "cooling_dhw")):
    check(uid, "cooling: switch written in neither direction, arbiter row writes no mode or set-point", lambda st=st: cooling_left(st))
    check(uid, "cooling: the compressor-frequency set value is not written either", lambda st=st: bool(frequency_writes("heating")) and frequency_writes(st) == [])


def asked(mode_state, key):
    h = FakeHass({"select.m": FakeState(mode_state)})
    inp = NS(hass=h, config={c.CONF_HEAT_PUMP_MODE_ENTITY: "select.m"}, entry_id="e")
    held = NS(cooling_asked=False, return_unheld=False, cooling_returned=None)
    supply_hold.note_cooling(held, inp, NS(mode=None), asks_heat=False)
    quiet = B.issue(h, "pump_mode_cooling") is None
    supply_hold.note_cooling(held, inp, NS(mode=None), asks_heat=True)
    return quiet and B.tkey(h, "pump_mode_cooling") == "pump_mode_cooling_" + key


check(U("5a008ee646"), "raised only when heat is asked while the mode reads cooling", lambda: asked("cooling", "cool"))
check(U("f46fc5c28c"), "raised only when heat is asked while the mode reads cooling and hot water", lambda: asked("cooling_dhw", "cooldhw"))
for uid, st, key in ((U("9bd46ea329"), "cooling", "cool"), (U("71cc0b6bd0"), "cooling_dhw", "cooldhw")):
    check(uid, "no-cooling-circuit install: heating mode written, notice while it still reads cooling",
          lambda st=st, key=key: (lambda w, k: bool(w) and all("cool" not in x for x in w) and k == "pump_mode_cooling_kept_" + key)(*B._return(st, 30)))
    check(uid, "the pump is not switched while it reads cooling", lambda st=st: cooling_left(st))


# ---------------- write ignored ----------------
def ignored(reads):
    hass = FakeHass({"number.d": FakeState(reads, attributes={"min": 30, "max": 70, "step": 1, "unit_of_measurement": "°C"})})
    inp = NS(hass=hass, config={c.CONF_DHW_SETPOINT_ENTITY: "number.d"}, entry_id="e")
    coord = Obj()
    coord.hass, coord.arbiter_inputs = hass, lambda: inp
    held = pump_arbiter.state_for(coord)
    out = []
    for _ in range(2):
        held.written["dhw_setpoint"] = (55.0, NOW - timedelta(minutes=10))
        pump_arbiter.hold(coord, NOW)
        out.append(B.issue(hass, "pump_write_ignored"))
    return out


check(U("8d56335e11"), "raised after the rewrite also fails, naming entity, reading and written value",
      lambda: (lambda o: o[0] is None and o[1]["translation_placeholders"] == {"entity": "number.d", "observed": "50.0", "value": "55.0"})(ignored("50")))


# ---------------- store versions ----------------
def load(stored, reads=2, key="s4"):
    h = FakeHass()
    k = f"heatpump_optimizer_e_{key}_{stored}"
    ha_storage._DISK[k] = json.dumps({"learned": 1})
    ha_storage._VERSIONS[k] = stored
    s = store_mod.QuarantiningStore(h, reads, k)
    got = run(store_mod.load_mapping(s, "x"))
    return got, h


def skey(stored, reads=2):
    got, h = load(stored, reads)
    kw = next((k for _d, i, k in getattr(h, "issues", []) if i.startswith("store_version_")), None)
    return None if kw is None else kw["translation_key"]


def fresh(stored):
    got, _h = load(stored, key="f")
    return got is None


check(U("ddb7e01692"), "an older version with no migration loads as nothing (defaults)", lambda: fresh(1))
check(U("ddb7e01692.1"), "a newer release's data loads as nothing (defaults)", lambda: fresh(3))
check(U("870dda8844"), "newer-version data is refused with the newer notice, naming the store",
      lambda: skey(3) == "store_version_newer" and B.issue(load(3)[1], "store_version_")["translation_placeholders"]["store"] != "")
check(U("2f30c0ce1b"), "older stored version (update) raises this notice", lambda: skey(1) == "store_version")


def migrate_downgrade():
    h, _s = B._store_ver("s4d", True)
    return B.tkey(h, "store_version_") == "store_version"


check(U("2f30c0ce1b"), "a downgrade handed to the migration hook raises this notice", migrate_downgrade)
check(U("2f30c0ce1b.1"), "installing an older release over newer data raises the newer notice", lambda: skey(3) == "store_version_newer")
check(U("2f30c0ce1b.1"), "installing a newer release that changed the format raises this 'saved by a newer release' notice",
      lambda: skey(1) == "store_version_newer")
for uid, v in ((U("8e2a903701"), 1), (U("8e2a903701.1"), 3)):
    check(uid, "the failed load is swallowed: caller gets nothing and no exception", lambda v=v: fresh(v))


# ---------------- quiet silent ----------------
def qcfg(ent):
    return {c.CONF_QUIET_SILENT_WINDOWS: "22:00-06:00", c.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: ent, c.CONF_SILENT_MODE_FRACTION: 0.5}


def quiet_notice(ent):
    h = FakeHass()
    setpoint_check._quiet(h, qcfg(ent), "e")
    return B.issue(h, "quiet_silent_not_enforced")


check(U("e3844ec949"), "non-switch control and no fitting night schedule raises, naming the slot; a switch does not",
      lambda: quiet_notice("number.x")["translation_placeholders"] == {"entity": "number.x"} and quiet_notice("switch.x") is None)
check(U("e3844ec949"), "a two-window spec does not fit the pump's night schedule",
      lambda: not quiet_windows.gchv_fits_pump("01:00-02:00, 13:00-14:00") and quiet_windows.gchv_fits_pump("22:00-06:00"))


def compose(ent):
    return quiet_windows.compose(None, qcfg(ent), lambda e: None, NOW, 96, 0.25, 4.0)


def silent_target(ent):
    inp = NS(config=qcfg(ent), mode="auto")
    return pump_arbiter._silent_target(Obj(), inp, NOW.replace(hour=23))


check(U("a4e17e7f70"), "unholdable rows cap nothing (switch: capped)",
      lambda: compose("number.x").caps is None and compose("number.x").silent_dropped and compose("switch.x").caps is not None)
check(U("a4e17e7f70"), "no silent command for an unholdable row (switch: commanded)",
      lambda: silent_target("number.x") is None and silent_target("switch.x") is True)


# ---------------- hot-water start ----------------
def start_notice(floor=50.0, target=52.0, hyst=5.0):
    h = FakeHass({"sensor.h": FakeState(str(hyst), attributes={"unit_of_measurement": "°C"})})
    p = tm.ThermalParameters.from_config({c.CONF_DHW_SETPOINT: target, c.CONF_DHW_MIN_TEMP: floor})
    p.dhw_enabled, p.dhw_min_temp, p.dhw_setpoint = True, floor, target
    setpoint_check._dhw_start(h, {c.CONF_DHW_HYSTERESIS_ENTITY: "sensor.h"}, p, "e")
    return B.issue(h, "dhw_minimum_above_start")


def lower_to_start():
    kw = start_notice()
    return kw is not None and start_notice(floor=float(kw["translation_placeholders"]["start"])) is None


check(U("29acf20c8c"), "lowering the minimum to {start}, raising the set-point or cutting hysteresis each clears",
      lambda: lower_to_start() and start_notice(target=60.0) is None and start_notice(hyst=1.0) is None)


# ---------------- plan breaches ----------------
def breach(kind, gaps, caps_reason=None, blocked=False, title="Koti", off=None):
    n = len(gaps)
    res = NS(power_schedule=[1.0] * n, dhw_power_schedule=None, predictive_info={f"mode_blocked_{kind}": blocked} if blocked else {})
    reasons = None if caps_reason is None else np.array([caps_reason] * n, dtype=object)
    lim = plan_breach.Limits(np.full(n, 1.0), reasons, off, 5.0, None)
    plan_breach.publish_causes(res, np.array(gaps) if kind == "space" else None, np.array(gaps) if kind == "dhw" else None, lim)
    return res.predictive_info


def note(info, h=None):
    h = h or FakeHass()
    issues.note_plan_breaches(h, NS(entry_id="e", title="Koti"), {"mode": "auto", "predictive_info": info})
    return h


def bkey(h, kind):
    return B.tkey(h, plan_breach.ISSUES[kind] + "_e")


def placeholders(kind):
    h = note(breach(kind, [0.2, 1.3, 0.4], payload.REASON_IDLE_CAPACITY))
    return B.issue(h, plan_breach.ISSUES[kind] + "_e")["translation_placeholders"] == {"name": "Koti", "shortfall": "1.3"}


def clears(kind, cause=payload.REASON_IDLE_CAPACITY):
    h = note(breach(kind, [1.3], cause))
    had = bkey(h, kind) is not None
    note({}, h)
    return had and B.issue(h, plan_breach.ISSUES[kind] + "_e") is None


def many(kind):
    two = {plan_breach._FIGURE[kind]: 1.3, plan_breach._CAUSES[kind]: ["a", "b"]}
    none = {plan_breach._FIGURE[kind]: 1.3}
    return bkey(note(two), kind) == plan_breach.ISSUES[kind] == bkey(note(none), kind)


def attrs(kind):
    import heatpump_optimizer.sensor as se
    info = breach(kind, [1.3], payload.REASON_IDLE_CAPACITY)
    cls = se.SpaceHeatingPlanSensor if kind == "space" else se.DHWHeatingPlanSensor
    me = object.__new__(cls)
    data = {"mode": "auto", "predictive_info": info, cls._plan_key: {"slots": []}}
    from unittest.mock import MagicMock
    me.coordinator = MagicMock(data=data, currency="SEK")
    me.coordinator.configured_quiet_windows.return_value = {}
    me._data = lambda: data
    return cls.extra_state_attributes.fget(me).get("floor_breach_causes") == [payload.REASON_IDLE_CAPACITY]


for kind, i in (("space", ""), ("dhw", ".1")):
    sh = "436ba6a308" if kind == "space" else "867db809df"
    for sfx in (("", ".1", ".2", ".3", ".4")):
        check(U(sh + sfx), "notice carries the entry name and the worst planned shortfall", lambda kind=kind: placeholders(kind))
    check(U("79d0479105" + i), "two causes or none pick the general text", lambda kind=kind: many(kind))
    check(U("cb1a025c56" + i), "plan sensor attribute floor_breach_causes lists the limits", lambda kind=kind: attrs(kind))
check(U("b039f30b5b"), "clears when the shortfall is gone", lambda: clears("space"))
check(U("b039f30b5b.6"), "clears when the shortfall is gone", lambda: clears("dhw"))
check(U("b039f30b5b.2"), "silent-mode notice clears on recovery", lambda: clears("space", payload.REASON_IDLE_SILENT_MODE))
check(U("b039f30b5b.8"), "silent-mode notice clears on recovery", lambda: clears("dhw", payload.REASON_IDLE_SILENT_MODE))


def fuse(kind, stem):
    cfg = EntryConfig.from_mapping({c.CONF_FUSE_GUARD_ENABLED: True, c.CONF_MAIN_FUSE_A: 16.0})
    caps = solve_record.fuse_caps(cfg, np.array([cfg.fuse_kw() - 1.0]))
    caps, reasons = quiet_windows.tighten_caps(caps, None, None, payload.REASON_IDLE_CAPACITY)
    res = NS(power_schedule=[1.0], dhw_power_schedule=None, predictive_info={})
    g = np.array([1.3])
    plan_breach.publish_causes(res, g if kind == "space" else None, g if kind == "dhw" else None,
                               plan_breach.Limits(caps, reasons, None, 5.0, None))
    return bkey(note(res.predictive_info), kind) == stem + "_idle_fuse"


check(U("8d5b4ce08e"), "a fuse-guard cap left by the house picks this text", lambda: fuse("space", "plan_below_comfort_floor"))
check(U("8d5b4ce08e.1"), "a fuse-guard cap left by the house picks this text", lambda: fuse("dhw", "plan_below_hot_water_floor"))
for sfx in ("", ".1"):
    check(U("81f7720bad" + sfx), "main fuse size is an options field", lambda: "main_fuse_amperes" in page("grid_connection"), kind="value")


def silent_text(kind):
    cfg = lambda f: {c.CONF_SILENT_MODE_FRACTION: f, c.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.x"}
    return quiet_windows.silent_cap_kw(cfg(0.8), lambda e: None, 5.0) > quiet_windows.silent_cap_kw(cfg(0.5), lambda e: None, 5.0) \
        and bkey(note(breach(kind, [1.3], payload.REASON_IDLE_SILENT_MODE)), kind).endswith("_idle_silent_mode")


check(U("04a1e7676d"), "silent cause picks this text; a higher kept power raises the cap", lambda: silent_text("space"))
check(U("04a1e7676d.1"), "silent cause picks this text; a higher kept power raises the cap", lambda: silent_text("dhw"))


def capacity(kind):
    def caps(samples):
        me = NS(_ctx=NS(_config=NS(capacity_curve_enabled=True), _thermal_params=tm.ThermalParameters.from_config({})),
                _learned=NS(capacity_envelope={-2: [3.0, samples]}), _thermal_model=None)
        return co.HeatPumpOptimizerCoordinator._capacity_caps(me, np.array([-4.0, 10.0]), model=tm.ThermalModel(me._ctx._thermal_params))
    got = caps(co.CAPACITY_MIN_SAMPLES)
    return got is not None and got[0] < got[1] and caps(0) is None \
        and bkey(note(breach(kind, [1.3], payload.REASON_IDLE_CAPACITY)), kind).endswith("_idle_capacity")


check(U("821b606bd3"), "a learned envelope caps only weather it has samples for; picks this text", lambda: capacity("space"))
check(U("821b606bd3.1"), "a learned envelope caps only weather it has samples for; picks this text", lambda: capacity("dhw"))
check(U("9743be10be.1"), "an Off window picks this text",
      lambda: bkey(note(breach("dhw", [1.3], off=np.array([True]))), "dhw") == "plan_below_hot_water_floor_quiet_off")
check(U("ddffbb13ee"), "a blocked mode picks this text",
      lambda: bkey(note(breach("space", [1.3], blocked=True)), "space") == "plan_below_comfort_floor_pump_mode")
check(U("ddffbb13ee.1"), "a blocked mode picks this text",
      lambda: bkey(note(breach("dhw", [1.3], blocked=True)), "dhw") == "plan_below_hot_water_floor_pump_mode")


# ---------------- scenario offer ----------------
def flow(states=None, cfg=None):
    h = FakeHass(states or {})
    h.config.currency = "SEK"
    ent = FakeEntry(data=cfg or {}, entry_id="e")
    ent.domain = c.DOMAIN
    h.config_entries.entries.append(ent)

    async def reload(i):
        return True
    h.config_entries.async_reload = reload
    f = repairs.ScenarioExternalOfferRepairFlow()
    f.hass, f.data = h, {"entry_id": "e"}
    f.async_show_form = lambda **k: k
    f.async_create_entry = lambda **k: {"type": "create_entry"}
    return f, ent


def series(unit="SEK/kWh"):
    rows = [{"start": (NOW + timedelta(hours=i)).isoformat(), "value": 1.0} for i in range(-2, 30)]
    return FakeState("1.0", attributes={"unit_of_measurement": unit, "hypothetical": True, "today": rows, "raw_today": rows})


def connect(entity="sensor.h", factor=1.0, state=None):
    f, ent = flow({"sensor.h": state or series()})
    res = run(f.async_step_confirm({"offer_action": "connect", c.CONF_SCENARIO_ENTITY: entity, c.CONF_SCENARIO_CURRENCY_FACTOR: factor}))
    return res, ent


def errs(**kw):
    return connect(**kw)[0].get("errors", {})


def offered_again(action):
    async def go():
        ha_storage._DISK.pop(scenario_offer._OFFER_STORE_KEY, None)
        f, ent = flow({"sensor.h": series()})
        h = f.hass
        h.config.components = set(getattr(h.config, "components", ())) | {scenario_offer.EXTERNAL_INTEGRATION_DOMAIN}
        await scenario_offer.async_maybe_offer_external_integration(h)
        first = B.issue(h, "scenario_external_offer") is not None
        if action:
            await f.async_step_confirm({"offer_action": action})
        if hasattr(h, "issues"):
            h.issues.clear()
        h.data.clear()
        await scenario_offer.async_maybe_offer_external_integration(h)
        again = B.issue(h, "scenario_external_offer") is not None
        ha_storage._DISK.pop(scenario_offer._OFFER_STORE_KEY, None)
        return first, again
    return run(go())


def connects():
    res, ent = connect()
    return res == {"type": "create_entry"} and ent.options[c.CONF_SCENARIO_SAVINGS_ENABLED] and ent.options[c.CONF_SCENARIO_ENTITY] == "sensor.h"


def shows_currency():
    f, _e = flow()
    return run(f.async_step_confirm(None))["description_placeholders"] == {"currency": "SEK"}


check(U("266edd5e8a"), "form shows the feed currency; connect enables the sensor; decline closes without enabling",
      lambda: shows_currency() and connects() and offered_again("decline") == (True, False))
check(U("1ce9fa6d0f"), "connect enables scenario savings; decline is permanent", lambda: connects() and offered_again("decline") == (True, False) and offered_again(None) == (True, True))


def other_platform():
    from homeassistant.helpers import entity_registry as er
    f, _e = flow({"sensor.h": series()})
    reg = er.async_get(f.hass)
    sel = scenario_offer.entity_selector(f.hass, {c.CONF_SCENARIO_SOURCE: c.SCENARIO_SOURCE_EXTERNAL})
    conf = getattr(sel, "config", {})
    return "nuclear_whatif" in str(conf) and reg is not None


check(U("61582c50ab"), "the field offers only nuclear_whatif sensors", other_platform)


def converted(factor):
    cfg = EntryConfig.from_mapping({c.CONF_SCENARIO_SAVINGS_ENABLED: True, c.CONF_SCENARIO_SOURCE: c.SCENARIO_SOURCE_EXTERNAL,
                                    c.CONF_SCENARIO_ENTITY: "sensor.h", c.CONF_SCENARIO_CURRENCY_FACTOR: factor})
    return scenario_savings.resolve_live_price(cfg, "SEK", 1.0, series("EUR/kWh"), 1.0, 0.0, NOW, owner=Obj())


for uid in (U("141f7a797d"), U("0000daa8b1")):
    check(uid, "a EUR price is multiplied by the factor into SEK", lambda: converted(11.0)[0] == 11.0 and converted(2.0)[0] == 2.0)
check(U("920d8ec890"), "connect without an entity asks for one", lambda: errs(entity=None) == {c.CONF_SCENARIO_ENTITY: "scenario_entity_required"})
check(U("8a2c1c7e78.2"), "a non-hypothetical sensor is refused",
      lambda: errs(state=FakeState("1.0", attributes={"hypothetical": False})) == {c.CONF_SCENARIO_ENTITY: "scenario_entity_not_price"})
check(U("70097c22e8"), "currency differs with factor 1.0 is refused; another factor passes",
      lambda: errs(state=series("EUR/kWh")) == {c.CONF_SCENARIO_CURRENCY_FACTOR: "scenario_currency_mismatch"} and errs(state=series("EUR/kWh"), factor=11.0) == {})
check(U("d47cf4a304"), "factor accepted from 0.001 to 1000 only",
      lambda: errs(factor=0.001) == {} and errs(factor=1000.0) == {}
      and all(errs(factor=v) == {c.CONF_SCENARIO_CURRENCY_FACTOR: "scenario_invalid_number"} for v in (0.0009, 1001.0)))
EMPTY = {c.CONF_SCENARIO_ENTITY: "price_entity_empty"}
NOSERIES = {c.CONF_SCENARIO_ENTITY: "price_entity_no_series"}
UNAV = FakeState("unavailable")
PLAIN = FakeState("1.0", attributes={"hypothetical": True, "unit_of_measurement": "SEK/kWh"})
check(U("90527973b4.2"), "unavailable sensor gives this error", lambda: errs(state=UNAV) == EMPTY)
check(U("a0c7ac410a.2"), "a sensor with a value and series passes where the empty one fails", lambda: errs(state=UNAV) == EMPTY and errs() == {})
check(U("1a3202cb8a.2"), "a sensor without a price series gives this error", lambda: errs(state=PLAIN) == NOSERIES)
check(U("bdf8403a95.2"), "a sensor with today's prices passes where a series-less one fails", lambda: errs(state=PLAIN) == NOSERIES and errs() == {})

# ---------------- set-up check ----------------
LO, HI = c.HOUSE_HEAT_LOSS_SCALE_MIN, c.HOUSE_HEAT_LOSS_SCALE_MAX


def bv(scale):
    return next(setup_check.building(B._ev(loss_scale=scale, loss_answered=True)))


def loss_answered_only_by_preset():
    base = presets.BuildingPreset()
    got = setup_history._loss({c.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: presets.derive(base)["house_heat_loss_coefficient"]}, None)[0]
    other = setup_history._loss({c.CONF_HOUSE_HEAT_LOSS_COEFFICIENT: 0.987}, None)[0]
    return got and not other


check(U("7dda8da9ae"), "asked only at the learner's limits, figure shown as a multiple",
      lambda: bv(LO).state == bv(HI).state == "question" and bv(1.0).state == "fits" and setup_check.measured(bv(HI)) == f"{HI:.2f}×")
check(U("7dda8da9ae"), "judged only while the entered loss is the one the answers give", loss_answered_only_by_preset)


def moved_by(field, values):
    from dataclasses import replace
    return len({presets.derive(replace(presets.BuildingPreset(), **{field: v}))["house_heat_loss_coefficient"] for v in values}) > 1


for field, values in (("heated_area_m2", (140.0, 200.0)), ("era", tuple(presets._ERA_LOSS_W_PER_M2K)),
                      ("foundation", tuple(presets._FOUNDATION_ADJUST)), ("structure", tuple(presets.STRUCTURES))):
    check(U("7dda8da9ae"), f"the derived heat loss depends on the {field} answer", lambda field=field, values=values: moved_by(field, values))


def evidence_for(rule):
    hw = np.array(([0] * 4 + [1] * 4) * 24, dtype=float)
    N = len(hw)
    if rule == "building":
        return B._ev(loss_scale=HI, loss_answered=True)
    if rule == "hot_water_answer":
        return B._ev(c={"pump_supply": np.full(N, 30.0), "hot_water": np.full(N, 50.0)}, entity={"pump_supply": "sensor.a", "hot_water": "sensor.t"},
                     hot_water=hw, dhw=True)
    if rule == "loop_level":
        return B._ev(c={"loop_return": np.full(N, 50.0), "indoor": np.full(N, 20.0)}, entity={"loop_return": "sensor.l", "indoor": "sensor.i"},
                     floor_loop=True, loop_tempered=True, dhw=False)
    raise KeyError(rule)


def repairs_run(rule, hass=None, ev=None, entry=None):
    h = hass or FakeHass()
    ent = entry or FakeEntry(entry_id="e", data={"x": 1}, options={"y": 2})
    ev = ev if ev is not None else evidence_for(rule)

    async def evidence(_h, _e):
        return ev
    o = setup_history.async_evidence
    setup_history.async_evidence = evidence
    try:
        run(setup_history.async_repairs(h, ent))
    finally:
        setup_history.async_evidence = o
    return h, ent


def untouched(rule):
    h, ent = repairs_run(rule)
    raised = [k for _d, i, k in getattr(h, "issues", []) if i.startswith("setup_check_" + rule)]
    return bool(raised) and dict(ent.data) == {"x": 1} and dict(ent.options) == {"y": 2} and not h.services.calls


check(U("404332f15f"), "building question raised; entry and entities untouched", lambda: untouched("building"))
check(U("404332f15f.1"), "hot-water question raised; entry and entities untouched", lambda: untouched("hot_water_answer"))
check(U("404332f15f.2"), "loop-level question raised; entry and entities untouched", lambda: untouched("loop_level"))


def order_ev():
    N = 96
    return B._ev(c={"indoor": np.full(N, 5.0), "outdoor": np.full(N, 20.0)}, entity={"indoor": "sensor.i", "outdoor": "sensor.o"},
                 kw=np.full(N, 3.0), on_kw=0.5, cooling=np.zeros(N), dhw=False)


def outlet_ev():
    hw = np.array(([0] * 4 + [1] * 4) * 24, dtype=float)
    N = len(hw)
    return B._ev(c={"hot_water": np.full(N, 45.0), "pump_supply": np.full(N, 50.0)}, entity={"hot_water": "sensor.t", "pump_supply": "sensor.a"},
                 hot_water=hw, dhw=True, set_point=np.full(N, 60.0), max_outlet_c=None)


def power_ev():
    return B._ev(kw=np.full(96, 9.0), on_kw=0.5, max_kw=3.0, heater_unseen=False, entity={"power": "sensor.p"})


def untouched_ev(rule, ev):
    h, ent = repairs_run(rule, ev=ev)
    raised = [i for _d, i, k in getattr(h, "issues", []) if i.startswith("setup_check_" + rule)]
    return bool(raised) and dict(ent.data) == {"x": 1} and dict(ent.options) == {"y": 2} and not h.services.calls


check(U("404332f15f.3"), "order question raised; entry and entities untouched", lambda: untouched_ev("order", order_ev()))
check(U("404332f15f.4"), "outlet-limit question raised; entry and entities untouched", lambda: untouched_ev("outlet_limit", outlet_ev()))
check(U("404332f15f.5"), "power question raised; entry and entities untouched", lambda: untouched_ev("power", power_ev()))


def page_and_clear(rule, ev, changed, fits):
    v = setup_check.review(ev)
    ask, _clear = setup_check.speak((), v)
    keys = {x.key for x in ask if x.rule == rule and (rule != "hot_water_answer" or x.roles == ("pump_supply",))}
    rows = [r for st in setup_page._STATES for r in setup_check.lines(ev, v, st, {}, {})]
    gone = [keys <= setup_check.speak(keys, setup_check.review(e))[1] for e in (changed, fits) if e is not None]
    return bool(keys) and len(rows) == len(v) and all(gone)


def P(rule):
    from dataclasses import replace
    ev = {"order": order_ev, "outlet_limit": outlet_ev, "power": power_ev}.get(rule, lambda: evidence_for(rule))()
    if rule == "building":
        return page_and_clear(rule, ev, replace(ev, answers="other", loss_answered=False), replace(ev, loss_scale=1.0))
    if rule == "hot_water_answer":
        return page_and_clear(rule, ev, replace(ev, entity={**ev.entity, "pump_supply": "sensor.b"}, c={"hot_water": ev.c["hot_water"]}),
                              replace(ev, c={**ev.c, "pump_supply": 30.0 + 10 * ev.hot_water}))
    if rule == "loop_level":
        return page_and_clear(rule, ev, replace(ev, floor_loop=False), replace(ev, c={**ev.c, "loop_return": np.full(len(ev.c["indoor"]), 21.0)}))
    if rule == "order":
        return page_and_clear(rule, ev, replace(ev, entity={**ev.entity, "indoor": "sensor.j"}, c={"outdoor": ev.c["outdoor"]}),
                              replace(ev, c={"indoor": ev.c["outdoor"], "outdoor": ev.c["indoor"]}))
    if rule == "outlet_limit":
        return page_and_clear(rule, ev, replace(ev, max_outlet_c=50.0), replace(ev, c={**ev.c, "hot_water": ev.set_point}))
    return page_and_clear(rule, ev, replace(ev, max_kw=9.0), replace(ev, kw=ev.kw / 3))


for uid, rule in (("b2ad6f892a", "building"), ("b2ad6f892a.1", "hot_water_answer"), ("b2ad6f892a.2", "loop_level"),
                  ("b2ad6f892a.3", "order"), ("b2ad6f892a.4", "outlet_limit")):
    check(U(uid), "every verdict has a page row; question cleared on changed entry and on fitting readings", lambda rule=rule: P(rule))


def moves(jump):
    hw = np.array(([0] * 4 + [1] * 4) * 6, dtype=float)
    ev = B._ev(c={"loop_return": 30.0 + jump * hw, "hot_water": np.full(len(hw), 50.0)}, entity={"loop_return": "sensor.l"},
               hot_water=hw, dhw=True, apart_return=True)
    v = next(x for x in setup_check.hot_water_answer(ev) if x.roles == ("loop_return",))
    return setup_check.sensors_note(ev, v), setup_check.measured(v)


check(U("ea66d4e747"), "names the sensor and the median rise at a hot-water start", lambda: moves(10.0) == ("sensor.l", "10.0 °C"))


def loop_over():
    ev = evidence_for("loop_level")
    v = next(setup_check.loop_level(ev))
    return v.state == "question" and setup_check.measured(v) == "30.0 °C" and setup_check.sensors_note(ev, v) == "sensor.l, sensor.i"


check(U("b7b8c01ebb"), "reports the median loop return minus room, naming sensors", loop_over)
check(U("0c69d035bc"), "answering that the loop is not floor heating clears the question", lambda: P("loop_level"))


def outlet_counts():
    def kw(limit):
        p = tm.ThermalParameters.from_config({} if limit is None else {c.CONF_HEAT_PUMP_MAX_OUTLET_TEMP: limit})
        st = tm.ThermalModel(p)
        return tm.outlet_bounded_kw(p, p.dhw_store, 20.0, 49.0, 0.25)
    return "heat_pump_max_outlet_temp" in page("thermal_model") and kw(50.0) < kw(None)


check(U("41375ea739"), "entered outlet limit bounds the planned hot-water charge", outlet_counts)
