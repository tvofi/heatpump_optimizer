"""What stands on the pump while one update cycle never ends. Run: PYTHONPATH=tests:tests/hastub python hung_cycle.py

One house on the shared fixture plant. The plan heats 06:00-06:30, is off to 09:00 and then alternates by the hour.
Two cycles land (06:01, 06:31); the 07:01 cycle meets the fault. Every minute the timers production armed are fired,
a cycle starts each 30 minutes unless one is running (Home Assistant's own rule), and a writer's call is applied.
arm ``hang``: the call never returns. arm ``fail`` (null control): the same call raises at once. arm ``ok``: no fault.
"""
import asyncio
import logging
import sys
from collections import Counter
from datetime import timedelta

from harness import FakeEntry
import plants as P
from homeassistant.util import dt
from heatpump_optimizer import coordinator as C, pump_arbiter as PA, off_restore as OR
from heatpump_optimizer.const import MODE_OFF
from heatpump_optimizer.store import QuarantiningStore

if "-v" not in sys.argv:
    logging.disable(logging.CRITICAL)
T0 = P._R11AR_T0
DUTIES = "dd" + "-" * 10 + ("ssss" + "----") * 8
FAULTS = ("price", "weather", "solve", "worker30", "supply_lost", "supply_landed", "mode_call", "mqtt", "valve",
          "save_all", "save_accuracy")
TICKS = []


def _interval(_hass, action, every, **_k):
    row = [action, every, None]
    TICKS.append(row)
    return lambda: TICKS.remove(row) if row in TICKS else None


PA.async_track_time_interval = _interval
C.async_get_clientsession = lambda _hass: None


async def spin(n=40):
    for _ in range(n):
        await asyncio.sleep(0)


async def run(house, fault, arm, hours=8):
    TICKS.clear()
    hass = P._r11ar_hass()
    cfg = P._r11ar_config(duty="control" if house == "timed" else "off")
    cfg["weather_entity"] = "weather.home"
    if house == "switch":  # a power switch and nothing else
        for k in ("compressor_freq_entity", "mixing_valve_write_entity", "vvc_pump_entity", "heat_curve_displace_entity",
                  "ecl110_displace_set_topic", "ecl110_command_topic", "heat_pump_mode_entity", "dhw_setpoint_entity",
                  "space_setpoint_entity", "dhw_disinfection_switch_entity"):
            cfg[k] = "" if "topic" in k else None
        cfg["mixing_valve_mode"] = "none"
        cfg["freq_control_mode"] = "advisory"
    c = P._r11ar_coord(hass, FakeEntry(data=cfg, entry_id=f"hung_{next(P._R11AR_IDS)}"))
    never, state, hits = asyncio.Event(), {"on": False}, Counter()

    def live(name):
        return state["on"] and arm != "ok" and fault == name

    async def trouble():
        hits[fault] += 1
        if arm == "hang":
            await never.wait()
        raise RuntimeError("injected")

    inner = hass.services.async_call

    async def call(domain, service, data=None, **kw):
        ent = P._r11ar_key(data)
        if (live("weather") and domain == "weather") or (live("mqtt") and domain == "mqtt") \
                or (live("mode_call") and ent in ("select.pump_mode", "number.water_set", "number.dhw_set")) \
                or (live("valve") and ent == "number.valve") or (live("supply_lost") and ent == "switch.hp"):
            await trouble()
        out = await inner(domain, service, data, **kw)
        if live("supply_landed") and ent == "switch.hp":
            await trouble()
        return out

    hass.services.async_call = call

    async def prices(*_a, **_k):
        if live("price"):
            if arm == "refused":
                hits[fault] += 1
                from heatpump_optimizer import pump_signals as _ps
                return "reauth", C.PriceFailure("refused")
            await trouble()
        return "ok", [{"startsAt": (T0 + timedelta(minutes=15 * i)).isoformat(), "total": 1.0, "level": "NORMAL", "starts_at": T0 + timedelta(minutes=15 * i)} for i in range(-96, 192)]

    async def nothing():
        return None

    async def solve():
        if live("solve"):
            await trouble()
        if live("worker30"):
            hits[fault] += 1
            began = dt.now()
            while arm == "hang" and dt.now() - began < timedelta(minutes=30):
                await asyncio.sleep(0)
            C._raise_update_failed("process_worker_timeout", "timed out", None, minutes="30")
        c._last_optimization = dt.now()
        c._cut_action()

    real_pull, C.pull_prices = C.pull_prices, prices
    c._update_current_state = c._fetch_solar_forecast = c._async_learn_price_shape = nothing
    c.async_run_optimization = solve
    real_save = QuarantiningStore.async_save

    async def save(self, data):
        if live("save_all") or (live("save_accuracy") and self is c._accuracy_store):
            await trouble()
        return await real_save(self, data)

    QuarantiningStore.async_save = save
    tasks, cycle, log, reads = set(), None, [], {}

    def go(coro):
        t = asyncio.ensure_future(coro)
        tasks.add(t)
        return t

    try:
        c._mode, c._optimization_result = P._R11AR_AUTO, P._r11ar_plan(DUTIES)
        timers, cycles, stale_at = [], 0, None
        for m in range(1, 62 + hours * 60):
            dt.freeze(T0 + timedelta(minutes=m))
            # a supply fault starts with the 06:31 cycle, which writes the off
            state["on"] = m >= (31 if fault.startswith("supply") else 61)
            for row in list(TICKS):
                if row[2] is None:
                    row[2] = m
                elif timedelta(minutes=m - row[2]) >= row[1]:
                    row[2] = m
                    go(row[0](dt.now()))
            for entry in list(getattr(hass, "timers", [])):
                due = next((d for e, d in timers if e is entry), None)
                if due is None:
                    timers.append((entry, m + entry[0] / 60))
                elif m >= due:
                    hass.timers.remove(entry)
                    r = entry[1](dt.now())
                    if asyncio.iscoroutine(r):
                        go(r)
            if m % 30 == 1 and (cycle is None or cycle.done()) and not isinstance(c.last_exception, C.ConfigEntryAuthFailed):
                cycle = go(c.async_refresh())
                cycles += 1
            await spin()
            P._r11ar_settle(hass)
            await spin(5)
            if stale_at is None and c._plan_is_stale():
                stale_at = m
            on = hass.states.get("switch.hp").state
            if not log or log[-1][1] != on:
                log.append((m, on))
            if m - 61 in (30, 120, 480):
                reads[m - 61] = on
        out = {"err": repr(c.last_exception)[:200], "hit": hits[fault], "at": reads, "switch": log[:7], "cycles": cycles, "running": not cycle.done(),
               "stale_at": stale_at, "published_stale": (c.data or {}).get("plan_stale"),
               "left": sum(not t.done() for t in tasks)}
        was = hass.states.get("switch.hp").state
        off = go(c.async_set_mode(MODE_OFF))
        await asyncio.wait({off}, timeout=1.0)
        P._r11ar_settle(hass)
        out["off"] = (was, hass.states.get("switch.hp").state, "answers" if off.done() else "never answers")
        loop = asyncio.get_running_loop()
        began = loop.time()
        stop = go(OR.async_let_go(hass, c.entry, c.effective_config, "stop"))
        await asyncio.wait({stop}, timeout=20)
        P._r11ar_settle(hass)
        out["stop"] = (round(loop.time() - began, 1), hass.states.get("switch.hp").state, stop.done())
        return out
    finally:
        C.pull_prices, QuarantiningStore.async_save = real_pull, real_save
        dt.freeze(None)
        for t in tasks:
            t.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)


if __name__ == "__main__":
    for house in sys.argv[1:] or ("switch", "untimed", "timed"):
        for arm in ("refused",):
            try:
                r = asyncio.run(run(house, "price", arm, hours=48 if arm == "refused" else 8))
            except Exception as e:  # noqa: BLE001
                import traceback; traceback.print_exc(); r = repr(e)[:300]
            print(house, arm, r, flush=True)
