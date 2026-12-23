"""D6-s11 list L: do the English exception fallbacks, refusal reasons and log strings match what production does?

Command (from the export root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/probes_l.py [probe ...]
Expected: one PROBE line per probe, 0 errored; FAILS marks a sentence the code contradicts in some branch.
Baseline: 3b7bae2f. Machine: 4-CPU Linux container.
"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from probe_lib import probe, main

import asyncio, json, logging, math
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS

import numpy as np
import voluptuous as vol

from harness import FakeHass, FakeEntry, FakeState
from homeassistant.config_entries import ConfigEntryState
from homeassistant.util import dt as dt_util

from heatpump_optimizer import (services as S, sysid as Y, quiet_windows as Q, thermal_model as T, coordinator as C,
                                boost as B, topology, const as K, solve_gate, assistant, assistant_flow, pump_arbiter,
                                dhw_planner, pump_signals, pump_mode)

logging.disable(logging.NOTSET)
logging.getLogger().addHandler(logging.NullHandler())
UTC = timezone.utc
T0 = datetime(2026, 1, 10, 23, 0, tzinfo=UTC)


class Cap(logging.Handler):
    def __init__(self, name):
        super().__init__(1)
        self.msgs, self.log = [], logging.getLogger(f"heatpump_optimizer.{name}")

    def emit(self, r):
        self.msgs.append(r.getMessage())

    def __enter__(self):
        self.old = self.log.level
        self.log.setLevel(1)
        self.log.addHandler(self)
        return self

    def __exit__(self, *a):
        self.log.removeHandler(self)
        self.log.setLevel(self.old)


def run(c):
    return asyncio.run(c)


def err(coro_or_fn):
    """(exception text, translation key) of what the call raises."""
    try:
        r = coro_or_fn() if callable(coro_or_fn) else run(coro_or_fn)
        return "", f"no-raise {r!r}"
    except Exception as e:  # noqa: BLE001
        return str(e), getattr(e, "translation_key", type(e).__name__)


def entry(coord=None, eid="e1", loaded=True, data=None):
    e = FakeEntry(data=data or {}, entry_id=eid)
    e.state = ConfigEntryState.LOADED if loaded else ConfigEntryState.NOT_LOADED
    e.runtime_data = coord
    return e


def hass_of(*entries, states=None):
    h = FakeHass(states or {})
    h.config_entries.entries = list(entries)
    return h


def call(**data):
    return NS(data=data)


def tank(has):
    return NS(effective_config={K.CONF_DHW_ENABLED: has}, _ctx=NS(_thermal_params=NS(dhw_enabled=has)),
              thermal_params=NS(dhw_enabled=has, dhw_setpoint=55.0, dhw_min_temp=45.0))


# ---- services ---------------------------------------------------------

def _sim(answers):
    def coord(a):
        async def sim(o, steady=False):
            return a
        return NS(async_simulate=sim, effective_config={})
    h = hass_of(*[entry(coord(a), f"e{i+1}") for i, a in enumerate(answers)])
    return err(S.handle_simulate_plan(h, call()))


@probe
def simulate_generic():
    t, k = _sim([{"error": "boom"}])
    return t == "The what-if simulation could not run for e1" and k == "simulate_plan_failed", f"{k}: {t}"


@probe
def simulate_no_plan_multi():
    t1, _ = _sim([{"error": "no_plan"}])
    t2, _ = _sim([{"error": "no_plan"}, {"error": "boom"}])
    return "e1, e2: no plan exists" not in t2, f"one={t1!r}; e2 failed on a solve error, text={t2!r}"


@probe
def simulate_no_prices_multi():
    t2, _ = _sim([{"error": "no_prices"}, {"error": "boom"}])
    return "e1, e2: fewer than four" not in t2, f"e2 failed on a solve error, text={t2!r}"


def _real(data=None, states=None):
    base = {"tibber_token": "x", "weather_entity": "weather.home"}
    base.update(data or {})
    e = FakeEntry(data=base)
    c = C.HeatPumpOptimizerCoordinator(FakeHass(states or {}), e)
    return c


@probe
def simulate_wait_fixed_mode():
    async def go():
        c = _real()
        c._mode = "off"
        now = dt_util.now().replace(hour=0, minute=0, second=0, microsecond=0)

        async def prices():
            c._prices = [{"starts_at": (now + timedelta(hours=h)).isoformat(), "total": 1.0} for h in range(48)]
        c._fetch_tibber_prices = prices
        for _ in range(3):
            await c.async_refresh()
        return c.last_update_success, c._optimization_result, await c.async_simulate({}, steady=False)
    ok, res, ans = run(go())
    return res is not None, f"mode off, 3 successful refreshes={ok}: plan={'None' if res is None else 'set'}, simulate={ans}"


def _runopt(reasons):
    old = S.async_optimize_now
    async def fake(c):
        return c.reason
    S.async_optimize_now = fake
    try:
        h = hass_of(*[entry(NS(reason=r), f"e{i+1}") for i, r in enumerate(reasons)])
        return err(S.handle_run_optimization(h, call()))
    finally:
        S.async_optimize_now = old


@probe
def runopt_no_prices():
    t, k = _runopt(["no_prices", "solve_failed"])
    return "e1, e2: fewer than four" not in t, f"{k} with e2 reason solve_failed: {t!r}"


@probe
def runopt_solve_failed_auth():
    async def go():
        c = _real()
        old = C.pull_prices

        async def pull(*a):
            return "reauth", C.PriceFailure("Tibber refused the token", "_auth") if _pf_two() else C.PriceFailure("x")
        C.pull_prices = pull
        C.async_get_clientsession = lambda h: None
        c._tibber_start_reauth = lambda: None
        solved = []
        orig = c.async_run_optimization

        async def spy():
            solved.append(1)
            return await orig()
        c.async_run_optimization = spy
        c._mode = "auto"
        try:
            reason = await solve_gate.async_optimize_now(c)
        finally:
            C.pull_prices = old
        return reason, len(solved), getattr(c.last_exception, "translation_key", None)
    reason, solves, key = run(go())
    t, k = _runopt([reason])
    return "the solve failed" not in t, f"refused token: refresh error={key}, solves run={solves}, reason={reason}, text={t!r}"


def _pf_two():
    import inspect
    return len(inspect.signature(C.PriceFailure).parameters) > 1


@probe
def runopt_log():
    with Cap("services") as c:
        _runopt([None])
    return c.msgs == ["Manual optimization triggered via service call"], str(c.msgs)


def _boost(tankless_ok=True, **data):
    d = dict(channel="space", active=True, block=False)
    d.update(data)
    h = hass_of(entry(tank(tankless_ok)))
    return err(S.handle_set_boost(h, call(**d)))


@probe
def block_length():
    t, k = _boost(block=True, duration=30.0)
    ok = k == "block_length_needs_all" and B.BLOCK_HOURS == 2 and _boost(block=True, extend=30.0)[1] == k
    sch = S.SERVICE_SCHEMA_SET_BOOST({"channel": "all", "block": True, "duration": 30})
    return ok and sch["channel"] == B.CHANNEL_ALL, f"BLOCK_HOURS={B.BLOCK_HOURS}; {t}"


@probe
def all_needs_block():
    t, k = _boost(channel="all", block=False)
    h = B.BoostState()
    return k == "boost_all_needs_block" and B._block_targets(h, "all", B.CHANNELS, T0, extending=False) == B.CHANNELS, t


@probe
def no_tank_boost():
    t, k = _boost(False, channel="dhw")
    off = _boost(False, channel="dhw", active=False)[1]
    return k == "boost_no_hot_water" and t == "No hot water is configured for e1: there is no tank to boost", f"{t}; cancel->{off[:40]}"


@probe
def boost_bounds():
    lo, hi = int(B.BOOST_MIN.total_seconds() // 60), int(B.BOOST_MAX.total_seconds() // 60)
    got = {m: _boost(duration=float(m))[1] for m in (lo - 1, hi + 1)}
    inside = [S._boost_minutes(call(duration=float(m)), "duration") for m in (lo, hi)]
    t = _boost(extend=5.0)[0]
    return set(got.values()) == {"boost_invalid_duration"} and None not in inside and f"{lo} to {hi} minutes" in t, t


@probe
def presence_tank():
    h = hass_of(entry(tank(False)))
    t, k = err(S.handle_set_thermal_params(h, call(dhw_tank_volume=200.0)))
    cfg = lambda **kw: T.dhw_enabled_from_config(kw)
    return (k == "set_thermal_params_no_hot_water" and cfg(dhw_tank_volume=200.0) and cfg(dhw_windows="")
            and "dhw_tank_volume would configure a tank it does not have" in t), t


@probe
def plumbing_layout():
    t, k = err(lambda: S._refuse_plumbing("no_valve", {K.CONF_TANK_COUPLING: K.TANK_COUPLINGS[0]}, {}, None))
    lab = topology.LAYOUTS["two_tank_4way"].label
    ok = err(lambda: S._refuse_plumbing("two_tank_4way", {K.CONF_TANK_COUPLING: K.TANK_COUPLINGS[0]}, {}, None))[0]
    return t == f"How the tanks are joined applies only to the {lab} layout" and not ok, t


@probe
def exchanger_tank():
    from heatpump_optimizer import process_plant as PP
    ans = {k: v[0] for k, v in PP.DHW_ANSWERS.items()}
    t, k = err(lambda: S._refuse_plumbing("no_valve", ans, {}, False))
    sep = err(lambda: S._refuse_plumbing("no_valve", ans, {K.CONF_DHW_TANK_VOLUME: 200}, True))[0]
    return k == "apply_topology_exchanger_tank" and not sep, t


@probe
def layout_requirement():
    want = {"no_valve": lambda th, tz, w: not th, "single_tank_valve": lambda th, tz, w: th,
            "two_tank_4way": lambda th, tz, w: th and tz and w,
            "valve_upper_direct_slab": lambda th, tz, w: th and tz and not w}
    bad = [(key, th, tz, w) for key, f in want.items() for th in (0, 1) for tz in (0, 1) for w in (0, 1)
           if bool(K.topology_layout_valid(key, two_zone=bool(tz), throttling=bool(th), wood_probe=bool(w))) != bool(f(th, tz, w))]
    h = hass_of(entry(NS(), data={}))
    t, k = err(S.handle_apply_topology(h, call(layout="two_tank_4way")))
    l = topology.LAYOUTS["two_tank_4way"]
    return not bad and t == f"This system cannot use the {l.label} layout: it needs {l.requirement}", t


@probe
def topology_log():
    h = hass_of(entry(NS()))
    with Cap("services") as c:
        run(S.handle_apply_topology(h, call(layout="no_valve")))
    return c.msgs == ["Topology layout no_valve stored on 1 entry(ies)"], str(c.msgs)


@probe
def windows_overlap():
    t, k = err(lambda: S._refuse_quiet({"quiet_off_windows": "06:00-08:00"}, "", "", "07:00-09:00"))
    t2, k2 = err(lambda: S._refuse_quiet({"quiet_off_windows": "06:00-08:00", "quiet_silent_windows": "07:00-09:00"}, "", "", ""))
    ok = ("off window 06:00-08:00 overlaps the hot-water window 07:00-09:00 on Monday" in t
          and "overlaps the silent window 07:00-09:00 on Monday" in t2)
    return ok and t.startswith("Overlapping quiet windows: "), f"{t} | {t2}"


@probe
def deadband():
    c = tank(True)
    async def up(p):
        pass
    c.async_update_thermal_params = up
    h = hass_of(entry(c))
    m = K.DHW_MIN_TEMP_SETPOINT_MARGIN
    t, k = err(S.handle_set_thermal_params(h, call(dhw_min_temperature=51.0, dhw_setpoint=55.0)))
    e = entry(NS(), data={K.CONF_DHW_ENABLED: True})
    t2, k2 = err(S.handle_apply_schedule(hass_of(e), call(dhw_min_temperature=51.0, dhw_setpoint=55.0)))
    want = f"A hot water minimum of 51 °C leaves no deadband below the 55 °C setpoint; it must be at most {55-m:g} °C"
    edge = err(S.handle_set_thermal_params(h, call(dhw_min_temperature=55 - m, dhw_setpoint=55.0)))[1]
    return t == want == t2 and edge.startswith("no-raise"), f"margin={m}; {t} | at ceiling: {edge[:20]}"


def _zone_cfg(two):
    return {K.CONF_TWO_ZONE_MODE: K.TWO_ZONE_MODE_ON if two else K.TWO_ZONE_MODE_OFF}


@probe
def zone_refusals():
    a = err(lambda: S._refuse_zone_fields_on_one_zone([("e1", NS(effective_config=_zone_cfg(False)))], {"radiator_power_fraction": 0.5}))
    b = err(lambda: S._refuse_house_fields_on_two_zones([("e1", NS(effective_config=_zone_cfg(True)))], {"house_thermal_mass": 5}))
    import inspect
    from heatpump_optimizer import config_flow
    src = inspect.getsource(config_flow)
    page = json.load(open("custom_components/heatpump_optimizer/translations/en.json"))["options"]["step"]
    title = [v.get("menu_options", {}).get("thermal_model_zones") for v in page.values() if "thermal_model_zones" in v.get("menu_options", {})]
    keys = all(f'_F("thermal_model_zones", {k}' in src for k in (
        "CONF_TWO_ZONE_MODE", "CONF_UPPER_FLOOR_HEAT_LOSS", "CONF_LOWER_FLOOR_HEAT_LOSS"))
    sch = S.SERVICE_SCHEMA_SET_THERMAL_PARAMS({"house_thermal_mass": 5, "house_heat_loss_coefficient": 0.2,
                                              "upper_floor_thermal_mass": 3, "lower_floor_thermal_mass": 9})
    ok = a[1].endswith("zone_field_one_zone") and b[1].endswith("house_field_two_zone") and keys and "Two-zone model" in title
    return ok, f"page titles={title} fields-on-page={keys}; {a[0]} | {b[0]}"


@probe
def params_log():
    c = tank(True)
    c.effective_config = {}
    async def up(p):
        c.got = p
    c.async_update_thermal_params = up
    with Cap("services") as cap:
        run(S.handle_set_thermal_params(hass_of(entry(c)), call(window_area=5.0)))
    return cap.msgs == ["Updating thermal parameters: {'window_area': 5.0}"] and c.got == {"window_area": 5.0}, str(cap.msgs)


@probe
def mode_log():
    seen = []
    async def sm(m):
        seen.append(m)
    with Cap("services") as c:
        run(S.handle_set_mode(hass_of(entry(NS(async_set_mode=sm))), call(mode="off")))
    return c.msgs == ["Setting optimizer mode to: off"] and seen == ["off"], str(c.msgs)


@probe
def schedule_log_and_nothing():
    a, b = entry(NS(), "e1"), entry(NS(), "e2")
    h = hass_of(a, b)
    with Cap("services") as c:
        r = run(S.handle_apply_schedule(h, call(day_start_hour=6)))
    n = run(S.handle_apply_schedule(h, call()))
    n2 = run(S.handle_apply_schedule(h, call(dhw_setpoint=55.0)))  # no hot water anywhere: nothing stored
    ok = (c.msgs and c.msgs[0].startswith("Applied schedule to 2 entry(ies): {'e1'") and n["reason"] == n2["reason"] == "nothing to apply"
          and a.options == {"day_start_hour": 6})
    return ok, f"{c.msgs} | empty={n} tankless={n2}"


@probe
def manual_log():
    async def ap(o):
        return {}
    h = hass_of(entry(NS(async_apply_manual_plan=ap), "e1"), entry(NS(async_apply_manual_plan=ap), "e2"))
    with Cap("services") as c:
        run(S.handle_apply_manual_plan(h, call(space_slots=[])))
    return c.msgs == ["Applied manual plan to 2 entry(ies)"], str(c.msgs)


@probe
def away_field():
    try:
        S.SERVICE_SCHEMA_SET_AWAY({})
        return False, "empty accepted"
    except vol.Invalid as e:
        ok = S.SERVICE_SCHEMA_SET_AWAY({"active": True}) and S.SERVICE_SCHEMA_SET_AWAY({"return_time": None})
        return bool(ok) and str(e) == "at least one of active or return_time is required", str(e)


@probe
def return_time():
    t, k = err(S.handle_set_away(hass_of(), call(return_time="banana")))
    return t == "Invalid return_time 'banana': not a date and time", t


@probe
def no_entry_texts():
    a = err(lambda: S._loaded_entries(hass_of(), None))
    b = err(lambda: S._loaded_entries(hass_of(), "zz"))
    c = err(lambda: S._loaded_entries(hass_of(entry(loaded=False)), "e1"))
    d = err(lambda: S._loaded_entries(hass_of(entry(loaded=False)), None))
    ok = (a[0] == d[0] == "No loaded Heat Pump Optimizer config entry matched this call"
          and b[0] == "No Heat Pump Optimizer config entry has the id 'zz'"
          and c[0] == "Heat Pump Optimizer config entry 'e1' is not loaded")
    return ok, f"{a[0]} | {b[0]} | {c[0]}"


@probe
def assign_missing():
    t, k = err(S.handle_assign_entity(hass_of(), call(key=sorted(S.setup_slots.ASSIGNABLE_KEYS)[0], entity_id="sensor.nope")))
    return t == "Entity sensor.nope does not exist", t


@probe
def expires_at():
    t, k = err(S.handle_apply_manual_plan(hass_of(), call(expires_at="banana")))
    return t == "Invalid expires_at 'banana': not an ISO 8601 datetime", t


def _learned(c):
    """The learners' payloads less their save stamps."""
    return json.dumps({k: {f: v for f, v in d.items() if f != "updated_at"} if isinstance(d, dict) else d
                       for k, d in c._learner_snapshot_payloads().items()}, default=str)


@probe
def factory_reset_refused():
    async def go():
        c = _real()
        saved, removed, set_up = [], [], []
        async def unload(eid):
            return False
        async def setup(eid):
            set_up.append(eid)
        c.hass.config_entries.async_unload = unload
        c.hass.config_entries.async_setup = setup
        for s in C._restored_stores(c):
            async def sv(*a, _s=s):
                saved.append(_s)
            s.async_save = s.async_remove = sv
        before = (dict(c.entry.data), dict(c.entry.options), _learned(c))
        voided = []
        async def reset(*a):
            voided.append(1)
        c.async_reset_heat_loss_learners = reset
        e = entry(c, "test_entry", data=c.entry.data)
        e.runtime_data = c
        t = None
        try:
            await S.handle_factory_reset(hass_of(e), call(entry_id="test_entry", scope=K.FACTORY_RESET_SCOPES[-1]))
        except Exception as x:  # noqa: BLE001
            t = str(x)
        return t, voided, set_up, before == (dict(c.entry.data), dict(c.entry.options), _learned(c)), len(c._snapshot_ring.snapshots)
    t, voided, set_up, same, n = run(go())
    return bool(t and "was not applied" in t and not voided and not set_up and same and n == 1), f"learners voided={len(voided)} settings+learners same={same} snapshots={n}; {t}"


@probe
def restore_undo_refused():
    async def go():
        c = _real()
        async def unload(eid):
            return False
        c.hass.config_entries.async_unload = unload
        c._snapshot_ring.take(dt_util.now(), c._learner_snapshot_payloads(), {}, True,
                              {"scope": K.FACTORY_RESET_SCOPES[-1], "stores": {}})
        e = entry(c, "test_entry")
        usable = c._snapshot_ring.undo_target() is not None
        try:
            await S.handle_restore_snapshot(hass_of(e), call())
        except Exception as x:  # noqa: BLE001
            return usable, str(x)
        return usable, ""
    usable, t = run(go())
    return "No learner snapshot qualifies" not in t, f"an undo snapshot qualifies={usable}, unload refused; text={t!r}"


@probe
def no_refit():
    from heatpump_optimizer import accuracy
    old = S.async_adopt_heat_loss_refit
    async def no(c):
        return False
    S.async_adopt_heat_loss_refit = no
    try:
        t, k = err(S.handle_restore_snapshot(hass_of(entry(NS())), call(source="refit")))
    finally:
        S.async_adopt_heat_loss_refit = old
    f = lambda days, pairs: accuracy._clipped_refit_scale(1.0, 0.1, 1.0, pairs, days, 0.2, 0.5)
    ok = f(2.9, 500) is None and f(3.0, 500) is not None and accuracy.REFIT_SETTLED_DAYS == 3.0
    return ok and t == "No heat-loss refit is on offer for e1: a refit needs an active drift alarm and 3 settled days of evidence", t


@probe
def diagnose():
    async def bad():
        raise S.ProcessWorkerUnavailable("worker gone")
    with Cap("services") as c:
        t, k = err(S.handle_diagnose_interval(hass_of(entry(NS(async_diagnose_interval=bad))), call()))
    ok = t == "The interval diagnosis could not run for e1" and c.msgs == ["The interval diagnosis could not run for e1: worker gone"]
    return ok, f"{t} | {c.msgs}"


@probe
def multi_entry_assistant():
    h = hass_of(entry(NS(), "e1"), entry(NS(), "e2"))
    t, k = err(lambda: S._assistant_target_entry(h, None))
    one = S._assistant_target_entry(h, "e2").entry_id
    return t == "Multiple Heat Pump Optimizer config entries are loaded; specify entry_id." and one == "e2", t


@probe
def one_source():
    both = err(S.handle_suggest_settings(hass_of(), call(answer="x", ai_task_entity="ai_task.a")))[0]
    neither = err(S.handle_suggest_settings(hass_of(), call()))[0]
    return both == neither == "Fill either the reply field or the AI Task entity, not both.", both


@probe
def reply_limits():
    cat = NS(all_option_keys=set(), marked_keys=set(), items={})
    def doc(n):
        return json.dumps({"format": assistant.ANSWER_FORMAT_VERSION, "items": [{"key": f"k{i}", "value": 1, "reason": ""} for i in range(n)]})
    p12 = assistant._parse_json_envelope(doc(12))[1]
    p13 = assistant._parse_json_envelope(doc(13))[1]
    bad = assistant._parse_json_envelope("hello")[1]
    ok = p12 is None and p13 == "too-many-items" and bad == "unknown-format" and assistant.ANSWER_FORMAT_VERSION == "hpo-suggest/1"
    import inspect
    src = inspect.getsource(S.handle_suggest_settings)
    return ok and '"too-many-items"' in src, f"12->{p12} 13->{p13} junk->{bad} format={assistant.ANSWER_FORMAT_VERSION} source: handler branch"


@probe
def brief_failed():
    old = assistant_flow.build_entry_brief
    def boom(*a):
        raise ValueError("bad leaf")
    assistant_flow.build_entry_brief = boom
    try:
        t, k = err(lambda: S._entry_brief(None, None, None, {}))
    finally:
        assistant_flow.build_entry_brief = old
    return k == "assistant_brief_failed" and t.startswith("Could not build the tuning brief"), t


def _ai(kind):
    saved = (S._assistant_target_entry, S.assistant_runtime, S.settings_index.load_translations, S._entry_brief, assistant_flow.async_answer_from_ai_task)
    async def tr(*a):
        return {}
    async def ans(*a):
        raise assistant_flow.AssistantTransportError(kind)
    S._assistant_target_entry = lambda *a: NS(entry_id="e1")
    S.assistant_runtime = lambda: None
    S.settings_index.load_translations = tr
    S._entry_brief = lambda *a: (NS(items={}), {}, "p")
    assistant_flow.async_answer_from_ai_task = ans
    try:
        return err(S.handle_suggest_settings(hass_of(), call(ai_task_entity="ai_task.a")))
    finally:
        (S._assistant_target_entry, S.assistant_runtime, S.settings_index.load_translations, S._entry_brief, assistant_flow.async_answer_from_ai_task) = saved


@probe
def ai_task():
    a, b = _ai("unavailable"), _ai("failed")
    h = FakeHass({})
    u = err(assistant_flow.async_answer_from_ai_task(h, "ai_task.a", "p", ()))[1]
    ok = (a[1] == "assistant_ai_task_unavailable" and b[1] == "assistant_ai_task_failed"
          and assistant_flow.AI_TASK_TIMEOUT_SECONDS == 60 and "within 60 seconds" in b[0])
    return ok, f"timeout={assistant_flow.AI_TASK_TIMEOUT_SECONDS}; no service->{u}; {a[0]} | {b[0]}"


# ---- thermal model / quiet windows -------------------------------------

@probe
def dhw_fallback_always():
    with Cap("thermal_model") as c:
        p = T.ThermalParameters.from_config({K.CONF_DHW_WINDOWS: "banana", K.CONF_DHW_TANK_VOLUME: 200})
    self_ = NS(model=NS(params=p))
    win, learned = _planner(self_)
    return win == [T.FULL_DAY], (
        f"logged {c.msgs[:1]}; schedule_enabled={p.dhw_schedule_enabled} planner windows={win} learned={learned}")


def _planner(self_):
    for obj in vars(dhw_planner).values():
        if isinstance(obj, type) and "_effective_dhw_windows" in vars(obj):
            return obj._effective_dhw_windows(self_)
    raise LookupError("planner")


@probe
def quiet_reasons():
    now = datetime(2026, 1, 10, 12, 0, tzinfo=UTC)
    off = Q.quiet_reason({K.CONF_QUIET_OFF_WINDOWS: "11:00-13:00"}, now)
    sil = Q.quiet_reason({K.CONF_QUIET_SILENT_WINDOWS: "11:00-13:00"}, now)
    none = Q.quiet_reason({}, now)
    return (off, sil, none) == ("inside a quiet off window", "inside a quiet silent window", None), f"{off} | {sil} | {none}"


@probe
def overlap_str():
    o = Q.overlap_problem("", "06:00-08:00", "Tu 07:00-09:00")
    return str(o) == "off window 06:00-08:00 overlaps the hot-water window 07:00-09:00 on Tuesday", str(o)


# ---- system identification --------------------------------------------

def _plant(**kw):
    return T.ThermalParameters(two_zone_enabled=False, **kw)


def _probe_store(top=None, since=None):
    return NS(learned_max_kw=lambda s: top, probe_since=lambda: since)


def _prices(flat=False):
    a = np.ones(192)
    if not flat:
        a[96:] = 3.0
    return a


def _step(x, now, room=21.0, out=2.0, price=1.0, horizon=None, samples=0, kw=3.0, house=None):
    return x.step(now, room, out, price, _prices() if horizon is None else horizon, samples, kw, 3.0, 1.0,
                  house or Y.HousePlant.of_params(_plant()))


def _armed(kind=Y.KIND_FIT, **kw):
    x = Y.SystemIdentification()
    x.arm(T0, **kw)
    return x


@probe
def arm_logs():
    with Cap("sysid") as c:
        x = Y.SystemIdentification()
        x.arm(T0, enabled=False)
        x.arm(T0, learner_samples=200)
        cfg = NS(system_identification_enabled=True, get=lambda k, d=None: d)
        old = Y.ceiling_probe_install
        Y.ceiling_probe_install = lambda cfg: False
        try:
            Y.arm_from_config(Y.SystemIdentification(), T0, cfg, _plant(), 0, None)
        finally:
            Y.ceiling_probe_install = old
    want = ["System identification is disabled in the configuration",
            "System identification not armed: house already converged, and no metered flow set-point to probe the ceiling on",
            "System identification armed (fit); it will start at the next mild, cheap night hour"]
    return c.msgs == want, str(c.msgs)


@probe
def arm_causes():
    cfg = Y.SysIdConfig()
    cases = {
        "converged": (Y.armable(cfg, T0, None, 200, None, None)[1], "house already converged, and no metered flow set-point to probe the ceiling on"),
        "not_conv": (Y._fit_waits(cfg, T0, None, 199), None),
        "recent": (Y._fit_waits(cfg, T0, T0 - timedelta(days=2), 0), "ran 2.0 days ago; waiting for the 30 day minimum"),
        "old": (Y._fit_waits(cfg, T0, T0 - timedelta(days=30), 0), None),
        "probe7": (Y._probe_waits(_probe_store(), T0 - timedelta(days=2), T0.timestamp()), "the ceiling probe ran 2.0 days ago, waiting for the 7 day minimum"),
        "probe30": (Y._probe_waits(_probe_store(top=3.0), T0 - timedelta(days=8), T0.timestamp()), "the ceiling probe ran 8.0 days ago, waiting for the 30 day minimum"),
        "sweep_none": (Y._sweep_armable(None, ((0, 1.0), (0, 2.0)))[1], "no metered flow set-point to sweep"),
        "sweep_narrow": (Y._sweep_armable(_probe_store(), ((0, 2.0),))[1], "the configured power band is too narrow to sweep"),
        "fixed_band": (len(Y.sweep_levels_kw(3.0, 3.0)), 1),
    }
    bad = {k: v for k, v in cases.items() if v[0] != v[1]}
    return not bad, f"bad={bad}; {len(cases)} cases"


@probe
def running_and_cannot():
    x = _armed()
    cfg = NS(system_identification_enabled=True)
    old = Y.ceiling_probe_install
    Y.ceiling_probe_install = lambda c: False
    try:
        r = Y.arm_refusal(x, T0, cfg, _plant(), 0, None)
        y = Y.SystemIdentification()
        bad = Y.arm_refusal(y, T0, cfg, _plant(slab_heat_transfer=0.0), 0, None)
    finally:
        Y.ceiling_probe_install = old
    ok = str(r) == "an experiment is already armed or running" and str(bad) == (
        "slab constants not configured; the two-state slab fit cannot be seeded on this plant")
    return ok and Y.ArmCause("cannot_arm") == "the experiment cannot be armed now", f"{r} | {bad}"


@probe
def armed_reason():
    x = Y.SystemIdentification()
    x.arm(T0, probe=_probe_store())
    a = x.result.reason
    y = Y.SystemIdentification()
    y.arm(T0, probe=_probe_store(), probe_run=None) if False else None
    y.probe_run = T0 - timedelta(days=1)
    y.arm(T0, probe=_probe_store())
    b = y.result.reason
    return a == "armed the ceiling probe: the pump's top is not learned yet" and b.startswith("armed the fit: the ceiling probe ran 1.0 days ago"), f"{a} | {b}"


@probe
def flat_price():
    x = Y.SystemIdentification()
    x.arm(T0, probe=_probe_store())
    r = Y._hour_price_refusal(x.config, T0, 1.0, _prices(True), True)
    _step(x, T0, horizon=_prices(True))
    reason = x.result.reason
    x.arm(T0 + timedelta(minutes=30), probe=_probe_store())
    ok = r == "a flat price has no cheap hour to probe in" and reason == r + "; the next press arms the fit" and x.kind == Y.KIND_FIT
    return ok, f"{reason}; next press kind={x.kind}"


@probe
def gate_reasons():
    x = _armed()
    g = lambda **kw: x.conditions_met(kw.get("now", T0), kw.get("out", 2.0), kw.get("price", 1.0), _prices(), kw.get("n", 0))
    got = [g(price=None)[1], g(n=200)[1], g(out=20.0)[1], g(out=-6.0)[1], g(now=T0.replace(hour=12))[1], g(price=2.9)[1], g()[1]]
    want = ["no current electricity price", "house already converged", "outdoor temperature outside the safe band",
            "outdoor temperature outside the safe band", "outside the night window", "electricity is not cheap enough", "ready"]
    return got == want, str(got)


def _arb(ceiling, inlet):
    cfg = {K.CONF_PUMP_DUTY_MODE: "control", K.CONF_SPACE_SETPOINT_UNIT: "flow", K.CONF_SPACE_SETPOINT_ENTITY: "number.f",
           K.CONF_POWER_ENTITY: "sensor.p", K.CONF_FLOW_HEAT_C: ceiling}
    states = {}
    if inlet is not None:
        cfg[pump_arbiter.flow_anchor.FLOW_INLET_KEYS[0]] = "sensor.in"
        states["sensor.in"] = FakeState(str(inlet), attributes={"unit_of_measurement": "°C"})
    return NS(config=cfg, hass=FakeHass(states), state=NS(space_start_hysteresis_k=None))


@probe
def water_too_warm():
    band = pump_arbiter.sweep_band_k(_arb(40.0, None))
    x = Y.SystemIdentification()
    x.arm(T0, probe=_probe_store(), sweep=((0, 1.0), (0, 2.0), (0, 3.0)))
    why = Y.sweep_hold_reason(x, lambda: band)
    return why != "the water is too warm for a sweep", (
        f"heating ceiling 40 C, no inlet temperature configured: band={band} K, published hold={why!r}")


@probe
def no_band():
    x = Y.SystemIdentification()
    x.arm(T0, probe=_probe_store(), sweep=((0, 1.0), (0, 2.0)))
    off = pump_arbiter.sweep_band_k(NS(config={}))
    return off is None and Y.sweep_hold_reason(x, lambda: off) == "no flow set-point band is read", f"band={off}"


@probe
def sweep_few_hours():
    x = Y.SystemIdentification()
    x.arm(T0, probe=_probe_store(), sweep=((0, 1.0), (0, 2.0)))
    late = T0.replace(hour=3, minute=30)
    a = Y._sweep_start_refusal(x.config, late, _prices())
    x.phase, x._baseline_temp = Y.PHASE_SETTLING, 21.0
    Y._begin_bounded(x, T0.replace(hour=4, minute=30), 2.0, 3.0, 3.0, Y.HousePlant.of_params(_plant()), _prices())
    return a == x.result.reason == "too few cheap night hours are left for a sweep", f"{a} | {x.result.reason}"


def _bounded(kind):
    x = Y.SystemIdentification()
    x.arm(T0, probe=_probe_store(), sweep=((0, 1.0), (0, 2.0)) if kind == "s" else None)
    x.phase, x._baseline_temp = Y.PHASE_SETTLING, 21.0
    tiny = Y.HousePlant(ua=2.0, capacity=0.2, gains=0.0, slab_mass=0.1, slab_transfer=20.0)
    Y._begin_bounded(x, T0, -5.0, 40.0, 3.0, tiny, _prices())
    return x.result.reason


@probe
def no_probe_no_sweep_step():
    a, b = _bounded("p"), _bounded("s")
    ok = a == "no probe step of two cycles fits within the comfort bound" and b == "no sweep fits within the comfort bound"
    return ok and Y.PROBE_MIN_CYCLES == 2, f"{a} | {b}"


@probe
def sweep_unit_minutes():
    """A sweep's arm text says N levels of 30 minutes; drive production at a 60-minute optimization interval."""
    x = Y.SystemIdentification()
    x.arm(T0 - timedelta(hours=1), probe=_probe_store(), sweep=tuple((0, k) for k in (0.5, 1.0, 1.5, 2.0, 2.5)))
    text = x.result.reason
    house = Y.HousePlant(ua=0.1, capacity=60.0, gains=0.3, slab_mass=20.0, slab_transfer=1.0)
    cmds = []
    for h in range(0, 8):
        p = _step(x, T0 + timedelta(hours=h), house=house, kw=2.5)
        cmds.append(p)
        if not x.active:
            break
    levels = [p for p in cmds if p is not None]
    lo, hi = K.OPTIMIZATION_INTERVAL_RANGE if hasattr(K, "OPTIMIZATION_INTERVAL_RANGE") else (10, 120)
    return "of 30 minutes" not in text, f"armed text={text!r}; interval 60 min (option allows {lo}-{hi}): each command lasts 60 min, commands={levels}"


@probe
def sweep_held_count():
    x = Y.SystemIdentification()
    x.arm(T0 - timedelta(hours=1), probe=_probe_store(), sweep=tuple((0, k) for k in (0.5, 1.0, 1.5, 2.0, 2.5)))
    house = Y.HousePlant(ua=0.1, capacity=60.0, gains=0.3, slab_mass=20.0, slab_transfer=1.0)
    cmds = []
    for h in range(0, 8):
        p = _step(x, T0 + timedelta(hours=h), house=house, kw=2.5)
        if p is not None:
            cmds.append(p)
        if not x.active:
            break
    r = x.result.reason
    return f"held {len(cmds)} of" in r, f"60-min cycles: {len(cmds)} distinct commands {cmds}, published {r!r}"


@probe
def sweep_held_default():
    x = Y.SystemIdentification()
    x.arm(T0 - timedelta(hours=1), probe=_probe_store(), sweep=tuple((0, k) for k in (0.5, 1.0, 1.5)))
    house = Y.HousePlant(ua=0.1, capacity=60.0, gains=0.3, slab_mass=20.0, slab_transfer=1.0)
    arm = x.result.reason
    cmds = []
    for i in range(16):
        p = _step(x, T0 + timedelta(minutes=30 * i), house=house, kw=1.5)
        if p is not None:
            cmds.append(p)
        if not x.active:
            break
    return x.result.reason == f"power-response sweep held {len(cmds)} of 3 levels; per-level yield in the draw diagnostics", f"{arm} | {cmds} | {x.result.reason}"


@probe
def probe_ran():
    x = Y.SystemIdentification()
    x.arm(T0 - timedelta(hours=1), probe=_probe_store())
    house = Y.HousePlant(ua=0.1, capacity=60.0, gains=0.3, slab_mass=20.0, slab_transfer=1.0)
    n = []
    for i in range(20):
        p = _step(x, T0 + timedelta(minutes=30 * i), house=house, kw=2.5)
        if p is not None:
            n.append(p)
        if not x.active:
            break
    want = f"ceiling probe ran {len(n)*0.5:.1f} h at 2.50 kW"
    return x.result.reason == want, f"30-min cycles: {x.result.reason} commands={len(n)}"


@probe
def probe_ran_long_interval():
    """The same probe at a 90-minute optimization interval (the option allows 10-120)."""
    x = Y.SystemIdentification()
    x.arm(T0 - timedelta(hours=1), probe=_probe_store())
    house = Y.HousePlant(ua=0.1, capacity=60.0, gains=0.3, slab_mass=20.0, slab_transfer=1.0)
    n = []
    for i in range(10):
        p = _step(x, T0 + timedelta(minutes=90 * i), house=house, kw=2.5)
        if p is not None:
            n.append(p)
        if not x.active:
            break
    return f"ran {len(n)*1.5:.1f} h" in x.result.reason, f"{len(n)} commands of 90 min = {len(n)*1.5} h, published {x.result.reason!r}"


@probe
def heat_mode_text():
    mode = next(m for m in vars(pump_mode).values() if isinstance(m, pump_mode.ModeCapability) and not m.space_heat) \
        if any(isinstance(m, pump_mode.ModeCapability) and not m.space_heat for m in vars(pump_mode).values()) \
        else pump_mode.ModeCapability(None, "Hot water", False, True)
    sig = pump_signals.PumpSignals(mode=mode, mode_observed=True)
    r = Y.hold_reason(sig, None, {}, T0)
    return r == f"heat pump mode {mode.label} cannot heat the house", r


@probe
def valve_text():
    p = _plant(mixing_valve_mode=next(iter(sorted(__import__("heatpump_optimizer.mixing_valve", fromlist=["x"]).THROTTLING_MODES))),
               mixing_valve_target=21.0)
    hot = Y._valve_regulates(p, 21.0, 2.0)
    x = Y.SystemIdentification()
    x.arm(T0)
    x._two_zone_plant, x._baseline_temp, x.phase = p, 21.0, Y.PHASE_SETTLING
    old = Y._valve_regulates
    Y._valve_regulates = lambda *a: True
    try:
        x._begin_step_phase(T0, 2.0, 3.0, 3.0, Y.HousePlant.of_params(p))
    finally:
        Y._valve_regulates = old
    m = Y.ThermalModel(p)
    a = m.flow_target_for_indoor(21.0, 2.0)
    return x.result.reason == Y.VALVE_REGULATES_REASON and isinstance(hot, bool), f"regulates(21C)={hot} flow target={a:.1f}; {x.result.reason}"


@probe
def no_step_fits():
    x = Y.SystemIdentification()
    x.arm(T0)
    x._baseline_temp, x.phase = 21.0, Y.PHASE_SETTLING
    x.config.max_excursion_c = 1e-6
    x._begin_step_phase(T0, -5.0, 3.0, 3.0, Y.HousePlant.of_params(_plant()))
    return x.result.reason == "no step fits within the comfort bound", x.result.reason


@probe
def step_logs():
    x = Y.SystemIdentification()
    x.arm(T0)
    with Cap("sysid") as c:
        _step(x, T0)
        _step(x, T0 + timedelta(hours=1))
        p = _step(x, T0 + timedelta(hours=1, minutes=30))
    start = [m for m in c.msgs if m.startswith("Starting")]
    inj = [m for m in c.msgs if "injecting" in m]
    sizer = [m for m in c.msgs if "sizer" in m]
    ok = start == ["Starting system identification (fit): ready"] and inj == [f"System identification step: injecting {p:.2f} kW"]
    if sizer:
        ok = ok and sizer[0].startswith(f"System identification sizer: two-state step {p:.2f} kW")
    return ok, f"{start} {inj} {sizer} p={p}"


@probe
def sizer_log():
    x = Y.SystemIdentification()
    x.arm(T0)
    with Cap("sysid") as c:
        p = x._size_step_power(20.0, 3.0, 21.0, 2.0, Y.HousePlant.of_params(_plant()))
    m = [m for m in c.msgs if "sizer" in m]
    return bool(m) and m[0].startswith(f"System identification sizer: two-state step {p:.2f} kW") and m[0].endswith(" K"), f"{m} p={p}"


@probe
def drift_abort():
    out = []
    for ph in (Y.PHASE_SETTLING, Y.PHASE_STEP):
        x = Y.SystemIdentification()
        x.arm(T0)
        _step(x, T0)
        x.phase = ph
        with Cap("sysid") as c:
            _step(x, T0 + timedelta(minutes=30), room=21.9)
        out.append((x.result.reason, c.msgs))
    want = "room temperature drifted beyond the allowed excursion"
    return all(r == want and m == [f"Aborting system identification: {want}"] for r, m in out), str(out)


@probe
def unadoptable_text():
    x = Y.SystemIdentification()
    x._slab_pair, x._slab_prior, x._baseline_temp = (5.0, 0.8), (0.2, 3.0), 21.0
    x.samples = [Y.SysIdSample(T0 + timedelta(minutes=30 * i), 21.0, 2.0, 1.0, Y.PHASE_SETTLING) for i in range(3)]
    old = Y._declared_night_halfwidth
    try:
        Y._declared_night_halfwidth = lambda *a: math.log(1.3)
        a = x._unadoptable(2.0, 2.0)
        Y._declared_night_halfwidth = lambda *a: math.log(1.099)
        b = x._unadoptable(2.0, 2.0)
    finally:
        Y._declared_night_halfwidth = old
    want = "even a noise-free night on the declared plant places the heat-loss interval at +-30 %, wider than the +-10 % adoption bar"
    return a == want and b is None, f"{a} | under-bar={b}"


def _res(**kw):
    d = dict(completed=True, ua_profile_halfwidth=0.01, heat_loss_kw_per_c=0.2, reason="ok")
    d.update(kw)
    return Y.SysIdResult(**d)


@probe
def adoption_texts():
    p = _plant()
    a = Y.adoption_decision(_res(ua_profile_halfwidth=None), p).reason
    b = Y.adoption_decision(_res(ua_profile_halfwidth=math.log(1.25)), p).reason
    c = Y.adoption_decision(_res(heat_loss_kw_per_c=None), p).reason
    d = Y.adoption_decision(_res(), _plant(heat_loss_coefficient=0.0)).reason
    ok = (a == "the fit placed no interval on the heat-loss coefficient"
          and b == "heat-loss interval (+-25 %) is wider than the +-10 % adoption bar"
          and c == "the fit returned no heat-loss coefficient" and d == "no configured heat-loss coefficient to scale")
    return ok, f"{a} | {b} | {c} | {d}"


@probe
def slab_refusals():
    a = Y._slab_refusal(-1.0, 3.0, 0.3, 5.0).reason
    b = Y._slab_refusal(0.2, 3.0, 3.0, 5.0).reason
    c = Y._slab_refusal(10.0, 3.0, 0.3, 5.0).reason
    return (a, b, c) == ("fit gave implausible signs", "fitted gains outside plausible bounds",
                         "fitted parameters outside plausible bounds"), f"{a} | {b} | {c}"


def _series(n, room, power, out=0.0, dt=0.5, phase=None):
    ph = phase or (lambda i: Y.PHASE_SETTLING if i < 3 else (Y.PHASE_STEP if i < 7 else Y.PHASE_RELAX))
    return [Y.SysIdSample(T0 + timedelta(hours=i * dt), room(i), out, power(i), ph(i)) for i in range(n)]


def _ident(samples):
    x = Y.SystemIdentification()
    x.samples = samples
    return x.identify().reason


@probe
def too_few():
    x = Y.SystemIdentification()
    x.samples = _series(5, lambda i: 21.0, lambda i: 1.0)
    a = x.identify().reason
    x._slab_pair, x._slab_prior = (5.0, 0.8), (0.2, 3.0)
    b = x.identify_slab().reason
    a2 = _ident(_series(8, lambda i: 21.0, lambda i: 1.0, dt=3.0))
    old = Y._slab_series
    x.samples = _series(8, lambda i: 21.0, lambda i: 1.0)
    Y._slab_series = lambda u: None
    try:
        b2 = x.identify_slab().reason
    finally:
        Y._slab_series = old
    return a == b == "not enough samples" and a2 == b2 == "not enough usable intervals", f"{a} {b} {a2} {b2}"


@probe
def identify_reasons():
    noise = _ident(_series(14, lambda i: 21.0 + (0.3 if i % 2 else -0.3), lambda i: 1.0 if i < 7 else 0.0,
                           phase=lambda i: Y.PHASE_STEP))
    exc = _ident(_series(10, lambda i: 21.0, lambda i: 0.0))
    signs = _ident(_series(12, lambda i: 21.0 - 0.05 * i if i < 6 else 20.7 + 0.05 * (i - 6), lambda i: 2.0 if i < 6 else 0.0))
    ok = noise == "sensor noise dominates the excursion" and exc == "step gave insufficient excitation" and signs == "fit gave implausible signs"
    return ok, f"{noise} | {exc} | {signs}"


def _clean(bump=0.0):
    ua, c, g, dt = 0.2, 10.0, 0.3, 0.5
    room, rows = 21.0, []
    for i in range(12):
        ph = Y.PHASE_SETTLING if i < 4 else (Y.PHASE_STEP if i < 8 else Y.PHASE_RELAX)
        q = 3.9 if i < 4 else (6.0 if i < 8 else 0.0)
        rows.append([i, room, q, ph])
        room += dt * (q + g - ua * (room - 0.0)) / c
    rows[3][2] += bump
    return [Y.SysIdSample(T0 + timedelta(hours=i * dt), r, 0.0, q, ph) for i, r, q, ph in rows]


@probe
def drift_collapsed_without_drift():
    seen = {}
    for bump in (0.0, -1.0, 1.0, -2.0, 2.0):
        seen[bump] = _ident(_clean(bump))
    hit = [b for b, r in seen.items() if r == "sensor drift collapsed into heat-loss"]
    return not hit, f"no sensor drift in any series; settle power bumped by kW {hit} publishes the drift text: {seen}"


@probe
def cadence_and_slab_mode():
    x = Y.SystemIdentification()
    x._slab_pair, x._slab_prior = (5.0, 0.8), (0.2, 3.0)
    x.samples = _series(8, lambda i: 21.0 + 0.01 * i, lambda i: 1.0, dt=2.5)
    a = x.identify_slab().reason
    tau = Y.slab_mode_tau_fast(3.0, 5.0, 0.8)
    want = (f"slab mode too slow for the excitation window: tau_fast={tau:.2f} h needs {Y.FAST_MODE_SETTLE_TAUS*tau:.1f} h to "
            "settle, but the shortest phase of the 5.0 h window is 1.0 h")
    x._slab_pair = (5.0, 500.0)
    b = x.identify_slab().reason
    c = Y.slab_mode_one_state_identifiability(3.0, 0.0, 0.8, x.config)[1]
    ok = (a == want and b.startswith("cadence gap breaks the two-state rollout on a declared plant")
          and c == "slab constants not configured; the one-state fit cannot be interpreted on this plant")
    return ok, f"{a} | {b} | {c}"


@probe
def fit_failed_and_raised():
    x = Y.SystemIdentification()
    x.samples = _series(8, lambda i: 21.0, lambda i: 1.0)
    x._slab_pair, x._slab_prior = (5.0, 0.8), (0.2, 3.0)
    old = Y._lm_solve
    Y._lm_solve = lambda r, x0, **k: (x0, float("inf"))
    try:
        a = x.identify_slab().reason
    finally:
        Y._lm_solve = old
    ols = np.linalg.lstsq
    def boom(*a, **k):
        raise np.linalg.LinAlgError("x")
    np.linalg.lstsq = boom
    try:
        b = x.identify().reason
    finally:
        np.linalg.lstsq = ols
    def raiser():
        raise OverflowError("cannot convert")
    x.identify_slab = raiser
    with Cap("sysid") as c:
        x._finish(T0)
    ok = a == b == "fit failed" and x.result.reason == "fit raised" and c.msgs == ["System identification fit raised: cannot convert"]
    return ok, f"{a} {b} {x.result.reason} {c.msgs}"


@probe
def complete_log():
    x = Y.SystemIdentification()
    x._slab_pair = (5.0, 0.8)
    x.identify_slab = lambda: _res(time_constant_hours=40.0, thermal_mass_kwh_per_c=8.0, confidence=0.5)
    with Cap("sysid") as c:
        x._finish(T0)
    want = "System identification complete: tau=40.00 h, UA=0.2000 kW/°C, C=8.00 kWh/°C (confidence 0.50)"
    return c.msgs == [want], str(c.msgs)


if __name__ == "__main__":
    sys.exit(main())
