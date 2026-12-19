"""D1 M1 (s1/m1c): real-loop lifecycle harness over enumerate.py d1-lifecycle lines 41-59.

Metric (per generation g of the coordinator, after its unload/reload and a settle):
  leaked_regs_g   = tracker registrations (state / interval / call_later, recorded by rl.py with
                    their production call site) still uncancelled whose action reaches the torn-down
                    coordinator by gc referents  [key: the registration object the production helper
                    was handed, not a label]
  alive_g         = 1 when the torn-down coordinator survives gc.collect()
  tasks_ref_g     = live asyncio tasks (asyncio.all_tasks) whose coroutine reaches it
  timers_ref_g    = loop._scheduled handles whose callback reaches it
  futures_pending = executor futures not done at the end
  escaped         = exceptions escaping a task, the loop's handler or an entry function
  first_cycle_g   = 1 when the generation's first full cycle (a solve) completed
  override_carried= 1 when the away override set on gen 1 is on gen 2 after restore, and its solve ran
Drive: migrate -> async_setup -> setup (HA starting: is_running False) -> first refresh ->
  trackers exercised -> override stored -> options save (async_update_options) reloads while the
  old instance's solve is held in the executor -> gen 2 first cycle -> unload while its solve is
  held -> setup again (gen 3) -> first cycle -> unload -> async_remove_entry.
Command:  cd <repo root> && PYTHONPATH=tests/hastub python3 <this file> [--perturb NAME]
Expected at baseline 20d2f3a9: see NOTES.md (all leak counts 0 unless a finding says otherwise).
Machine: 4-core shared Linux box, Python 3.14.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rl  # noqa: E402  (thread pin + tracker patch happen here, before numpy / the integration)

import asyncio  # noqa: E402
import gc  # noqa: E402
import logging  # noqa: E402
import threading  # noqa: E402
import time  # noqa: E402
import weakref  # noqa: E402
from collections import Counter  # noqa: E402
from datetime import timedelta  # noqa: E402

from homeassistant.util import dt as dt_util  # noqa: E402

import heatpump_optimizer as integ  # noqa: E402
from heatpump_optimizer import coordinator as cmod  # noqa: E402

PERTURB = sys.argv[sys.argv.index("--perturb") + 1] if "--perturb" in sys.argv else None
VERBOSE = "-v" in sys.argv

ITEM_SITES = {
    "away.py:263": "async_track_state_change_event custom_components/heatpump_optimizer/away.py:263 _watch",
    "coordinator.py:631": "async_track_state_change_event custom_components/heatpump_optimizer/coordinator.py:631 _track_states",
    "coordinator.py:8479": "async_track_state_change_event custom_components/heatpump_optimizer/coordinator.py:8479 HeatPumpOptimizerCoordinator._async_setup_defrost_watch",
    "coordinator.py:8516": "async_track_state_change_event custom_components/heatpump_optimizer/coordinator.py:8516 HeatPumpOptimizerCoordinator._async_setup_peak_guard",
    "early_cutoff.py:192": "async_track_state_change_event custom_components/heatpump_optimizer/early_cutoff.py:192 arm",
    "fault_log.py:312": "async_track_state_change_event custom_components/heatpump_optimizer/fault_log.py:312 async_setup",
    "pump_arbiter.py:2331": "async_track_state_change_event custom_components/heatpump_optimizer/pump_arbiter.py:2331 _listen",
    "running_signal.py:111": "async_track_state_change_event custom_components/heatpump_optimizer/running_signal.py:111 attach",
    "debugger.py:1032": "async_track_time_interval custom_components/heatpump_optimizer/debugger.py:1032 async_setup_debugger",
    "pump_arbiter.py:2133": "async_track_time_interval custom_components/heatpump_optimizer/pump_arbiter.py:2133 note_supply",
    "pump_arbiter.py:2325": "async_track_time_interval custom_components/heatpump_optimizer/pump_arbiter.py:2325 _listen",
}

E = {
    "indoor": "sensor.indoor", "outdoor": "sensor.outdoor", "switch": "switch.hp",
    "hp_power": "sensor.hp_power", "house_power": "sensor.house_power",
    "defrost": "binary_sensor.defrost", "fault": "binary_sensor.fault",
    "mode": "select.hp_mode", "dhw_sp": "number.dhw_sp", "dhw": "sensor.dhw",
    "presence": "binary_sensor.presence", "holiday": "calendar.holiday",
    "humidity": "sensor.humidity_missing",
}

CONFIG = {
    "price_source": "entity", "price_entity": "sensor.prices", "weather_entity": "weather.home",
    "frost_hold": False,
    "indoor_temp_entity": E["indoor"], "outdoor_temp_entity": E["outdoor"],
    "heat_pump_switch_entity": E["switch"], "heat_pump_power_entity": E["hp_power"],
    "house_power_entity": E["house_power"], "peak_guard_enabled": True,
    "heat_pump_defrost_entity": E["defrost"], "heat_pump_fault_entity": E["fault"],
    "pump_duty_mode": "control", "heat_pump_mode_entity": E["mode"],
    "dhw_setpoint_entity": E["dhw_sp"], "dhw_tank_volume": 180.0, "dhw_temp_entity": E["dhw"],
    "dhw_legionella_enabled": True, "away_presence_entity": E["presence"],
    "holiday_calendar_entity": E["holiday"], "indoor_humidity_entity": E["humidity"],
}
OPTIONS = {"debug_collect_enabled": True}


def St(v, **attrs):
    now = dt_util.utcnow()
    return rl.FakeState(v, last_updated=now, attributes=attrs or None)


def seed(hass):
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", rl.FakeState("0.5", attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": round(0.5 + 0.3 * (h % 6), 3)}
        for h in range(48)]}))
    for k, v in {"indoor": St("21.0", unit_of_measurement="°C"), "outdoor": St("-2.0", unit_of_measurement="°C"),
                 "switch": St("on"), "hp_power": St("1.2", unit_of_measurement="kW"),
                 "house_power": St("3.0", unit_of_measurement="kW"), "defrost": St("off"),
                 "fault": St("off"), "mode": St("heat", options=["heat", "dhw", "off"]),
                 "dhw_sp": St("50", unit_of_measurement="°C", min=30, max=65),
                 "dhw": St("unavailable"), "outdoor_unavail": None, "presence": St("on"),
                 "holiday": St("off")}.items():
        if v is not None:
            hass.states.set(E[k], v)


# ---- the held solve ---------------------------------------------------------------------------
HOLD = {"armed": False, "seconds": 2.0, "gate": threading.Event()}
RACE_AT = sys.argv[sys.argv.index("--race-at") + 1] if "--race-at" in sys.argv else ("platforms" if "--race" in sys.argv else None)
RACE = RACE_AT is not None
SOLVE_STARTED = threading.Event()
SOLVES = Counter()
_orig_rip = cmod._run_in_process


def _held_run_in_process(fn, args, cancelled=None):
    if getattr(fn, "__name__", "") == "optimize_in_process":
        SOLVES["started"] += 1
        if HOLD["armed"] and RACE:
            # the solve itself runs, then its reply is held until the unload starts
            out = _orig_rip(fn, args, cancelled)
            SOLVE_STARTED.set()
            HOLD["gate"].wait(HOLD["seconds"])
            SOLVES["finished"] += 1
            return out
        if HOLD["armed"]:
            SOLVE_STARTED.set()
            HOLD["gate"].wait(HOLD["seconds"])
    out = _orig_rip(fn, args, cancelled)
    if getattr(fn, "__name__", "") == "optimize_in_process":
        SOLVES["finished"] += 1
    return out


cmod._run_in_process = _held_run_in_process

from heatpump_optimizer import legionella as _leg  # noqa: E402
LEG = Counter()
_orig_tc = _leg.LegionellaGuard.async_track_cycle
_GUARD_OWNER: dict[int, "weakref.ref"] = {}


async def _tc(self, dhw_temp):
    LEG["calls"] += 1
    owner = _GUARD_OWNER.get(id(self))
    c = owner() if owner else None
    if c is not None and getattr(c, "_entry_released", False):
        LEG["after_release"] += 1
    return await _orig_tc(self, dhw_temp)
_leg.LegionellaGuard.async_track_cycle = _tc


def own(c):
    _GUARD_OWNER[id(c._legionella)] = weakref.ref(c)

# ---- perturbations (in memory; each a one-line production change) -----------------------------
if PERTURB == "no_release_registrations":
    # coordinator.py _release_registrations: drop the unsubscribe loop (one line)
    _orig_rel = cmod.HeatPumpOptimizerCoordinator._release_registrations

    def _rel(self):
        self._entry_released = True
        cmod.running_signal.detach(cmod.running_signal.signal_for(self))
        self._input_returns.release()
    cmod.HeatPumpOptimizerCoordinator._release_registrations = cmod.callback(_rel)
elif PERTURB == "no_arbiter_release":
    # pump_arbiter.release: skip release_listeners/release_supply
    from heatpump_optimizer import pump_arbiter as _pa

    async def _release(coord):
        held = _pa.state_for(coord)
        _pa.fault_hold.release(coord.hass, coord.entry)
        if held.loaded:
            await _pa._persist(coord)
    _pa.release = _release
elif PERTURB == "no_refresh_cancel":
    # coordinator.async_shutdown: never cancel the in-flight refresh
    _orig_cancel_shutdown = cmod.HeatPumpOptimizerCoordinator.async_shutdown

    async def _sd(self):
        self._refresh_task = None
        await _orig_cancel_shutdown(self)
    cmod.HeatPumpOptimizerCoordinator.async_shutdown = _sd
elif PERTURB == "clear_wiring":
    # pump_arbiter.release_supply: also drop the wiring note_supply stored (one line:
    # ``held.wiring = None`` beside ``held.supply_unsub = None``)
    from heatpump_optimizer import pump_arbiter as _pa
    _orig_rs = _pa.release_supply

    def _rs(held):
        _orig_rs(held)
        held.wiring = None
    _pa.release_supply = _rs


# ---- checks -------------------------------------------------------------------------------------
RESULTS: dict[str, object] = {}
DETAIL: list[str] = []
ESCAPED: list[str] = []
SITE_SEEN: Counter = Counter()


def R(name, value):
    RESULTS[name] = value


async def settle(hass, seconds=0.2, rounds=30):
    for _ in range(rounds):
        await asyncio.sleep(seconds)
        if not [t for t in hass.tasks if not t.done()] and not hass.futures:
            return


async def wait_cycle(c, since_solves, timeout=120):
    t0 = time.time()
    while time.time() - t0 < timeout:
        await asyncio.sleep(0.2)
        if c._last_optimization is not None and SOLVES["finished"] > since_solves:
            return True
    return False


def leak_report(tag, hass, ref, live_coord, entry):
    old = ref()
    if live_coord is None:  # the entry is not loaded: every live registration is a leak
        live = [r for r in rl.REG if not r.cancelled]
        R(f"live_regs_unloaded_{tag}", len(live))
        for r in live:
            DETAIL.append(f"{tag} LIVE-WHILE-UNLOADED {r.kind} {r.site}")
    stop = {id(hass), id(entry), id(live_coord) if live_coord is not None else 0, id(rl.REG),
            id(hass.tasks), id(hass.futures), id(sys.modules)}
    live_regs = [r for r in rl.REG if not r.cancelled]
    leaked = []
    for r in live_regs:
        path = rl.reaches(r.action, old, stop)
        if path is not None:
            leaked.append((r, path))
    tasks = []
    for t in asyncio.all_tasks():
        if t is asyncio.current_task():
            continue
        if rl.reaches(t.get_coro(), old, stop) is not None:
            tasks.append(t.get_name())
    loop = asyncio.get_running_loop()
    timers = []
    for h in list(getattr(loop, "_scheduled", [])):
        if h.cancelled():
            continue
        if rl.reaches(h, old, stop) is not None:
            timers.append(repr(h)[:120])
    R(f"leaked_regs_{tag}", len(leaked))
    R(f"on_unload_left_{tag}", sum(1 for f in entry._on_unload if rl.reaches(f, old, stop) is not None))
    R(f"bus_listeners_ref_{tag}", sum(1 for _k, f in hass.bus.listeners if rl.reaches(f, old, stop) is not None))
    for r, path in leaked:
        DETAIL.append(f"{tag} LEAK {r.kind} {r.site} path={'>'.join(path[:8])}")
    R(f"tasks_ref_{tag}", len(tasks))
    for n in tasks:
        DETAIL.append(f"{tag} TASK {n}")
    R(f"timers_ref_{tag}", len(timers))
    for n in timers:
        DETAIL.append(f"{tag} TIMER {n}")
    del old, leaked, live_regs, tasks
    gc.collect()
    gc.collect()
    alive = ref() is not None
    R(f"alive_{tag}", int(alive))
    if alive:
        roots = {id(hass): "hass", id(hass.data): "hass.data", id(rl.REG): "REG", id(entry): "entry",
                 id(asyncio.get_running_loop()): "loop", id(hass.bus): "hass.bus"}
        for p in rl.retention_paths(ref(), roots, max_paths=8):
            DETAIL.append(f"{tag} ALIVE via {p}")
    return ref


def record_sites():
    for r in rl.REG:
        key = r.site.split("/")[-1]
        SITE_SEEN[key] += 1


async def guarded(name, coro):
    try:
        return await coro
    except Exception as err:  # noqa: BLE001
        ESCAPED.append(f"{name}: {type(err).__name__}: {err}")
        return None


def exercise(hass):
    """Fire every tracked entity once and every interval tracker once."""
    hass.set_state(E["indoor"], St("21.1", unit_of_measurement="°C"))
    hass.set_state(E["hp_power"], St("1.6", unit_of_measurement="kW"))
    hass.set_state(E["house_power"], St("3.4", unit_of_measurement="kW"))
    hass.set_state(E["defrost"], St("on"))
    hass.set_state(E["defrost"], St("off"))
    hass.set_state(E["fault"], St("off"))
    hass.set_state(E["mode"], St("heat", options=["heat", "dhw", "off"]))
    hass.set_state(E["dhw_sp"], St("50", unit_of_measurement="°C", min=30, max=65))
    hass.set_state(E["presence"], St("on"))
    hass.set_state(E["holiday"], St("off"))
    # the input that was unavailable returns, then drops again (re-arms the return watch)
    hass.set_state(E["dhw"], St("48.0", unit_of_measurement="°C"))
    hass.set_state(E["dhw"], St("unavailable"))
    hass.fire_intervals()


async def main():
    lc = rl.LogCatch()
    logging.getLogger().addHandler(lc)
    logging.getLogger().setLevel(logging.DEBUG)
    for noisy in ("asyncio",):
        logging.getLogger(noisy).setLevel(logging.WARNING)
    loop = asyncio.get_running_loop()
    loop_errors = []
    loop.set_exception_handler(lambda l, ctx: loop_errors.append(ctx.get("message", "") + " " + repr(ctx.get("exception"))))

    hass = rl.RealHass()
    hass.config_entries.integration = integ
    seed(hass)
    entry = rl.FakeEntry(data=dict(CONFIG), options=dict(OPTIONS))
    entry.version, entry.minor_version = 6, 1
    hass.config_entries.entries.append(entry)

    # migrate (HA runs it before setup when the version is older)
    ok = await guarded("async_migrate_entry", integ.async_migrate_entry(hass, entry))
    R("migrate_ok", int(bool(ok) and entry.version == 7))

    # gen 1: HA still starting
    hass.is_running = False
    s0 = SOLVES["finished"]
    ok = await guarded("setup1", rl.ha_setup_entry(integ, hass, entry))
    R("setup1_ok", int(bool(ok)))
    c1 = entry.runtime_data
    own(c1)
    R("first_cycle_gen1", int(await wait_cycle(c1, s0)))
    await settle(hass)
    started_listeners = len(hass.bus.listeners_for("homeassistant_started"))
    R("started_listeners_gen1", started_listeners)
    exercise(hass)
    await settle(hass)
    # the stored override
    ret = dt_util.now() + timedelta(days=2)
    await guarded("set_away", c1.async_set_away(active=True, return_time=ret, refresh=False))
    await settle(hass)

    # reload mid-solve, through the options listener
    HOLD["armed"] = True
    SOLVE_STARTED.clear()
    refresh = hass.async_create_task(c1.async_refresh(), name="scheduled_refresh_gen1")
    got = await asyncio.get_running_loop().run_in_executor(None, SOLVE_STARTED.wait, 30)
    R("gen1_solve_held", int(got))
    exercise(hass)  # trackers fire while the solve is in the executor
    entry.options = {**entry.options, "target_temp": 21.5}
    s1 = SOLVES["finished"]
    HOLD["armed"] = False
    await guarded("async_update_options", integ.async_update_options(hass, entry))
    R("reloaded", int(hass.config_entries.reloaded == [entry.entry_id]))
    c2 = entry.runtime_data
    own(c2)
    R("new_instance_gen2", int(c2 is not c1))
    await guarded("refresh_gen1_task", asyncio.wait_for(asyncio.shield(refresh), 30)) if not refresh.done() else None
    R("started_listeners_after_reload", len(hass.bus.listeners_for("homeassistant_started")))
    R("first_cycle_gen2", int(await wait_cycle(c2, s1)))
    await settle(hass)
    R("override_carried", int(bool(c2._away_state.override_active)
                              and c2._away_state.override_return_iso is not None
                              and c2._last_optimization is not None))
    del refresh
    w1 = weakref.ref(c1)
    del c1
    leak_report("gen1", hass, w1, c2, entry)
    exercise(hass)
    await settle(hass)

    # unload mid-solve (--race: the held solve returns the moment the unload starts, so the
    # cycle runs on through the unload's own awaits, as a solve finishing at that instant does)
    HOLD["gate"].clear()
    if RACE:
        HOLD["seconds"] = 30.0
        from heatpump_optimizer import debugger as _dbg, fault_log as _fl, off_restore as _or, room_record as _rr

        def _gate_on(owner, name):
            orig = getattr(owner, name)

            async def wrapped(*a, **k):
                if not HOLD["gate"].is_set():
                    HOLD["gate"].set()
                    exercise(hass)  # ticks and events land at the same instant
                    await asyncio.sleep(0)
                return await orig(*a, **k)
            setattr(owner, name, wrapped)
            return owner, name, orig
        target = {"platforms": (hass.config_entries, "async_unload_platforms"),
                  "debugger": (_dbg, "async_unload_debugger"), "restore": (_or, "async_unload"),
                  "flush": (_rr, "async_flush"), "fault": (_fl, "async_close"),
                  "shutdown": (c2, "async_shutdown")}[RACE_AT]
        RACE_UNDO = _gate_on(*target)
    HOLD["armed"] = True
    SOLVE_STARTED.clear()
    refresh = hass.async_create_task(c2.async_refresh(), name="scheduled_refresh_gen2")
    got = await asyncio.get_running_loop().run_in_executor(None, SOLVE_STARTED.wait, 30)
    R("gen2_solve_held", int(got))
    exercise(hass)
    HOLD["armed"] = False
    async with hass.config_entries.lock(entry.entry_id):
        ok = await guarded("unload2", rl.ha_unload_entry(integ, hass, entry))
    R("unload2_ok", int(bool(ok)))
    if RACE:
        setattr(*RACE_UNDO)
    R("started_listeners_after_unload2", len(hass.bus.listeners_for("homeassistant_started")))
    R("stop_listeners_after_unload2", len(hass.bus.listeners_for("homeassistant_stop")))
    R("on_unload_len_after_unload2", len(entry._on_unload))
    calls_at_unload = len(hass.services.calls)
    await settle(hass, rounds=60)
    R("service_calls_after_unload2", len(hass.services.calls) - calls_at_unload)
    for call in hass.services.calls[calls_at_unload:]:
        DETAIL.append(f"gen2 CALL after unload {call[0]}.{call[1]} {call[2]}")
    R("refresh2_outcome", "cancelled" if refresh.cancelled() else ("exc" if refresh.exception() else "done"))
    HOLD["seconds"] = 2.0
    del refresh
    exercise(hass)  # an event after the unload must reach no torn-down listener
    await settle(hass)
    w2 = weakref.ref(c2)
    del c2
    leak_report("gen2", hass, w2, None, entry)

    # setup again, HA running
    hass.is_running = True
    s2 = SOLVES["finished"]
    async with hass.config_entries.lock(entry.entry_id):
        ok = await guarded("setup3", rl.ha_setup_entry(integ, hass, entry))
    R("setup3_ok", int(bool(ok)))
    c3 = entry.runtime_data
    own(c3)
    R("first_cycle_gen3", int(await wait_cycle(c3, s2)))
    R("override_after_unload_setup", int(bool(c3._away_state.override_active)))
    exercise(hass)
    await settle(hass)
    async with hass.config_entries.lock(entry.entry_id):
        ok = await guarded("unload3", rl.ha_unload_entry(integ, hass, entry))
    await guarded("async_remove_entry", integ.async_remove_entry(hass, entry))
    await settle(hass, rounds=60)
    w3 = weakref.ref(c3)
    del c3
    leak_report("gen3", hass, w3, None, entry)
    for tag, w in (("gen1", w1), ("gen2", w2), ("gen3", w3)):
        gc.collect()
        R(f"alive_at_end_{tag}", int(w() is not None))
    R("handover_left", len(hass.data.get("heatpump_optimizer_plan_handover", {})))

    record_sites()
    R("legionella_track_cycle_calls", LEG["calls"])
    R("legionella_track_cycle_after_release", LEG["after_release"])
    R("futures_pending", len([f for f in hass.futures if not f.done()]))
    errs = [f"task {n}: {type(e).__name__}: {e}" for n, e in hass.task_errors]
    errs += [f"loop: {m}" for m in loop_errors]
    errs += ESCAPED
    errs += [f"log {r.levelname} {r.name}: {r.message[:160]}" for r in lc.records
             if r.exc and r.levelno >= logging.WARNING]
    R("escaped", len(errs))
    for e in errs:
        DETAIL.append("ESCAPED " + e)
    warns = Counter(f"{r.levelname} {r.name}: {r.msg[:110] if isinstance(r.msg, str) else r.msg}"
                    for r in lc.records if r.levelno >= logging.WARNING)
    for k, v in warns.items():
        DETAIL.append(f"WARNLOG x{v} {k}")
    for key, item in ITEM_SITES.items():
        R(f"site_regs[{key}]", SITE_SEEN.get(key, 0))
    hass.executor.shutdown(wait=True)


asyncio.run(main())
cmod._shutdown_process_pool()
for k, v in RESULTS.items():
    print(f"RESULT {k}={v}")
for d in DETAIL:
    print("  " + d)
print(f"RESULT solves_started={SOLVES['started']} solves_finished={SOLVES['finished']}")
rl.tail_results()
