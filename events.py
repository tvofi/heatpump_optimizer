"""What a person sees and what the plan does, event by event, on a real entry set up as Home Assistant does.

Stands on the finder's rig (dev/audit/rounds/round13/D17/s3/rig.py, commit 45451cf66e4). Each row:
  event | the thermostat's target | asked, until, waits for, calculating, reached at, cost | the plan's room at
  15:00, 21:00 and 03:00 | options written | what the store keeps of the wish
Run from the tree: PYTHONPATH=tests:tests/hastub:dev/audit/rounds/round13/D17/s3 python3 events.py [name ...]
On a tree without the prototype the same calls run where they exist; that is today's column.
"""
import asyncio, json, os, sys
from datetime import datetime, timedelta, timezone
sys.path[:0] = ["tests", "custom_components", "tests/hastub", "dev/audit/rounds/round13/D17/s3"]
from rig import Rig, T0, fresh, dt_util, storage
from heatpump_optimizer import coordinator as cm
try:
    from heatpump_optimizer import thermostat, wishes
except ImportError:
    thermostat = None
from homeassistant.helpers.update_coordinator import CoordinatorEntity
if not hasattr(CoordinatorEntity, "_handle_coordinator_update"):  # Home Assistant's has it; the suite's stand-in does not
    CoordinatorEntity._handle_coordinator_update = lambda self: None
BASE = {"comfort_temp_day": 21.0, "comfort_temp_night": 19.5, "target_temperature": 21.0, "min_temperature": 18.0, "max_temperature": 25.0}
NEW = thermostat is not None
view_ = lambda c, *a: thermostat.view(c, *a)
turn_ = lambda c, *a, **k: thermostat.turn(c, *a, **k)
press_ = lambda c, w, z="house": thermostat.press(c, w, z)


def cfg(c):
    return getattr(c, "_ctx", c)._opt_config


def room(r, hour):
    """The plan's room at the next ``hour`` o'clock, °C."""
    res = r.c._optimization_result
    if res is None or not res.timestamps:
        return float("nan")
    at = r.now.replace(hour=hour, minute=0, second=0, microsecond=0)
    at += timedelta(days=1) if at <= r.now else timedelta()
    k = min(range(len(res.timestamps)), key=lambda i: abs((res.timestamps[i] - at).total_seconds()))
    return res.room_temp_trajectory[k]


def line(r, what):
    e = r.ents["climate.climate"]
    e._handle_coordinator_update()
    a = view_(r.c) if NEW else {}
    hm = lambda s: "-" if not s else datetime.fromisoformat(s).strftime("%a %H:%M")
    say = (f"{a['asked_temperature']:g} {a['asked_of']} until {hm(a['asked_until'])}"
           + (f", waits for {a['asked_waits_for']}" if a["asked_waits_for"] else "") + (", calculating" if a["asked_calculating"] else "")
           + (f", there {hm(a['asked_reached_at'])}{' LATE' if a.get('asked_late') else ''}" if "asked_reached_at" in a else "" if a["asked_calculating"] or a["asked_waits_for"] else ", no plan")
           + (f", costs {a['asked_cost']:.1f}" if a.get("asked_cost") is not None else "")) if a else "-"
    kept = next(({k2: v2 for k2, v2 in (json.loads(d) if isinstance(d, str) else d).items() if k2 in ("wishes", "feel_days")} for k, d in storage._DISK.items() if "boost" in k), None)
    print(f"  {r.now:%a %H:%M} | {what} | shows {e.native_target_temperature:g} | {say} | plan 15h {room(r, 15):.1f} 21h {room(r, 21):.1f} 03h {room(r, 3):.1f}"
          f" | target option {r.cfg().get('target_temperature')} | store {kept}", flush=True)


async def start(t0=T0, **extra):
    fresh()
    r = Rig({**BASE, **extra}, t0=t0)
    await r.start()
    line(r, "set up")
    return r


async def turn(r, v, why="turned to"):
    try:
        await r.ents["climate.climate"].async_set_temperature(temperature=v)
    except Exception as err:  # noqa: BLE001
        line(r, f"{why} {v}: {type(err).__name__} {getattr(err, 'translation_key', '')} {err}")
        return
    line(r, f"{why} {v}, at once")
    if not NEW:
        await r.reload()
    await r.settle()
    line(r, "after the solve")


async def until(r, v, hour, zone="house"):
    end = r.now.replace(hour=hour, minute=0)
    end += timedelta(days=1) if end <= r.now else timedelta()
    await turn_(r.c, v, zone, until=end.isoformat())
    line(r, f"card: {v} until {hour}:00, at once")
    await r.settle()
    line(r, "after the solve")


async def app():
    """A turn in the app, which can name no end: the rest of the day, and the next night is the schedule's; then one kept by Always."""
    r = await start()
    await turn(r, 23.0)
    await r.cycle(60 * 11)
    line(r, "the same night")
    await turn(r, 20.0, "that night")
    await r.call("set_room_temperature", {"until": "always"})
    await r.settle()
    line(r, "Always, on the card")
    await turn(r, 19.5, "turned back to the schedule's own")


async def tonight():
    """An end from the card, over a restart and past it."""
    r = await start()
    await until(r, 23.0, 22)
    await r.restart(1)
    line(r, "restarted after a minute")
    r.now = r.now.replace(hour=22, minute=1); r.touch()
    await r.cycle(1)
    line(r, "past the end")
    r = await start()
    await until(r, 23.0, 22)
    await r.restart(60 * 11)
    line(r, "restarted after the end")


async def two():
    """Two people within a minute, in the same and in the other direction."""
    r = await start()
    await r.ents["climate.climate"].async_set_temperature(temperature=23.0)
    r.now += timedelta(seconds=30); r.touch()
    await turn(r, 20.0, "another person")
    r = await start()
    await until(r, 23.0, 22)
    await turn(r, 23.0, "the same again, in the app")


async def away():
    """Away on, a turn, and the return."""
    r = await start()
    await r.call("set_away", {"active": True, "return_time": (r.now + timedelta(days=1)).isoformat()})
    await r.settle()
    line(r, "away until tomorrow noon")
    await turn(r, 23.0)
    await r.cycle(60 * 24 + 15)
    line(r, "home again")


async def boosted():
    """In a boost, then a block, then off."""
    for name, data in (("boost", {"channel": "space", "duration": 120}), ("block", {"channel": "all", "duration": 120, "block": True})):
        r = await start()
        await r.call("set_boost", data)
        await r.settle()
        line(r, f"{name} of two hours")
        await turn(r, 23.0)
        await r.cycle(60 * 3)
        line(r, "three hours on")
    r = await start()
    await r.ents["climate.climate"].async_set_hvac_mode("off")
    await r.settle()
    await turn(r, 23.0, "off, and turned to")
    await r.ents["climate.climate"].async_set_hvac_mode("auto")
    await r.settle()
    line(r, "on again")


async def outside():
    """Out of range, not a number, and a thermostat in Fahrenheit: 70 F is 21.1 C, 73 F is 22.8 C."""
    r = await start()
    for v in (35.0, 12.0, float("nan")):
        await turn(r, v)
    await turn(r, (70 - 32) / 1.8)
    await turn(r, (73 - 32) / 1.8)


async def mirror():
    """A wall thermostat of whole degrees repeats each change it sees, over two nights; the plan's cost beside it without one."""
    for there in (False, True):
        r = await start(T0.replace(hour=21, minute=52))
        last, e, held, steps = 21.0, r.ents["climate.climate"], 0, 0
        for _ in range(2 * 24 * 2):
            await r.cycle(30)
            e = r.ents["climate.climate"]
            seen = e.native_target_temperature
            if there and seen != last:  # it answers a change, once, in its own whole degrees
                await e.async_set_temperature(temperature=float(int(seen + 0.5)))
                last = e.native_target_temperature
            held += bool(cfg(r.c).asked); steps += 1
            if r.now.hour in (22, 7) and r.now.minute < 30:
                await r.settle()
                line(r, f"{'mirrored' if there else 'no mirror'}, plan's cost {r.c._optimization_result.predicted_cost:.1f}")
        print(f"    {'mirrored' if there else 'no mirror'}: a wish in force in {held} of {steps} half hours")


async def turns():
    """No turn is lost: 22 twenty seconds after 21.5 from the button and from the action; 20 and 19 forty seconds after a start at night."""
    for how in ("button", "action"):
        r = await start(T0.replace(hour=14), **({"comfort_temp_day": 20.5} if how == "button" else {}))
        if how == "button":
            r.vals["sensor.indoor"] = ("20.4", "°C"); r.touch()
            await press_(r.c, True)
        else:
            await r.call("set_room_temperature", {"temperature": 21.5})
        line(r, f"21.5 or so, by the {how}")
        r.now += timedelta(seconds=20); r.touch()
        await turn(r, 22.0, "twenty seconds later, dialled")
    for v in (20.0, 19.0):
        r = await start(T0.replace(hour=23))
        r.now += timedelta(seconds=40); r.touch()
        await turn(r, v, "forty seconds after the start, dialled")


async def refused():
    """A refused call leaves every wish as it was; an end for a room that only follows the house is refused in words."""
    r = await start()
    await r.call("set_room_temperature", {"temperature": 22.5, "until": "tonight"})
    for service, data in (("apply_schedule", {"comfort_temp_day": 18.5}), ("set_room_temperature", {"until": "always"}), ("set_room_temperature", {"active": False}),
                          ("set_room_temperature", {"until": "always"})):
        try:
            await r.call(service, data)
            line(r, f"{service} {data}")
        except Exception as err:  # noqa: BLE001
            line(r, f"{service} {data}: {type(err).__name__} {getattr(err, 'translation_key', '')} {err}")


async def update():
    """A home that set the thermostat to 24 before the update: options and store of v12.0.0."""
    r = await start(target_temperature=24.0)
    await r.ents["climate.climate"].async_set_preset_mode("comfort")
    await r.settle()
    line(r, "comfort mode")
    act = r.c._current_action
    print("    comfort mode's set-point", act.get("setpoint"))
    await turn(r, 22.0)
    print("    comfort mode's set-point", r.c._current_action.get("setpoint"))


async def schedule():
    """The action apply_schedule: a lone target, and the day's comfort after it."""
    r = await start()
    await r.call("apply_schedule", {"target_temperature": 22.5})
    if not NEW:
        await r.reload()
    await r.settle()
    line(r, "apply_schedule target alone")
    await r.call("apply_schedule", {"target_temperature": 22.0, "comfort_temp_day": 22.0})
    await r.reload()
    await r.settle()
    line(r, "apply_schedule with the day's comfort")


async def cut():
    """The solve is cut short, and then fails."""
    r = await start()
    from heatpump_optimizer import optimizer as O
    full = O.HeatPumpOptimizer.optimize

    def short(self, *, inputs):
        from dataclasses import replace
        return full(self, inputs=replace(inputs, limits=replace(inputs.limits, work_budget=20)))
    O.HeatPumpOptimizer.optimize = short
    try:
        await turn(r, 23.0, "a solve cut at 20 units of work, turned to")
    finally:
        O.HeatPumpOptimizer.optimize = full

    def broken(self, *, inputs):
        raise ValueError("no plan")
    r = await start()
    O.HeatPumpOptimizer.optimize = broken
    try:
        await turn(r, 23.0, "no solve at all, turned to")
    finally:
        O.HeatPumpOptimizer.optimize = full
    await r.settle()
    line(r, "the next solve")


async def press():
    """The buttons too cold and too warm: twice, then another person the other way; and late at night."""
    r = await start()
    for warmer, who in ((True, "too cold"), (True, "too cold again"), (False, "another person: too warm")):
        await press_(r.c, warmer)
        line(r, f"{who}, at once")
        r.now += timedelta(seconds=20); r.touch()
    await r.settle()
    line(r, "after the solve")
    r = await start(T0.replace(hour=23, minute=37))
    await press_(r.c, True)
    await r.settle()
    line(r, "too cold at 23:37, after the solve")


async def rule():
    """What a lasting setting would do instead of a wish that stays."""
    for name, extra in (("as it is", {}), ("day's comfort +1", {"comfort_temp_day": 22.0}), ("lowest temperature +1", {"min_temperature": 19.0})):
        r = await start(**extra)
        line(r, name)
    r = await start()
    await turn(r, 22.0, "always")


async def action():
    """The action set_room_temperature, by voice or an automation: ends by name and by time, back, and what is refused; then the button."""
    r = await start()
    for data in ({"temperature": 23.0, "until": "tonight"}, {"temperature": 22.0, "until": "tomorrow_morning"}, {"temperature": 22.0, "until": "2026-01-01 08:00"},
                 {"temperature": 22.0, "until": "soon"}, {"temperature": 22.0, "zone": "attic"}, {"temperature": 30.0}, {}, {"active": False}):
        try:
            await r.call("set_room_temperature", data)
        except Exception as err:  # noqa: BLE001
            line(r, f"{data}: {type(err).__name__} {getattr(err, 'translation_key', '')} {err}")
            continue
        await r.settle()
        line(r, f"{data}, after the solve")
    await next(e for k, e in r.ents.items() if k.startswith("button") and "too_cold" in k).async_press()
    await r.settle()
    line(r, "the button too cold, after the solve")


async def habit():
    """Too cold at the same hour three days running; a restart in between, and what the card then offers."""
    r = await start()
    for day in range(3):
        if day:
            await r.cycle(60 * 24 - 10)
            await r.restart(1)
        await next(e for k, e in r.ents.items() if k.startswith("button") and "too_cold" in k).async_press()
        await r.settle()
        a = view_(r.c)
        print("   ", f"{r.now:%a %H:%M}", "offers to keep it:", a.get("asked_again"), "| ends", a.get("asked_ends"), "| options", r.cfg().get("target_temperature"), r.cfg().get("comfort_temp_day"))


async def learners():
    """What a turn up says to the learners: the floor the heat curve is judged by, and the evidence of the turn."""
    r = await start()
    from heatpump_optimizer import coordinator as cm
    ports = cm._learning_ports(r.c)
    seen = []
    keep = type(r.c._comfort_learner).record_override
    type(r.c._comfort_learner).record_override = lambda self, event: seen.append(event) or keep(self, event)
    try:
        print("    judged by", ports.comfort_floor_c(r.now), "planned at", cfg(r.c).get_temp_bounds(r.now.hour, r.now)[0])
        await r.ents["climate.climate"].async_set_temperature(temperature=23.0)
        print("    judged by", ports.comfort_floor_c(r.now), "planned at", cfg(r.c).get_temp_bounds(r.now.hour, r.now)[0])
        await r.ents["climate.climate"].async_set_temperature(temperature=24.0)
        print("    evidence", [repr(e)[:160] for e in seen])
    finally:
        type(r.c._comfort_learner).record_override = keep


async def window():
    """A window the house notices as open, its option on, and Economy: what a wish is held to then."""
    for name, extra, mode, tripped in (("closed", {}, None, False), ("open", {"open_window_relax_enabled": True}, None, True), ("economy", {}, "economy", False)):
        r = await start(**extra)
        r.c._learned.vent_cusum.tripped = tripped
        if mode:
            await r.c.async_set_mode(mode)
        for wish in (None, 23.0):
            if wish:
                await r.ents["climate.climate"].async_set_temperature(temperature=wish)
            r.c._learned.vent_cusum.tripped = tripped
            r.touch()
            await r.settle()
            line(r, f"{name}, {wish or 'no wish'}")


async def down():
    """Half a degree down by day; the night, another end for it then, a restart; and too warm just before the night."""
    r = await start()
    r.now += timedelta(minutes=2); r.touch()
    await turn(r, 20.5)
    await r.cycle(60 * 11)
    line(r, "that night")
    await r.call("set_room_temperature", {"temperature": 20.5, "until": "tomorrow_morning"})
    await r.settle()
    line(r, "the same figure until the morning")
    await r.restart(1)
    line(r, "restarted after a minute")
    r = await start(T0.replace(hour=21, minute=40))
    await press_(r.c, False)
    await r.settle()
    line(r, "too warm at 21:40, after the solve")


ALL = [turns, refused, down, press, habit, window, action, rule, learners, app, tonight, two, away, boosted, outside, mirror, update, schedule, cut]
if __name__ == "__main__":
    import logging
    logging.disable(logging.CRITICAL)
    pick = sys.argv[1:]
    for f in ALL:
        if pick and f.__name__ not in pick:
            continue
        fresh()
        print(f"{f.__name__}: {f.__doc__}", flush=True)
        try:
            asyncio.run(f())
        except Exception as err:  # noqa: BLE001
            import traceback
            print("  ERROR", repr(err)[:300], traceback.format_exc()[-700:], flush=True)
