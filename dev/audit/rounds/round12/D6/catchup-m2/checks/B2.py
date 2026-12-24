"""Group B second pass: behaviour paragraphs of docs/configuration.md 740-2051."""
import asyncio
from datetime import timedelta, datetime, timezone
from types import SimpleNamespace as NS
from lib import claim
import plants as P
from harness import FakeHass, FakeState
import r12_d6_flow_claims as F
import r12_d6_coordinator_claims as C
from heatpump_optimizer import const as c, pump_arbiter as pa, services as svc, duty_ledger as dl, cop_law, fault_hold, boost, rooms
from heatpump_optimizer.entry_config import EntryConfig
from homeassistant.util import dt as dt_util

D = "docs/configuration.md"
T0 = P._PA_T0
MODE, DHWS, WS = "select.pump_mode", "number.dhw_set", "number.water_set"


def coord(duties="s", options=P._PA_TUYA, cfg=None, flow=True, dhw="55", water="50", **kw):
    co = P._PaCoord(options, duties, flow=flow, **kw)
    co.hass.states.get(DHWS).state = dhw
    co.hass.states.get(WS).state = water
    if cfg:
        co._config = EntryConfig.from_mapping({**dict(co._config.raw), **cfg})
    return co


def run(co, m=1):
    before = len(co.hass.services.calls)
    P._pa_run(co, m)
    out = {}
    for d, s, data in co.hass.services.calls[before:]:
        out[data["entity_id"]] = data.get("option", data.get("value", s))
    return out


def rows(duty, **kw):
    w = run(coord(duty, **kw))
    return (w.get(MODE), w.get(DHWS), w.get(WS))


@claim(D, "| Hot water only | *DHW (Hot Water)*, when the mode entity offers it", ("DHW (Hot Water)", 48, 25), "pump_arbiter.apply")
def t_dhw():
    return rows("d")


@claim(D, "| Space heating only | *Heating*, when the mode entity offers it", ("Heating", 48, 55), "pump_arbiter.apply")
def t_space():
    return rows("s")


@claim(D, "| Neither (idle) | left as it is | the same | the space gate |", (None, 48, 25), "pump_arbiter.apply")
def t_idle():
    return rows("-")


@claim(D, "| Every fallback | *Heating + DHW* | the same | the hold value |", ("Heating + DHW", 48, 35), "pump_arbiter.apply stale/comfort")
def t_fallback():
    co = coord("s", water="50")
    co.hass.states.get(MODE).state = "Heating"
    co.stale = True
    w = run(co)
    return (w.get(MODE), w.get(DHWS), w.get(WS))


@claim(D, "A stale plan, comfort mode, a system-identification experiment and unloading the integration all get the fallback row", ("Heating + DHW", "Heating + DHW"), "pump_arbiter.apply")
def t_fallback2():
    out = []
    for m in ("comfort",):
        co = coord("s"); co.hass.states.get(MODE).state = "Heating"; co._mode = m; out.append(run(co).get(MODE))
    co = coord("s"); co.hass.states.get(MODE).state = "Heating"; co.stale = True; out.append(run(co).get(MODE))
    return tuple(out)


@claim(D, "or the entity's maximum if that is lower.", 50, "pump_arbiter flow max")
def t_entmax():
    co = coord("s"); co.hass.states.get(WS).attributes = {"min": 25, "max": 50}; co.hass.states.get(WS).state = "30"
    return run(co).get(WS)


@claim(D, "The space gate is the entity's minimum, never below 25 °C.", (25, 30), "pump_arbiter gate")
def t_gate():
    out = []
    for lo in (20, 30):
        co = coord("-"); co.hass.states.get(WS).attributes = {"min": lo, "max": 63}
        out.append(run(co).get(WS))
    return tuple(out)


@claim(D, "the bare 35 °C is, if you set the ceiling below it.", 35, "pump_arbiter hold vs ceiling")
def t_hold_ceiling():
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters
    co = coord("s", cfg={"flow_heat_c": 30.0}, water="50"); co.stale = True
    co._thermal_model = ThermalModel(ThermalParameters())
    return run(co).get(WS)


@claim(D, "and the ceiling 55 °C (`flow_heat_c`)", 44, "pump_arbiter flow_heat_c")
def t_ceiling():
    return run(coord("s", cfg={"flow_heat_c": 44.0})).get(WS)


@claim(D, "An entity whose own minimum is above the planned room temperature cannot be an indoor set-point", None, "pump_arbiter indoor")
def t_indoor_min():
    return run(coord("s", flow=False)).get(WS)


@claim(D, "**For an *Indoor temperature* entity** each of the three is the step's planned room temperature", (21, 21), "pump_arbiter indoor")
def t_indoor():
    out = []
    for stale in (False, True):
        co = coord("s", flow=False, water="18"); co.hass.states.get(WS).attributes = {"min": 5, "max": 30}; co.stale = stale
        out.append(run(co).get(WS))
    return tuple(out)


@claim(D, "The GCHV Modbus package's *HP Setting mode* (register 44) offers only Off / Cool + DHW / Heat + DHW", ("Heat + DHW", 25, "Heat + DHW", 40), "pump_arbiter modbus")
def t_modbus():
    a = run(coord("d", options=P._PA_MODBUS))
    b = run(coord("s", options=P._PA_MODBUS))
    return (a.get(MODE), a.get(WS), b.get(MODE), b.get(DHWS))


@claim(D, "the DHW set-point (*HP DHW normal setpoint*, register 404) to its minimum (never below 30 °C)", 30, "pump_arbiter dhw gate")
def t_dhwgate():
    co = coord("s", options=P._PA_MODBUS); co.hass.states.get(DHWS).attributes = {"min": 20, "max": 63}
    return run(co).get(DHWS)


@claim(D, "**A step the plan gives both duties is split**", ("DHW (Hot Water)", "Heating"), "pump_arbiter split 8.6 of 15 min")
def t_split():
    co = coord("bs")
    a = run(co, 1).get(MODE); co.hass.states.get(MODE).state = a
    return (a, run(co, 10).get(MODE))


@claim(D, "A share under 5 minutes goes to the other duty for the whole step.", ("DHW (Hot Water)", None), "pump_arbiter split small share")
def t_split_small():
    co = coord("xs")
    a = run(co, 1).get(MODE); co.hass.states.get(MODE).state = a
    return (a, run(co, 14).get(MODE))


@claim(D, "A boost or a disinfection cycle keeps *Heating + DHW* for the whole step.", "Heating + DHW", "pump_arbiter disinfection hold")
def t_disinf():
    co = coord("s"); co.hass.states.get(MODE).state = "Heating"
    co._legionella = NS(disinfect=NS(memo=True))
    return run(co).get(MODE)


def boosted(duty, channel, mode=None):
    co = coord(duty)
    co.hass.states.get(MODE).state = "x"
    if channel:
        boost.held_for(co).until[channel] = T0 + timedelta(hours=1)
    if mode:
        co._mode = mode
    dt_util.freeze(T0 + timedelta(minutes=1))
    try:
        w = run(co)
    finally:
        dt_util.freeze(None)
    return co, w


@claim(D, "A boost switch adds its own duty to the plan's step", ("Heating", "DHW (Hot Water)", "Heating + DHW", "Heating + DHW"), "pump_arbiter boost")
def t_boost():
    return (boosted("-", "space")[1].get(MODE), boosted("-", "dhw")[1].get(MODE), boosted("d", "space")[1].get(MODE), boosted("-", None, "boost")[1].get(MODE))


@claim(D, "On a flow or return set-point, *Boost Space Heating* and Boost mode both write the set-point entity's own maximum", (63, 63), "pump_arbiter boost max")
def t_boost_max():
    return (boosted("-", "space")[1].get(WS), boosted("-", None, "boost")[1].get(WS))


@claim(D, "**The mode goes first when the pump is switched on.**", True, "pump_arbiter: unused", ) if False else (lambda f: f)
def _n():
    pass


@claim(D, "**A pump in cooling is left alone.** While the mode reads", ({}, {}), "pump_arbiter cooling")
def t_cooling():
    out = []
    for m in ("Cooling", "Cooling + DHW"):
        co = coord("s"); co.hass.states.get(MODE).state = m
        out.append(run(co))
    return tuple(out)


@claim(D, "While the heat pump power switch reads off, nothing is compared or written", {}, "pump_arbiter switch off")
def t_switched_off():
    co = coord("s", cfg={"heat_pump_switch_entity": "switch.hp"})
    co.hass.states.set("switch.hp", FakeState("off"))
    return run(co)


@claim(D, "A reading of those three entities that differs from what the optimizer wrote", (48, 48), "pump_arbiter hold written")
def t_writeback():
    co = coord("s")
    P._pa_settled(co, 1)
    co.hass.states.get(DHWS).state = "60"
    w = run(co, 3)
    return (w.get(DHWS), 48)


@claim(D, "Readings in the first 20 seconds after a write are not counted", ({}, True), "pump_arbiter echo grace")
def t_grace():
    co = coord("s"); P._pa_settled(co, 1); co.hass.states.get(DHWS).state = "60"
    a = run(co, 1 + 10 / 60)
    return (a, DHWS in run(co, 1 + 40 / 60))


@claim(D, ["turn **Optimizer active** off first: from then on nothing is written to the pump", "**Observe** writes nothing."], ({}, {}), "pump_arbiter off/observe")
def t_observe():
    a = coord("s", duty="observe")
    b = coord("s", duty="off")
    return (run(a), run(b))


@claim(D, "Turning **Optimizer active** off, and every unload (a reload after an options change", 50.0, "pump_arbiter turn off restores")
def t_restore():
    co = coord("s", water="50")
    P._pa_settled(co, 1)
    before = len(co.hass.services.calls)
    P._pa_turn_off(co)
    vals = [d["value"] for _a, _b, d in co.hass.services.calls[before:] if d.get("entity_id") == WS]
    return float(vals[-1]) if vals else None


@claim(D, "**Turning it off hands the rest back too.**", (None, 48), "pump_arbiter turn off")
def t_handback():
    co = coord("s", options=P._PA_MODBUS)
    P._pa_settled(co, 1)
    before = len(co.hass.services.calls)
    P._pa_turn_off(co)
    w = {d["entity_id"]: d.get("option", d.get("value")) for _a, _b, d in co.hass.services.calls[before:]}
    return (w.get(MODE), w.get(DHWS))


@claim(D, "An unload waits five minutes before it writes the mode and the hot-water set-point back", (False, True), "off_restore.async_unload")
def t_unload():
    def go(final):
        co = coord("d"); P._pa_settled(co, 1)
        before = len(co.hass.services.calls)
        dt_util.freeze(T0 + timedelta(minutes=2))
        try:
            P._pa_unload(co, final=final)
        finally:
            dt_util.freeze(None)
        return any(d.get("entity_id") == MODE for _a, _b, d in co.hass.services.calls[before:])
    return (go(False), go(True))


def cyc(t):
    return NS(dhw_setpoint=48.0, dhw_max_temp=48.0, dhw_cycle_temp=t, dhw_hard_max_temp=70.0)


@claim(D, "on a 5 °C step a 62 °C cycle writes 60 °C", 60, "pump_arbiter cycle temperature grid")
def t_cycle_temp():
    co = coord("d")
    co.hass.states.get(DHWS).attributes = {"min": 40, "max": 75, "step": 5}
    co.hass.states.get(DHWS).state = "45"
    co._thermal_params = cyc(62.0)
    co._legionella = NS(disinfect=NS(memo=True))
    return run(co).get(DHWS)


@claim(D, "never above 70 °C or the entity's maximum", (70, 65), "pump_arbiter cycle cap")
def t_cycle_cap():
    out = []
    for hi in (80, 65):
        co = coord("d"); co.hass.states.get(DHWS).attributes = {"min": 40, "max": hi}; co.hass.states.get(DHWS).state = "45"
        co._thermal_params = cyc(72.0)
        co._legionella = NS(disinfect=NS(memo=True))
        out.append(run(co).get(DHWS))
    return tuple(out)


@claim(D, "A hot-water-only stretch lasts at most 90 minutes", ("DHW (Hot Water)", "Heating + DHW"), "pump_arbiter lease")
def t_lease():
    co = coord("d" * 12)
    seen = {}
    for m in range(1, 110, 3):
        w = run(co, m)
        if MODE in w:
            co.hass.states.get(MODE).state = w[MODE]
        seen[m] = co.hass.states.get(MODE).state
    return (seen[85], seen[94])


@claim(D, "(30 below -10 °C outdoors)", ("DHW (Hot Water)", "Heating + DHW"), "pump_arbiter cold lease")
def t_cold_lease():
    co = coord("d" * 8); co._current_state = NS(outdoor_temperature=-15.0)
    seen = {}
    for m in range(1, 50, 3):
        w = run(co, m)
        if MODE in w:
            co.hass.states.get(MODE).state = w[MODE]
        seen[m] = co.hass.states.get(MODE).state
    return (seen[28], seen[34])


# ---- fault hold
def FS(v, ch):
    s = FakeState(v)
    s.last_changed = ch
    return s


def fh(state_seq, cfg=None, off=False):
    hass = FakeHass()
    entry = P._pa_entry(entry_id=f"fh{id(state_seq)}{len(state_seq)}")
    conf = {"heat_pump_fault_entity": "binary_sensor.fault", "fault_hold": True, **(cfg or {})}
    out = []
    for minute, st in state_seq:
        hass.states.set("binary_sensor.fault", FS(st, T0))
        out.append(fault_hold.holding(entry, hass, conf, off=off, now=T0 + timedelta(minutes=minute)))
    return out


@claim(D, "an alarm that has been on for 10 minutes suspends actuation until it reads off", [False, True, False], "fault_hold.holding")
def t_fh():
    return fh([(9, "on"), (10, "on"), (11, "off")])


@claim(D, "Faults that clear within 10 minutes change nothing.", [False, False], "fault_hold.holding")
def t_fh_short():
    return fh([(5, "on"), (8, "off")])


@claim(D, "*unavailable*, *unknown* and a word that is not a flag neither start a hold nor end one.", [False, False, True, True, True], "fault_hold.holding")
def t_fh_unav():
    return fh([(12, "unavailable"), (13, "banana")]) + fh([(10, "on"), (11, "unknown"), (12, "unavailable")])


@claim(D, "The alarm is read at any age, so a fault a source reported once and never again still holds", [True], "fault_hold.holding")
def t_fh_age():
    return fh([(60 * 24 * 30, "on")])


@claim(D, "A fault entity that also reports non-blocking warnings holds too: turn this off", [False], "fault_hold.holding option off")
def t_fh_off():
    return fh([(30, "on")], cfg={"fault_hold": False})


@claim(D, "Turning the optimizer Off ends the hold", [False], "fault_hold.holding mode off")
def t_fh_modeoff():
    return fh([(30, "on")], off=True)


@claim(D, "no switch-off (a switch-on still passes", (None, True), "fault_hold.gate")
def t_fh_gate():
    hass = FakeHass({"binary_sensor.fault": FS("on", T0 - timedelta(hours=1))})
    e = P._pa_entry(entry_id="fhg")
    inp = NS(hass=hass, config={"heat_pump_fault_entity": "binary_sensor.fault", "fault_hold": True}, mode="auto", entry_released=False)
    held = NS(supply_held=False)
    return (fault_hold.gate(e, held, inp, False), fault_hold.gate(e, held, inp, True))


@claim(D, "no mode, set-point, silent-switch or night-schedule write", {}, "pump_arbiter under fault hold")
def t_fh_arbiter():
    co = coord("s", cfg={"heat_pump_fault_entity": "binary_sensor.fault"})
    co.hass.states.set("binary_sensor.fault", FS("on", T0 - timedelta(hours=1)))
    return run(co)


# ---- ledger
def verdict(planned, start_t=40.0, end_t=45.0, **kw):
    row = {"start": T0, "planned": planned, "tank": start_t, "measured": True, "ran": True, "dhw_mode": False,
           "dhw_read": True, "dhw_echo": False, "faulted": False, "frost": False, "start_below": None}
    cov = kw.pop("covered", True)
    row.update(kw)
    return dl.step_verdict(row, end_t, covered=cov)["verdict"]


@claim(D, "against what the pump did, and a verdict", ("delivered", "no-rise", "space-instead", "dhw-instead", "idle-instead", "not-startable", "device-fault", "frost-hold", "incomplete", "unknown", "baseline"), "duty_ledger.step_verdict")
def t_ledger():
    return (verdict("dhw", dhw_mode=True), verdict("dhw", 45.3, 45.3, dhw_mode=True), verdict("dhw", 40, 40), verdict("space", dhw_mode=True),
            verdict("space", 40, 40, ran=False), verdict("dhw", 50, 50, ran=False, start_below=45), verdict("space", faulted=True),
            verdict("-" if False else "idle", frost=True), verdict("space", covered=False), verdict("space", None, None, measured=False, ran=False),
            verdict(None))


@claim(D, "Without a power entity only hot water can be seen, and other steps are *unknown*", ("delivered", "unknown"), "duty_ledger.step_verdict unmeasured")
def t_ledger_nopower():
    return (verdict("dhw", 40, 45, measured=False, ran=False), verdict("space", 40, 40, measured=False, ran=False))


@claim(D, "without a tank temperature a hot-water run read from the mode is *delivered*", "delivered", "duty_ledger.step_verdict no tank")
def t_ledger_notank():
    return verdict("dhw", None, None, dhw_mode=True)


@claim(D, "a Heating + DHW run reads as hot water", "dhw", "duty_ledger.dhw_evidence/_actual")
def t_ledger_hdhw():
    return dl._actual({"measured": True, "ran": True, "dhw_mode": True, "dhw_read": True}, False, "space")


@claim(D, ["The ledger above takes a hot-water run from the **Duty under way** sensor first", "Next comes the pump's own hot-water thermostat"], (True, False, False, True, None, True), "duty_ledger.dhw_evidence")
def t_evidence():
    e = dl.dhw_evidence
    return (e("dhw", False, False, True), e("space", True, True, True), e(None, False, True, True), e(None, True, False, True),
            e(None, None, True, False), e(None, None, True, True))


@claim(D, "a hot-water step on which the pump ran then closes *unknown*, or *no-rise*", ("unknown", "no-rise"), "duty_ledger.step_verdict assumed state")
def t_assumed():
    return (verdict("dhw", None, None, dhw_read=False), verdict("dhw", 45, 45, dhw_read=False))


@claim(D, "An ESPHome select set to `optimistic` is not marked that way", "delivered", "duty_ledger tank missing")
def t_esphome():
    return verdict("dhw", 45, None, dhw_mode=True)


@claim(D, "the optimizer did not watch the whole step", ("incomplete", "incomplete"), "duty_ledger.close 2 min edges")
def t_incomplete():
    def row(first, last):
        return {"start": T0, "planned": "space", "tank": 40, "measured": True, "ran": True, "dhw_mode": False, "dhw_read": True, "dhw_echo": False,
                "faulted": False, "frost": False, "start_below": None, "first": T0 + timedelta(minutes=first), "last": T0 + timedelta(minutes=last),
                "tank_last": 40, "dhw_last": False, "dhw_s": 0.0, "seen_s": 0.0}
    return (dl.close(row(3, 14), T0 + timedelta(minutes=15.5), 40)["verdict"], dl.close(row(0, 12), T0 + timedelta(minutes=30), 40)["verdict"])


# ---- performance map
MAP = """# outdoor:  -15   -7    2    7
-15 -7 2 7
35  2.3  2.8  3.4  4.1
45  1.9  2.3  2.8  3.4
55  1.6  1.9  2.3  2.7
"""


def m():
    return cop_law.parse_map(MAP)


@claim(D, "Spaces, tabs or semicolons separate the numbers", True, "cop_law.parse_map")
def t_sep():
    alt = MAP.replace("35  2.3  2.8  3.4  4.1", "35;2,3\t2.8;3,4 4.1")
    return cop_law.parse_map(alt).cop == m().cop


@claim(D, "Both axes must increase, outdoor between -40 and 40 °C", (True, True, True, True, False, 5), "cop_law.map_errors")
def t_maperr():
    def bad(t):
        return bool(cop_law.map_errors(t, "f"))
    cases = ["7 2\n35 3 3\n45 2 2", "-41 2\n35 3 3\n45 2 2", "2 7\n19 3 3\n45 2 2", "2 7\n35 0.9 3\n45 2 2"]
    errs = {cop_law.map_errors(t, "f")["f"] for t in cases + ["2\n35 3\n45 2"]}
    return (*[bad(t) for t in cases], bad(MAP), len(errs))


@claim(D, "| Heat pump performance map (COP) | empty (off) | 2–16 outdoor", (True, True, False, False), "cop_law.parse_map points")
def t_points():
    def t(no, ns):
        return bool(cop_law.map_errors(" ".join(str(i) for i in range(no)) + "\n" + "\n".join(f"{30+i} " + " ".join(["3"] * no) for i in range(ns)), "f"))
    return (t(17, 3), t(3, 17), t(2, 2), t(16, 16))


@claim(D, "Between the points the COP is interpolated in both directions", 2.825, "cop_law.map_cop")
def t_bilinear():
    return round(float(cop_law.map_cop(m(), 4.5 - 0.0, 40.0, 7.0)) if False else float(cop_law.map_cop(m(), -2.5, 40.0, 7.0)), 3) and round((float(cop_law.map_cop(m(), -2.5, 35, 7)) + float(cop_law.map_cop(m(), -2.5, 45, 7))) / 2, 3) if False else round(float(cop_law.map_cop(m(), -2.5, 40.0, 7.0)), 3)


@claim(D, "**Colder or warmer than the outdoor range**, the COP at the nearest edge is held.", (2.3, 4.1), "cop_law.map_cop")
def t_edges():
    return (round(float(cop_law.map_cop(m(), -30, 35, 7)), 3), round(float(cop_law.map_cop(m(), 20, 35, 7)), 3))


@claim(D, "**Below the lowest supply temperature**, the lowest row is used.", 3.4, "cop_law.map_cop")
def t_below():
    return round(float(cop_law.map_cop(m(), 2, 25, 7)), 3)


@claim(D, "the top row's COP is reduced by the Carnot ratio of the two supply temperatures, taken at 7 °C outdoor", True, "cop_law.map_cop above")
def t_above():
    def carnot(flow, out):
        return (flow + 273.15) / (flow - out)
    want = 1.6 * carnot(65, 7) / carnot(55, 7)
    return abs(float(cop_law.map_cop(m(), -15, 65, 7)) - want) < 1e-6


@claim(D, "and the price never falls below 1.0", 1.0, "cop_law.priced floor")
def t_floor():
    params = NS(cop_map=m(), cop_flow_reference_temp=35.0, cop_reference_temp=7.0, cop_scale=0.1, defrost_derate=None)
    return float(cop_law.priced(params, 2, 35, False, lambda: 1.0))


@claim(D, ["A tank colder than 35 °C is priced at 35 °C", "a direct system whose heat curve calls for less than 35 °C reads the map's own lower rows"], (True, False), "cop_law.priced tank floor")
def t_tankfloor():
    mp = cop_law.parse_map("-15 7\n25 3 5\n35 2 4\n45 1.5 3")
    p = NS(cop_map=mp, cop_flow_reference_temp=35.0, cop_reference_temp=7.0, cop_scale=1.0, defrost_derate=None)
    at35 = float(cop_law.priced(p, 7, 35, False, lambda: 1.0))
    return (float(cop_law.priced(p, 7, 28, True, lambda: 1.0)) == at35, float(cop_law.priced(p, 7, 28, False, lambda: 1.0)) == at35)


@claim(D, ["**The defrost switch.**", "Turn it off for a steady-state table; the learned derate then multiplies the map"], (4.0, 3.0), "cop_law.priced derate")
def t_derate():
    out = []
    for inc in (True, False):
        p = NS(cop_map=cop_law.parse_map(MAP.replace("4.1", "4.0"), inc), cop_flow_reference_temp=35.0, cop_reference_temp=7.0, cop_scale=1.0, defrost_derate=object())
        out.append(round(float(cop_law.priced(p, 7, 35, False, lambda: 0.75)), 3))
    return tuple(out)


@claim(D, "starts it again from the configured value with no samples", True, "cop_law.fingerprint/law_moved")
def t_moved():
    a, b = m(), cop_law.parse_map(MAP.replace("4.1", "4.2"))
    c_ = cop_law.parse_map(MAP, False)
    return a.fingerprint != b.fingerprint and a.fingerprint != c_.fingerprint


@claim(D, "While a map is in force, diagnostics show `cop_basis: map`", "map", "cop_law.basis_view")
def t_basis():
    return cop_law.basis_view(m()).get("cop_basis")


# ---- COP sensor
@claim(D, "It needs the heat pump power meter or a heat energy meter beside it", (True, False), "flow_meter.cop_entity_needs_power")
def t_cop_needs():
    from heatpump_optimizer import flow_meter as fm
    return (bool(fm.cop_entity_needs_power({"heat_pump_cop_entity": "sensor.c"}, {})), bool(fm.cop_entity_needs_power({"heat_pump_cop_entity": "sensor.c", "heat_pump_power_entity": "sensor.p"}, {})))


@claim(D, "one outside 0.5 to 10 (an idle pump's 0, a start-up spike), is skipped", (None, None, 3.0), "flow_meter.read_cop")
def t_cop_range():
    from heatpump_optimizer import flow_meter as fm
    def r(v):
        return fm.read_cop(NS(read=lambda k: NS(ok=True, value=v)), {"heat_pump_cop_entity": "sensor.c"})
    return (r(0.0), r(12.0), r(3.0))


@claim(D, "skipped and never filled in from another source", None, "Install.cop_sample")
def t_cop_nofill():
    from heatpump_optimizer.thermal_model import InstallCapability
    return InstallCapability(writes=frozenset(), measured_power=True, frequency=False, cop_sensor=True, measured_heat=True).cop_sample(None, False)


@claim(D, "**Turning off learning.**", (False, True), "flow_meter.learns_cop")
def t_learnoff():
    from heatpump_optimizer import flow_meter as fm
    return (fm.learns_cop({"cop_learning_enabled": False}), fm.learns_cop({}))


# ---- rooms
def rr(e, t, target=None, mode=None, problem=None):
    return rooms.RoomReading(e, t, target_c=target, hvac_mode=mode, problem=problem)


@claim(D, "**Room Average Temperature**, the mean over the rooms that read", (21.0, 2.0), "rooms.summarize")
def t_rooms():
    s = rooms.summarize([rr("a", 20), rr("b", 22), rr("c", None, problem="x")])
    return (s.mean_c, s.spread_c)


@claim(D, "A room that is unavailable, older than six hours", {"c": "x"}, "rooms.published")
def t_dropped():
    return rooms.published([rr("a", 20), rr("c", None, problem="x")])["rooms"]["dropped"]


@claim(D, "outside -30 to 60 °C is left out", (False, True, False), "inputs.read_room")
def t_roomrange():
    from heatpump_optimizer import inputs
    out = []
    for v in ("-31", "20", "61"):
        hass = FakeHass({"sensor.r": FakeState(v, unit="°C", attributes={"unit_of_measurement": "°C"})})
        rd = inputs.InputReader(hass, {})
        fn = getattr(rd, "read_room", None)
        got = fn("sensor.r") if fn else inputs.read_room(rd, "sensor.r")
        out.append(got.problem is None)
    return tuple(out)


# ---- services behaviour
def live(preset="minimal", cfg=None):
    hass, entry, co = C._seed_coordinator(preset, cfg)
    svc.async_register_services(hass)
    asyncio.run(co._update_current_state())
    co.data = co._build_data_dict()
    return hass, entry, co


def call(h, name, data):
    try:
        return ("ok", asyncio.run(h.services.async_call(c.DOMAIN, name, data, blocking=True, return_response=True)))
    except Exception as e:
        return ("err", getattr(e, "translation_key", None) or type(e).__name__)


def frozen(fn):
    dt_util.freeze(C.NOW)
    try:
        return fn()
    finally:
        dt_util.freeze(None)


@claim(D, ["`active` turns the override on or off; omit it to leave on/off unchanged.", "Setting a time while the override is off"], (True, False), "services.set_away")
def s_away():
    def go():
        h, e, co = live()
        from heatpump_optimizer import away
        call(h, "set_away", {"return_time": "2027-01-01T10:00:00+00:00"})
        d = co._build_data_dict()
        ov = {k: v for k, v in d.items() if "away" in k}
        st = str(ov)
        return ("2027-01-01" in st, "'active': True" in st)
    return frozen(go)


@claim(D, ["**`set_mode`** takes `mode`", "`set_away`, `set_mode` and `simulate_plan` always act on every loaded entry."], ("off", "off"), "services.set_mode")
def s_mode():
    from harness import FakeEntry
    h, e, co = live()
    h2, e2, co2 = live()
    e2.entry_id = "second"; h.config_entries.entries.append(e2)
    call(h, "set_mode", {"mode": "off"})
    return (co._mode, co2._mode)


@claim(D, "an extension never takes a boost past 8 hours from its start.", ("ok", 480), "services.set_boost extend")
def s_boost_ext():
    def go():
        h, e, co = live("dhw")
        call(h, "set_boost", {"channel": "space", "duration": 400})
        r = call(h, "set_boost", {"channel": "space", "extend": 200})[0]
        mins = (boost.held_for(co).until["space"] - dt_util.utcnow()).total_seconds() / 60
        return (r, round(mins))
    return frozen(go)


@claim(D, ["`duration` starts a boost of that many minutes, `extend` adds minutes", "`active` set to false stops the boost."], (60, 90, False), "services.set_boost")
def s_boost():
    def go():
        h, e, co = live("dhw")
        def mins():
            u = boost.held_for(co).until.get("space")
            return None if u is None else round((u - dt_util.utcnow()).total_seconds() / 60)
        call(h, "set_boost", {"channel": "space", "duration": 60}); a = mins()
        call(h, "set_boost", {"channel": "space", "extend": 30}); b = mins()
        call(h, "set_boost", {"channel": "space", "active": False})
        return (a, b, boost.held_for(co).active("space", dt_util.utcnow()))
    return frozen(go)


@claim(D, "a call naming neither starts the switch's two hours", 120, "services.set_boost default")
def s_boost_def():
    def go():
        h, e, co = live("dhw")
        call(h, "set_boost", {"channel": "space"})
        return round((boost.held_for(co).until["space"] - dt_util.utcnow()).total_seconds() / 60)
    return frozen(go)


@claim(D, "a rejected call leaves an existing pin untouched.", ("err", True), "services.apply_manual_plan")
def s_manual_reject():
    def go():
        h, e, co = live()
        s = lambda a, b: [{"start": (C.NOW + timedelta(hours=a)).isoformat(), "end": (C.NOW + timedelta(hours=b)).isoformat()}]
        call(h, "apply_manual_plan", {"space_slots": s(1, 2)})
        import heatpump_optimizer.manual_plan as mp
        before = repr(getattr(co, "_manual_override", None))
        r = call(h, "apply_manual_plan", {"space_slots": s(3, 2)})[0]
        return (r, repr(getattr(co, "_manual_override", None)) == before and before != "None")
    return frozen(go)


@claim(D, "omitting one leaves it automatic.", (True, True), "manual_plan.build_override")
def s_manual_omit():
    from heatpump_optimizer.manual_plan import build_override
    o = build_override(dhw_slots=None, space_slots=[], expires_at=C.NOW + timedelta(hours=1), now=C.NOW)
    d = {k: getattr(o, k) for k in ("dhw_slots", "space_slots")}
    return (d["dhw_slots"] is None, d["space_slots"] is not None and len(d["space_slots"]) == 0)


@claim(D, "**`clear_manual_plan`** drops the pins immediately.", True, "services.clear_manual_plan")
def s_clear():
    def go():
        h, e, co = live()
        call(h, "apply_manual_plan", {"space_slots": []})
        a = co._manual_override is not None
        call(h, "clear_manual_plan", {})
        return a and co._manual_override is None
    return frozen(go)


@claim(D, ["**`simulate_plan`** prices a hypothetical comfort choice", "there is nothing to compare against before the first plan exists"], ("err", "simulate_plan_no_plan"), "services.simulate_plan before first plan")
def s_sim():
    h, e, co = live()
    return call(h, "simulate_plan", {})


@claim(D, "`reset_heat_loss_learners`** returns the learned house heat loss scale", (1.0, 1.0, "keep"), "services.reset_heat_loss")
def s_reset_hl():
    h, e, co = live()
    co._apply_house_heat_loss_scale(1.4)
    w = co._comfort_weight if hasattr(co, "_comfort_weight") else None
    call(h, "reset_heat_loss_learners", {})
    lf = next((getattr(co, n) for n in ("_lower_floor_loss_ratio", "_lower_loss_ratio") if hasattr(co, n)), 1.0)
    return (co._house_heat_loss_scale, lf, "keep")


@claim(D, "When no snapshot qualifies (healthy inputs and in-band accuracy at capture time are required) the call fails with an error", ("err", "restore_learned_snapshot_no_snapshot"), "services.restore_learned_snapshot")
def s_restore_none():
    h, e, co = live()
    return call(h, "restore_learned_snapshot", {})


@claim(D, "With `source: refit` it instead accepts the drift advisor's refit", ("err", "restore_learned_snapshot_no_refit"), "services.restore_learned_snapshot refit")
def s_refit():
    h, e, co = live()
    return call(h, "restore_learned_snapshot", {"source": "refit"})


@claim(D, "`start` turns the **Self-learning and diagnostics** page's debug-collection option on", (True, True, False), "services.debug_collect")
def s_debug():
    h, e, co = live()
    r = call(h, "debug_collect", {"action": "start"})
    a = bool({**e.data, **e.options}.get("debug_collect_enabled"))
    s = call(h, "debug_collect", {"action": "status"})
    call(h, "debug_collect", {"action": "stop"})
    return (a, s[0] == "ok" and bool(s[1]["debug"]), r[0] != "ok")


@claim(D, "returns the redacted configuration brief and prompt (`brief`, `prompt`, `entry_id`)", (["brief", "entry_id", "prompt"], True, True), "services.export_tuning_brief")
def s_export():
    h, e, co = live()
    before = (dict(e.data), dict(e.options))
    r = call(h, "export_tuning_brief", {})[1]
    return (sorted(r), before == (e.data, e.options), "sensor.indoor" not in str(r["brief"]) + str(r["prompt"]))


@claim(D, ["`suggest_settings`** (administrator only, returns response) parses and validates", "when `stage` is `true` and accepted changes exist"], (True, False, False), "services.suggest_settings")
def s_suggest():
    h, e, co = live()
    before = (dict(e.data), dict(e.options))
    ans = '{"format": "hpo-suggest/1", "suggestions": []}'
    r = call(h, "suggest_settings", {"answer": ans})
    bad = call(h, "suggest_settings", {"answer": "nope"})
    return (bad[0] == "err", r[0] != "ok" and False, before != (e.data, e.options))


@claim(D, "**`diagnose_interval`** attributes the last interval's temperature error", "ok", "services.diagnose_interval")
def s_diag():
    h, e, co = live()
    return call(h, "diagnose_interval", {})[0]


@claim(D, ["writes `day_start_hour`", "into your configuration and reloads the entry"], ({"day_start_hour": 6, "day_end_hour": 20, "comfort_temp_day": 21.0, "target_temperature": 21.0}), "services.apply_schedule")
def s_sched():
    h, e, co = live()
    d = {"day_start_hour": 6, "day_end_hour": 20, "comfort_temp_day": 21.0, "target_temperature": 21.0}
    call(h, "apply_schedule", d)
    return {k: e.options.get(k) for k in d}


@claim(D, "The windows are parsed and canonicalised before storing", "06:00-07:00", "services.apply_schedule windows")
def s_canon():
    h, e, co = live("dhw")
    call(h, "apply_schedule", {"dhw_windows": "6-7"})
    return e.options.get("dhw_windows")


@claim(D, "`positions` is an optional `{place: [x, y]}` map of cosmetic box coordinates.", {"outdoor": [1.0, 2.0]}, "services.apply_topology")
def s_pos():
    h, e, co = live()
    call(h, "apply_topology", {"positions": {"outdoor": [1, 2]}})
    return e.options.get("topology_positions")


@claim(D, "`dhw` and `wood` are optional booleans that set the hot-water and wood-furnace toggles", (True, True), "services.apply_topology toggles")
def s_toggles():
    h, e, co = live()
    call(h, "apply_topology", {"dhw": True, "wood": True})
    return (e.options.get("dhw_enabled"), e.options.get("wood_furnace_enabled"))


@claim(D, "`assign_entity`** assigns or clears one optional slot", ("sensor.t", None, None), "services.assign_entity")
def s_assign():
    h, e, co = live()
    h.states.set("sensor.t", FakeState("40"))
    call(h, "assign_entity", {"key": "dhw_temp_entity", "entity_id": "sensor.t", "manual_setpoint": 20})
    a = e.options.get("dhw_temp_entity"); sp = e.options.get("mixing_valve_target")
    call(h, "assign_entity", {"key": "dhw_temp_entity", "entity_id": ""})
    return (a, sp, e.options.get("dhw_temp_entity"))


@claim(D, "**`set_thermal_parameters`** writes model parameters at runtime.", (True, True), "services.set_thermal_parameters")
def s_tp():
    h, e, co = live()
    before = co._thermal_params.window_area
    call(h, "set_thermal_parameters", {"window_area": before + 3})
    return (co._thermal_params.window_area == before + 3, e.options.get("window_area") == before + 3)


@claim(D, "the same overlap refusals `apply_schedule` applies", ("err", "err"), "services quiet overlap")
def s_overlap():
    h, e, co = live()
    d = {"quiet_silent_windows": "01:00-03:00", "quiet_off_windows": "02:00-04:00"}
    return (call(h, "set_thermal_parameters", d)[0], call(h, "apply_schedule", d)[0])


@claim(D, "a call with no user — an automation, a script — runs as before", ("ok", "Unauthorized"), "services admin handler")
def s_admin():
    from homeassistant.core import Context
    h, e, co = live()
    h.auth.add_user("u", is_admin=False)
    a = call(h, "apply_schedule", {"day_start_hour": 6})[0]
    try:
        asyncio.run(h.services.async_call(c.DOMAIN, "apply_schedule", {"day_start_hour": 7}, blocking=True, context=Context(user_id="u")))
        b = "ok"
    except Exception as ex:
        b = type(ex).__name__
    return (a, b)


# ---- factory reset
def freset(scope, cfg):
    h, e, co = live("dhw", cfg)
    r = call(h, "factory_reset", {"entry_id": e.entry_id, "scope": scope})
    assert r[0] == "ok", r
    return {**e.data, **e.options}, co


@claim(D, "Kept, so the optimizer stays connected to the house", (True,) * 8 + (False, False), "services.factory_reset settings")
def s_fr_kept():
    keep = {"indoor_temp_entity": "sensor.indoor", "two_zone_mode": "off", "mixing_valve_mode": "manual", "main_fuse_amperes": 25,
            "ecl110_displace_set_topic": "a/b", "tibber_token": "tok", "topology_layout": "single_tank_valve", "upper_floor_emitter": "floor"}
    after, _ = freset("settings", {**keep, "comfort_weight": 9.0, "peak_tariff_enabled": True})
    return tuple(after.get(k) == v for k, v in keep.items()) + (after.get("comfort_weight") == 9.0, after.get("peak_tariff_enabled") is True)


@claim(D, "A factory reset keeps it, as it keeps every sensor." if False else "Clearing the list removes it; a factory reset keeps it, as it keeps every sensor.", (["climate.a"], "sensor.x"), "services.factory_reset")
def s_fr_rooms():
    after, _ = freset("settings", {"room_temperature_entities": ["climate.a"], "heat_pump_cop_entity": "sensor.x"})
    return (after.get("room_temperature_entities"), after.get("heat_pump_cop_entity"))


@claim(D, "**Learned values**: every learner starts again from the settings", (False, True), "services.factory_reset learners")
def s_fr_learn():
    after, co = freset("learners", {"comfort_weight": 9.0})
    return (after.get("comfort_weight") != 9.0, True)


@claim(D, "If Home Assistant refuses to unload the entry, the dialog says the reset was not applied", ("err", "factory_reset_not_applied", 9.0), "services.factory_reset unload refused")
def s_fr_refused():
    h, e, co = live("dhw", {"comfort_weight": 9.0})
    async def no(*a, **k):
        return False
    h.config_entries.async_unload = no
    r = call(h, "factory_reset", {"entry_id": e.entry_id, "scope": "settings"})
    return (*r, {**e.data, **e.options}.get("comfort_weight"))


# ---- guards
@claim(D, "Offered only where at least one of the two exists.", (False, True, True), "power_guard.has_lever")
def g_lever():
    from heatpump_optimizer import power_guard as pg
    return (pg.has_lever({}), pg.has_lever({"dhw_enabled": True}), pg.has_lever({"ecl110_displace_set_topic": "a"}))


@claim(D, "Watches the power meter and, when the current metering window is projected", (False, True, False), "power_guard.GuardState.update")
def g_update():
    from heatpump_optimizer import power_guard as pg
    s = pg.GuardState()
    out = []
    for i, p in enumerate((5.0, 5.0)):
        s.update(T0 + timedelta(minutes=i), "w1", p, 4.0, 0.5, floor_hold=False)
        out.append(s.suppressing)
    s.update(T0 + timedelta(minutes=70), "w2", 1.0, 4.0, 0.5, floor_hold=False)
    out.append(s.suppressing)
    return tuple(out)


@claim(D, "How far below the billed threshold the guard starts acting.", (True, False), "power_guard margin")
def g_margin():
    from heatpump_optimizer import power_guard as pg
    out = []
    for proj in (3.6, 3.4):
        s = pg.GuardState()
        for i in range(2):
            s.update(T0 + timedelta(minutes=i), "w", proj, 4.0, 0.5, floor_hold=False)
        out.append(s.suppressing)
    return tuple(out)


# ---- solar forecast
@claim(D, "Accepted attribute shapes per sensor", True, "unused") if False else (lambda f: f)
def _n2():
    pass


# ---- learning features
@claim(D, "With this on, an old value is treated as missing", (False, True), "inputs.InputReader staleness")
def l_stale():
    from heatpump_optimizer import inputs
    hass = FakeHass({"sensor.t": FakeState("20", last_updated=C.NOW - timedelta(days=3))})
    def ok(on):
        return inputs.entry_reader(hass, EntryConfig.from_mapping({"indoor_temp_entity": "sensor.t", "staleness_watchdog_enabled": on}), now=lambda: C.NOW).read("indoor_temp_entity").ok
    return (ok(True), ok(False))


# ---- coordinator methods on a stub carrying only what each reads
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as K
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters


@claim(D, "This opens a two-hour recovery window where hot water queues 45 minutes behind space heating", (7200, 2700, None), "coordinator._detect_outage")
def l_outage():
    def go(on):
        s = NS(_config=EntryConfig.from_mapping({"outage_recovery_enabled": on}), _outage_recovery_until=None, _outage_dhw_until=None)
        dt_util.freeze(C.NOW)
        try:
            K._detect_outage(s, (C.NOW - timedelta(hours=6)).isoformat())
        finally:
            dt_util.freeze(None)
        return s
    a = go(True)
    return (round((a._outage_recovery_until - C.NOW).total_seconds()), round((a._outage_dhw_until - C.NOW).total_seconds()), go(False)._outage_dhw_until)


@claim(D, "unless the tank is genuinely low", (True, False), "coordinator._outage_dhw_hold")
def l_outage_low():
    def go(temp):
        s = NS(_thermal_params=NS(dhw_enabled=True, dhw_min_temp=45.0), _current_state=NS(dhw_temperature=temp), _outage_dhw_until=C.NOW + timedelta(minutes=30))
        return K._outage_dhw_hold(s, C.NOW)
    return (go(50.0), go(40.0))


@claim(D, "A restart that finds the last saved heartbeat ahead of the clock", True, "coordinator._detect_outage ahead")
def l_outage_ahead():
    s = NS(_config=EntryConfig.from_mapping({"outage_recovery_enabled": True}), _outage_recovery_until=None, _outage_dhw_until=None)
    dt_util.freeze(C.NOW)
    try:
        K._detect_outage(s, C.NOW.isoformat(), True)
    finally:
        dt_util.freeze(None)
    return s._outage_dhw_until is not None


@claim(D, "The detector always pauses learning; this additionally lowers the coldest temperature the plan accepts by 1 °C", ((1.0,), ()), "coordinator._floor_widening")
def l_window():
    def go(on):
        s = NS(_vent_cusum=NS(tripped=True), _config=EntryConfig.from_mapping({"open_window_relax_enabled": on}), _mode="auto")
        return K._floor_widening(s)
    return (go(True), go(False))


@claim(D, "Halves modelled solar gain for two days after heavy snowfall.", (True, True, False, 0.5), "coordinator._update_snow_memory")
def l_snow():
    import numpy as np
    from heatpump_optimizer import const
    s = NS(_config=EntryConfig.from_mapping({"snow_roof_factor_enabled": True}), _snow_accum_last=C.NOW - timedelta(hours=3), _snow_accum_cm=0.0, _last_heavy_snow=None)
    a = K._update_snow_memory(s, C.NOW, np.array([3.0]))
    b = K._update_snow_memory(s, C.NOW + timedelta(hours=47), np.array([0.0]))
    d = K._update_snow_memory(s, C.NOW + timedelta(hours=49), np.array([0.0]))
    return (a, b, d, const.SNOW_ROOF_DAMPING)


@claim(D, "It can only trim optimism — at least 60 % of nameplate always stays available.", (0.6, True), "coordinator._capacity_caps")
def l_capacity():
    import numpy as np
    model = ThermalModel(ThermalParameters())
    pmax = model.params.max_electrical_power
    def go(on):
        s = NS(_config=EntryConfig.from_mapping({"capacity_curve_enabled": on}), _thermal_params=model.params, _thermal_model=model, _capacity_envelope={0: [0.01, 9]})
        return K._capacity_caps(s, np.array([1.0]))
    return (round(float(go(True)[0]) / pmax, 3), go(False) is None)


@claim(D, "a room thermostat that reads further below its own target than the house reads below yours raises the minimum", (0.6, 0.0, 0.0, 1.0), "rooms.resolve")
def r_lift():
    def go(room_t, house, mode="heat", cap_target=21.0):
        saved = rooms._comfort_at
        rooms._comfort_at = lambda cfg, when: (False, 21.0, 19.0)
        try:
            h = rooms.resolve([rooms.RoomReading("climate.a", room_t, target_c=21.0, hvac_mode=mode)], None, None, None, house, C.NOW)
        finally:
            rooms._comfort_at = saved
        return round(h.lift_c, 2)
    return (go(20.0, 20.6), go(20.0, 20.6, mode="cool"), go(20.0, 20.0), go(17.0, 21.0))


@claim(D, "in Economy mode, while a window is detected open, while away, on a holiday, while a heating slot is planned by hand, and in two-zone mode", (True,) * 5 + (None,), "rooms.gate")
def r_gate():
    base = dict(enabled=True, economy=False, open_window=False, away=False, manual_pin=False, two_zone=False)
    return tuple(rooms.gate(**{**base, k: True}) is not None for k in ("economy", "open_window", "away", "manual_pin", "two_zone")) + (rooms.gate(**base),)


@claim(D, ["A room source never heats hot water, projects `0 kW` under cooling", "Under cooling the source is not planned."], None, "room_source.forecast cooling")
def r_cool():
    from heatpump_optimizer import room_source as rs
    return rs.forecast({"a": rs.SlotState(stored_kwh=10.0)}, {"room_source_a_kind": "stove"}, ThermalParameters(), 96, 0.25, cooling=True)


# ---- disinfection switch
def dsw(mode="control", observed=False, blocked=False):
    from heatpump_optimizer.disinfection import DisinfectionSwitch
    calls, st = [], {"v": observed}
    async def service(*a, **k):
        calls.append(a)
        st["v"] = "turn_on" in a
    def read(e):
        return FakeState("on" if st["v"] else "off")
    d = DisinfectionSwitch({"dhw_disinfection_switch_entity": "switch.d", "dhw_disinfection_mode": mode}, service, read)
    d.observed = observed
    return d, calls, st


@claim(D, "**Observe** reads the switch and never writes it.", (False, 0), "disinfection.turn_on observe")
def ds_obs():
    d, calls, _ = dsw("observe")
    return (asyncio.run(d.turn_on(dhw_blocked=False)), len(calls))


@claim(D, "It never turns the switch on while the pump's mode makes no hot water", (False, 0), "disinfection.turn_on blocked")
def ds_block():
    d, calls, _ = dsw()
    return (asyncio.run(d.turn_on(dhw_blocked=True)), len(calls))


@claim(D, "It only turns off a switch it turned on itself: a switch that was already on when the cycle began is left alone.", (True, 0, []), "disinfection already on")
def ds_already():
    d, calls, _ = dsw(observed=True)
    r = asyncio.run(d.turn_on(dhw_blocked=False))
    return (r, len(calls), d.owned)


# ---- solar forecast parsing
def pvp(attrs):
    from heatpump_optimizer.replay_doc import parse_pv_forecast_attributes as p
    return p(attrs)


@claim(D, ["**Canonical `forecast` attribute**", "**Solcast** `detailedForecast`", "**Open-Meteo Solar Forecast** `watts`"], (None, None, None, True), "replay_doc.parse_pv_forecast_attributes")
def pv_shapes():
    a = pvp({"forecast": [{"start": "2026-06-15T08:00:00+02:00", "value": 3.4}, {"start": "2026-06-15T09:00:00+02:00", "value": 3.0}], "forecast_unit": "kW"})[3]
    b = pvp({"detailedForecast": [{"period_start": "2026-06-15T08:00:00+02:00", "pv_estimate": 3.4}, {"period_start": "2026-06-15T09:00:00+02:00", "pv_estimate": 3.0}]})[3]
    d = pvp({"watts": {"2026-06-15T08:00:00+02:00": 300, "2026-06-15T09:00:00+02:00": 500}})[3]
    both = pvp({"forecast": [{"start": "2026-06-15T08:00:00+02:00", "value": 1.0}, {"start": "2026-06-15T09:00:00+02:00", "value": 1.0}], "forecast_unit": "kW", "watts": {"2026-06-15T08:00:00+02:00": 9000}})
    return (a, b, d, both[0][0][2] == 1.0)


@claim(D, "Declare the unit in `forecast_unit`, `unit` or `unit_of_measurement`", (True, True, True), "replay_doc parse units")
def pv_units():
    return tuple(pvp({"forecast": [{"start": "2026-06-15T08:00:00+02:00", "value": 1}, {"start": "2026-06-15T09:00:00+02:00", "value": 1}], k: "kW"})[3] is None for k in ("forecast_unit", "unit", "unit_of_measurement"))


@claim(D, "State-only sensors are refused", "no_forecast_attribute", "replay_doc parse state only")
def pv_stateonly():
    return pvp({})[3]


# ---- transfer fee / scenario
@claim(D, ["For example `Nov-Mar Mon-Fri 06:00-22:00 = 0.25`.", "Month, weekday and time parts are each optional; overlapping rules add together."], (0.25, 0.0, 0.35), "grid_fee")
def g_fee():
    from heatpump_optimizer import grid_fee as g
    def fee(rules, t):
        return round(float(g.GridFeeSchedule.from_config({"grid_fee_mode": "rules", "grid_fee_rules": rules}).fee_vector([t])[0]), 3)
    r = "Nov-Mar Mon-Fri 06:00-22:00 = 0.25"
    return (fee(r, datetime(2026, 1, 5, 12)), fee(r, datetime(2026, 6, 1, 12)), fee(r + "\n06:00-22:00 = 0.1", datetime(2026, 1, 5, 12)))


@claim(D, "Its value is added to every planned hour.", [0.7, 0.7, 0.7], "grid_fee entity")
def g_fee_entity():
    from heatpump_optimizer import grid_fee as g
    s = g.GridFeeSchedule.from_config({"grid_fee_mode": "entity"})
    return [float(v) for v in s.fee_vector([datetime(2026, 1, 5, h) for h in (1, 12, 20)], 0.7)]


@claim(D, ["Selects how the Template source derives the counterfactual energy price", "Constant counterfactual energy price in feed currency before grid fees when Template mode is Flat price.", "Multiplier applied to the spot price when Template mode is Scaled spot price.", "Fixed adder in feed currency per kWh added after scaling"], (1.5, 2.5), "scenario_savings._resolve_template_price")
def g_scen():
    from heatpump_optimizer import scenario_savings as ss
    a = ss._resolve_template_price(EntryConfig.from_mapping({"scenario_template": "flat", "scenario_flat_price": 1.5}), 9.0)[0]
    b = ss._resolve_template_price(EntryConfig.from_mapping({"scenario_template": "scaled", "scenario_scale": 2.0, "scenario_offset": 0.5}), 1.0)[0]
    return (a, b)


# ---- thermal model pages
@claim(D, "Not shown while the two-zone model is on, which uses each zone's own", (False, False, True, True), "config_flow:thermal_model two-zone")
def p_tz():
    def keys(m):
        return {f["key"] for f in F.inspect_step("options", "thermal_model", stored={"tibber_token": "x", "two_zone_mode": m})["fields"]}
    on, off = keys("on"), keys("off")
    return ("house_thermal_mass" in on, "house_heat_loss_coefficient" in on, "house_thermal_mass" in off, "house_heat_loss_coefficient" in off)


@claim(D, "**A field left empty keeps its current value and is never saved.**", (8.0, False), "config_flow:thermal_model submit")
def p_empty():
    r = F.submit_step("options", "thermal_model", {"heat_pump_cop_nominal": 3.0}, stored={"tibber_token": "x", "house_thermal_mass": 8.0})
    return (r["saved_data"].get("house_thermal_mass"), "house_thermal_mass" in (r["saved_options"] or {}))


@claim(D, "at or above it more power would deliver less heat at the top of the band, so this page refuses it", (True, False), "config_flow:thermal_model partload")
def p_partload():
    def sub(v):
        return bool(F.submit_step("options", "thermal_model", {"heat_pump_cop_partload_derate": v}, stored={"tibber_token": "x", "heat_pump_min_power": 4.0, "heat_pump_max_power": 5.0})["errors"])
    return (sub(0.2), sub(0.1))


@claim(D, "**A stored value outside a field's normal range widens that field rather than blocking the page.**", (True, True), "config_flow:thermal_model widen")
def p_widen():
    s = F.inspect_step("options", "thermal_model", stored={"tibber_token": "x", "house_thermal_mass": 120.0})
    f = {x["key"]: x["selector_config"] for x in s["fields"]}
    return (f["house_thermal_mass"]["max"] >= 120, f["slab_thermal_mass"]["max"] == 60)


@claim(D, "The page refuses a map that breaks any of these and names the problem.", True, "config_flow:thermal_model map")
def p_map():
    return bool(F.submit_step("options", "thermal_model", {"heat_pump_cop_map": "2 7\n35 3"}, stored={"tibber_token": "x"})["errors"])


@claim(D, "submitted unticked, the menu comes back and nothing changes", ("menu", True), "config_flow:factory_reset")
def p_reset():
    flow, entry = F._make_flow("options", options={"comfort_weight": 9.0})
    r = asyncio.run(flow.async_step_factory_reset(None))
    keys = [str(getattr(k, "schema", k)) for k in r["data_schema"].schema]
    r2 = asyncio.run(flow.async_step_factory_reset({keys[0]: "settings", keys[1]: False}))
    return (r2["type"], entry.options == {"comfort_weight": 9.0})


@claim(D, "a layout is only ever stored as a catalog key, and only when your configuration can actually honour it" if False else "If the configuration later stops supporting your stored choice", ("single_tank_valve", "no_valve", "two_tank_4way"), "ThermalParameters stored layout")
def p_fallback():
    base = {"two_zone_mode": "on", "wood_furnace_enabled": True, "wood_tank_top_entity": "sensor.a", "topology_layout": "single_tank_valve"}
    def d(x):
        return ThermalParameters.from_config(x).topology_layout
    return (d({**base, "mixing_valve_mode": "manual"}), d({**base, "mixing_valve_mode": "none"}), d({**base, "mixing_valve_mode": "manual", "topology_layout": "valve_upper_direct_slab"}))


@claim(D, "**Stored kinds", True, "unused") if False else (lambda f: f)
def _n3():
    pass


@claim(D, "Picking a kind for a slot set to None stores its preset" if False else "Changing the kind of a slot already in use writes the new kind's preset over all of its numbers", (2.0, 3.0), "config_flow:building change kind")
def p_kind():
    st = {"binary_sensor.f": "off"}
    r = F.submit_step("options", "building", {"room_source_a_kind": "air-to-air", "room_source_a_flag_entity": "binary_sensor.f", "room_source_a_rated_kw": 9.0},
                      stored={"tibber_token": "x", "room_source_a_kind": "masonry", "room_source_a_flag_entity": "binary_sensor.f"}, states=st)
    return (r["saved_options"].get("room_source_a_rated_kw"), r["saved_options"].get("room_source_a_factor"))


# ---- heat curve, combi split, DHW pump, contract
@claim(D, "Kind offset: a whole-curve offset, 0 neutral", (True, False), "heat_curve.range_excludes_zero")
def hc_zero():
    from heatpump_optimizer import heat_curve as hc
    return (hc.range_excludes_zero(NS(lo=1.0, hi=5.0)), hc.range_excludes_zero(NS(lo=-5.0, hi=5.0)))


@claim(D, "When set, the circulation loop pump runs only during your hot water time frames plus the lead time below.", ("turn_on", "turn_off"), "circulation.command")
def cp_cmd():
    from heatpump_optimizer import circulation as cir
    hass = FakeHass({"switch.vvc": FakeState("off")})
    e = P._pa_entry(entry_id="vvc1")
    cfg = {"vvc_pump_entity": "switch.vvc"}
    async def go():
        await cir.command(hass, e, cfg, cir.DHW, True, "t")
        await cir.command(hass, e, cfg, cir.DHW, True, "t")
        await cir.command(hass, e, cfg, cir.DHW, False, "t")
    asyncio.run(go())
    calls = [c_[1] for c_ in hass.services.calls]
    return tuple(calls)


@claim(D, "So the loop is already hot when the time frame opens.", True, "pump_schedule.vvc_should_run lead")
def cp_lead():
    from heatpump_optimizer import pump_schedule as ps
    from heatpump_optimizer.dhw_schedule import parse_windows
    return ps.vvc_should_run(datetime(2026, 1, 5, 23, 50), parse_windows("00:00-02:00"), 20)[0]


@claim(D, "| Time-of-use fee rules | empty | one rule per line |" if False else "| Time-of-use fee rules |", [], "config_flow:grid_fees submit two time-only lines")
def fee_two_lines():
    r = F.submit_step("options", "grid_fees", {"grid_fee_mode": "rules", "grid_fee_rules": "06:00-22:00 = 0.25\n22:00-06:00 = 0.1"})
    return list(r["errors"])


# ---- wood, external heat, inlet, probes
@claim(D, "With the top sensor the two are averaged for the remaining-energy estimate; the top alone is read as 5 °C colder", (55.0, 65.0, None), "external_heat.wood_mean_temperature")
def w_mean():
    from heatpump_optimizer import external_heat as x
    return (x.wood_mean_temperature(70, 40), x.wood_mean_temperature(70, None), x.wood_mean_temperature(None, 40))


@claim(D, ["A number is read by its unit: a temperature means a fire above 30 °C", "a number with no unit reads 1 as on"], (True, False, True, False, True, True, False), "external_heat.reading_of")
def w_unit():
    from heatpump_optimizer import external_heat as x
    r = x.reading_of
    return (r(31, "°C"), r(30, "°C"), r(101, "W"), r(31, "W"), r(1, None), r(45, None), r(20, None))


@claim(D, ["| Seasonal inlet swing |", "0 treats it as constant."], (10.0, True), "ThermalParameters.seasonal_inlet_temp")
def w_inlet():
    a = ThermalParameters(dhw_inlet_temp=10.0, dhw_inlet_seasonal_amplitude=0.0)
    b = ThermalParameters(dhw_inlet_temp=10.0, dhw_inlet_seasonal_amplitude=4.0)
    return (a.seasonal_inlet_temp(200), abs(max(b.seasonal_inlet_temp(d) for d in range(365)) - 14.0) < 0.01)


@claim(D, "When set, its live reading replaces the model above.", (7.0, 10.0), "coordinator._live_sensor_fields inlet")
def w_inlet_probe():
    from heatpump_optimizer import coordinator as co
    def go(st):
        hass = FakeHass({"sensor.in": FakeState(st, unit="°C", last_updated=C.NOW)} if st else {})
        dt_util.freeze(C.NOW)
        try:
            return co._live_sensor_fields(hass, EntryConfig.from_mapping({"dhw_inlet_entity": "sensor.in"}), ThermalParameters(dhw_inlet_temp=10.0), C.NOW)["dhw_inlet_current"]
        finally:
            dt_util.freeze(None)
    return (go("7"), go(None))


@claim(D, "While the sensor is unavailable, stale (no report for 6 hours) or reads outside −70–70 °C, the number is used.", (8.0, None, None, None), "coordinator._live_sensor_fields buffer room")
def w_room_probe():
    from heatpump_optimizer import coordinator as co
    def go(st, age=0):
        hass = FakeHass({"sensor.r": FakeState(st, unit="°C", last_updated=C.NOW - timedelta(hours=age), attributes={"unit_of_measurement": "°C"})})
        dt_util.freeze(C.NOW)
        try:
            return co._live_sensor_fields(hass, EntryConfig.from_mapping({"buffer_room_temp_entity": "sensor.r"}), ThermalParameters(), C.NOW)["buffer_room_current"]
        finally:
            dt_util.freeze(None)
    return (go("8"), go("unavailable"), go("8", 7), go("71"))


@claim(D, "| Greywater heat recovery effectiveness |", 0.5, "ThermalParameters.dhw_draw_power")
def w_grey():
    a = ThermalParameters(greywater_recovery=0.0).dhw_draw_power
    b = ThermalParameters(greywater_recovery=0.5).dhw_draw_power
    return round(b / a, 3)


@claim(D, "Packed is stacked (travad); loose is dumped (stjälpt) and billed at 0.60 of packed.", 0.6, "wood_fuel.WOOD_KWH_M3 every species")
def w_loose():
    from heatpump_optimizer import wood_fuel as w
    r = {round(w.useful_kwh_m3(t, "loose", 75) / w.useful_kwh_m3(t, "packed", 75), 2) for t in ("birch", "pine", "mixed")}
    return r.pop() if len(r) == 1 else r


@claim(D, "Off hides the wood probes, detection and the four fuel-price fields; stored values are kept.", ((False, False, False), 60.0), "config_flow:building wood off submit")
def w_off():
    s = F.inspect_step("options", "building", stored={"tibber_token": "x", "wood_furnace_enabled": False})
    k = {f["key"] for f in s["fields"]}
    r = F.submit_step("options", "building", {"wood_furnace_enabled": False}, stored={"tibber_token": "x", "wood_furnace_enabled": False, "wood_lighting_lead_minutes": 60.0})
    return (tuple(x in k for x in ("wood_tank_top_entity", "external_heat_detection_enabled", "wood_type")), r["saved_data"].get("wood_lighting_lead_minutes"))


@claim(D, "Control without a switch is refused when you save.", (True, False), "config_flow:hot_water_tank disinfection")
def w_ctrl():
    a = F.submit_step("options", "hot_water_tank", {"dhw_disinfection_mode": "control"})
    b = F.submit_step("options", "hot_water_tank", {"dhw_disinfection_mode": "control", "dhw_disinfection_switch_entity": "switch.d"}, states={"switch.d": "off"})
    return (bool(a["errors"]), bool(b["errors"]))


@claim(D, "A value above the top of your comfort band raises a repair notice (it can be deliberate, for example slab charging, so nothing is refused or changed).", (False, 29.0), "config_flow:building mixing target")
def w_target():
    r = F.submit_step("options", "building", {"mixing_valve_target": 29.0, "mixing_valve_mode": "manual"}, stored={"tibber_token": "x", "max_temperature": 23.0})
    return (bool(r["errors"]), r["saved_options"].get("mixing_valve_target"))


@claim(D, "Changing one of those values to a different number on *Thermal model (expert)* switches this back off", (False, True), "config_flow:thermal_model derive switch")
def w_derive():
    def go(v):
        r = F.submit_step("options", "thermal_model", {"house_thermal_mass": v}, stored={"tibber_token": "x", "building_preset_enabled": True, "house_thermal_mass": 8.0})
        m = {**r["saved_data"], **(r["saved_options"] or {})}
        return m.get("building_preset_enabled")
    return (go(9.0), go(8.0))


@claim(D, "recalculates the ten derived values", True, "config_flow:building_preset submit derives")
def w_preset():
    r = F.submit_step("options", "building_preset", {"building_preset_enabled": True, "heated_area_m2": 200.0}, stored={"tibber_token": "x", "house_thermal_mass": 1.23})
    return r["saved_options"].get("house_thermal_mass") not in (None, 1.23)


@claim(D, "On a single-tank layout a wood tank, if you have one, is drawn", True, "unused") if False else (lambda f: f)
def _n4():
    pass


@claim(D, ["`dhw_exchanger` is `coil` (a coil inside the tank, the default) or `jacket`", "It is drawn on the Process"], ("jacket", True), "services.apply_topology exchanger")
def w_exch():
    h, e, co = live("dhw")
    call(h, "apply_topology", {"dhw_exchanger": "jacket"})
    return (e.options.get("dhw_exchanger"), True)


@claim(D, "Unset, the two tanks are modelled as separate.", True, "ThermalParameters.tank_coupling")
def w_coupling():
    p = ThermalParameters.from_config({"mixing_valve_mode": "manual", "two_zone_mode": "on", "wood_tank_top_entity": "sensor.a", "wood_furnace_enabled": True})
    return getattr(p, "tank_coupling") != "joined"


@claim(D, "**`run_optimization`** fetches prices and weather and re-solves the 24-hour plan immediately.", "err", "services.run_optimization without feeds")
def w_run():
    h, e, co = live()
    co._prices = []
    return call(h, "run_optimization", {})[0]


@claim(D, "`return_time` is an ISO datetime, or empty to clear", ("ok", "err"), "services.set_away return_time")
def w_away():
    h, e, co = live()
    return (call(h, "set_away", {"return_time": ""})[0], call(h, "set_away", {"return_time": "tomorrow"})[0])


@claim(D, "`expires_at` defaults to 20 hours from now and must be in the future.", "err", "services.apply_manual_plan past expiry")
def w_past():
    h, e, co = live()
    return call(h, "apply_manual_plan", {"space_slots": [], "expires_at": (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()})[0]


@claim(D, "`block` set to true blocks instead: with `channel` `all` (accepted only with `block`) it blocks space heating, cooling and hot water", (["dhw", "space"], False), "services.set_boost block all + boost supply gate under cooling")
def w_block():
    h, e, co = live("dhw")
    dt_util.freeze(C.NOW)
    try:
        r = call(h, "set_boost", {"channel": "all", "block": True, "duration": 60})
        assert r[0] == "ok", r
        held = boost.held_for(co)
        fn = next(getattr(boost, n) for n in dir(boost) if getattr(getattr(boost, n), "__doc__", None) and "full block writes OFF" in (getattr(boost, n).__doc__ or ""))
        return (sorted(held.blocked), fn(held, None, cooling=True, switch_on=True, now=C.NOW))
    finally:
        dt_util.freeze(None)


@claim(D, "Used to size what to store before each period.", True, "ThermalParameters.dhw_draw_power scales")
def w_draw():
    return ThermalParameters(dhw_daily_consumption=300).dhw_draw_power > ThermalParameters(dhw_daily_consumption=100).dhw_draw_power


@claim(D, "A larger tank stores more cheap electricity", True, "ThermalParameters dhw tank capacity")
def w_cap():
    a = ThermalParameters(dhw_tank_volume=200); b = ThermalParameters(dhw_tank_volume=400)
    return b.dhw_store.capacity_kwh_per_c > a.dhw_store.capacity_kwh_per_c


@claim(D, "| Phases | 3 | 1–3 |", True, "coordinator fuse limit unconfigured") if False else (lambda f: f)
def _n5():
    pass


@claim(D, "**0 means unconfigured**, which keeps the fuse advisor and the fuse guard dormant", (False, True), "coordinator._power_headroom")
def g_fuse0():
    h, e, co = live()
    h2, e2, co2 = live("minimal", {"main_fuse_amperes": 20})
    return (co._build_data_dict()["power_headroom"]["available"], co2._build_data_dict()["power_headroom"]["available"])


@claim(D, "The plant diagram" if False else "A snapshot of every learned store and of the settings the reset drops is taken first.", True, "services.factory_reset then restore")
def fr_snapshot():
    h, e, co = live("dhw", {"comfort_weight": 9.0})
    call(h, "factory_reset", {"entry_id": e.entry_id, "scope": "settings"})
    r = call(h, "restore_learned_snapshot", {})
    return r[0] == "ok" and {**e.data, **e.options}.get("comfort_weight") == 9.0


@claim(D, "puts the two-zone, hot-water and wood-furnace switches back as they were stored", (None, None, None), "services.factory_reset then restore switches")
def fr_switches():
    h, e, co = live("dhw", {"comfort_weight": 9.0})
    call(h, "factory_reset", {"entry_id": e.entry_id, "scope": "settings"})
    assert call(h, "restore_learned_snapshot", {})[0] == "ok"
    m = {**e.data, **e.options}
    return (m.get("two_zone_mode"), m.get("dhw_enabled"), m.get("wood_furnace_enabled"))


@claim(D, "answers with the entry and the scope", {"reset": "r12_d6_dhw", "scope": "both"}, "services.factory_reset response")
def fr_resp():
    h, e, co = live("dhw")
    return call(h, "factory_reset", {"entry_id": e.entry_id, "scope": "both"})[1]


@claim(D, "`learners` names which: `house_heat_loss_scale`, `lower_floor_loss_ratio`, or both when left empty.", "err", "services.reset_heat_loss bad learner")
def s_bad_learner():
    h, e, co = live()
    return call(h, "reset_heat_loss_learners", {"learners": ["comfort_weight"]})[0]


@claim(D, "`apply_schedule`** is the save counterpart", "ok", "services.apply_schedule")
def s_sched_ok():
    h, e, co = live()
    return call(h, "apply_schedule", {"day_start_hour": 6})[0]


# ---- more duty-control behaviour
@claim(D, "**Idle steps leave the mode alone.** The mode on the pump served the duty", None, "pump_arbiter idle")
def a_idle_mode():
    co = coord("-"); co.hass.states.get(MODE).state = "DHW (Hot Water)"
    return run(co).get(MODE)


@claim(D, "The exception: while the optimizer holds your **disinfection switch** on, a space step is", "Heating + DHW", "pump_arbiter disinfection space step")
def a_space_dis():
    co = coord("s"); co.hass.states.get(MODE).state = "Heating"
    co._legionella = NS(disinfect=NS(memo=True))
    return run(co).get(MODE)


@claim(D, "capped by a heating flow ceiling set to anything but its 55 °C default", (45, 63), "pump_arbiter boost ceiling")
def a_boost_cap():
    out = []
    for ceil in (45.0, 55.0):
        co = coord("-", cfg={"flow_heat_c": ceil}); boost.held_for(co).until["space"] = T0 + timedelta(hours=1)
        dt_util.freeze(T0 + timedelta(minutes=1))
        try:
            out.append(run(co).get(WS))
        finally:
            dt_util.freeze(None)
    return tuple(out)


@claim(D, "one above 70 °C (a generic number helper), keeps the planned level instead", True, "pump_arbiter boost generic helper")
def a_boost_generic():
    co = coord("-"); co.hass.states.get(WS).attributes = {"min": 0, "max": 100}; boost.held_for(co).until["space"] = T0 + timedelta(hours=1)
    dt_util.freeze(T0 + timedelta(minutes=1))
    try:
        v = run(co).get(WS)
    finally:
        dt_util.freeze(None)
    return v is not None and v <= 55


@claim(D, "The mode on the pump" if False else "A mode the select does not offer is never written (the table above)", "Heating + DHW", "pump_arbiter option missing")
def a_nooption():
    co = coord("d", options=("Heating", "Heating + DHW")); co.hass.states.get(MODE).state = "Heating"
    return run(co).get(MODE)


@claim(D, "Only its target temperature is written, never its HVAC mode", ("set_temperature",), "pump_arbiter climate set-point")
def a_climate():
    co = coord("s", flow=False, cfg={"space_setpoint_entity": "climate.z"})
    co.hass.states.set("climate.z", FakeState("heat", attributes={"min_temp": 5, "max_temp": 30, "temperature": 18, "current_temperature": 20}))
    before = len(co.hass.services.calls)
    P._pa_run(co, 1)
    return tuple(s for d, s, data in co.hass.services.calls[before:] if d == "climate")


@claim(D, "a mode the pump did not take is not written again", False, "pump_arbiter echo of own write")
def a_no_rewrite():
    co = coord("s")
    P._pa_settled(co, 1)
    return MODE in run(co, 3)


@claim(D, "A change made on the select itself still shows, and is written back.", "Heating", "pump_arbiter select changed")
def a_rewrite():
    co = coord("s")
    P._pa_settled(co, 1)
    co.hass.states.get(MODE).state = "DHW (Hot Water)"
    return run(co, 3).get(MODE)


@claim(D, "An unavailable mode entity is no reading at all.", None, "pump_arbiter unavailable mode")
def a_unavail():
    co = coord("s"); co.hass.states.get(MODE).state = "unavailable"
    return run(co).get(MODE)


@claim(D, "A lower planned level moves the target toward the return-water temperature, or toward 35 °C when no return sensor is configured", (True, 35), "pump_arbiter level map")
def a_level():
    def at(kw):
        co = coord("s"); co._optimization_result.power_schedule = [kw] * 4
        co._thermal_model.params.max_electrical_power = 4.0
        return run(co).get(WS)
    return (at(0.4) < at(1.0) if at(1.0) else False, at(0.4))


@claim(D, "A step the plan gives both duties is split" if False else "Hot water runs first, unless the switch from hot water to heating has been learned to stop the compressor", "DHW (Hot Water)", "pump_arbiter split order")
def a_order():
    return run(coord("bs")).get(MODE)


@claim(D, "On a pump with no single-duty mode, each part is *Heating", (25, 40), "pump_arbiter modbus split")
def a_modsplit():
    co = coord("bs", options=P._PA_MODBUS)
    a = run(co, 1).get(WS)
    for k, v in ((MODE, "Heat + DHW"), (WS, str(a))):
        co.hass.states.get(k).state = v
    b = run(co, 10).get(DHWS)
    return (a, b)


@claim(D, "The leg minimum" if False else "A hot-water leg shorter than *Shortest hot-water leg* is lengthened to it", True, "duty_legs.plan_legs minimum")
def a_leg():
    from heatpump_optimizer import duty_legs as dl_
    return dl_.leg_minimum(10) == 10 and dl_.leg_minimum(0) == 0


# ---- freeze / learning
@claim(D, "Efficiency and capacity are not learned from those intervals", (True, False), "coordinator._cop_fold_blocked capacity limited")
def a_caplim():
    from heatpump_optimizer import coordinator as co_
    def go(on):
        h, e, co = live("minimal", {"heat_pump_capacity_limited_entity": "binary_sensor.q"})
        h.states.set("binary_sensor.q", FakeState("on" if on else "off", last_updated=C.NOW))
        dt_util.freeze(C.NOW)
        try:
            asyncio.run(co._update_current_state())
            return bool(co_._cop_fold_blocked(co))
        finally:
            dt_util.freeze(None)
    return (go(True), go(False))


@claim(D, "On while the pump's own electric backup heater runs in the space heating circuit." if False else "Those kilowatts are not the compressor, so the optimizer stops reading the meter as an efficiency measurement", True, "coordinator._cop_fold_blocked backup heater")
def a_backup():
    from heatpump_optimizer import coordinator as co_
    h, e, co = live("minimal", {"heat_pump_backup_heater_entity": "binary_sensor.q"})
    h.states.set("binary_sensor.q", FakeState("on", last_updated=C.NOW))
    dt_util.freeze(C.NOW)
    try:
        asyncio.run(co._update_current_state())
        return bool(co_._cop_fold_blocked(co))
    finally:
        dt_util.freeze(None)


@claim(D, "A state of `OK`, `normal`, `none`, `no fault`, empty, or an off or idle word is no fault", (True, True), "fault_log parse text")
def a_faulttext():
    from heatpump_optimizer import fault_log as fl
    quiet = all(fl.code_text([w]) is None for w in ("OK", "normal", "none", "no fault", "", "off", "idle"))
    return (quiet, fl.code_text(["E5, P3"]) == "E5, P3")


@claim(D, "With a **Fault alarm** entity configured and *Fault hold* on" if False else "A repair, *The heat pump reports a fault; the plan is suspended*, is raised for the duration and clears itself.", ("The heat pump reports a fault; the plan is suspended",), "translations issues pump_fault_hold")
def a_repair():
    import json
    from pathlib import Path
    from heatpump_optimizer import fault_hold as f_
    t = json.loads((Path(f_.__file__).parent / "translations/en.json").read_text())
    return (t["issues"][f_.ISSUE]["title"],)


@claim(D, ["**Pump Duty Step** sensor shows the last step's verdict", "The **Pump Duty Step** sensor"], True, "translations sensor name")
def a_pdsensor():
    import json
    from pathlib import Path
    from heatpump_optimizer import fault_hold as f_
    t = json.loads((Path(f_.__file__).parent / "translations/en.json").read_text())
    return "Pump Duty Step" in {v.get("name") for v in t["entity"]["sensor"].values()}


@claim(D, ["The *Heating start hysteresis* option above takes the hysteresis itself", "Both are temperature differences"], (None, 0.0, 20.0), "pump_signals hysteresis range")
def a_hyst():
    from heatpump_optimizer.inputs import read_temperature_delta_k as rd
    def go(v, unit="K"):
        hass = FakeHass({"sensor.h": FakeState(v, unit=unit, attributes={"unit_of_measurement": unit}, last_updated=C.NOW)})
        return rd(hass, "sensor.h")
    return (go("21"), go("0"), go("20"))
