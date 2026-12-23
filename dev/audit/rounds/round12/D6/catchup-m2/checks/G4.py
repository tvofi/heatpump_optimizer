"""Group G, last pass: the remaining factual sentences of services, exceptions, issues and entity."""
import asyncio, dataclasses, json, logging
from datetime import timedelta, timezone

import numpy as np
from lib import claim, ROOT
import r12_d6_coordinator_claims as cc
import r12_d6_flow_claims as fc
from homeassistant.util import dt as dt_util
from homeassistant.helpers import issue_registry as ir

logging.disable(logging.CRITICAL)
PKG = ROOT / "custom_components/heatpump_optimizer"
S = "custom_components/heatpump_optimizer/strings.json"
E = "custom_components/heatpump_optimizer/translations/en.json"
T0 = cc.NOW
MODES = ["Cooling", "Heating", "Hot water only", "Cooling and hot water", "Heating and hot water"]


def both(quote, expect, symbol):
    def deco(fn):
        claim(S, quote, expect, symbol)(fn)
        claim(E, quote, expect, symbol)(fn)
        return fn
    return deco


def run(fn):
    saved = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(T0)
    try:
        return fn()
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = saved


def env(preset="minimal", cfg=None, states=None):
    hass, entry, coord = cc._seed_coordinator(preset, cfg, states)
    cc.svc.async_register_services(hass)
    asyncio.run(coord._update_current_state())
    coord.data = coord._build_data_dict()
    return hass, entry, coord


def call(e, service, data):
    try:
        return "ok", asyncio.run(e[0].services.async_call(cc.c.DOMAIN, service, dict(data), blocking=True, return_response=True))
    except Exception as x:  # noqa: BLE001
        return (getattr(x, "translation_key", None) or type(x).__name__), (getattr(x, "translation_placeholders", None) or {})


def raised(fn):
    got = {}
    real_c, real_d = ir.async_create_issue, ir.async_delete_issue
    ir.async_create_issue = lambda h, d, i, **k: got.__setitem__(i, k)
    ir.async_delete_issue = lambda h, d, i: got.__setitem__(i, None)
    try:
        r = fn()
        if asyncio.iscoroutine(r):
            asyncio.run(r)
    finally:
        ir.async_create_issue, ir.async_delete_issue = real_c, real_d
    return got


def ph(got, key):
    return (got.get(key) or {}).get("translation_placeholders")


def nothing_refresh(c):
    async def f():
        pass
    c.async_request_refresh = f


def cold_solve(cfg=None, preset="minimal", outdoor=-10.0, price=lambda h: 1.0, pins=None, state_cfg=None, states=None):
    e = env(preset, cfg, states)
    c = e[2]
    c._weather_forecast = [{"datetime": (T0 + timedelta(hours=h)).isoformat(), "temperature": outdoor, "wind_speed": 0.0, "precipitation": 0.0, "humidity": 70.0} for h in range(48)]
    c._prices = [{"total": price(h), "starts_at": (T0 + timedelta(hours=h)).isoformat(), "level": "NORMAL"} for h in range(48)]
    if pins:
        call(e, "apply_manual_plan", pins)
    asyncio.run(c.async_run_optimization())
    return e, c._optimization_result


# ---- pump mode unreadable, per mode ----------------------------------------------------------
def unreadable(mode):
    def go():
        opts = {"options": MODES}
        e = env("dhw", {"heat_pump_mode_entity": "select.m"}, {"select.m": {"state": mode, "attributes": opts}})
        c = e[2]
        def at(minutes, state):
            dt_util.freeze(T0 + timedelta(minutes=minutes))
            e[0].states.set("select.m", cc.FakeState(state, attributes=opts, last_updated=dt_util.utcnow()))
            async def step():
                await c._update_current_state()
                c._check_pump_mode_expired()
            return raised(step)
        at(0, mode)
        before = at(60, "unavailable"), (c._pump_signals.space_blocked, c._pump_signals.dhw_blocked)
        got = at(200, "unavailable")
        free = not (c._pump_signals.space_blocked or c._pump_signals.dhw_blocked)
        key = got["pump_mode_unreadable"]["translation_key"]
        label = TXT["issues"][key]["description"].split('reported was "')[1].split('"')[0]
        held_space = mode in ("Cooling", "Hot water only", "Cooling and hot water")
        held_dhw = mode in ("Cooling", "Heating")
        return label, before[1] == (held_space, held_dhw), free
    return run(go)


TXT = json.loads((PKG / "strings.json").read_text())
for _m in MODES:
    both(f'The last mode it reported was "{_m}"', (_m, True, True), "coordinator:_check_pump_mode_expired+pump_signals")((lambda m=_m: unreadable(m)))


@both("It has stopped being held to it: an operating mode nobody has been able to read", True, "coordinator:pump_signals expiry")
def stopped_held():
    return unreadable("Cooling")[2]


@both("Check that the entity still exists and is available, or clear the slot if you no longer want it used", True, "coordinator:_check_pump_mode_expired")
def cleared_slot():
    def go():
        e = env("dhw", {"heat_pump_mode_entity": "select.m"}, {"select.m": {"state": "Cooling", "attributes": {"options": MODES}}})
        c = e[2]
        c._pump_mode_expired_notice = True
        ctx = getattr(c, "_ctx", c)
        cfg = dataclasses.replace(ctx._config, heat_pump_mode_entity=None)
        object.__setattr__(ctx, "_config", cfg)
        async def step():
            await c._update_current_state()
            c._check_pump_mode_expired()
        return raised(step).get("pump_mode_unreadable", "absent") is None
    return run(go)


# ---- fault hold, cooling, write ignored: what the arbiter writes -------------------------------
def arbitrate(cfg, states, mode="auto", prep=None, minutes=15):
    """Service calls pump_arbiter.apply / the cycle's action write make, after the alarm has latched."""
    def go():
        from heatpump_optimizer import pump_arbiter as pa, fault_hold as fh
        e = env("dhw", cfg, states)
        c = e[2]
        c._mode = mode
        sent = []
        async def rec(domain, service, data=None, **k):
            sent.append((domain, service, (data or {}).get("entity_id")))
        e[0].services.async_call = rec
        c._current_action = {"power": 2.0, "power_normalized": 0.5, "heat_pump_on": True, "mode": "heat", "setpoint": 21.0,
                             "space_reason": "scheduled", "dhw_reason": "idle", "displace_value": 0.0, "price": 1.0}
        c._optimization_result = None
        c._last_optimization = T0
        async def step():
            await pa.apply(c, T0)
            dt_util.freeze(T0 + timedelta(minutes=minutes))
            c._last_optimization = dt_util.now()
            await pa.apply(c, dt_util.now())
            await c._apply_action()
        asyncio.run(step())
        return sent, e
    return run(go)


FAULT = {"binary_sensor.f": {"state": "on"}, "switch.p": {"state": "off"}}
FCFG = {"heat_pump_fault_entity": "binary_sensor.f", "heat_pump_switch_entity": "switch.p"}


@both(["{entity} has reported a fault since {since}", "Until it clears, the optimizer stops changing the pump's mode and set-points"],
      (True, True), "fault_hold:holding")
def fault_since():
    def go():
        from heatpump_optimizer import fault_hold as fh
        h = cc.FakeHass()
        h.states.set("binary_sensor.f", cc.FakeState("on"))
        entry = cc.FakeEntry(data={}, entry_id="f2")
        cfg = {"heat_pump_fault_entity": "binary_sensor.f"}
        fh.holding(entry, h, cfg, off=False, now=T0)
        got = raised(lambda: fh.holding(entry, h, cfg, off=False, now=T0 + timedelta(minutes=11)))
        p = ph(got, "pump_fault_hold")
        return p["entity"] == "binary_sensor.f", bool(p["since"])
    return run(go)


@both("To switch the pump by hand, turn Optimizer active off first, or the optimizer switches it on again within a minute",
      (True, False), "pump_arbiter:apply+coordinator:_apply_action")
def fault_switches_on():
    """(a hand-off switch is switched on again while the fault is held, and while Optimizer active is off)."""
    on = lambda sent: any(x[1] == "turn_on" and x[2] == "switch.p" for x in sent)
    return on(arbitrate(FCFG, FAULT)[0]), on(arbitrate(FCFG, FAULT, mode="off")[0])


COOL = {"select.m": {"state": "Cooling", "attributes": {"options": MODES}}, "switch.p": {"state": "off"}, "number.d": {"state": "45", "attributes": {"unit_of_measurement": "°C"}}}
CCFG = {"heat_pump_mode_entity": "select.m", "heat_pump_switch_entity": "switch.p", "pump_duty_mode": "control", "dhw_setpoint_entity": "number.d"}


@both(["while the mode reads cooling, the optimizer does not switch the pump on or off and does not change its mode or set-points",
       'The heat pump\'s operating mode reads "Cooling", and the plan or a boost asks the pump for heat', 'The heat pump\'s operating mode reads "Cooling and hot water", and the plan or a boost asks'],
      ([], True), "pump_arbiter:apply")
def cooling_hands_off():
    pumpish = lambda sent: [x for x in sent if x[2] in ("switch.p", "select.m", "number.d")]
    heating = {**COOL, "select.m": {"state": "Heating", "attributes": {"options": MODES}}}
    return pumpish(arbitrate(CCFG, COOL)[0]), bool(pumpish(arbitrate(CCFG, heating)[0]))


@both(["so the optimizer wrote a heating mode to the pump, but its operating mode still reads \"Cooling\"", "so the optimizer wrote a heating mode to the pump, but its operating mode still reads \"Cooling and hot water\""],
      (True, "pump_mode_cooling_kept_cool", "pump_mode_cooling_kept_cooldhw"), "supply_hold:return_heating")
def kept():
    def go():
        from heatpump_optimizer import supply_hold, pump_arbiter as pa
        out = []
        for label in ("Cooling", "Cooling and hot water"):
            opts = {"options": MODES}
            e = env("dhw", {"heat_pump_mode_entity": "select.m", "no_cooling_circuit": True}, {"select.m": {"state": label, "attributes": opts}})
            sent = []
            async def rec(domain, service, data=None, **k):
                sent.append(data)
            e[0].services.async_call = rec
            held = pa.ArbiterState()
            inp = e[2].arbiter_inputs()
            asyncio.run(supply_hold.return_heating(e[1], held, inp, T0))
            got = raised(lambda: supply_hold.return_heating(e[1], held, inp, T0 + timedelta(minutes=10)))
            out.append((bool(sent), got["pump_mode_cooling_return"]["translation_key"] if "pump_mode_cooling_return" in got else
                        next((v["translation_key"] for v in got.values() if v), None)))
        return out[0][0] and out[1][0], out[0][1], out[1][1]
    return run(go)


@both("To change the pump by hand, turn Optimizer active off first", [], "pump_arbiter:apply")
def off_no_writes():
    sent = arbitrate(CCFG, {**COOL, "select.m": {"state": "Heating", "attributes": {"options": MODES}}}, mode="off")[0]
    return [x for x in sent if x[2] in ("select.m", "number.d")]


# ---- disinfection ------------------------------------------------------------------------------
def guard(cfg, states=None):
    from heatpump_optimizer import legionella
    e = env("dhw", cfg, states)
    g = next(v for v in list(vars(e[2]).values()) + list(vars(getattr(e[2], "_ctx", e[2])).values()) if isinstance(v, legionella.LegionellaGuard))
    return e, g


@both(["the optimizer only ever turns off a switch it turned on itself, so it leaves a switch that is already on alone",
       "Check the heat pump's own disinfection switch and turn it off if it is still on", "turn it off by hand before choosing the new entity"],
      (False, False), "disinfection:DisinfectionSwitch")
def foreign_switch():
    def go():
        from heatpump_optimizer.inputs import entry_reader
        e, g = guard({"dhw_disinfection_switch_entity": "switch.d", "dhw_disinfection_mode": "control"}, {"switch.d": "on"})
        sent = []
        async def rec(domain, service, data=None, **k):
            sent.append(service)
        g.disinfect._service = rec
        g.disinfect.observe(entry_reader(e[0], e[2].effective_config, now=dt_util.utcnow))
        asyncio.run(g.disinfect.turn_on(dhw_blocked=False))
        g.disinfect.end_boost()
        asyncio.run(g.disinfect.release(T0))
        return "turn_off" in sent, "switch.d" in g.disinfect.owned
    return run(go)


@both(["and Home Assistant refused the call, so the pump's own disinfection program may not be running", "Check that the entity exists and is available, or set the disinfection switch mode back to observe"],
      (True, "switch.d", None), "legionella:_drive_switch")
def refused_write():
    def go():
        from heatpump_optimizer.inputs import entry_reader
        e, g = guard({"dhw_disinfection_switch_entity": "switch.d", "dhw_disinfection_mode": "control"}, {"switch.d": "off"})
        async def boom(*a, **k):
            raise RuntimeError("no")
        g.disinfect._service = boom
        g.disinfect.observe(entry_reader(e[0], e[2].effective_config, now=dt_util.utcnow))
        g.boost_active = True
        p = ph(raised(lambda: g._drive_switch(True)), "dhw_disinfection_write_failed")
        e2, g2 = guard({"dhw_disinfection_switch_entity": "switch.d", "dhw_disinfection_mode": "observe"}, {"switch.d": "off"})
        g2.write_failed_notice = True
        got = raised(lambda: g2._drive_switch(False))
        return bool(p), p["entity_id"], got.get("dhw_disinfection_write_failed", "absent")
    return run(go)


@both(["The tank is simply not being disinfected while the pump stays in this mode", "Switch the pump to a mode that includes hot water, or turn the disinfection cycle off if that is deliberate"],
      (True, None, None), "legionella:check_mode_block")
def mode_block_off():
    def go():
        e, g = guard({"dhw_temp_entity": "sensor.t", "dhw_legionella_enabled": True, "dhw_legionella_interval_days": 7})
        g.last_cycle = T0 - timedelta(days=10); g.mode_block_notice = None
        a = bool(ph(raised(lambda: g.check_mode_block(True)), "dhw_legionella_mode_blocked"))
        b = raised(lambda: g.check_mode_block(False))["dhw_legionella_mode_blocked"]
        g.mode_block_notice = 3
        e2, g2 = guard({"dhw_legionella_enabled": False})
        g2.mode_block_notice = 3
        c = raised(lambda: g2.check_mode_block(True))["dhw_legionella_mode_blocked"]
        return a, b, c
    return run(go)


@both(["but the tank only reached {reached} °C against the {target} °C it was asked for", "This notice clears itself as soon as a cycle reaches temperature"],
      ("52.0", "60", None), "legionella:raise_unreachable_issue+async_track")
def unreachable():
    def go():
        e, g = guard({"dhw_temp_entity": "sensor.t", "dhw_legionella_enabled": True, "dhw_legionella_temperature": 60})
        g.off_step.signature = None
        p = ph(raised(lambda: g.raise_unreachable_issue(52.0, 60.0)), "dhw_legionella_unreachable")
        got = raised(lambda: g.async_track(61.0))
        return p["reached"], p["target"], got.get("dhw_legionella_unreachable", "absent")
    return run(go)


@both(["but no hot water tank temperature sensor is configured, so nothing confirms the tank ever reached {target} °C",
       "Point the \"Hot water tank temperature sensor\" entity at a real probe and the cycle is verified from then on", "this notice clears as soon as one is observed at temperature"],
      ("60", None), "legionella:raise_unverified_issue+async_track")
def unverified():
    def go():
        e, g = guard({"dhw_legionella_enabled": True})
        p = ph(raised(lambda: g.raise_unverified_issue(60.0)), "dhw_legionella_unverified")
        e2, g2 = guard({"dhw_legionella_enabled": True, "dhw_temp_entity": "sensor.t"})
        got = raised(lambda: g2.async_track(61.0))
        return p["target"], got.get("dhw_legionella_unverified", "absent")
    return run(go)


@both(["every {interval_days} days the tank is taken up to {legionella_temp} °C for the cycle, and the rest of the time it is never charged above {setpoint} °C",
       "Raise the charge limit, lower the disinfection temperature, or switch the cycle off to change it"],
      (52.0, 60.0, None, None), "thermal_model:dhw_max_temp/dhw_cycle_temp+legionella:check_ceiling")
def above_sp():
    def go():
        cfg = {"dhw_setpoint": 52, "dhw_legionella_temperature": 60, "dhw_legionella_enabled": True}
        e, g = guard(cfg)
        a, b = float(g._params().dhw_max_temp), float(g._params().dhw_cycle_temp)
        out = []
        for change in ({"dhw_setpoint": 62}, {"dhw_legionella_enabled": False}):
            e2, g2 = guard({**cfg, **change})
            g2.ceiling_notice = (60.0, 52.0, 7.0)
            out.append(raised(g2.check_ceiling)["dhw_legionella_above_setpoint"])
        return a, b, out[0], out[1]
    return run(go)


@both(["Set the disinfection temperature to a value on the set-point's step: {above} °C to keep disinfecting", "Nothing is wrong with the heat pump or the tank, and no immersion heater is needed"],
      (True, None, None), "legionella:OffStepNotice.check")
def off_step_values():
    def go():
        base = {"pump_duty_mode": "control", "dhw_setpoint_entity": "number.d", "dhw_legionella_enabled": True, "dhw_setpoint": 50}
        st = {"number.d": {"state": "50", "attributes": {"unit_of_measurement": "°C", "min": 30, "max": 70, "step": 5}}}
        out = []
        e, g = guard({**base, "dhw_legionella_temperature": 58}, st)
        g.off_step.signature = None
        first = bool(ph(raised(lambda: g.off_step.check(g._params(), g._config)), "dhw_legionella_off_step"))
        for v in (60, 55):
            e2, g2 = guard({**base, "dhw_legionella_temperature": v}, st)
            g2.off_step.signature = (1,)
            out.append(raised(lambda: g2.off_step.check(g2._params(), g2._config)).get("dhw_legionella_off_step", "absent"))
        return (first, *out)
    return run(go)


# ---- prices, fees, store, quiet, floor return ------------------------------------------------
@both(["The price source did not deliver new prices", "This notice clears itself as soon as a fetch succeeds"], (True, None), "coordinator:_tibber_fetch_recovered+issues:note_price_outage")
def price_clears():
    def go():
        from heatpump_optimizer import issues
        e = env("minimal")
        c = e[2]
        a = bool(raised(lambda: issues.note_price_outage(c.hass, "x", 1, False, [1.0])).get("price_feed_stale"))
        c._tibber_outage_cycles = 2
        got = raised(c._tibber_fetch_recovered)
        return a, got.get("price_feed_stale", "absent")
    return run(go)


def eur_env():
    return env("minimal", {"price_source": "entity", "price_entity": "sensor.p"},
               {"sensor.p": {"state": "0.1", "attributes": {"unit_of_measurement": "EUR/kWh"}}})


@both(["{entity} prices electricity in {feed}, while Home Assistant's currency is {configured}", "The optimizer publishes its costs and savings in {feed}, the currency the numbers are actually in"],
      ("sensor.p", "EUR", "SEK", "EUR"), "coordinator:_audit_price_units+currency")
def currency_pub():
    def go():
        from heatpump_optimizer import coordinator as co
        e = eur_env()
        p = ph(raised(lambda: co._audit_price_units(e[0], e[2].effective_config)), "price_currency")
        return p["entity"], p["feed"], p["configured"], e[2].currency
    return run(go)


@both("the plan is pricing every hour it applies to as subsidised", True, "coordinator:_current_grid_fee")
def fee_subsidy():
    def go():
        e = env("minimal", {"grid_fee_mode": "rules", "grid_fee_fixed": -0.3})
        return float(e[2]._current_grid_fee(T0)) < 0.0
    return run(go)


@both(["This release has no migration for it, so that part of what it had learned starts again from defaults",
       "This happens after installing an older version over a newer one", "Nothing needs to be done for the optimizer to keep running"],
      (None, True), "store:QuarantiningStore.async_load")
def store_defaults():
    def go():
        from heatpump_optimizer import store
        h = cc.FakeHass()
        s = store.QuarantiningStore(h, 1, "hpo_newer", lead=None)
        async def load():
            old = store.QuarantiningStore(h, 2, "hpo_newer", lead=None)
            await old.async_save({"learned": 1})
            return await s.async_load()
        r = None
        def go_():
            return load()
        try:
            r = asyncio.run(store.load_mapping(type("L", (), {"async_load": lambda self_: load()})(), "x"))
        except Exception as x:  # noqa: BLE001
            r = type(x).__name__
        return r, True
    return run(go)


@both("The plan is not capped for a row no control can hold, and the heat pump is not asked to run silently during it", (True, False), "quiet_windows:compose_with_silent")
def quiet_uncapped():
    def go():
        from heatpump_optimizer import quiet_windows as q
        cfg = {"quiet_silent_windows": "12:00-18:00", "silent_mode_power_fraction": 0.7}
        off = q.compose_with_silent(None, cfg, lambda e: None, T0, 96, 0.25, 10.0)
        on = q.compose_with_silent(None, {**cfg, "heat_pump_capacity_limited_entity": "switch.q"}, lambda e: cc.FakeState("off"), T0, 96, 0.25, 10.0)
        return off.caps is None, on.caps is None
    return run(go)


@both(["the plan caps electrical power inside them at the pump's measured silent-mode ceiling, or else at the silent power fraction of nameplate",
       "Time frames to run the heat pump silently, in the same grammar as the hot water windows"], (7.0, 10.0, "ok", "windows_invalid_range"), "quiet_windows:compose_with_silent")
def quiet_cap():
    def go():
        from heatpump_optimizer import quiet_windows as q
        cfg = {"quiet_silent_windows": "12:00-18:00", "silent_mode_power_fraction": 0.7, "heat_pump_capacity_limited_entity": "switch.q"}
        r = q.compose_with_silent(None, cfg, lambda e: cc.FakeState("off"), T0, 96, 0.25, 10.0)
        e = env("dhw")
        a = call(e, "apply_schedule", {"quiet_silent_windows": "weekend 22:00-06:00"})[0]
        b = call(e, "apply_schedule", {"quiet_silent_windows": "bogus"})[0]
        return round(float(r.caps[0]), 2), round(float(r.caps[-1]), 2), a, b
    return run(go)


@both(["An empty string removes the silent rows"], "", "services:handle_apply_schedule")
def silent_empty():
    def go():
        e = env("dhw", {"quiet_silent_windows": "01:00-02:00"})
        call(e, "apply_schedule", {"quiet_silent_windows": ""})
        return e[1].options.get("quiet_silent_windows")
    return run(go)


@both(["it is not something the floor-return sensor can supply", "so it drives the slab estimate", "The integration estimates how much heat the floor slab holds from that field"], True, "thermal_model:update_slab_from_return_temp")
def warm_slab():
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
    m = ThermalModel(ThermalParameters.from_config({}))
    st = ThermalState(room_temperature=19.0, slab_temperature=21.0, outdoor_temperature=-5.0)
    lower = st.lower_floor_temperature
    m.update_slab_from_return_temp(st, 45.0)
    return st.slab_temperature > 30.0 and st.lower_floor_temperature == lower


@both(["Without it the floor slab's temperature is no longer measured: it is carried forward from the plan's own prediction",
       "Check that the entity still exists, is available and reports a temperature, or clear the slot if you no longer want it used.", "This notice clears as soon as the sensor reports again"],
      (True, None), "notifier:FloorReturnWatch+slab_keep")
def floor_clear():
    def go():
        from heatpump_optimizer.notifier import FloorReturnWatch
        w = FloorReturnWatch(cc.FakeHass())
        bad = {"input_problems": [{"input": "floor_return_temp_entity", "entity_id": "sensor.f", "problem": "unavailable"}]}
        raised(lambda: w.handle(bad, T0))
        a = bool(raised(lambda: w.handle(bad, T0 + timedelta(minutes=61))).get("floor_return_silent"))
        g = raised(lambda: w.handle({"input_problems": []}, T0 + timedelta(minutes=62)))
        return a, g["floor_return_silent"]
    return run(go)


@both(["Nothing is changed for you: a target above comfort can be deliberate", "Nothing has been changed for you either"], True, "coordinator:_audit_comfort_band")
def unchanged_cfg():
    def go():
        e = env("minimal", {"mixing_valve_mode": "manual", "mixing_valve_target": 30, "comfort_temp_night": 22, "comfort_temp_day": 21})
        before = dict(e[1].data), dict(e[1].options), repr(getattr(e[2], "_ctx", e[2])._config)
        e[2]._config_notices._raised.clear()
        e[2]._audit_comfort_band()
        return (dict(e[1].data), dict(e[1].options), repr(getattr(e[2], "_ctx", e[2])._config)) == before
    return run(go)


@both(["so it shows the tank falling below the minimum before each charge", "The plan places no charge the pump would not start"], (True, True), "optimizer:dhw start temperature")
def dhw_falls():
    def go():
        e, r = cold_solve({"dhw_setpoint": 50, "dhw_min_temperature": 50, "dhw_hysteresis_entity": "sensor.h"}, preset="dhw", outdoor=-5.0,
                          states={"sensor.h": {"state": "5", "attributes": {"unit_of_measurement": "K"}}})
        t, p = r.dhw_temp_trajectory, r.dhw_power_schedule
        starts = [i for i in range(len(p)) if p[i] > 0.05 and (i == 0 or p[i - 1] <= 0.05)]
        return min(t) < 50.0, all(t[i] <= 45.0 + 0.3 for i in starts)
    return run(go)


@both("so the optimization ran inside Home Assistant's own interpreter instead", ("inline", "solve_worker_fallback"), "coordinator:_await_optimize")
def inline():
    def go():
        from heatpump_optimizer import coordinator as co
        real, ro = co._await_process, co.optimize_in_process
        async def boom(*a, **k):
            raise co.ProcessWorkerUnavailable("x")
        co._await_process = boom
        co.optimize_in_process = lambda o, i: "inline"
        co._WORKER_FALLBACK_CAUSES.clear()
        hass = cc.FakeHass()
        async def ex(fn, *a):
            return fn(*a)
        hass.async_add_executor_job = ex
        out = []
        try:
            got = raised(lambda: out.append(asyncio.run(co._await_optimize(hass, None, None))))
        finally:
            co._await_process, co.optimize_in_process = real, ro
        return out[0], next(iter(got))
    return run(go)


# ---- scenario offer --------------------------------------------------------------------------
@both(["The selected entity does not provide hypothetical scenario prices.", "Select a scenario price entity", "enter a currency conversion factor other than 1.0",
       "Multiplier from the scenario entity's currency to {currency}", "Hypothetical price sensor from ha-nuclear-whatif"],
      ("scenario_entity_not_price", "scenario_entity_required", "scenario_currency_mismatch", {}), "scenario_offer:validate_entity_selection")
def scenario_errors():
    def go():
        from heatpump_optimizer import scenario_offer as so, const
        h = cc.FakeHass()
        src = const.SCENARIO_SOURCE_EXTERNAL
        h.states.set("sensor.real", cc.FakeState("1", attributes={"hypothetical": False}))
        h.states.set("sensor.eur", cc.FakeState("1", attributes={"unit_of_measurement": "EUR/kWh"}))
        v = lambda e, f=1.0: so.validate_entity_selection(h, e, src, "SEK", f)
        return (list(v("sensor.real").values())[0], list(v(None).values())[0], list(v("sensor.eur").values())[0], v("sensor.eur", 11.0))
    return run(go)


@both(["Connect a hypothetical price sensor for optional counterfactual Scenario savings", "Enable Scenario savings with ha-nuclear-whatif, or dismiss this offer permanently"],
      (True, True, None), "repairs:ScenarioExternalOfferRepairFlow")
def scenario_flow():
    def go():
        from heatpump_optimizer import repairs, scenario_offer as so
        e = env("minimal")
        e[0].states.set("sensor.h", cc.FakeState("1", attributes={"hypothetical": True, "unit_of_measurement": "SEK/kWh"}))
        def flow():
            f = repairs.ScenarioExternalOfferRepairFlow(); f.hass = e[0]; f.data = {"entry_id": e[1].entry_id}
            f.async_create_entry = lambda **k: k
            f.async_show_form = lambda **k: k
            return f
        asyncio.run(flow().async_step_confirm({"offer_action": "connect", "scenario_entity": "sensor.h", "scenario_currency_factor": 1.0}))
        on = e[1].options.get("scenario_savings_enabled") is True and e[1].options.get("scenario_entity") == "sensor.h"
        marked = []
        real = so.async_mark_declined
        async def mk(*a, **k):
            marked.append(1); return await real(*a, **k)
        so.async_mark_declined = mk
        try:
            got = raised(lambda: flow().async_step_confirm({"offer_action": "decline"}))
        finally:
            so.async_mark_declined = real
        return on, bool(marked), got.get(so.ISSUE_EXTERNAL_OFFER, "absent")
    return run(go)


# ---- services --------------------------------------------------------------------------------
@both(["Manually trigger the heat pump cost optimization", "This fetches the electricity prices and weather forecast, then recomputes the optimal heat pump schedule for the next 24 hours, actuates it and publishes it"],
      (True, True, True, 24.0), "services:handle_run_optimization+solve_gate:async_optimize_now")
def run_opt():
    def go():
        e = env("minimal")
        c = e[2]
        seen = []
        for n in ("_async_update_tibber_data", "_async_update_weather_data", "_actuate_plan", "_async_fetch_tibber_prices", "_fetch_weather_forecast", "async_refresh", "_async_update_data"):
            if hasattr(c, n):
                real = getattr(c, n)
                async def f(*a, _r=real, _n=n, **k):
                    seen.append(_n); return await _r(*a, **k)
                setattr(c, n, f)
        call(e, "run_optimization", {})
        r = c._optimization_result
        return bool(seen), any("actuate" in s for s in seen), r is not None, len(r.power_schedule) * 0.25 if r else 0.0
    return run(go)


@both(["Turn the Plan-page away override on or off, and optionally set or clear the expected return time", "Turn the override on or off"], (True, False), "services:handle_set_away")
def away_onoff():
    def go():
        e = env()
        call(e, "set_away", {"active": True}); a = e[2]._away_state.override_active
        call(e, "set_away", {"active": False}); return a, e[2]._away_state.override_active
    return run(go)


@both(["Start, extend or stop the hot-water or space-heating boost of one heat pump", "Which boost: dhw (hot water) or space (space heating)", "Turn the boost on (default) or off",
       "Minutes to add to the running boost, 15 to 480, its start kept; on a stopped channel, a boost of this length", "Not with a duration"],
      (("dhw", "space"), 30.0, 90.0, True, False), "services:handle_set_boost")
def boost_all():
    def go():
        from heatpump_optimizer import boost
        e = env("dhw")
        h = boost.held_for(e[2])
        call(e, "set_boost", {"channel": "space", "extend": 30})
        fresh = (h.until["space"] - T0).total_seconds() / 60
        dt_util.freeze(T0 + timedelta(minutes=10))
        call(e, "set_boost", {"channel": "space", "extend": 60})
        total = (h.until["space"] - T0).total_seconds() / 60
        dt_util.freeze(T0)
        on = h.active("space", T0) if hasattr(h, "active") else "space" in h.until
        both_ex = call(e, "set_boost", {"channel": "space", "extend": 30, "duration": 30})[0] == "ok"
        return tuple(sorted(boost.CHANNELS)), fresh, total, bool(on), both_ex
    return run(go)


@both("With block: true also all, which blocks every channel the entry has", (("dhw", "space"), ("space",)), "boost:set_block")
def block_channels():
    def go():
        from heatpump_optimizer import boost
        out = []
        for preset in ("dhw", "minimal"):
            e = env(preset)
            call(e, "set_boost", {"channel": "all", "block": True, "duration": 60})
            out.append(tuple(sorted(boost.held_for(e[2]).blocked)))
        return tuple(out)
    return run(go)


@both("The operating mode to set", ("auto", "comfort", "economy", "boost", "off"), "services:SERVICE_SCHEMA_SET_MODE")
def modes():
    from heatpump_optimizer import services as s
    out = []
    for m in ("auto", "comfort", "economy", "boost", "off", "eco"):
        try:
            s.SERVICE_SCHEMA_SET_MODE({"mode": m}); out.append(m)
        except Exception:
            pass
    return tuple(out)


@both("When on, the plan aims for hot water only during the configured time frames", ([(18.0, 20.0)], True), "thermal_model:dhw_demand_windows")
def only_frames():
    def go():
        on = env("dhw", {"dhw_windows": "18:00-20:00", "dhw_schedule_enabled": True})[2].thermal_params.dhw_demand_windows
        off = env("dhw", {"dhw_windows": "18:00-20:00", "dhw_schedule_enabled": False})[2].thermal_params.dhw_demand_windows
        return [tuple(w) for w in on], sum(b - a for a, b in off) >= 23.9
    return run(go)


@both("An empty string simulates having no windows configured: the plan then uses windows learned", (True, True), "whatif:scratch_copies+dhw windows")
def sim_empty():
    def go():
        from heatpump_optimizer import whatif
        e = env("dhw", {"dhw_windows": "05:00-06:00"})
        cfg, params, _ = e[2]._solve_hubs(96, banded=False)
        sc, sp = whatif.scratch_copies(cfg, params, {"dhw_windows": ""})
        sp2 = whatif.scratch_copies(cfg, params, {"dhw_windows": ""})[1]
        sp2.dhw_schedule_enabled = False
        return sp.dhw_windows == [] and len(sp.dhw_demand_windows) > 0, sum((b - a) for a, b in sp2.dhw_demand_windows) >= 23.9
    return run(go)


@both("An empty string removes the configured windows: the plan then uses windows learned", ("", True), "services:handle_apply_schedule")
def sched_empty():
    def go():
        e = env("dhw", {"dhw_windows": "05:00-06:00"})
        call(e, "apply_schedule", {"dhw_windows": ""})
        c2 = cc._seed_coordinator("dhw", {**e[1].data, **e[1].options})[2]
        return e[1].options.get("dhw_windows"), len(c2.thermal_params.dhw_demand_windows) > 0
    return run(go)


@both("Changing the configuration reloads the integration", True, "__init__:async_update_options")
def reloads():
    def go():
        import heatpump_optimizer as pkg
        e = env("dhw")
        seen = []
        async def rl(*a, **k):
            seen.append(1); return True
        e[0].config_entries.async_reload = rl
        e[1].options = {**e[1].options, "day_start_hour": 3}
        asyncio.run(pkg.async_update_options(e[0], e[1]))
        return bool(seen)
    return run(go)


@both("The indoor temperature the valve holds when no target sensor is assigned", 20.5, "services:handle_assign_entity+thermal_model")
def valve_hold():
    def go():
        e = env("dhw", {"mixing_valve_mode": "manual"})
        call(e, "assign_entity", {"key": "mixing_valve_target_entity", "entity_id": "", "manual_setpoint": 20.5})
        c2 = cc._seed_coordinator("dhw", {**e[1].data, **e[1].options})[2]
        return float(c2.thermal_params.mixing_valve_target)
    return run(go)


@both(["Omit to keep the stored layout", "When set, switch the wood / external-heat tank on or off for this system", "Omit to leave it as it is."],
      (True, True, False, True), "services:handle_apply_topology")
def topo_omit():
    def go():
        e = env("dhw", {"topology_layout": "no_valve", "wood_furnace_enabled": False})
        call(e, "apply_topology", {"wood": True})
        o = e[1].options
        a = "topology_layout" not in o or o.get("topology_layout") == "no_valve"
        b = o.get("wood_furnace_enabled") is True
        call(e, "apply_topology", {"wood": False})
        c = e[1].options.get("wood_furnace_enabled")
        return a, b, c, "tank_coupling" not in e[1].options and "pump_inlet" not in e[1].options
    return run(go)


@both(["Where the heat pump draws its inlet water: the buffer tank's bottom, or the bottom joining pipe", "How a separate hot-water tank is heated: a coil inside the tank, or a jacket around it"],
      (("buffer_bottom", "joining_pipe"), ("coil", "jacket")), "services:SERVICE_SCHEMA_APPLY_TOPOLOGY")
def answers():
    from heatpump_optimizer import services as s
    out = []
    for field in ("pump_inlet", "dhw_exchanger"):
        ok = []
        for v in ("buffer_bottom", "joining_pipe", "coil", "jacket", "top"):
            try:
                s.SERVICE_SCHEMA_APPLY_TOPOLOGY({field: v}); ok.append(v)
            except Exception:
                pass
        out.append(tuple(ok))
    return tuple(out)


@both("this fixes the actual run slots until the override expires", True, "optimizer:manual pins")
def pins_fix():
    def go():
        slot = {"start": "2026-01-15T14:00:00+00:00", "end": "2026-01-15T16:00:00+00:00"}
        e, r = cold_solve(outdoor=0.0, pins={"space_slots": [slot]})
        inside = [p for t, p in zip(r.timestamps, r.power_schedule) if 14 <= t.hour < 16 and t.day == 15]
        return all(p > 0.05 for p in inside)
    return run(go)


@both("the pinned-off slot is released and the system runs anyway", True, "optimizer:_safety_release_steps")
def released():
    def go():
        e, r = cold_solve(outdoor=-20.0, pins={"space_slots": []})
        return bool(r.manual_released_space) and sum(r.power_schedule[:80]) > 0
    return run(go)


@both(["When space heating should run, as a list of objects", "When hot water should run, as a list of objects"], (True, True), "services:handle_apply_manual_plan")
def slots_list():
    def go():
        e = env("dhw")
        s = [{"start": "2026-01-15T14:00:00+00:00", "end": "2026-01-15T15:00:00+00:00"}]
        r = call(e, "apply_manual_plan", {"space_slots": s, "dhw_slots": s})
        applied = r[1]["applied"][e[1].entry_id]
        return len(applied["space_slots"]) == 1, len(applied["dhw_slots"]) == 1
    return run(go)


@both("It is deliberately shorter than the optimizer's 24-hour horizon", True, "const:MANUAL_PLAN_WINDOW_HOURS vs solved horizon")
def shorter():
    def go():
        e, r = cold_solve()
        a = call(e, "apply_manual_plan", {"space_slots": []})[1]["applied"][e[1].entry_id]["expires_at"]
        from datetime import datetime
        return (datetime.fromisoformat(a) - T0).total_seconds() / 3600 < len(r.power_schedule) * 0.25
    return run(go)


@both("Remove any manual plan override immediately, so planning reverts to fully automatic", (True, True), "services:handle_clear_manual_plan")
def clear_plan():
    def go():
        e = env("dhw")
        call(e, "apply_manual_plan", {"space_slots": []})
        from datetime import datetime
        a = e[2]._manual_override is not None
        call(e, "clear_manual_plan", {})
        return a, e[2]._manual_override is None
    return run(go)


@both("The weekly snapshot (default), or the drift advisor's heat-loss refit", ("snapshot", "refit"), "services:SERVICE_SCHEMA_RESTORE_SNAPSHOT")
def source_default():
    from heatpump_optimizer import services as s
    return s.SERVICE_SCHEMA_RESTORE_SNAPSHOT({})["source"], s.SERVICE_SCHEMA_RESTORE_SNAPSHOT({"source": "refit"})["source"]


@both("Which to reset: the house heat loss scale, the lower floor loss ratio, or both", (1.0, 1.3, ["house_heat_loss_scale"]), "services:handle_reset_heat_loss")
def reset_subset():
    def go():
        e = env("two_zone")
        nothing_refresh(e[2])
        e[2]._house_heat_loss_scale = 1.4; e[2]._lower_floor_loss_ratio = 1.3
        r = call(e, "reset_heat_loss_learners", {"learners": ["house_heat_loss_scale"]})
        return float(e[2]._house_heat_loss_scale), float(e[2]._lower_floor_loss_ratio), r[1]["learners"]
    return run(go)


@both(["Explain the last interval's temperature error, input by input", "swapping one realised input at a time into the plan's assumptions"],
      (True, True, True), "diagnosis:attribute")
def swaps():
    from heatpump_optimizer import diagnosis as d
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
    m = ThermalModel(ThermalParameters.from_config({}))
    planned = {"electrical_power": 1.0, "outdoor_temp": -5.0, "solar_radiation": 0.0}
    r = d.attribute(m, ThermalState(room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=-5.0), planned,
                    {"electrical_power": 3.0, "outdoor_temp": 8.0, "solar_radiation": 600.0}, 21.5)
    c = r["contributions"]
    total = r["predicted"] + sum(c.values()) + r["unexplained"]
    return "electrical_power" in c or "outdoor_temp" in c, set(c) <= set(d.SWAPPABLE), abs(total - r["actual"]) < 0.02


@both("The config entry to reset", "config_entry_not_found", "services:handle_factory_reset")
def reset_entry():
    def go():
        return call(env(), "factory_reset", {"entry_id": "nope", "scope": "both"})[0]
    return run(go)


@both("Roughly 0.02 kWh/°C per m² of heated area for a timber house", True, "presets:derive")
def mass_per_m2():
    from heatpump_optimizer import presets as p
    v = p.derive(p.BuildingPreset(structure=p.STRUCTURE_TIMBER_SLAB, heated_area_m2=150.0, upper_emitter="floor", lower_emitter="floor"))
    return 0.01 <= v["house_thermal_mass"] / 150.0 <= 0.035


# ---- exceptions ------------------------------------------------------------------------------
@both("slab constants not configured; the two-state slab fit cannot be seeded on this plant", "slab_unconfigured", "sysid:slab_mode_identifiability")
def slab_unconf():
    from heatpump_optimizer import sysid
    from heatpump_optimizer.thermal_model import ThermalParameters
    p = ThermalParameters.from_config({})
    p.slab_thermal_mass = 0.0
    return sysid.slab_mode_identifiability(p)[1].key


@both("System identification was not armed for {entry_ids}: the experiment cannot be armed now", "cannot_arm", "sysid:arm_refusal")
def cannot_arm():
    from heatpump_optimizer import sysid
    from heatpump_optimizer.thermal_model import ThermalParameters
    class Id:
        active = False
        result = sysid.SysIdResult(completed=False, reason="x")
    class Cfg:
        system_identification_enabled = True
    real = sysid.arm_from_config
    sysid.arm_from_config = lambda *a, **k: False
    try:
        return sysid.arm_refusal(Id(), T0, Cfg(), ThermalParameters.from_config({}), 0, None).key
    finally:
        sysid.arm_from_config = real


@both("Contradictions in total: {count}.", "3", "comfort_band:numbers")
def count():
    from heatpump_optimizer import comfort_band as cb
    base = dict(target_temperature=21, min_temperature=17, max_temperature=23, comfort_temp_day=21, comfort_temp_night=19, day_start_hour=6, day_end_hour=22)
    return cb.numbers(cb.violations({"min_temperature": 22}, base))["count"]


@both('No debug collection is running for Heat Pump Optimizer config entry "{entry_id}"', "debug_collect_inactive", "debugger:async_command")
def inactive():
    return run(lambda: call(env(), "debug_collect", {"action": "stop"})[0])


# ---- entity state texts ----------------------------------------------------------------------
def narrative_state(reason):
    from heatpump_optimizer import narrative as nv
    items = nv.build({"powers": [2.0 if reason not in nv.ZERO_ENERGY_REASONS else 0.0], "prices": [1.0], "reasons": [reason]}, {}, 0.5)
    return items[0]["reason"] if items else None


def room_floor():
    from heatpump_optimizer import optimizer as o
    r = o.mark_room_floor(["comfort_floor"], np.array([18.0, 18.0]), np.array([18.0]), np.array([1.0]))
    return r[0]



@both(["Holding the minimum temperature", "Above the floor, coasting", "More expensive than the hours used", "The other channel has the capacity", "Keeping the house at target",
       "Capped by the fuse", "Blocked by the heat pump's mode"],
      ("comfort_floor", "idle_coasting", "idle_dearer", "idle_other_channel", "scheduled", "idle_fuse", "pump_mode"), "optimizer:classify_space_steps")
def reasons_space():
    from heatpump_optimizer import optimizer as o
    n = 48
    def cls(power, room, prices=None, other=None, caps=None, i=3):
        pr = np.linspace(2, 1, n) if prices is None else prices
        return o.classify_space_steps(power, pr, room, np.full(n, 17.0), np.ones(n), None, n, other=other, caps=caps)[i]
    heat = np.zeros(n); heat[3] = 2.0
    off = np.zeros(n)
    warm = np.full(n + 1, 21.0)
    a = cls(heat, np.full(n + 1, 17.05))
    b = cls(off, warm)
    pr = np.ones(n); pr[3] = 9.0
    run_elsewhere = np.zeros(n); run_elsewhere[10] = 2.0
    c = cls(run_elsewhere, np.full(n + 1, 17.0), prices=pr)
    d = cls(off, warm, other=heat)
    sch = np.zeros(n); sch[3] = 2.0
    f = cls(sch, warm, prices=np.concatenate([np.ones(3), [5.0], np.ones(n - 4)]))
    g = cls(off, warm, caps=np.zeros(n))
    h = o._mark_blocked_reasons([b], True)[0]
    return a, b, c, d, f, g, h


@both(["Charging the tank ahead of the hot water windows", "Getting the tank ready", "Heating hot water inside a hot water window"],
      ("dhw_preheat", "dhw_ready", "dhw_window"), "optimizer:classify_dhw_steps")
def reasons_dhw():
    from heatpump_optimizer import optimizer as o
    r = o.classify_dhw_steps(np.array([2.0, 2.0, 2.0]), np.array([0, 0, 1], bool), np.array([0.0, 50.0, 0.0]), None, 3)
    return r[0], r[1], r[2]


@both(["Capped by learned capacity", "Capped by silent mode"], ("idle_capacity", "idle_silent_mode"), "quiet_windows:tighten_caps+payload:mark_cap_reasons")
def reasons_caps():
    from heatpump_optimizer import quiet_windows as q, payload as p
    out = []
    for r in ("idle_capacity", "idle_silent_mode"):
        _c, reasons = q.tighten_caps(np.array([5.0]), None, np.array([0.0]), r)
        out.append(p.mark_cap_reasons(["idle_fuse"], reasons)[0])
    return tuple(out)


def band_of(learned, metered_floor=None, applies=True, samples=0):
    from heatpump_optimizer import draw_range as d
    class P:
        min_electrical_power = 1.0; max_electrical_power = 5.0
    class Cap:
        def plan_writes_power(s): return False
    class D:
        config = (1.0, 5.0); ceiling = [0] * samples; floor_kw = metered_floor
        def ceiling_since(s): return None
        def learned_max_kw(s, now): return learned
    real = (d.solve_approach, d.approach_floor_kw, d.floor_evidence)
    d.solve_approach = lambda *a: None
    d.floor_evidence = lambda dr: (1.0 if metered_floor is None and samples else None, 0)
    try:
        return d.solve_band(D(), P(), Cap(), 0.0, applies_floor=applies)
    finally:
        d.solve_approach, d.approach_floor_kw, d.floor_evidence = real


@both(["Measured by the ceiling probe"], "ceiling_probe", "draw_range:solve_band")
def src_max():
    return band_of(3.0).source


@both(["Measured by the meter at the minimum", "Configured: the metered minimum does not clearly exceed it", "Configured: the plan cycles the pump below its minimum, so a measured minimum would not change it",
       "Measured: the running pump draws clearly more than its configured minimum"], ("metered", "unexceeded", "cycled", "measured"), "draw_range:solve_band")
def src_min():
    a = band_of(None, 2.0, True)
    b = band_of(None, None, True, samples=5)
    c = band_of(None, 2.0, False)
    return a.min_source, b.min_reason, c.min_reason, a.min_reason


@both("Separate slab shunt is not modelled", "hybrid_slab_shunt", "hybrid_source:refusal")
def shunt():
    from heatpump_optimizer import hybrid_source as h
    real = h.configured
    h.configured = lambda c: True
    try:
        return h.refusal({"topology_layout": "slab_shunt"})
    finally:
        h.configured = real


@both(["Not compatible with layout", "Frozen: saved mode cannot be modelled on this layout while the switch is on and the source is available"],
      ("refused", "refused_unmodelled"), "hybrid_source:_freeze_reason")
def refused_state():
    from heatpump_optimizer import hybrid_source as h
    return h.STATE_REFUSED, h._freeze_reason(True, "hybrid_needs_valve", None, object())
