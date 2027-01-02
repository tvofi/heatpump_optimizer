"""The pause on the real entry: what is given back, when it ends, what ends it, and what a stop of Home Assistant leaves.

command: PYTHONPATH=tests/hastub python3 spike/pause_runs.py <section> ...   (needs the finder's D17/s3/rig.py)
sections: press away end window crash cold prices economy; each prints its own table.
"""
import os, sys  # noqa: E401
sys.path.insert(0, "dev/audit/rounds/round13/D17/s3")
from rig import *  # noqa: F401,F403,E402
from heatpump_optimizer import boost, off_restore, pause, pump_arbiter, wishes  # noqa: E402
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
MODES5 = ("auto", "economy", "comfort", "boost", "off")
HOUSES = {
    "all entities": ({}, ()),
    "no power switch": ({}, ("heat_pump_switch_entity",)),
    "only a power switch": ({}, ("heat_pump_mode_entity", "dhw_setpoint_entity", "space_setpoint_entity", "space_setpoint_unit")),
    "no hot water": ({"dhw_enabled": False}, ("dhw_temp_entity", "dhw_setpoint_entity", "dhw_tank_volume")),
    "no room sensor": ({}, ("indoor_temp_entity",)),
    "reads only": ({"pump_duty_mode": "observe"}, ("heat_pump_switch_entity",)),
}
COMMANDED = ("switch.hp", "select.mode", "number.dhw", "number.flow")


def values(r):
    return {e: r.act[e][0] for e in COMMANDED}


def listeners(r, entity, old, new):
    """What Home Assistant does on a state change: every listener on ``entity`` hears it."""
    from types import SimpleNamespace as N
    for ids, action in list(getattr(r.hass, "state_listeners", [])):
        if entity in ids:
            action(N(data={"entity_id": entity, "old_state": old, "new_state": new}))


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


async def booted(mode="auto", house="all entities", **k):
    fresh()
    DUE.clear()
    cfg, drop = HOUSES[house]
    r = Rig({**cfg, **k.pop("cfg", {})}, drop=drop, price=k.pop("price", lambda t: 3.0 if t.hour % 2 else 0.3), **k)
    r.vals["sensor.indoor"] = ("21.6", "°C")
    before = values(r)
    await r.start()
    if mode != "auto":
        await r.call("set_mode", {"mode": mode})
        await r.settle()
    await r.cycle(30)
    await r.cycle(30)
    r.writes()
    return r, before


def writes(r):
    return [f"{d}.{s} {x.get('entity_id')} {x.get('value', x.get('option', ''))}".strip() for d, s, x in r.writes()]


def notice(r):
    """The pause's own notice, if it stands."""
    reg = ir.async_get(r.hass)
    got = getattr(reg, "issues", {})
    return any("pause_ended_cold" in str(k) for k in got)


async def _press(mode, house):
    r, before = await booted(mode, house)
    held = [e for e, v in values(r).items() if v != before[e]]
    sw = r.ents["switch.pause"]
    await sw.async_turn_on()
    left = [e for e, v in values(r).items() if v != before[e]]  # before any cycle has run
    at_press = writes(r)
    await r.drain(); await r.settle()
    during, t0 = writes(r), r.now
    shown = (r.c.mode, r.c.data["mode"], r.c._mode, sw.is_on, r.ents["switch.optimizer_switch"].is_on)
    await minute(r, 119, regular=lambda now: (now - t0).total_seconds() % 1800 < 1)
    during += writes(r)
    off_first = None
    real = r.c.async_run_optimization

    async def solve(*a, **k):
        nonlocal off_first
        off_first = writes(r)
        return await real(*a, **k)
    r.c.async_run_optimization = solve
    await minute(r, 1)
    after = (r.c.mode, r.c.data["mode"], sw.is_on, round((r.now - t0).total_seconds() / 60))
    end = writes(r)
    await r.cycle(30); await r.cycle(30)
    again = [e for e, v in values(r).items() if v != before[e]]
    return dict(mode=mode, house=house, held=len(held), left=len(left), at_press=len(at_press), during=len(during), shown=shown,
                before_plan=off_first, after=after, off_at_end=sum("turn_off" in w for w in end), held_again=len(again), errors=r.errors[:2])


def press():
    """Every mode in every house: held before the press, still held after it, written in two hours, the way back."""
    tot = dict(runs=0, held=0, left=0, during=0, off=0)
    for house in HOUSES:
        for mode in MODES5:
            x = asyncio.run(_press(mode, house))
            tot["runs"] += 1; tot["held"] += x["held"]; tot["left"] += x["left"]; tot["during"] += x["during"]; tot["off"] += x["off_at_end"] + len(x["before_plan"] or [])
            print(f"{house:20} {mode:8} held {x['held']} left {x['left']} writes at press {x['at_press']}, in the pause {x['during']} | in force/shown/chosen/switch/active {x['shown']} | "
                  f"before the plan {x['before_plan']} | after {x['after']} supply off at the end {x['off_at_end']} held again {x['held_again']} {x['errors'] or ''}", flush=True)
    print("press totals:", tot)


async def _away(back, watch):
    r, before = await booted("auto")
    real = off_restore.watch_answer
    if not watch:
        off_restore.watch_answer = lambda *_a: None
    try:
        gone = next(e for e in ("select.mode", "number.flow", "number.dhw") if values(r)[e] != before[e])
        was = r.act[gone]
        r.act[gone] = ("unavailable", was[1]); r.touch()
        await r.ents["switch.pause"].async_turn_on()
        await r.drain(); await r.settle()
        others = [e for e, v in values(r).items() if v != before[e] and e != gone]
        t0, at = r.now, None
        for m in range(1, 61):
            if m == back:
                old = r.hass.states.get(gone)
                r.act[gone] = was; r.touch()
                listeners(r, gone, old, r.hass.states.get(gone))
                await r.drain(); await r.settle() if watch and r.hass.live else None
            await minute(r, 1, regular=lambda now: (now - t0).total_seconds() % 1800 < 1)
            if at is None and m >= back and values(r)[gone] == before[gone]:
                at = m
        return gone, others, None if at is None else at - back
    finally:
        off_restore.watch_answer = real


def away():
    """A device away at the press: minutes from its answer until it has its value back."""
    for back in (1, 7, 16, 29):
        for watch in (False, True):
            gone, others, late = asyncio.run(_away(back, watch))
            print(f"{gone} answers {back:2} min after the press, {'asked for at the answer' if watch else 'next cycle only     '}: others left {others}, its value back after {late} min", flush=True)


async def _end(length, act, whole):
    """A press of another wish between the pause's end and its cycle; ``whole``: that press lapses the whole book."""
    real = wishes.Wishes.lapse
    if whole:
        wishes.Wishes.lapse = lambda self, now, kinds: real(self, now, (*wishes.ON_THE_ACTION, wishes.AWAY, wishes.PAUSE, wishes.PAUSE_CUT))
    try:
        r, before = await booted("auto")
        await r.ents["datetime.pause_until"].async_set_value(r.now + timedelta(minutes=length))
        await r.drain(); await r.settle()
        if act == "cancel":  # a block pressed in the pause
            await r.ents["switch.block_space"].async_turn_on(); await r.drain()
        t0 = r.now
        await minute(r, length - 1, regular=lambda now: (now - t0).total_seconds() % 1800 < 1)
        writes(r)
        r.now += timedelta(seconds=63); r.touch()  # three seconds past the end: the refresh it asked for has not begun
        if act == "cancel":
            await r.ents["switch.block_space"].async_turn_off()
        elif act == "boost":
            await r.ents["switch.boost_dhw"].async_turn_on()
        else:
            boost.apply(r.c, boost.BoostOverlay(6.0, 24.0, 10.0, ecl_min=0.0, off=r.c.mode == "off"))
            await r.c._apply_action()
        await r.drain()
        out = (r.c.mode, [w for w in writes(r)], r.c._current_action.get("mode"))
        await r.settle()
        return out, (r.c.mode, r.c._current_action.get("mode")), r.errors[:1]
    finally:
        wishes.Wishes.lapse = real


def window():
    """Three seconds after the end another wish is pressed: what reaches the pump before the plan does."""
    for length in (45, 120):
        for act in ("cycle", "boost", "cancel"):
            for whole in (True, False):
                out, after, err = asyncio.run(_end(length, act, whole))
                print(f"pause of {length} min, {act:6} three seconds past its end, {'every look ends it' if whole else 'the cycle ends it '}: mode {out[0]}, action {out[2]}, written {out[1]}; after the cycle {after} {err or ''}", flush=True)


async def _crash(shape, at):
    """Stop Home Assistant at point ``at`` of the press and start it again; the mode then, and after the time chosen."""
    r, before = await booted("economy")
    c, end = r.c, r.now + timedelta(hours=2)

    class Stop(BaseException):
        pass

    async def dead(*_a, **_k):
        raise Stop
    saves = {"n": 0}
    try:
        if shape == "chosen":
            if at == "before the record":
                real, boost.persist = boost.persist, dead
            elif at == "before the hand-back":
                real, off_restore.async_mode_change = off_restore.async_mode_change, dead
            try:
                await c.async_pause(pause.until(end))
            except Stop:
                pass
            finally:
                if at == "before the record":
                    boost.persist = real
                elif at == "before the hand-back":
                    off_restore.async_mode_change = real
        else:  # the refused shape: Off stored as the mode, the mode before kept beside the wish
            if at == "between the two records":
                await c.async_set_mode("off", refresh=False)
    finally:
        pass
    try:
        await r.restart(minutes=5)
    except BaseException as err:  # noqa: BLE001
        return repr(err)
    await r.cycle(30)
    first = (r.c.mode, r.c._mode, [e for e, v in values(r).items() if v != before[e]])
    await r.cycle(120); await r.cycle(30)
    return first, (r.c.mode, r.c._mode)


def crash():
    """Home Assistant stops in the middle of the press (the mode chosen was economy)."""
    for shape, at in (("chosen", "before the record"), ("chosen", "before the hand-back"), ("chosen", "after all"), ("refused", "between the two records")):
        print(f"{shape:8} stop {at:24}: half an hour after the start (in force, chosen, entities held) and after the time chosen: {asyncio.run(_crash(shape, at))}", flush=True)


async def _down(minutes):
    r, before = await booted("economy")
    await r.ents["switch.pause"].async_turn_on(); await r.drain(); await r.settle()
    await r.restart(minutes=minutes)
    now = (r.c.mode, r.ents["switch.pause"].is_on)
    w = writes(r)
    await r.cycle(30)
    return now, w, (r.c.mode, r.c.data["mode"], r.ents["switch.pause"].is_on), [x for x in writes(r) if "turn_off" in x], r.errors[:1]


def restart():
    """A stop of Home Assistant in a two-hour pause, of thirty minutes and of three hours."""
    for m in (30, 180):
        print(f"down for {m} min: at the start {asyncio.run(_down(m))}", flush=True)


async def _cold(name, room, cfg, drop, t_out, extra=None, press_at="21.6"):
    fresh(); DUE.clear()
    r = Rig(cfg, drop=drop, t_out=t_out, price=lambda t: 3.0 if t.hour % 2 else 0.3)
    r.vals["sensor.indoor"] = (press_at, "°C")
    for e, v in (extra or {}).items():
        r.vals[e] = ("21.0", "°C")
    await r.start(); await r.cycle(30)
    line = round(max(15.0, r.c.comfort_floors_c(r.now)[0] - 1.5) + 0.3, 2)
    try:
        await r.ents["switch.pause"].async_turn_on()
    except Exception as err:  # noqa: BLE001
        return line, f"refused: {type(err).__name__} {getattr(err, 'translation_key', '')}", r.c.mode, notice(r)
    await r.drain(); await r.settle()
    r.vals["sensor.indoor"] = (room, "°C") if room is not None else ("unavailable", "°C")
    for e, v in (extra or {}).items():
        r.vals[e] = (v, "°C")
    await r.cycle(30)
    return line, "stands" if pause.wish_of(r.c) else "ended", r.c.mode, notice(r)


def cold():
    """What ends a pause early: half an hour into it, by house and by what the thermometers read."""
    two = {"two_zone_enabled": True, "lower_floor_temp_entity": "sensor.lower"}
    rows = [
        ("room well over the line, -3 out", "19.5", {}, (), -3.0, None, "21.6"),
        ("room at the line", "18.7", {}, (), -3.0, None, "21.6"),
        ("room under the line", "16.0", {}, (), -3.0, None, "21.6"),
        ("room over the line, -25 out", "19.5", {}, (), -25.0, None, "21.6"),
        ("room over the line, -25 out, frost hold on", "19.5", {"frost_hold": True}, (), -25.0, None, "21.6"),
        ("no room sensor, -25 out", "10.0", {}, ("indoor_temp_entity",), -25.0, None, "21.6"),
        ("room sensor falls silent, -25 out", None, {}, (), -25.0, None, "21.6"),
        ("lower floor at the line, its own sensor", "21.0", two, (), -3.0, {"sensor.lower": "18.0"}, "21.6"),
        ("lower floor over the line", "21.0", two, (), -3.0, {"sensor.lower": "20.5"}, "21.6"),
        ("pressed with the room at the line", "18.7", {}, (), -3.0, None, "18.6"),
    ]
    for row in rows:
        try:
            line, what, mode, told = asyncio.run(_cold(*row))
        except Exception as err:  # noqa: BLE001
            line, what, mode, told = None, repr(err)[:160], None, None
        print(f"{row[0]:44} line {line}: {what}; mode {mode}; notice {told}", flush=True)


async def _prices(length):
    r, before = await booted("auto")
    await r.ents["datetime.pause_until"].async_set_value(r.now + timedelta(minutes=length)); await r.drain(); await r.settle()
    real = r.c._fetch_tibber_prices

    async def none():
        raise UpdateFailed("no published price covers now")
    r.c._fetch_tibber_prices = none
    t0 = r.now
    await minute(r, length + 1, regular=lambda now: (now - t0).total_seconds() % 1800 < 1)
    mid = (r.c.mode, r.ents["switch.pause"].is_on, writes(r))
    r.vals["sensor.indoor"] = ("21.0", "°C")
    r.c._fetch_tibber_prices = real
    await r.cycle(30)
    return mid, (r.c.mode, r.c.data["mode"], r.c.last_update_success)


def prices():
    """No price covers now from the press on: does the pause still end at its time?"""
    for length in (45, 120):
        print(f"pause of {length} min in a price outage: a minute past its end {asyncio.run(_prices(length))}", flush=True)


async def _economy(mode, room):
    r, _ = await booted(mode)
    r.vals["sensor.indoor"] = (room, "°C"); await r.cycle(30)
    line = round(max(15.0, r.c.comfort_floors_c(r.now)[0] - 1.5) + 0.3, 2)
    try:
        await r.ents["switch.pause"].async_turn_on()
    except Exception as err:  # noqa: BLE001
        return line, "refused", getattr(err, "translation_key", repr(err))
    await r.drain(); await r.settle(); await r.cycle(30)
    return line, "stands" if pause.wish_of(r.c) else "ended", r.c.mode


def economy():
    """The line is the chosen mode's own: a house in economy planned to 18.5 degrees can be paused at 18.6."""
    for mode, room in (("auto", "18.6"), ("economy", "18.6"), ("economy", "17.2")):
        print(f"{mode:8} room {room}: {asyncio.run(_economy(mode, room))}", flush=True)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        t = time.time()
        print(f"## {name}", flush=True)
        globals()[name]()
        print(f"({time.time() - t:.0f} s)", flush=True)
