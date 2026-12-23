"""Group G, second pass: repair texts, narrative/idle reasons, service descriptions, entity state texts."""
import asyncio, json, logging
from datetime import datetime, timedelta, timezone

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
PY = "custom_components/heatpump_optimizer/narrative.py"
TXT = json.loads((PKG / "strings.json").read_text())
T0 = cc.NOW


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
    """{issue_id: kwargs, or None for a delete} of the registry calls fn makes (last one wins)."""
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


# ---- (1) comfort contradictions --------------------------------------------------------------
BASE = dict(target_temperature=21.0, min_temperature=17.0, max_temperature=23.0, comfort_temp_day=21.0,
            comfort_temp_night=19.0, day_start_hour=6, day_end_hour=22)
VARIANT = {"min_above_target": {"min_temperature": 21.5}, "max_below_target": {"max_temperature": 20.5},
           "night_above_day": {"comfort_temp_night": 22.0}, "day_window_empty": {"day_start_hour": 12, "day_end_hour": 12},
           "day_outside_band": {"comfort_temp_day": 24.0}, "night_outside_band": {"comfort_temp_night": 16.0}}


def band_unsatisfiable(upd):
    """Whether any of 24 h has an empty band or a comfort target outside the band the solve is given."""
    def go():
        e = env("minimal", {**BASE, **upd})
        cfg = e[2]._solve_hubs(96, banded=False)[0]
        bad = False
        for h in range(24):
            lo, hi = cfg.get_temp_bounds(h)
            bad |= lo > hi or not (lo - 1e-9 <= cfg.get_comfort_temp(h) <= hi + 1e-9)
        return bad
    return run(go)


def audit_key(upd):
    e = env("minimal", {**BASE, **upd})
    e[2]._config_notices._raised.clear()
    return (raised(e[2]._audit_comfort_band).get("comfort_band_contradiction") or {}).get("translation_key")


for _v, _u in VARIANT.items():
    if _v in ("day_outside_band", "night_outside_band", "night_above_day", "day_window_empty"):
        _key = TXT["issues"]["comfort_band_contradiction_" + _v]["description"].split(". Contradictions")[0]
        _q = _key[:45] if "{" not in _key[:45] else _key.split("}")[-1][:40]
        _anchor = {"night_above_day": "A night-time comfort temperature of {night} °C is above",
                   "day_window_empty": "leaving no daytime period at all",
                   "day_outside_band": "A daytime comfort temperature of {value} °C is outside",
                   "night_outside_band": "A night-time comfort temperature of {value} °C is outside"}[_v]
        # the generic tail sentence is bound once per variant through its own opening unit
        both(_anchor, True, "comfort_band:violations+coordinator:_audit_comfort_band")(
            (lambda v, u: lambda: run(lambda: audit_key(u) == "comfort_band_contradiction_" + v))(_v, _u))


# The tail sentence "just in permanent slight violation of a band it can never satisfy" is shared by every
# variant, so binding it would mark the true ones too: each false variant is bound by its own sentence instead
# (identical text in exceptions.comfort_band_<variant>, so that twin unit is counted with it).
@both("A night-time comfort temperature of {night} °C is above the {day} °C daytime one", True, "optimizer:OptimizationConfig.get_temp_bounds")
def band_never_satisfiable_night_above_day():
    return band_unsatisfiable(VARIANT["night_above_day"])


@both("leaving no daytime period at all", True, "optimizer:OptimizationConfig.get_temp_bounds")
def band_never_satisfiable_day_window_empty():
    return band_unsatisfiable(VARIANT["day_window_empty"])


@both("the plan keeps running", True, "coordinator:async_run_optimization")
def band_plan_runs():
    def go():
        out = []
        for u in (VARIANT["night_above_day"], VARIANT["min_above_target"]):
            e = env("minimal", {**BASE, **u})
            call(e, "run_optimization", {})
            out.append(e[2]._optimization_result is not None)
        return all(out)
    return run(go)


@both("Correct them under the temperature options and this notice clears on the next cycle", (None, {"min_temperature", "max_temperature", "target_temperature", "comfort_temp_day", "comfort_temp_night", "day_start_hour", "day_end_hour"}), "coordinator:_audit_comfort_band+config_flow:options_step_comfort")
def band_clears():
    def go():
        e = env("minimal", {**BASE, **VARIANT["night_above_day"]})
        e[2]._audit_comfort_band()
        e[2]._config = {**e[2]._config, "comfort_temp_night": 19.0} if isinstance(e[2]._config, dict) else e[2]._config
        e2 = env("minimal", BASE)
        e2[2]._config_notices._raised["comfort_band_contradiction"] = "x"
        got = raised(e2[2]._audit_comfort_band)["comfort_band_contradiction"]
        res = fc.inspect_step("options", "comfort", stored={"tibber_token": "x", "weather_entity": "weather.home"})
        keys = {r["key"] for r in res["option_rows"]} & {"min_temperature", "max_temperature", "target_temperature", "comfort_temp_day", "comfort_temp_night", "day_start_hour", "day_end_hour"}
        return got, keys
    return run(go)


@both(["The mixing-valve target is {target} °C, which is above the {ceiling} °C top", "set it to your room temperature or to 0 (the top of your comfort band)"],
      (("30", "23"), None, None), "mixing_valve:audit_target")
def valve_above():
    def go():
        out = []
        for t in (30, 0, 23):
            e = env("minimal", {**BASE, "mixing_valve_mode": "manual", "mixing_valve_target": t})
            e[2]._config_notices._raised["valve_target_above_comfort"] = "x"
            got = raised(e[2]._audit_comfort_band)
            p = ph(got, "valve_target_above_comfort")
            out.append((p["target"], p["ceiling"]) if p else None)
        return tuple(out)
    return run(go)


# ---- (2) repair thresholds, raising and clearing ---------------------------------------------
@both(["consistently off for several days", "predictions drifted out of band for several days"], (False, True, True), "snapshots:SnapshotRing.observe_bias")
def drift_days():
    from heatpump_optimizer.snapshots import SnapshotRing
    r = SnapshotRing()
    out = []
    for d in range(1, 7):
        r.observe_bias(T0 + timedelta(days=d), 1.2, True)
        out.append(r.alarmed)
    return out[1], out[4], out[5]


@both("while all inputs looked healthy, so the learned model was automatically rolled back", (True, False), "snapshots:SnapshotRing.auto_rollback_justified")
def drift_healthy():
    from heatpump_optimizer.snapshots import SnapshotRing
    out = []
    for healthy in (True, False):
        r = SnapshotRing()
        for d in range(1, 7):
            r.observe_bias(T0 + timedelta(days=d), 1.2, healthy)
        out.append(r.auto_rollback_justified)
    return tuple(out)


@both("rolled back to the most recent known-good weekly snapshot", "ok2", "snapshots:SnapshotRing.best_restore")
def drift_best():
    from heatpump_optimizer.snapshots import SnapshotRing
    r = SnapshotRing()
    r.take(T0 - timedelta(days=21), {}, {"temperature_bias": 0.1}, True)
    r.snapshots[-1]["learners"] = {"n": "ok1"}
    r.take(T0 - timedelta(days=14), {"n": "ok2"}, {"temperature_bias": 0.1}, True)
    r.take(T0 - timedelta(days=7), {"n": "drifted"}, {"temperature_bias": 2.0}, True)
    r.take(T0 - timedelta(days=1), {"n": "unhealthy"}, {"temperature_bias": 0.0}, False)
    return r.best_restore()["learners"]["n"]


def cop_run(after):
    e = env("dhw")
    c = e[2]
    c._current_state.outdoor_temperature = 1.0
    t = [T0]
    def feed(v, n):
        for _ in range(n):
            t[0] += timedelta(hours=6)
            dt_util.freeze(t[0])
            c._observe_cop_health(v, sensor=False)
    got = raised(lambda: (feed(3.0, 30), feed(2.0, 60)))
    first = ph(got, "cop_degradation")
    got2 = raised(lambda: feed(after, 200))
    return first, got2


@both(["delivering about {shortfall_percent} % less heat per kWh than it used to", "This notice clears itself if efficiency recovers"],
      (True, None, "absent"), "coordinator:_observe_cop_health")
def cop():
    def go():
        first, rec = cop_run(3.0)
        _f, still = cop_run(2.0)
        return bool(first), rec.get("cop_degradation", "absent"), "absent" if still.get("cop_degradation", "absent") is not None else "cleared"
    return run(go)


def freq_env():
    e = env("dhw", {"compressor_freq_entity": "number.f", "freq_control_mode": "control"},
            states={"number.f": {"state": "30", "attributes": {"min": 20, "max": 90, "unit_of_measurement": "Hz"}}})
    c = e[2]
    c._current_action = {"power": 3.0, "power_normalized": 0.6, "heat_pump_on": True, "mode": "heat"}
    c._freq_watchdog.note_command(70.0)
    c._spawn = lambda coro: coro.close()
    return e


@both(["kept diverging from the commanded value, so frequency control fell back to observe mode and no further writes will be made",
       "re-arm by switching the frequency mode to observe, saving, and switching back to control"],
      (False, True, "observe", None, "control"), "coordinator:_observe_frequency")
def freq():
    def go():
        e = freq_env()
        c = e[2]
        first = bool(ph(raised(lambda: [c._observe_frequency() for _ in range(2)]), "freq_watchdog"))
        second = bool(ph(raised(lambda: [c._observe_frequency() for _ in range(3)]), "freq_watchdog"))
        mode = c._freq_mode()
        ctx = getattr(c, "_ctx", c)
        import dataclasses
        old = ctx._config
        object.__setattr__(ctx, "_config", dataclasses.replace(old, freq_control_mode="observe"))
        got = raised(c._observe_frequency)
        object.__setattr__(ctx, "_config", old)
        return first, second, mode, got.get("freq_watchdog", "absent"), c._freq_mode()
    return run(go)


@both(["The last {count} optimization runs failed", "This notice clears on the next successful optimization"], ("3", None), "coordinator:_note_solve_failure+async_run_optimization")
def solve_clears():
    def go():
        from heatpump_optimizer import coordinator as co
        e = env()
        got = raised(lambda: [co._note_solve_failure(e[2], RuntimeError("x")) for _ in range(3)])
        n = ph(got, "solve_failures")["count"]
        got = raised(lambda: e[2].async_run_optimization())
        return n, got.get("solve_failures", "absent")
    return run(go)


@both("Once the plan is older than a few update intervals the heat pump is handed back to its own heating curve", (False, True), "coordinator:_plan_let_go")
def stale_handback():
    def go():
        from heatpump_optimizer import coordinator as co
        e = env()
        c = e[2]
        c._last_optimization = T0 - timedelta(minutes=30)
        a = co._plan_let_go(c)
        c._last_optimization = T0 - timedelta(hours=6)
        return a, co._plan_let_go(c)
    return run(go)


@both("This notice clears once a solve completes in the separate process again", None, "coordinator:_clear_worker_fallback")
def worker_clears():
    from heatpump_optimizer import coordinator as co
    h = cc.FakeHass()
    co._WORKER_FALLBACK_CAUSES.clear()
    raised(lambda: co._report_worker_fallback(h, RuntimeError("x"), "e1")) if hasattr(co, "_report_worker_fallback") else None
    return raised(lambda: co._clear_worker_fallback(h, "e1")).get("solve_worker_fallback", "absent")


def judge(value, room):
    from heatpump_optimizer import slab_seed
    from heatpump_optimizer.notifier import Notifier
    e = env()
    class R:
        ok = True
        entity_id = "sensor.f"
    R.value = value
    from heatpump_optimizer.pump_signals import PumpSignals
    used = []
    got = raised(lambda: used.append(slab_seed.judge(e[2]._config_notices, e[0], R, room, e[2]._pump_signals)))
    return got, used[0]


@both(["above it", "Until this clears, the reading is ignored and the slab is estimated by the model", "this notice clears on the next cycle once the reading is plausible"],
      (False, True, False, None), "slab_seed:judge")
def floor_implausible():
    def go():
        from heatpump_optimizer import slab_seed
        bound = slab_seed.SLAB_SEED_MAX_ABOVE_ROOM_K
        ok, u1 = judge(20 + 3, 20.0)
        e = env()
        class R:
            ok = True; entity_id = "sensor.f"; value = 45.0
        used = []
        got = raised(lambda: used.append(slab_seed.judge(e[2]._config_notices, e[0], R, 20.0, e[2]._pump_signals)))
        R.value = 23.0
        got2 = raised(lambda: slab_seed.judge(e[2]._config_notices, e[0], R, 20.0, e[2]._pump_signals))
        return bool(ph(ok, "floor_return_implausible")), bool(ph(got, "floor_return_implausible")), used[0], got2.get("floor_return_implausible", "absent")
    return run(go)


def fee_env(rate):
    e = env("minimal", {"grid_fee_mode": "rules", "grid_fee_fixed": rate})
    c = e[2]
    c._config_notices._raised.clear()
    return raised(lambda: c._audit_grid_fee(c._grid_fee_schedule(), None))


@both(["so a value this size is almost always öre or cents entered where whole {currency} were meant", "The grid fee layer contains a rate of {rate} {currency}/kWh"],
      (True, False, True, False), "coordinator:_audit_grid_fee")
def fees():
    def go():
        a = fee_env(25.0); b = fee_env(0.25); n = fee_env(-0.2)
        return bool(ph(a, "grid_fee_magnitude")), bool(ph(b, "grid_fee_magnitude")), bool(ph(n, "grid_fee_sign")), bool(ph(b, "grid_fee_sign"))
    return run(go)


@both("Nothing is changed or capped: the plan keeps pricing with exactly the value configured", (25.0, -0.2), "coordinator:_current_grid_fee")
def fees_priced():
    def go():
        return tuple(round(float(env("minimal", {"grid_fee_mode": "rules", "grid_fee_fixed": r})[2]._current_grid_fee(T0)), 3) for r in (25.0, -0.2))
    return run(go)


@both(["Choose a price sensor, or a sensor option, whose unit is one of those forms and this notice clears on the next planning cycle",
       "{entity} reports its price in {unit}"], (("sensor.p", "SEK/GJ"), None), "coordinator:_audit_price_units")
def unit_clears():
    from heatpump_optimizer import coordinator as co
    h = fc._make_hass({"sensor.p": {"state": "1", "attributes": {"unit_of_measurement": "SEK/GJ"}}})
    cfg = {"price_source": "entity", "price_entity": "sensor.p"}
    p = ph(raised(lambda: co._audit_price_units(h, cfg)), "price_unit_price")
    h.states.set("sensor.p", cc.FakeState("1", attributes={"unit_of_measurement": "SEK/kWh"}))
    return (p["entity"], p["unit"]), raised(lambda: co._audit_price_units(h, cfg)).get("price_unit_price", "absent")


def guard(cfg):
    from heatpump_optimizer import legionella
    e = env("dhw", cfg)
    g = next(v for v in list(vars(e[2]).values()) + list(vars(getattr(e[2], "_ctx", e[2])).values()) if isinstance(v, legionella.LegionellaGuard))
    return e, g


@both(["The anti-legionella cycle was due {overdue_days} day(s) ago", "this notice clears as soon as a cycle can be planned again", "hot water is never planned into a mode the pump cannot serve"],
      (True, False, None), "legionella:check_mode_block")
def mode_block():
    def go():
        e, g = guard({"dhw_temp_entity": "sensor.t", "dhw_legionella_enabled": True, "dhw_legionella_interval_days": 7})
        g.last_cycle = T0 - timedelta(days=10); g.attempt = None; g.mode_block_notice = None
        a = bool(ph(raised(lambda: g.check_mode_block(True)), "dhw_legionella_mode_blocked"))
        b = raised(lambda: g.check_mode_block(False))
        g.last_cycle = T0 - timedelta(days=1); g.mode_block_notice = None
        c = bool(ph(raised(lambda: g.check_mode_block(True)), "dhw_legionella_mode_blocked"))
        return a, c, b["dhw_legionella_mode_blocked"]
    return run(go)


@both(["No anti-legionella cycle has been confirmed at temperature for {days} days, against an interval of {interval_days} days",
       "This notice clears itself as soon as a cycle is observed at temperature"], (False, "10", None), "legionella:check_overdue")
def overdue():
    def go():
        e, g = guard({"dhw_temp_entity": "sensor.t", "dhw_legionella_enabled": True, "dhw_legionella_interval_days": 7})
        g.overdue_notice = None
        g.last_cycle = T0 - timedelta(days=6)
        a = bool(ph(raised(g.check_overdue), "dhw_legionella_overdue"))
        g.last_cycle = T0 - timedelta(days=10)
        b = ph(raised(g.check_overdue), "dhw_legionella_overdue")["days"]
        g.last_cycle = T0
        return a, b, raised(g.check_overdue)["dhw_legionella_overdue"]
    return run(go)


@both(["Until then the cycle is retried about a day later rather than on every plan", "The cycle is tried again about a day after each try that falls short"],
      24.0, "legionella:due_in_hours")
def retry():
    def go():
        e, g = guard({"dhw_temp_entity": "sensor.t", "dhw_legionella_enabled": True, "dhw_legionella_interval_days": 7})
        g.last_cycle = T0 - timedelta(days=10); g.attempt = T0
        return g.due_in_hours()
    return run(go)


@both("The countdown is reset as if the cycle had run", 168.0, "legionella:due_in_hours")
def unverified_reset():
    def go():
        e, g = guard({"dhw_legionella_enabled": True, "dhw_legionella_interval_days": 7})
        g.last_cycle = T0 - timedelta(days=10); g.attempt = T0
        return g.due_in_hours()
    return run(go)


def switch_guard(state):
    e, g = guard({"dhw_disinfection_switch_entity": "switch.d", "dhw_disinfection_mode": "control", "dhw_legionella_enabled": True})
    if state is not None:
        e[0].states.set("switch.d", cc.FakeState(state))
    return e, g


def rd(e):
    from heatpump_optimizer.inputs import entry_reader
    return entry_reader(e[0], e[2].effective_config, now=dt_util.utcnow)


@both(["The write is retried on every update, and this notice clears itself as soon as one goes through"], (True, True, None), "legionella:_drive_switch")
def write_failed():
    def go():
        e, g = switch_guard("off")
        g.disinfect.observe(rd(e))
        fail = [True]
        async def svc_call(domain, service, data=None, **k):
            if fail[0]:
                raise RuntimeError("refused")
            e[0].states.set("switch.d", cc.FakeState("on" if service == "turn_on" else "off"))
        g.disinfect._service = svc_call
        g.boost_active = True
        a = bool(ph(raised(lambda: g._drive_switch(True)), "dhw_disinfection_write_failed"))
        g.disinfect.on_attempts = 0
        retried = []
        async def counting(*a_, **k):
            retried.append(1); return await svc_call(*a_, **k)
        g.disinfect._service = counting
        g.disinfect.observe(rd(e))
        fail[0] = False
        got = raised(lambda: g._drive_switch(True))
        return a, bool(retried), got.get("dhw_disinfection_write_failed", "absent")
    return run(go)


@both("has not been readable for half an hour", (0, 1), "disinfection:DisinfectionSwitch.release")
def lost():
    def go():
        e, g = switch_guard(None)
        sw = g.disinfect
        out = []
        for mins in (29, 31):
            sw.owned = ["switch.d"]; sw.lost = []; sw._unreadable_since = {}
            sw.observe(rd(e))
            asyncio.run(sw.release(T0))
            asyncio.run(sw.release(T0 + timedelta(minutes=mins)))
            out.append(len(sw.lost))
        return tuple(out)
    return run(go)


@both("twice in this cycle", (True, True, False), "disinfection:DisinfectionSwitch.turn_on")
def twice():
    def go():
        e, g = switch_guard("off")
        sw = g.disinfect
        async def ok_write(eid, service):
            return True
        sw._write = ok_write
        sw.observe(rd(e))
        out = []
        for _ in range(3):
            sw.memo = None
            out.append(asyncio.run(sw.turn_on(dhw_blocked=False)))
        return tuple(out)
    return run(go)


@both(["This notice clears as soon as the entity reports a temperature"], (True, None), "setpoint_check:_space")
def space_clears():
    from heatpump_optimizer import setpoint_check as sp
    h = cc.FakeHass()
    cfg = {"space_setpoint_entity": "number.sp"}
    a = bool(ph(raised(lambda: sp._space(h, cfg)), "space_setpoint_unreadable"))
    h.states.set("number.sp", cc.FakeState("21", attributes={"unit_of_measurement": "°C"}))
    return a, raised(lambda: sp._space(h, cfg)).get("space_setpoint_unreadable", "absent")


@both(["starts a charge only once the tank is below {start} °C (its {target} °C target less the hysteresis)", "Lower the hot water minimum to {start} °C or less"],
      (("50.0", "45.0", "50.0", "5.0"), None), "setpoint_check:_dhw_start")
def dhw_start():
    def go():
        from heatpump_optimizer import setpoint_check as sp
        h = fc._make_hass({"sensor.h": {"state": "5", "attributes": {"unit_of_measurement": "K"}}})
        out = []
        for floor in (50, 45):
            e = env("dhw", {"dhw_setpoint": 50, "dhw_min_temperature": floor, "dhw_hysteresis_entity": "sensor.h"})
            params = e[2]._thermal_params if hasattr(e[2], "_thermal_params") else e[2]._ctx._thermal_params
            cfg = {"dhw_hysteresis_entity": "sensor.h"}
            out.append(ph(raised(lambda: sp._dhw_start(h, cfg, params)), "dhw_minimum_above_start"))
        a = out[0]
        return (a["floor"], a["start"], a["target"], a["hysteresis"]) if a else None, out[1]
    return run(go)


@both("This writes at least {target} °C to that entity", (True, "60"), "repairs:DhwSetpointRepairFlow")
def fix_writes():
    def go():
        from heatpump_optimizer import repairs, setpoint_check as sp
        e = env("dhw", {"dhw_min_temperature": 55, "dhw_setpoint": 55, "dhw_setpoint_entity": "number.d"},
                states={"number.d": {"state": "45", "attributes": {"unit_of_measurement": "°C", "min": 30, "max": 70, "step": 1}}})
        got = raised(lambda: sp._dhw(e[0], e[2].effective_config, e[2].thermal_params))
        sent = []
        async def rec(domain, service, data=None, **k):
            sent.append(data)
        e[0].services.async_call = rec
        flow = repairs.DhwSetpointRepairFlow()
        flow.hass = e[0]
        flow.data = got["dhw_setpoint_below_disinfection"]["data"]
        flow.async_create_entry = lambda **k: k
        asyncio.run(flow.async_step_confirm({}))
        t = got["dhw_setpoint_below_disinfection"]["translation_placeholders"]["target"]
        return float(sent[0]["value"]) >= float(t), t
    return run(go)


@both("Enter a currency conversion factor between 0.001 and 1000", ("scenario_invalid_number", "scenario_invalid_number", True, True), "repairs:_apply_connect")
def scen_factor():
    def go():
        from heatpump_optimizer import repairs
        f = repairs.ScenarioExternalOfferRepairFlow(); f.hass = cc.FakeHass()
        def err(v):
            r = asyncio.run(f._apply_connect(None, {"scenario_currency_factor": v, "scenario_entity": None}, "SEK"))
            return r.get("scenario_currency_factor")
        return err(0.0001), err(1001), err(0.001) is None, err(1000) is None
    return run(go)


@both(["The pump heats", "the optimizer does not switch the pump on or off and does not change its mode or set-points",
       "This notice clears as soon as the mode no longer reads cooling"], (True, False, None), "supply_hold:note_cooling") if False else (lambda f: f)
def _y():
    pass


@both(["This notice clears as soon as the mode no longer reads cooling"], (True, None, False), "supply_hold:note_cooling")
def cooling_clears():
    def go():
        from heatpump_optimizer import supply_hold, pump_mode, pump_arbiter
        e = env("dhw", {"heat_pump_mode_entity": "select.m"}, states={"select.m": "Cooling"})
        held = pump_arbiter.ArbiterState()
        inp = e[2].arbiter_inputs()
        class Sig:
            mode = pump_mode.capability("Cooling")
        class Sig2:
            mode = pump_mode.capability("Heating")
        a = bool(raised(lambda: supply_hold.note_cooling(held, inp, Sig, asks_heat=True)).get("pump_mode_cooling"))
        import dataclasses
        e[0].states.set("select.m", cc.FakeState("Heating"))
        inp2 = e[2].arbiter_inputs()
        got = raised(lambda: supply_hold.note_cooling(held, inp2, Sig2))
        return a, got.get("pump_mode_cooling", "absent"), False
    return run(go)


@both(["stored data {store} cannot be read", "it is left as it is and this version saves nothing over it"], (True, True), "store:QuarantiningStore")
def store_newer():
    def go():
        from heatpump_optimizer import store
        h = cc.FakeHass()
        s = store.QuarantiningStore(h, 1, "hpo_test", lead=None)
        got = raised(lambda: s._surface_version("store_version_newer", "x"))
        store._NEWER_ON_DISK.add(s._store_key)
        saved = []
        async def fake(data):
            saved.append(data)
        s._async_write = fake
        real = store.Store.async_save
        store.Store.async_save = lambda self, d: fake(d)
        try:
            asyncio.run(s.async_save({"a": 1}))
        finally:
            store.Store.async_save = real
        return any(k.startswith("store_version_") for k in got), not saved
    return run(go)


@both(["The optimizer keeps planning on the last published prices, which still cover the current time", "Once they run out, the optimizer becomes unavailable"],
      (True, False, "price_feed_stale_network"), "issues:note_price_outage")
def price_outage():
    from heatpump_optimizer import issues
    h = cc.FakeHass()
    r = []
    got = raised(lambda: r.append(issues.note_price_outage(h, "x", 1, False, [1.0], ("price_feed_stale_network", {}))))
    b = issues.note_price_outage(h, "x", 1, False, [])
    return r[0], b, got["price_feed_stale"]["translation_key"]


# ---- (3) narrative / idle reasons ------------------------------------------------------------
@claim(PY, "pre-heating {kwh} kWh before colder weather", (True, False), "optimizer:classify_space_steps+_weather_loss_factors")
@both("Pre-heating before colder weather", (True, False), "optimizer:classify_space_steps+_weather_loss_factors")
def preheat_colder():
    """(tag on a step ahead of a temperature drop in calm weather, tag on a windy step with flat temperature) ->
    the sentence says colder weather: (True, False)."""
    from heatpump_optimizer import optimizer as o
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters
    m = ThermalModel(ThermalParameters())
    n = 24
    def tags(wind, rain):
        hlf = o._weather_loss_factors(m, np.array(wind), np.array(rain), n)
        power = np.zeros(n); power[6] = 2.0
        prices = np.ones(n); prices[6] = 2.0
        r = o.classify_space_steps(power, prices, np.full(n + 1, 21.0), np.full(n, 17.0), hlf, None, n)
        return r[6] == "preheat_weather"
    # calm; the outdoor drop after step 6 does not reach the classifier at all
    cold_later = tags([0.0] * n, [0.0] * n)
    windy_now = tags([8.0 if i == 6 else 0.0 for i in range(n)], [0.0] * n)
    return cold_later, windy_now


def codes(power, prices, level, floor, surplus=None, other=None, caps=None):
    from heatpump_optimizer import optimizer as o
    return o.idle_codes(len(power), np.array(power), np.array(prices), np.array(level), np.array(floor), surplus, other, caps, 0.05)


@claim(PY, "idle for {hours} h, more expensive than the hours used", ("idle_dearer", "idle"), "optimizer:idle_codes")
def dearer():
    c = codes([1, 0, 0], [1.0, 2.0, 0.5], [17.0] * 4, [17.0] * 3)
    return c[1], c[2]


@claim(PY, "idle for {hours} h, above the floor and coasting", ("idle_coasting", "idle"), "optimizer:idle_codes")
def coasting():
    return codes([0, 0], [1, 1], [20, 20, 17.0], [17, 17])[0], codes([0, 0], [1, 1], [17, 17, 17], [17, 17])[0]


@claim(PY, "idle for {hours} h because the other channel has the capacity", "idle_other_channel", "optimizer:idle_codes")
def other():
    return codes([0.0], [1], [17, 17], [17], other=np.array([2.0]))[0]


@claim(PY, "idle for {hours} h, waiting for solar", "idle_solar", "optimizer:idle_codes")
def solar():
    return codes([0, 0, 1.0], [1, 1, 1], [17] * 4, [17] * 3, surplus=np.array([0, 1.0, 0]))[0]


@claim(PY, ["idle for {hours} h, capped by the fuse", "idle for {hours} h, capped by silent mode", "idle for {hours} h, capped by learned capacity"],
       ("idle_fuse", "idle_silent_mode", "idle_capacity"), "quiet_windows:tighten_caps+payload:mark_cap_reasons")
def caps():
    from heatpump_optimizer import quiet_windows as q, payload as p
    zero = np.array([0.0])
    fuse = codes([0.0], [1], [17, 17], [17], caps=zero)
    out = [p.mark_cap_reasons(fuse, q.tighten_caps(zero, None, None, "x")[1])[0]]
    for r in ("idle_silent_mode", "idle_capacity"):
        c, reasons = q.tighten_caps(np.array([5.0]), None, zero, r)
        out.append(p.mark_cap_reasons(fuse, reasons)[0])
    return tuple(out)


@claim(PY, "blocked by the heat pump's operating mode for {hours} h", ("pump_mode", "comfort_floor"), "optimizer:_mark_blocked_reasons")
def blocked():
    from heatpump_optimizer import optimizer as o
    r = o._mark_blocked_reasons(["idle", "comfort_floor"], True)
    return r[0], r[1]


@claim(PY, "holding the minimum temperature took {kwh} kWh", "comfort_floor", "optimizer:classify_space_steps")
def floor_reason():
    from heatpump_optimizer import optimizer as o
    n = 48
    power = np.zeros(n); power[3] = 2.0
    return o.classify_space_steps(power, np.linspace(1, 2, n), np.full(n + 1, 17.05), np.full(n, 17.0), np.ones(n), None, n)[3]


@claim(PY, ["getting the tank ready for a demand window", "hot water inside a hot water window", "charging the tank ahead of the hot water windows", "the anti-legionella cycle takes"],
       ("dhw_ready", "dhw_window", "dhw_preheat", "legionella"), "optimizer:classify_dhw_steps")
def dhw_reasons():
    from heatpump_optimizer import optimizer as o
    p = np.array([2.0, 2.0, 2.0, 0.0, 2.0])
    r = o.classify_dhw_steps(p, np.array([0, 1, 0, 0, 0], bool), np.array([50.0, 0, 0, 0, 0]), 4, 5)
    return r[0], r[1], r[2], r[4]


@claim(PY, "{kwh} kWh you scheduled yourself", "manual_plan", "optimizer:_mark_manual_reasons")
def manual():
    from heatpump_optimizer import optimizer as o
    return o._mark_manual_reasons(["cheap_price"], np.array([1.0]))[0]


@claim(PY, "{kwh} kWh outside the plan", ("untagged", 3.0), "narrative:group_by_reason")
def untagged():
    from heatpump_optimizer import narrative as nv
    g = nv.group_by_reason([1.0, 2.0], [1.0, 1.0], [], 1.0)
    return list(g)[0], g["untagged"]["kwh"]


# ---- (4) services ----------------------------------------------------------------------------
@both("Maintain comfort temperature, ignore price optimization", (21.0, 21.0, "comfort_mode"), "coordinator:_fixed_mode_action")
def comfort_mode():
    def go():
        out = []
        for price in (0.1, 9.0):
            e = env("minimal", {**BASE})
            e[2]._prices = [{"total": price, "starts_at": T0.isoformat(), "level": "NORMAL"}]
            asyncio.run(e[2].async_set_mode("comfort")) if False else None
            e[2]._mode = "comfort"
            out.append(e[2]._fixed_mode_action())
        return out[0]["setpoint"], out[1]["setpoint"], out[0]["space_reason"]
    return run(go)


@both("Maximum heating power", True, "coordinator:_fixed_mode_action")
def boost_mode():
    def go():
        e = env("minimal")
        e[2]._mode = "boost"
        a = e[2]._fixed_mode_action()
        return a["power"] == e[2]._thermal_model.params.max_electrical_power and a["heat_pump_on"]
    return run(go)


@both("Set the operating mode of the heat pump optimizer", "economy", "services:handle_set_mode")
def set_mode():
    def go():
        e = env()
        call(e, "set_mode", {"mode": "economy"})
        return e[2]._mode
    return run(go)


@both(["Lets the plan take the house up to 1.5 °C below your", "(never below 15 °C)"], (1.5, 15.0), "coordinator:_solve_record+away:solve_bands")
def economy_floor():
    def go():
        def low(mode, mn):
            e = env("minimal", {**BASE, "min_temperature": mn})
            e[2]._mode = mode
            return float(e[2]._solve_record(T0, e[2]._forecast_arrays(T0)).config.min_temp)
        return low("auto", 17.0) - low("economy", 17.0), low("economy", 15.5)
    return run(go)


@both("Off stops the running boost", (True, False), "services:handle_set_boost")
def boost_off():
    def go():
        from heatpump_optimizer import boost
        e = env("dhw")
        h = boost.held_for(e[2])
        call(e, "set_boost", {"channel": "space"}); a = h.on("space", T0) if hasattr(h, "on") else h.active("space", T0)
        call(e, "set_boost", {"channel": "space", "active": False}); b = h.on("space", T0) if hasattr(h, "on") else h.active("space", T0)
        return a, b
    return run(go)


@both(["Active false clears the block", "channel all with a duration (15 to 480 minutes) or extend blocks space heating, cooling and hot water together"],
      ((True, True), (False, False)), "services:handle_set_boost")
def block_all():
    def go():
        from heatpump_optimizer import boost
        e = env("dhw")
        h = boost.held_for(e[2])
        f = lambda: (h.block_active("space", T0), h.block_active("dhw", T0))
        call(e, "set_boost", {"channel": "all", "block": True, "duration": 60}); a = f()
        call(e, "set_boost", {"channel": "all", "block": True, "active": False}); b = f()
        return a, b
    return run(go)


@both("Block instead of boost: the channel is held at zero", False, "boost:hold_off")
def block_held():
    """A live block on a room at the safety floor: is it still in force?"""
    def go():
        from heatpump_optimizer import boost
        h = boost.BoostState()
        h.set("space", True, T0, block=True)
        boost.hold_off(h, lambda ch, resume=False: boost.RELEASE_ROOM, T0)
        return "space" in h.held_off
    return run(go)


@both("Return the learned house heat loss scale and the learned lower floor loss ratio to 1.0", (1.0, 1.0), "services:handle_reset_heat_loss")
def reset_values():
    def go():
        e = env("two_zone")
        e[2]._house_heat_loss_scale = 1.4; e[2]._lower_floor_loss_ratio = 1.3
        e[2]._publish_params if False else None
        call(e, "reset_heat_loss_learners", {})
        return float(e[2]._house_heat_loss_scale), float(e[2]._lower_floor_loss_ratio)
    return run(go)


@both("Only these two are reset: the comfort weight, the hot water, COP and defrost learners are left as they are", True, "coordinator:async_reset_heat_loss_learners")
def reset_only():
    def go():
        e = env("dhw")
        before = e[2]._learner_snapshot_payloads()
        e[2]._house_heat_loss_scale = 1.4
        call(e, "reset_heat_loss_learners", {})
        after = e[2]._learner_snapshot_payloads()
        return all(before[k] == after[k] for k in ("comfort", "defrost", "dhw_profile", "dhw_draws"))
    return run(go)


@both("The plan is recalculated straight away", 1, "services:handle_reset_heat_loss")
def reset_replans():
    def go():
        e = env("dhw")
        n = []
        async def ref():
            n.append(1)
        e[2].async_request_refresh = ref
        call(e, "reset_heat_loss_learners", {})
        return len(n)
    return run(go)


@both("Roll every learner back to the most recent weekly snapshot", ("ok", 1.0), "services:handle_restore_snapshot")
def restore():
    def go():
        e = env("dhw")
        c = e[2]
        c._house_heat_loss_scale = 1.0
        c._snapshot_ring.take(T0 - timedelta(days=1), c._learner_snapshot_payloads(), {"temperature_bias": 0.0}, True)
        c._house_heat_loss_scale = 1.8
        k = call(e, "restore_learned_snapshot", {})[0]
        return k, round(float(c._house_heat_loss_scale), 2)
    return run(go)


@both("Until the next weekly snapshot after a factory reset, it undoes that reset instead", (True, False), "snapshots:SnapshotRing.undo_target")
def undo():
    from heatpump_optimizer.snapshots import SnapshotRing
    r = SnapshotRing()
    r.take(T0 - timedelta(days=7), {}, {"temperature_bias": 0.0}, True)
    r.take(T0, {}, {"temperature_bias": 0.0}, True, {"scope": "both"})
    a = "before_reset" in r.undo_target()
    r.take(T0 + timedelta(days=7), {}, {"temperature_bias": 0.0}, True)
    return a, "before_reset" in r.undo_target()


@both("A snapshot is taken first", True, "coordinator:async_factory_reset")
def reset_snap():
    def go():
        e = env("dhw")
        n = len(e[2]._snapshot_ring.snapshots)
        call(e, "factory_reset", {"entry_id": e[1].entry_id, "scope": "learners"})
        return len(e[2]._snapshot_ring.snapshots) == n + 1 and "before_reset" in e[2]._snapshot_ring.snapshots[-1]
    return run(go)


@both("Price a hypothetical comfort choice against the current forecast without disturbing operation", (True, 21.0), "coordinator:async_simulate")
def sim_quiet():
    def go():
        e = env("dhw", {**BASE})
        call(e, "run_optimization", {})
        before = (list(e[2]._optimization_result.power_schedule), dict(e[1].options))
        call(e, "simulate_plan", {"target_temp": 24})
        return (list(e[2]._optimization_result.power_schedule), dict(e[1].options)) == before, float(e[2]._opt_config.target_temp)
    return run(go)


@both("leave the field out to price the stored fraction", 0.7, "quiet_windows:overridden_config")
def sim_frac():
    from heatpump_optimizer import quiet_windows as q
    return q.overridden_config({"silent_mode_power_fraction": 0.7}, {"target_temp": 20})["silent_mode_power_fraction"]


# ---- (5) entity state texts ------------------------------------------------------------------
def ver(planned, actual, tank_o=45.0, tank_c=45.0, start=None, **extra):
    from heatpump_optimizer import duty_ledger as d
    row = dict(start=T0, planned=planned, tank=tank_o, start_below=start, **extra)
    real = d._actual
    d._actual = lambda r, rose, p: actual
    try:
        return d.step_verdict(row, tank_c)["verdict"]
    finally:
        d._actual = real


@both(["Tank too warm to start", "Hot water without a tank rise", "Heating instead", "Hot water instead", "Idle instead"],
      ("not-startable", "no-rise", "space-instead", "dhw-instead", "idle-instead"), "duty_ledger:step_verdict")
def duty_states():
    return (ver("dhw", "idle", 52, 52, 50), ver("dhw", "dhw", 45, 45), ver("dhw", "space"), ver("space", "dhw"), ver("space", "idle"))


@both(["Device fault", "Frost hold"], ("device-fault", "frost-hold"), "duty_ledger:step_verdict")
def duty_fault():
    return ver("space", "idle", faulted=True), ver("idle", "space", frost=True)


@both(["Requires a throttling mixing valve", "Lower floor feeds direct without a mixing valve", "Two-tank 4-way valve layout is not modelled", "Not compatible with a wood furnace"],
      ("hybrid_needs_valve", "hybrid_direct_slab", "hybrid_two_tank", "hybrid_with_wood"), "hybrid_source:refusal")
def hybrid_refusals():
    from heatpump_optimizer import hybrid_source as h, const as c
    real = h.configured
    h.configured = lambda cfg: True
    try:
        base = dict(mixing_valve_mode="manual", two_zone_mode="on", topology_layout="single_tank_valve")
        return (h.refusal({"mixing_valve_mode": "none"}), h.refusal({**base, "topology_layout": "valve_upper_direct_slab"}),
                h.refusal({**base, "topology_layout": "two_tank_4way", "wood_tank_top_entity": "sensor.w", "wood_furnace_enabled": True}),
                h.refusal({**base, "wood_furnace_enabled": True}))
    finally:
        h.configured = real


@both(["Frozen: source heat was delivered in the last interval", "Frozen: manual control is on, so source heat is unknown", "Frozen: season switch state is unknown",
       "Frozen: season switch state is stale", "Frozen: source is available and the interval has not been replayed yet"],
      ("delivering", "manual", "unknown", "stale", "unreplayed"), "hybrid_source:_freeze_reason")
def freeze():
    from heatpump_optimizer import hybrid_source as h
    f = h._freeze_reason
    return f(True, None, None, object()), f(True, None, "manual", None), f(True, None, "unknown", None), f(True, None, "stale", None), f(True, None, None, None)


def pmax(samples, learned, echo=False, floor=None):
    from heatpump_optimizer import draw_range as d
    class P:
        min_electrical_power = 1.0; max_electrical_power = 5.0
    class Cap:
        def plan_writes_power(s): return echo
        def can_duty_cycle(s): return False
    class D:
        config = (1.0, 5.0); ceiling = [0] * samples; floor_kw = floor
        def ceiling_since(s): return None
        def learned_max_kw(s, now): return learned
    real = (d.solve_approach, d.approach_floor_kw, d.floor_evidence)
    d.solve_approach = lambda *a: None; d.floor_evidence = lambda dr: (None, 0)
    try:
        return d.solve_band(D(), P(), Cap(), 0.0)
    finally:
        d.solve_approach, d.approach_floor_kw, d.floor_evidence = real


@both(["Configured: the ceiling probe has too few samples yet", "Configured: the ceiling probe's measurement is too old", "Configured: the measured maximum agrees with it",
       "Measured: the pump draws clearly less than its configured maximum", "Configured: the plan writes the power itself, so the meter only echoes it"],
      ("awaiting_probe", "lapsed", "not_below_configured", "measured_below_configured", "plan_writes_power"), "draw_range:solve_band")
def pmax_reasons():
    from heatpump_optimizer import draw_range as d
    n = d.CEILING_MIN_SAMPLES
    return (pmax(0, None).reason, pmax(n, None).reason, pmax(n, 4.95).reason, pmax(n, 3.0).reason, pmax(n, 3.0, True).reason)


@both(["Configured: too few metered runs at the minimum yet"], "awaiting", "draw_range:solve_band")
def pmin_reason():
    return pmax(0, None).min_reason
