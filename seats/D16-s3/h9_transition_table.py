"""D16.M5 evidence. Transition table of the holds that gate the power switch and the row without a log_held site: the
boost block, a boost, the early cut-off, the minimum run and pause. Per state: whether the hold held (held), and
one-minute passes until the switch follows the plan again with no person (released_after; -1 never within the budget).
Key: the switch's delivered state. No restart, option change or service call ends a hold; the block is pressed once.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux x86_64 4-vCPU cloud box. Run from the export root:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3/h9_transition_table.py [--perturb]
Expected: never_released=0, not_held=0; exact. --perturb: never_released>=1.
Hooks heatpump_optimizer.boost:BoostState.set, expire, hold_off; early_cutoff:on_room_event, allow_on; supply_hold:hold_supply.
Perturbation, in memory: a block never expires (BoostState.expire replaced by nothing)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from types import SimpleNamespace
from rig import *
from heatpump_optimizer import boost, coordinator as cm, early_cutoff

if "--perturb" in sys.argv:
    boost.BoostState.expire = lambda self, now: None
    boost.BoostState.block_active = lambda self, channel, now: channel in self.blocked


RUN, IDLE = "s" * 48, "-" * 48  # twelve hours, so no release below is the plan running out


def stamp(hass, before):
    """The device's own last_changed: the state machine stamps a change with the clock."""
    s = hass.states.get("switch.hp")
    if s.state != before:
        s.last_changed = s.last_updated = s.last_reported = dt_util.now()


async def step(c, hass, minute, on, duties):
    before = hass.states.get("switch.hp").state
    dt_util.freeze(T0 + timedelta(minutes=minute))
    held = boost.held_for(c)
    held.expire(dt_util.now())
    boost.hold_off(held, lambda ch, resume=False: boost.block_release_reason(c, ch, dt_util.now(), resume=resume), dt_util.now())
    await run_pass(c, duties, minute, on)
    P._r11ar_settle(hass)
    stamp(hass, before)
    return hass.states.get("switch.hp").state


async def ready(duties=RUN, on=True, **over):
    hass, entry = plant(None, **over)
    hass.states.get("sensor.dhw").state = "55.0"  # a warm tank: a cold one exempts the cut-off and lifts a block
    c = await start(hass, entry, duties, on, minute=0)
    s = hass.states.get("switch.hp")
    s.last_changed = s.last_updated = s.last_reported = T0 - timedelta(hours=2)
    return hass, c


async def until(c, hass, first, want, budget, duties=RUN, on=True, each=1):
    for i in range(budget):
        if await step(c, hass, first + i * each, on, duties) == want:
            return i * each
    return -1


async def block(channels, how, hours=2):
    hass, c = await ready(dhw_windows="06:00-22:00" if how == "tank" else "08:00-09:00")
    held, now = boost.held_for(c), T0 + timedelta(minutes=1)
    for ch in channels:
        held.set(ch, True, now, block=True, duration=timedelta(hours=hours))
    seen = [await step(c, hass, m, True, RUN) for m in range(1, 13)]
    if how == "held-off":  # a safety floor: the room at its floor takes the block off, then recovers
        hass.states.get("sensor.indoor").state = "5.0"
    if how == "tank":  # the tank falls to its minimum inside its window while the block stands
        hass.states.get("sensor.dhw").state = "40.0"
        cm._ctx_of(c)._current_state.dhw_temperature = 40.0
    if how == "cancel":
        for ch in channels:
            held.set(ch, False, T0 + timedelta(minutes=13), block=True)
    if how == "clock-back":  # the clock steps back a day: the block is held to its own length
        end = held.blocked[channels[0]]
        held.blocked = {ch: end + timedelta(days=1) for ch in channels}
    full = len(channels) == 2
    return ("off" in seen) if full else ("off" not in seen), await until(c, hass, 13, "on", 300)


async def boosted(channel):
    """A boost holds the supply on over an idle plan; its end lets the plan's OFF through."""
    hass, c = await ready(IDLE, False)
    boost.held_for(c).set(channel, True, T0 + timedelta(minutes=1), duration=timedelta(hours=1))
    seen = [await step(c, hass, m, False, IDLE) for m in range(1, 13)]
    return "on" in seen, await until(c, hass, 13, "off", 120, IDLE, False)


async def cut():
    """The early cut-off switches a warm house off; the next cycle past the minimum stop switches it on."""
    hass, c = await ready()
    await step(c, hass, 1, True, RUN)
    held = early_cutoff.state_for(c)
    before = hass.states.get("switch.hp").state
    dt_util.freeze(T0 + timedelta(minutes=2))
    spawned = []
    wiring = early_cutoff.replace(held.wiring, spawn=lambda coro, **k: spawned.append(coro)) if hasattr(early_cutoff, "replace") \
        else early_cutoff.CutoffInputs(held.wiring.inputs, held.wiring.boosts, held.wiring.entry, lambda coro, **k: spawned.append(coro))
    early_cutoff.on_room_event(held, wiring, SimpleNamespace(data={"new_state": FakeState("29.0", unit="°C")}))
    for coro in spawned:
        await coro
    P._r11ar_settle(hass)
    stamp(hass, before)
    cut_now = hass.states.get("switch.hp").state == "off"
    if not cut_now:
        print("   early cut-off refused:", held.last_held)
    return cut_now, await until(c, hass, 3, "on", 60)


async def minimum(kind):
    """A young run (pause) holds the plan's OFF (ON) back until its minimum has passed."""
    run_ = kind == "run"
    hass, c = await ready(RUN if run_ else IDLE, run_)
    hass.states.get("switch.hp").last_changed = T0
    want, plan = ("off", IDLE) if run_ else ("on", RUN)
    first = await step(c, hass, 1, not run_, plan)
    return first != want, await until(c, hass, 2, want, 40, plan, not run_)


CASES = {"full block, expiry": (block, ("dhw", "space"), "expiry"), "full block, cancel": (block, ("dhw", "space"), "cancel"),
         "full block, room at its floor": (block, ("dhw", "space"), "held-off"),
         "full block, tank cold in its window": (block, ("dhw", "space"), "tank"),
         "full block, clock a day back": (block, ("dhw", "space"), "clock-back"),
         "house block alone": (block, ("space",), "expiry"), "tank block alone": (block, ("dhw",), "expiry"),
         "house boost over an idle step": (boosted, "space"), "tank boost over an idle step": (boosted, "dhw"),
         "early cut-off": (cut,), "minimum run": (minimum, "run"), "minimum pause": (minimum, "pause")}

if __name__ == "__main__":
    t = clocks()
    got = {}
    for name, (fn, *args) in CASES.items():
        got[name] = held, after = run(fn(*args))
        print(f"   {name}: held {held}, released after {after} min")
    print(f"RESULT holds={len(got)} holds")
    print(f"RESULT not_held={sum(not h for h, _a in got.values())} holds")
    print(f"RESULT never_released={sum(a < 0 for _h, a in got.values())} holds")
    print(f"RESULT slowest_release={max(a for _h, a in got.values())} minutes")
    tail(t)
