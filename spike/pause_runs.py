"""The pause on the real entry: what is given back, when it ends, what ends it, and what a stop of Home Assistant leaves.

command: PYTHONPATH=tests/hastub python3 spike/pause_runs.py <section> ...   (needs the finder's D17/s3/rig.py)
sections: press away others window gap inflight turnon inoff crash restart cold line prices; each prints its own table.
"""
import os, sys  # noqa: E401
sys.path.insert(0, "dev/audit/rounds/round13/D17/s3")
from rig import *  # noqa: F401,F403,E402
from dataclasses import replace  # noqa: E402
from types import SimpleNamespace  # noqa: E402
from heatpump_optimizer import boost, off_restore, pause, pump_arbiter, wishes, work  # noqa: E402
from heatpump_optimizer.optimizer import optimize_in_process  # noqa: E402
from homeassistant.helpers import issue_registry as ir  # noqa: E402
from homeassistant.helpers.update_coordinator import UpdateFailed  # noqa: E402

DUE = []
_later = wishes.async_call_later


def _recorded(hass, delay, action):
    row = [dt_util.now() + timedelta(seconds=delay), action]
    DUE[:] = [row]  # one timer: a new one stands in place of the last
    cancel = _later(hass, delay, action)

    def drop():
        if row in DUE:
            DUE.remove(row)
        cancel()
    return drop


wishes.async_call_later = _recorded


async def _least(_hass, optimizer, inputs_, *_a, **_k):
    """The solver on its least work budget, as spike/null.py: what is measured is who writes when, never how good a plan is."""
    return optimize_in_process(optimizer, replace(inputs_, limits=replace(inputs_.limits, work_budget=work.LEAST_UNITS / 4)))

cm._await_optimize = _least
TWO = {"two_zone_mode": "on", "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0, "upper_floor_heat_loss": 0.08,
       "lower_floor_heat_loss": 0.07}
LOWER = {**TWO, "lower_floor_temp_entity": "sensor.lower"}
MODES5 = ("auto", "economy", "comfort", "boost", "off")
HOUSES = {
    "all entities": ({}, ()),
    "no power switch": ({}, ("heat_pump_switch_entity",)),
    "only a power switch": ({}, ("heat_pump_mode_entity", "dhw_setpoint_entity", "space_setpoint_entity", "space_setpoint_unit")),
    "no hot water": ({"dhw_enabled": False}, ("dhw_temp_entity", "dhw_setpoint_entity", "dhw_tank_volume")),
    "no room sensor": ({}, ("indoor_temp_entity",)),
    "two zones, smart valve": ({**LOWER, "mixing_valve_mode": "smart_write", "buffer_tank_volume": 500.0, "mixing_valve_target": 21.0, "mixing_valve_write_entity": "number.valve"}, ()),
    "reads only": ({"pump_duty_mode": "observe"}, ("heat_pump_switch_entity",)),
}
PUMPS = {"space_circulation_pump_entity": "switch.space_pump", "vvc_pump_entity": "switch.vvc", "compressor_freq_entity": "number.hz"}
EXTRA = {"number.valve": ("20", {"min": 10, "max": 35, "step": 0.5}), "switch.space_pump": ("on", {}), "switch.vvc": ("on", {}),
         "number.hz": ("45", {"min": 20, "max": 90, "step": 1})}
COMMANDED = ("switch.hp", "select.mode", "number.dhw", "number.flow", "number.valve")


def values(r):
    return {e: r.act[e][0] for e in COMMANDED if e in r.act}


def on_optimizer(r):
    """Entities the ledger still holds."""
    rec = off_restore._RECORDS.get(r.entry)
    return [] if rec is None else sorted({h.entity_id for h in rec.armed.values()} | {h.entity_id for _k, h in rec.left})


def listeners(r, entity, old, new):
    """What Home Assistant does on a state change: every listener on ``entity`` hears it."""
    for ids, action in list(getattr(r.hass, "state_listeners", [])):
        if entity in ids:
            action(SimpleNamespace(data={"entity_id": entity, "old_state": old, "new_state": new}))


async def minute(r, n=1, *, regular=None):
    """``n`` minutes: the clock, the due end, the step tick, and the regular cycle where ``regular`` says it is due."""
    for _ in range(n):
        r.now += timedelta(minutes=1)
        r.touch()
        for row in [x for x in DUE if x[0] <= r.now]:
            DUE.remove(row)
            row[1](r.now)
            await r.drain()
            await r.settle()
        held = pump_arbiter.state_for(r.c)
        if held.wiring is not None:
            await pump_arbiter.supply_tick(held, held.wiring)
        if regular is not None and regular(r.now):
            await r.c.async_refresh()
            await r.drain()


def half_hours(t0):
    return lambda now: (now - t0).total_seconds() % 1800 < 1


async def booted(mode="auto", house="all entities", **k):
    fresh()
    DUE.clear()
    cfg, drop = HOUSES[house]
    r = Rig({**cfg, **k.pop("cfg", {})}, drop=drop, price=k.pop("price", lambda t: 3.0 if t.hour % 2 else 0.3), **k)
    r.vals["sensor.indoor"] = ("21.6", "°C")
    r.act.update({e: v for e, v in EXTRA.items() if e in str(r.entry.data)})
    if "sensor.lower" in str(cfg):
        r.vals["sensor.lower"] = ("21.0", "°C")
    await r.start()
    if mode != "auto":
        await r.call("set_mode", {"mode": mode})
        await r.settle()
    await r.cycle(30)
    await r.cycle(30)
    r.writes()
    return r


def writes(r):
    return [f"{s} {x.get('entity_id')} {x.get('value', x.get('option', ''))}".strip() for d, s, x in r.writes()]


def notice(r):
    """The pause's own notice, if it stands."""
    return any("pause_ended_cold" in str(k) for k in getattr(ir.async_get(r.hass), "issues", {}))


async def _off(mode, house):
    """The same house and minute, Off pressed by hand: what Off gives back."""
    r = await booted(mode, house)
    await r.call("set_mode", {"mode": "off"})
    return values(r), on_optimizer(r)


def owed(r):
    """What the ledger holds as each entity's own value."""
    rec = off_restore._RECORDS.get(r.entry)
    return {} if rec is None else {h.entity_id: h.before for h in rec.armed.values()}


async def _press(mode, house):
    r = await booted(mode, house)
    held, sw, own = on_optimizer(r), r.ents["switch.pause"], owed(r)
    await sw.async_turn_on()
    vals, left, at_press = values(r), on_optimizer(r), writes(r)  # before any cycle has run
    await r.drain(); await r.settle()
    during, t0 = writes(r), r.now
    shown = (r.c.mode, r.c.data["mode"], r.c._mode, sw.is_on, r.ents["switch.optimizer_switch"].is_on)
    await minute(r, 119, regular=half_hours(t0))
    during += writes(r)
    await minute(r, 1)
    after = (r.c.mode, r.c.data["mode"], sw.is_on, round((r.now - t0).total_seconds() / 60))
    await r.cycle(30); await r.cycle(30)
    return dict(held=len(held), left=left, vals=vals, own=own, at_press=len(at_press), during=len(during), shown=shown, after=after, errors=r.errors[:2])


def press():
    """Every mode in every house: held before the press and after it, the values against Off's own, written in two hours, the way back."""
    tot = dict(runs=0, held=0, left=0, unlike_off=0, during=0, back=0)
    for house in HOUSES:
        for mode in MODES5:
            x, (off_vals, off_left) = asyncio.run(_press(mode, house)), asyncio.run(_off(mode, house))
            want = "auto" if mode == "off" else mode
            same = x["vals"] == off_vals and x["left"] == off_left
            back = x["after"] == (want, want, False, 120) and x["shown"] == ("off", "off", want, True, False)
            tot["runs"] += 1; tot["held"] += x["held"]; tot["left"] += len(x["left"]); tot["unlike_off"] += not same; tot["during"] += x["during"]; tot["back"] += back
            print(f"{house:22} {mode:8} held {x['held']}, left {x['left']}, values as Off leaves them {same}; writes at the press {x['at_press']}, in the two hours {x['during']}; Off shown, {want} back after 120 min {back}; own {x['own']} {x['errors'] or ''}", flush=True)
    print("press totals:", tot)


async def _away(entity, back, watch, house="all entities", cfg=None, first=None):
    r = await booted("auto", house, cfg=cfg or {})
    real = off_restore.unanswered
    if not watch:
        off_restore.unanswered = lambda *_a: []
    try:
        if entity not in on_optimizer(r):
            return f"not held; held {on_optimizer(r)}"
        was = r.act[entity]
        r.act[entity] = ("unavailable", was[1]); r.touch()
        await r.ents["switch.pause"].async_turn_on()
        await r.drain(); await r.settle()
        others, t0 = [e for e in on_optimizer(r) if e != entity], r.now
        for m in range(1, 61):
            old = r.hass.states.get(entity)
            if m == back:
                r.act[entity] = was
            r.now += timedelta(minutes=1); r.touch()
            if m == back:
                n = len(r.hass.live)
                listeners(r, entity, old, r.hass.states.get(entity))
                if len(r.hass.live) > n:  # a refresh was asked for: it waits out the debouncer's ten seconds
                    await r.drain(); await r.settle()
            if half_hours(t0)(r.now):
                await r.c.async_refresh(); await r.drain()
            if m >= back and entity not in on_optimizer(r):
                return f"others left {others}, back after {m - back} min at {r.act[entity][0]}"
        return f"others left {others}, not back within the hour"
    finally:
        off_restore.unanswered = real


def away():
    """A device away at the press: minutes from its answer until it has its value back."""
    for entity in ("select.mode", "number.flow", "number.dhw", "switch.hp"):
        for back in (7, 16):
            for watch in (False, True):
                print(f"{entity:12} answers {back:2} min after the press, {'owed entities watched' if watch else 'as the ledger alone  '}: {asyncio.run(_away(entity, back, watch))}", flush=True)


def others():
    """The same for held entities the optimizer never reads as an input: the valve's set-point, the circulation pumps, the frequency."""
    for entity, house, cfg in (("number.valve", "two zones, smart valve", {}), ("switch.space_pump", "all entities", PUMPS),
                               ("switch.vvc", "all entities", PUMPS), ("number.hz", "all entities", PUMPS)):
        for back in (7, 16):
            for watch in (False, True):
                print(f"{entity:17} answers {back:2} min after the press, {'owed entities watched' if watch else 'as the ledger alone  '}: {asyncio.run(_away(entity, back, watch, house, cfg))}", flush=True)


async def _end(length, act, whole):
    """A press of another wish between the pause's end and its cycle; ``whole``: that press lapses the whole book."""
    real = wishes.Wishes.lapse
    if whole:
        wishes.Wishes.lapse = lambda self, now, kinds: real(self, now, (*wishes.ON_THE_ACTION, wishes.AWAY, wishes.PAUSE, wishes.PAUSE_CUT))
    try:
        r = await booted("auto")
        await r.ents["datetime.pause_until"].async_set_value(r.now + timedelta(minutes=length))
        await r.drain(); await r.settle()
        if act == "cancel":  # a block pressed in the pause
            await r.ents["switch.block_space"].async_turn_on(); await r.drain()
        await minute(r, length - 1, regular=half_hours(r.now))
        writes(r)
        r.now += timedelta(seconds=63); r.touch()  # three seconds past the end: the refresh it asked for has not begun
        await r.ents["switch.block_space" if act == "cancel" else "switch.boost_dhw"]._press(act != "cancel")
        await r.drain()
        out = (r.c.mode, writes(r))
        return out, r.errors[:1]
    finally:
        wishes.Wishes.lapse = real


def window():
    """Three seconds after the end another wish is pressed or taken back: what reaches the pump before any plan is made."""
    for length in (45, 120):
        for act in ("boost", "cancel"):
            for whole in (True, False):
                out, err = asyncio.run(_end(length, act, whole))
                print(f"pause of {length} min, {act:6} {'every look ends the pause' if whole else 'only a cycle ends it     '}: mode {out[0]}, written {out[1]} {err or ''}", flush=True)


async def _gap(length, who, by_hand):
    """The first solve after the end takes a minute: the step tick, or an arbiter pass, runs inside it."""
    r = await booted("auto")
    if by_hand:
        await r.call("set_mode", {"mode": "off"})
    else:
        await r.ents["datetime.pause_until"].async_set_value(r.now + timedelta(minutes=length))
    await r.drain(); await r.settle()
    await minute(r, length - 1, regular=half_hours(r.now))
    writes(r)
    got = []
    real = r.c.async_run_optimization

    async def solve(*a, **k):
        if not got:
            held = pump_arbiter.state_for(r.c)
            got.append((r.c.mode, (r.c._current_action or {}).get("mode"), writes(r)))
            if who == "tick" and held.wiring is not None:
                await pump_arbiter.supply_tick(held, held.wiring)
            if who == "pass":
                await pump_arbiter.apply(r.c)
            got.append(writes(r))
        return await real(*a, **k)
    r.c.async_run_optimization = solve
    if by_hand:
        r.now += timedelta(minutes=1); r.touch()
        await r.ents["switch.optimizer_switch"].async_turn_on()
        await r.drain(); await r.settle()
    else:
        await minute(r, 1)
    return got


def gap():
    """Between the end and the first plan: what the tick and a pass write while the plan is being made; beside it, Off left by hand."""
    for length in (45, 120):
        for who in ("tick", "pass"):
            for by_hand in (False, True):
                print(f"{'Off left by hand' if by_hand else 'pause ended     '} after {length} min, a {who} in the first solve: {asyncio.run(_gap(length, who, by_hand))}", flush=True)


async def _inflight(mode):
    """The pause's end falls inside a regular cycle, after its settling: the forecast takes ninety seconds to come."""
    r = await booted(mode)
    await r.ents["datetime.pause_until"].async_set_value(r.now + timedelta(minutes=30))
    await r.drain(); await r.settle()
    await minute(r, 29)
    writes(r)
    seen, real = [], r.c._fetch_weather_forecast

    async def slow():
        if not seen:
            r.now += timedelta(seconds=90); r.touch()
            for row in [x for x in DUE if x[0] <= r.now]:
                DUE.remove(row)
                row[1](r.now)
            await asyncio.sleep(0)
            seen.append(r.c.mode)
        return await real()
    r.c._fetch_weather_forecast = slow
    await r.c.async_refresh()
    at_once, during = r.c.mode, writes(r)
    for _ in range(3):  # the clock stands: whatever follows, follows at once
        await r.drain(); await r.settle()
        for row in [x for x in DUE if x[0] <= r.now]:
            DUE.remove(row)
            row[1](r.now)
    return f"mode inside it after the end {seen}, when it is over {at_once}, written by it {during}; with the clock standing still: mode {r.c.mode}, shown {r.c.data['mode']}, {r.errors[:1]}"


async def _turnon(mode, which):
    """Turned on from the switch or the thermostat, in a pause and in Off."""
    r = await booted(mode)
    ent = next(e for e in r.ents.values() if type(e).__name__ == which)
    await r.ents["switch.pause"].async_turn_on()
    await r.drain(); await r.settle()
    paused = r.c.mode
    await ent.async_turn_on()
    await r.drain(); await r.settle()
    after = r.c.mode
    await ent.async_turn_off()
    await r.drain(); await r.settle()
    await ent.async_turn_on()
    await r.drain(); await r.settle()
    return f"paused {paused}, turned on {after}, turned off and on without a pause {r.c.mode} {r.errors[:1]}"


async def _inoff(which):
    """Pressed while the optimizer is off, then taken back: refused, nothing chosen and nothing written."""
    r = await booted("off")
    writes(r)
    try:
        if which in ("switch",):
            await r.ents["switch.pause"].async_turn_on()
        else:
            await r.ents["datetime.pause_until"].async_set_value(r.now + timedelta(hours=3))
        said = "accepted"
    except Exception as err:  # noqa: BLE001
        said = f"refused {getattr(err, 'translation_key', err)!s}"
    await r.drain(); await r.settle()
    await r.ents["switch.pause"].async_turn_off()
    await r.drain(); await r.settle()
    return f"{said}; after the second tap mode {r.c.mode}, written {writes(r)}"


def inoff():
    for which in ("switch", "time"):
        print(f"in Off, {which:7s}: {asyncio.run(_inoff(which))}")


def turnon():
    for mode in ("economy", "auto"):
        for which in ("OptimizerEnableSwitch", "HeatPumpOptimizerClimate"):
            print(f"{mode:8s}{which:28s}: {asyncio.run(_turnon(mode, which))}")


def inflight():
    """The end falls inside a running cycle: is it lost until the next regular one?"""
    for mode in ("auto", "economy"):
        print(f"{mode:8}: {asyncio.run(_inflight(mode))}", flush=True)


async def _crash(shape, at):
    """Stop Home Assistant at point ``at`` of the press and start it again; the mode then, and after the time chosen."""
    r = await booted("economy")
    c, end = r.c, r.now + timedelta(hours=2)

    class Stop(BaseException):
        pass

    async def dead(*_a, **_k):
        raise Stop
    persist, change = boost.persist, off_restore.async_mode_change
    if at == "before the record":
        boost.persist = dead
    elif at == "before the hand-back":
        off_restore.async_mode_change = dead
    try:
        if shape == "chosen":
            await c.async_set_mode(None, refresh=False, after=pause.until(end))
        else:  # the refused shape: Off stored as the mode, the mode before kept beside the wish in the other store
            await c.async_set_mode("off", refresh=False)
    except Stop:
        pass
    finally:
        boost.persist, off_restore.async_mode_change = persist, change
    await r.restart(minutes=5)
    await r.cycle(30)
    first = f"mode {r.c.mode}, chosen {r.c._mode}, held {len(on_optimizer(r))}"
    await r.cycle(120); await r.cycle(30)
    return first, f"mode {r.c.mode}"


def crash():
    """Home Assistant stops in the middle of the press; the mode chosen was economy."""
    for shape, at in (("chosen", "before the record"), ("chosen", "before the hand-back"), ("chosen", "after all"), ("refused", "between its two records")):
        print(f"{shape:8} shape, stop {at:24}: half an hour after the start, and after the time chosen: {asyncio.run(_crash(shape, at))}", flush=True)


async def _down(minutes):
    r = await booted("economy")
    await r.ents["switch.pause"].async_turn_on(); await r.drain(); await r.settle()
    writes(r)
    await r.restart(minutes=minutes)
    now, w = (r.c.mode, r.ents["switch.pause"].is_on), writes(r)
    await r.cycle(30)
    return now, w, (r.c.mode, r.c.data["mode"], r.ents["switch.pause"].is_on), r.errors[:1]


def restart():
    """A stop of Home Assistant in a two-hour pause, of thirty minutes and of three hours."""
    for m in (30, 180):
        print(f"down for {m} min: at the start {asyncio.run(_down(m))}", flush=True)


async def _cold(name, room, cfg, drop, t_out, lower=None, press_at="21.6"):
    fresh(); DUE.clear()
    r = Rig(cfg, drop=drop, t_out=t_out, price=lambda t: 3.0 if t.hour % 2 else 0.3)
    r.vals["sensor.indoor"] = (press_at, "°C"); r.vals["sensor.lower"] = ("21.0", "°C")
    await r.start(); await r.cycle(30)
    line = round(max(min(15.0, f := r.c.comfort_floors_c(r.now)[0]), f - 1.5) + 0.3, 2)
    try:
        await r.ents["switch.pause"].async_turn_on()
    except Exception as err:  # noqa: BLE001
        return line, f"refused ({getattr(err, 'translation_key', err)})", r.c.mode, notice(r), ""
    await r.drain(); await r.settle()
    r.vals["sensor.indoor"] = (room, "°C") if room is not None else ("unavailable", "°C")
    if lower is not None:
        r.vals["sensor.lower"] = (lower, "°C")
    await r.cycle(30)
    first, mode, told = "stands" if pause.wish_of(r.c) else "ended", r.c.mode, notice(r)
    extra = ""
    if first == "ended":  # the notice over a restart, and at the time chosen
        await r.restart(minutes=5); mid = notice(r)
        await r.cycle(60); await r.cycle(30)
        extra = f"after a restart {mid}, past the time chosen {notice(r)}"
    return line, first, mode, told, extra


def cold():
    """What ends a pause early: half an hour into it, by house and by what the thermometers read."""
    rows = [
        ("room over the line, -3 out", "17.9", {}, (), -3.0),
        ("room at the line", "17.8", {}, (), -3.0),
        ("room over the line, -25 out", "17.9", {}, (), -25.0),
        ("room over the line, -25 out, frost hold on", "17.9", {"frost_hold": True}, (), -25.0),
        ("no room sensor, -25 out", "10.0", {}, ("indoor_temp_entity",), -25.0),
        ("room sensor falls silent, -25 out", None, {}, (), -25.0),
        ("lower floor at the line, its own sensor", "21.0", LOWER, (), -3.0, "17.8"),
        ("lower floor over the line", "21.0", LOWER, (), -3.0, "17.9"),
        ("lower floor without a sensor, -25 out", "21.0", TWO, (), -25.0),
        ("pressed with the room at the line", "17.8", {}, (), -3.0, None, "17.8"),
    ]
    for row in rows:
        try:
            line_c, what, mode, told, extra = asyncio.run(_cold(*row))
        except Exception as err:  # noqa: BLE001
            line_c, what, mode, told, extra = None, repr(err)[:200], None, None, ""
        print(f"{row[0]:44} line {line_c}: {what}; mode {mode}; notice {told} {extra}", flush=True)


async def _line(floor, room, away_to=None, old=False):
    fresh(); DUE.clear()
    real = boost.room_at_lowest
    if old:  # the line as the base has it: 15 degrees however cool the house is kept
        boost.room_at_lowest = lambda f, snap, k=0.0: any(a <= max(15.0, f - 1.5) + 0.3 + k for a in boost._zones_read_c(snap))
    try:
        r = Rig({"min_temperature": floor, "target_temperature": max(floor + 1.0, 16.0), **({} if away_to is None else {"away_enabled": True, "away_temperature": away_to})}, t_out=-3.0)
        r.vals["sensor.indoor"] = (room, "°C")
        await r.start()
        if away_to is not None:
            await r.ents["switch.away"].async_turn_on(); await r.drain(); await r.settle()
        await r.cycle(30)
        f = r.c.comfort_floors_c(r.now)[0]
        try:
            await r.ents["switch.pause"].async_turn_on()
        except Exception as err:  # noqa: BLE001
            return f"floor in force {f:.1f}: refused ({getattr(err, 'translation_key', err)})"
        await r.drain(); await r.settle(); await r.cycle(30)
        return f"floor in force {f:.1f}: {'stands' if pause.wish_of(r.c) else 'ended'}"
    finally:
        boost.room_at_lowest = real


def line():
    """A house kept under fifteen degrees on purpose: may it be paused at the temperature it is kept at?"""
    for floor, room, away_to in ((19.0, "18.0", None), (14.0, "14.6", None), (19.0, "13.0", 12.0), (19.0, "16.0", 16.0)):
        for old in (True, False):
            print(f"minimum {floor}, room {room}, {'at home' if away_to is None else f'away at {away_to}'}, {'15 degrees always' if old else 'never over its floor'}: {asyncio.run(_line(floor, room, away_to, old))}", flush=True)


async def _prices(length):
    r = await booted("auto")
    await r.ents["datetime.pause_until"].async_set_value(r.now + timedelta(minutes=length)); await r.drain(); await r.settle()
    writes(r)
    real = r.c._fetch_tibber_prices

    async def none():
        raise UpdateFailed("no published price covers now")
    r.c._fetch_tibber_prices = none
    await minute(r, length + 1, regular=half_hours(r.now))
    mid = (r.c.mode, r.ents["switch.pause"].is_on, writes(r))
    r.c._fetch_tibber_prices = real
    await r.cycle(30)
    return mid, (r.c.mode, r.c.data["mode"], r.c.last_update_success)


def prices():
    """No price covers now from the press on: does the pause still end at its time?"""
    for length in (45, 120):
        print(f"pause of {length} min in a price outage: a minute past its end {asyncio.run(_prices(length))}", flush=True)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        t = time.time()
        print(f"## {name}", flush=True)
        globals()[name]()
        print(f"({time.time() - t:.0f} s)", flush=True)
