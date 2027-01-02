"""A power switch that turns itself on again, under the real cycle, minute tick, arbiter pass and hold ledger.

Run in a worktree: PYTHONPATH=tests:tests/hastub python <this file> [part ...]
The relay is the only thing simulated: an off starts its timer, each off starts it again, at the end it comes on.
"""
from __future__ import annotations

import asyncio
import contextlib
import hashlib
import inspect
import itertools
import json
import logging
import sys
import time
from datetime import timedelta
from types import SimpleNamespace

from harness import FakeEntry, FakeState
import plants as P
from homeassistant.core import Context
from homeassistant.util import dt as D
from heatpump_optimizer import off_restore as OR, pump_arbiter as PA
from heatpump_optimizer.const import MODE_AUTO, MODE_OFF

try:
    from heatpump_optimizer import power_switch as TO
except ImportError:
    TO = None  # the base: the option is unknown there

logging.disable(logging.CRITICAL)
SW, T0, IDS = "switch.hp", P._R11AR_T0, itertools.count()
MIN = timedelta(minutes=1)
OPT = "heat_pump_switch_return_minutes"
#: One day from 06:00, an hour a letter: 11 h of pause in three, the last of them after hot water.
DAY = "----" "sss" "---" "d" "----" "s" "d" "sssssss"
ALL = ("heat_pump_mode_entity", "dhw_setpoint_entity", "space_setpoint_entity", "compressor_freq_entity", "freq_control_mode",
       "mixing_valve_mode", "mixing_valve_write_entity", "vvc_pump_entity", "heat_curve_displace_entity",
       "ecl110_displace_set_topic", "ecl110_command_topic", "dhw_disinfection_switch_entity", "dhw_disinfection_mode")
DROPS = {
    "switch only": ALL, "mode and water": ALL[3:], "mode only": ALL[1:],
    "curve only": tuple(k for k in ALL if "curve" not in k and "ecl110" not in k) + ("heat_pump_switch_entity",),
    "no switch": ("heat_pump_switch_entity",), "no room sensor": ("indoor_temp_entity",),
}


def house(kind="mixed", **more):
    """The config of one kind of house."""
    cfg = {**P._r11ar_config(), "dhw_enabled": True, "dhw_temp_entity": "sensor.dhw"}
    for key in DROPS.get(kind, ()):
        cfg.pop(key, None)
    if kind in ("switch only", "curve only"):
        cfg["pump_duty_mode"] = "observe"
    if kind == "no hot water":
        cfg["dhw_enabled"] = False
        cfg.pop("dhw_temp_entity")
    if kind == "zones":
        cfg.update(building_type="two_zone")
    if kind == "valve fixed":
        cfg["mixing_valve_mode"] = "manual"
    if kind == "space pump":
        cfg["space_circulation_pump_entity"] = "switch.cp"
    if kind == "helper":
        cfg["heat_pump_switch_entity"] = "input_boolean.hp"
    return {k: v for k, v in {**cfg, **more}.items() if v is not None}


class World:
    """One house, its relay and its Home Assistant, a minute at a time."""

    def __init__(self, cfg, days=1, timer=None, cycle=30, plan=None, carried=False, proof=None, entry_id=None, report=0, lag=0, quirk=False):
        self.timer, self.cycle, self.carried, self.proof, self.report = timer, cycle, carried, proof, report
        self.hass = P._r11ar_hass()
        self.hass.states.set("sensor.dhw", FakeState("44.0", unit="°C"))
        self.sw = cfg.get("heat_pump_switch_entity")
        if cfg.get("space_circulation_pump_entity"):
            self.hass.states.set("switch.cp", FakeState("on", last_updated=T0 - timedelta(hours=5)))
        if self.sw:
            self.hass.states.set(self.sw, FakeState("on", last_updated=T0 - timedelta(hours=5)))
        self.real, self.real_on, self.ends, self.tell = self.hass.services.async_call, True, None, None
        self.hass.services.async_call = self._device
        self.hass.async_create_task = lambda coro, name=None, eager_start=True: asyncio.ensure_future(coro)
        self.entry = FakeEntry(data=cfg, entry_id=entry_id or f"safe_stop_{next(IDS)}")
        self.plan = P._r11ar_plan("".join(c * 4 for c in (plan or DAY)) * days)
        self.calls, self.trace, self.now, self.m = [], [], T0, 0
        self.net, self.lost = True, False  # the network to the relay; an order answered that never arrives
        self.lag, self.quirk, self.wake = lag, quirk, None  # the reading follows the order late; a pump that is off reads 25
        self.water = 45.0 if not cfg.get("space_setpoint_entity") else float(self.hass.states.get("number.water_set").state)
        self.c = None

    async def up(self):
        """The coordinator, and the ledger's own setup: its store and its watcher."""
        D.freeze(self.now)
        self.c = P._r11ar_coord(self.hass, self.entry)
        self.c._mode, self.c._optimization_result = MODE_AUTO, self.plan
        await OR.async_setup(self.hass, self.entry, self.c._config)
        if self.proof and TO:
            (await OR.async_consumer_state(self.hass, self.entry, TO.SUPPLY))["timer"] = {
                "entity": self.sw, "minutes": float(self.proof), "at": (T0 - timedelta(days=1)).isoformat(), "came": True}
        return self

    async def _device(self, domain, service, data=None, **kw):
        ent = (data or {}).get("entity_id")
        if ent and ent == self.sw and not self.net:
            raise RuntimeError("no route to the relay")
        out = await self.real(domain, service, data, **kw)
        self.calls.append((self.m, P._r11ar_key(data), service, {k: v for k, v in (data or {}).items() if k != "entity_id"}))
        if ent and ent == self.sw:
            if not self.lost:
                self.order(service == "turn_on", timed=True)
                await self.show() if not self.lag else asyncio.ensure_future(self._late())
            return out
        key = P._r11ar_key(data)
        if key and self.hass.states.get(key) is not None:
            value = {"select_option": "option", "set_value": "value", "set_temperature": "temperature", "publish": "payload"}.get(service)
            new = data.get(value) if value else {"turn_on": "on", "turn_off": "off"}.get(service)
            if new is not None:
                if service == "publish" and str(new).startswith("{"):
                    new = json.loads(new)["command"]["displace"]
                if key == "number.water_set":
                    self.water = float(new)
                await self.put(key, str(int(new)) if isinstance(new, float) and new.is_integer() else str(new))
        return out

    def order(self, on, timed):
        """What the relay does with an order; ``timed``: it came through the optimizer's own switch entity."""
        self.real_on, self.tell = on, None
        runs = self.timer and not on and (timed or not self.carried)
        self.ends = self.now + timedelta(minutes=self.timer) if runs else None

    async def put(self, ent, value, user=None):
        old = self.hass.states.get(ent)
        same = old is not None and old.state == value
        new = FakeState(value, last_updated=self.now, attributes=dict(getattr(old, "attributes", {}) or {}))
        new.last_changed = old.last_changed if same else self.now
        new.context = Context(user_id=user) if user else Context()
        self.hass.states.set(ent, new)
        if same:
            return
        for ids, action in list(getattr(self.hass, "state_listeners", [])):
            if ent in ids:
                out = action(SimpleNamespace(data={"entity_id": ent, "old_state": old, "new_state": new}))
                if inspect.isawaitable(out):
                    await out
        for _ in range(4):
            await asyncio.sleep(0)

    async def _late(self):
        for _ in range(self.lag):
            await asyncio.sleep(0)
        await self.show()

    async def show(self, user=None):
        """Home Assistant reads the relay."""
        if not self.sw:
            return
        await self.put(self.sw, ("on" if self.real_on else "off") if self.net else "unavailable", user)
        if self.quirk and self.net:
            self.wake = self.now + 2 * MIN if self.real_on else None
            if not self.real_on:
                await self.put("number.water_set", "25")

    async def person(self, on):
        """A signed-in person's order on the relay itself."""
        self.order(on, timed=False)
        await self.show(user="someone")

    async def minute(self, alive=True, cycles=True):
        D.freeze(self.now)
        if self.ends is not None and self.now >= self.ends:
            self.real_on, self.ends, self.tell = True, None, self.now + timedelta(minutes=self.report)
        if self.tell is not None and self.now >= self.tell and self.net and alive:
            self.tell = None
            await self.show()
        if self.wake is not None and self.now >= self.wake and alive:
            self.wake = None
            await self.put("number.water_set", f"{self.water:g}")
        if alive:
            held = PA.state_for(self.c)
            if cycles and self.m % self.cycle == 0:
                self.c._last_optimization = self.now
                self.c._cut_action()
                await self.c._apply_action()
                async with held.tail_lock:
                    await held.run_tail(self.c._async_step_tail)
            elif held.wiring is not None:
                await PA.supply_tick(held, held.wiring)
            await PA.apply(self.c)
            for _ in range(4 + self.lag):
                await asyncio.sleep(0)
        self.trace.append((self.real_on, self._heats(), self.wanted()))
        self.m, self.now = self.m + 1, self.now + MIN

    def wanted(self):
        i = self.m // 15
        return None if i >= len(self.plan.timestamps) else self.plan.power_schedule[i] + self.plan.dhw_power_schedule[i] > 0

    def _heats(self):
        """Whether the pump, powered, would heat the rooms on the mode and the water set-point as they stand."""
        cfg, get = self.entry.data, self.hass.states.get
        mode = get("select.pump_mode").state if cfg.get("heat_pump_mode_entity") else "Heating"
        return "Heating" in mode and self.water >= 30.0

    async def run(self, minutes, **kw):
        for _ in range(minutes):
            await self.minute(**kw)
        return self

    def n(self, service):
        return sum(1 for _m, key, s, _d in self.calls if key == self.sw and s == service)


def starts_of(on):
    return sum(1 for a, b in zip(on, on[1:]) if b and not a)


def figures(w, days):
    """Orders and starts a day, and the pause minutes the pump stood on."""
    on, want = [t[0] for t in w.trace], [t[2] for t in w.trace]
    runs = [len(list(g)) for v, g in itertools.groupby(on) if v]
    rests = [len(list(g)) for v, g in itertools.groupby(on) if not v]
    return {"off": round(w.n("turn_off") / days, 1), "on": round(w.n("turn_on") / days, 1), "starts": round(starts_of(on) / days, 2),
            "on in pauses, min": round(sum(1 for a, b in zip(on, want) if a and not b) / days, 1),
            "shortest run": min(runs[1:-1] or runs), "shortest rest": min(rests[1:-1] or rests or [0])}


async def steady(kind="switch only", days=2, option=None, **kw):
    w = await World(house(kind, **{OPT: option, "optimization_interval": kw.get("cycle", 30)}), days=days, **kw).up()
    await w.run(days * 1440)
    return figures(w, days)


def go(coro):
    try:
        return asyncio.run(coro)
    finally:
        D.freeze(None)


@contextlib.contextmanager
def without(name):
    """The spike less one rule (the ablations)."""
    if name is None:
        yield
        return
    kept = TO.MARGIN, TO.LATE, TO.off_again, dict(OR.HOLDS), OR.LENT, TO.going_off
    if name == "the margin":
        TO.MARGIN = TO.LATE = timedelta(0)
    elif name == "the third":  # an order every minute
        TO.off_again = lambda entry, config, now: TO.limit(config) is None or OR.armed(entry, TO.SUPPLY)
    elif name == "the give-back":
        for key, kind in kept[3].items():
            OR.HOLDS[key] = OR.Kind(kind.name, kind.exits - {OR.TIMED})
    elif name == "the kept hold":
        OR.LENT = frozenset()
    elif name == "just sent is off":
        TO.going_off = lambda entry, now: False
    elif name == "ours only":
        TO.off_again = lambda entry, config, now: True
    try:
        yield
    finally:
        TO.MARGIN, TO.LATE, TO.off_again, OR.LENT, TO.going_off = *kept[:3], *kept[4:]
        OR.HOLDS.update(kept[3])


def part_smoke():
    for kind in ("switch only", "mixed"):
        t = time.process_time()
        print("one day,", kind, go(steady(kind, days=1)), round(time.process_time() - t, 1), "s")


def part_steady():
    print("\n## Steady days, a day's figures: the plan pauses 11 h in 3 pauses (switch only)")
    print("no timer, no option:", go(steady()))
    for n, cycle in ((30, 30), (60, 30), (120, 30), (240, 30), (60, 60), (120, 60), (60, 120), (120, 120)):
        print(f"timer {n} cycle {cycle}, option unset:", go(steady(timer=n, cycle=cycle)))
        if TO:
            print("    option, return seen:    ", go(steady(timer=n, cycle=cycle, option=n, proof=n)))
            print("    option, not seen before:", go(steady(timer=n, cycle=cycle, option=n)))
            with without("the third"):
                print("    option, every minute:   ", go(steady(timer=n, cycle=cycle, option=n, proof=n)))


async def crash_any_minute(kind, n=120, use=True):
    """Were Home Assistant to die in minute m: when does the relay come on, and does the pump then heat the rooms?"""
    w = await World(house(kind, **{OPT: n if use else None}), timer=n, proof=n).up()
    rows = []
    for _ in range(1440):
        await w.minute()
        on, heats, _want = w.trace[-1]
        rows.append((on, heats, None if on or w.ends is None else (w.ends - w.now).total_seconds() / 60))
    off, run = [r for r in rows if not r[0]], [r for r in rows if r[0]]
    return {"paused min": len(off), "of them back and heating": sum(1 for r in off if r[1] and r[2] is not None),
            "longest wait": round(max([r[2] for r in off if r[2] is not None] or [0])),
            "running min": len(run), "of them heating": sum(1 for r in run if r[1]),
            "writes": {k: sum(1 for c in w.calls if c[1] == k) for k in ("select.pump_mode", "number.water_set", "number.dhw_set")}}


def part_crash():
    print("\n## Home Assistant dies in any minute of the day, relay timer 120")
    for kind in ("switch only", "mode and water", "mixed", "mode only"):
        print(f"{kind} | option unset:", go(crash_any_minute(kind, use=False)))
        if TO:
            print(f"{kind} | option:", go(crash_any_minute(kind)))
            with without("the give-back"):
                print(f"{kind} | option, no give-back:", go(crash_any_minute(kind)))


async def lend(kind, n=120, days=3, **kw):
    """A pump that reads 25 while off: does the owner's set-point stay known, and how soon does the plan's come back?"""
    w = await World(house(kind, **{OPT: n}), days=days, timer=n, proof=n, quirk=True, **kw).up()
    before, waits, on_at = set(), [], None
    for _ in range(days * 1440):
        was = w.trace[-1][0] if w.trace else True
        sent = len(w.calls)
        await w.minute()
        if w.trace[-1][0] and not was:
            on_at = w.m
        if on_at is not None and any(c[1] == "number.water_set" and c[3]["value"] != 45 for c in w.calls[sent:]):
            waits.append(w.m - on_at)
            on_at = None
        hold = (await OR._armed_record(w.hass, w.entry)).armed.get("pump_arbiter_space")
        before.add(None if hold is None else hold.before)
    return {"value before, as held": sorted(map(str, before)), "min from switch-on to the plan's set-point": waits,
            "writes a day": {k: round(sum(1 for c in w.calls if c[1] == k) / days, 1) for k in ("select.pump_mode", "number.water_set", "number.dhw_set")},
            "off with room heat owed": sum(1 for t in w.trace if not t[0] and not t[1])}


def part_lend():
    print("\n## The values lent back before a timed off: a pump that reads 25 while off, three days")
    for kind in ("mode and water", "mixed"):
        print(f"{kind} | option unset:", go(lend(kind, n=None)))
        if TO:
            for drop in (None, "the kept hold", "the give-back"):
                with without(drop):
                    print(f"{kind} | option{'' if drop is None else ', less ' + drop}:", go(lend(kind)))
            for drop in (None, "just sent is off"):
                with without(drop):
                    print(f"{kind} | the switch's reading lags | option{'' if drop is None else ', less ' + drop}:", go(lend(kind, lag=60)))


async def one_crash(kind, at=90, n=120):
    """A real crash: nothing of Home Assistant runs after minute ``at`` of a pause that follows hot water."""
    w = await World(house(kind, **{OPT: n}), timer=n, proof=n, plan="sd" + "-" * 10).up()
    await w.run(120 + at)
    await w.run(n + 1, alive=False)
    return {"back after min": next((i for i, t in enumerate(w.trace[120 + at:]) if t[0]), None), "heats": w.trace[-1][1]}


def part_one():
    print("\n## One crash 90 minutes into a pause after hot water")
    for kind in ("switch only", "mode and water", "mixed"):
        print(kind, go(one_crash(kind)))


async def stall(gap, how, n=120, report=0):
    """Home Assistant lives, but for ``gap`` minutes from 06:30 no order arrives: the loop stalls, the net is down or orders are lost."""
    w = await World(house("switch only", **{OPT: n}), timer=n, proof=n, plan="-" * 10 + "s", report=report).up()
    await w.run(30)
    if how == "net":
        w.net = False
        await w.show()
    w.lost = how == "lost"
    await w.run(gap, alive=how != "stall")
    w.net, w.lost = True, False
    if not report:
        await w.show()
    await w.run(600 - 30 - gap)
    on = [t[0] for t in w.trace]
    return starts_of(on), min([len(list(g)) for v, g in itertools.groupby(on) if v] or [0]), sum(on)


def part_late():
    print("\n## Late orders while Home Assistant lives: a ten-hour pause, timer 120, cycle 30: (starts, shortest run, minutes on)")
    for how in ("stall", "net", "lost"):
        print(how, {gap: go(stall(gap, how)) for gap in (60, 90, 118, 125, 200)})
    print("the switch's reading is 3 min slow, the loop back after 80..110 min: gaps with a run under 10 min")
    for label, drop in [("option" if TO else "base", None)] + ([("option less the margin", "the margin")] if TO else []):
        with without(drop):
            got = {gap: go(stall(gap, "stall", report=3)) for gap in range(80, 111)}
        print("   ", label, [(gap, r) for gap, r in got.items() if r[0] and r[1] < 10] or "none", "| starts:", sum(r[0] for r in got.values()))


async def own_off(n=None):
    """A person turns the pump off at 12:45, a quarter before a planned pause; the relay's timer is carried by our orders alone."""
    w = await World(house("switch only", **{OPT: n}), timer=120, proof=120, carried=True).up()
    await w.run(6 * 60 + 45)
    await w.person(False)
    before = w.n("turn_off")
    await w.run(60)
    timer = w.ends is not None
    await w.run(180, alive=False)
    return {"off orders to it": w.n("turn_off") - before, "a timer on the person's off": timer, "on 3 h after a crash at 13:45": w.real_on}


def part_own_off():
    print("\n## A person's own off")
    print("option unset:", go(own_off()))
    if TO:
        print("option:", go(own_off(120)))


async def hung(n=120):
    """The solver hangs at 06:30 and no cycle runs again; the minute tick lives on."""
    w = await World(house("switch only", **{OPT: n}), timer=n, proof=n, plan="-" * 14).up()
    await w.run(30)
    await w.run(700, cycles=False)
    return {"pump back after min": next((i for i, t in enumerate(w.trace[30:]) if t[0]), None), "off orders": w.n("turn_off")}


def part_hung():
    print("\n## The solver hangs, the loop lives (timer 120):", go(hung()))


async def cut(n=30, cycle=120):
    """An early cut-off at 10:05 in a heating block: it stands until the next cycle at 12:00."""
    w = await World(house("switch only", **{OPT: n, "optimization_interval": cycle}), timer=n, proof=n, cycle=cycle).up()
    await w.run(4 * 60 + 5)
    from heatpump_optimizer import early_cutoff as EC
    EC.state_for(w.c).cut_at = D.as_utc(w.now)
    await PA.switch_supply(w.hass, w.entry, w.c.arbiter_inputs().config, SW, False, "early_cutoff")
    await w.run(115)
    return {"minutes off of 115": sum(1 for t in w.trace[-115:] if not t[0]), "on orders": sum(1 for m, k, s, _ in w.calls if s == "turn_on" and k == SW and m >= 245),
            "off orders": sum(1 for m, k, s, _ in w.calls if s == "turn_off" and k == SW and m >= 245)}


def part_cut():
    print("\n## An early cut-off held two hours, timer 30, cycle 120:", go(cut()))


async def restart(n, down):
    """A crash at the worst moment, just before the next order is due; ``down`` minutes later the first cycle runs again."""
    cfg = house("switch only", **{OPT: n})
    w = await World(cfg, timer=n, proof=n, plan="-" * 14, cycle=240, entry_id=f"restart_{n}_{down}_{next(IDS)}").up()
    await w.run(60)
    while w.ends is not None and (w.ends - w.now).total_seconds() / 60 > 3 * n / 4 + 1 and w.m < 240:
        await w.minute()
    await OR.async_save_state(w.hass, w.entry)
    left = None if w.ends is None else (w.ends - w.now).total_seconds() / 60
    await w.run(down, alive=False)
    w.entry = FakeEntry(data=cfg, entry_id=w.entry.entry_id)
    w.hass.state_listeners = []
    w.proof = None
    await w.up()
    kept = bool(TO and TO.came_back(w.entry, cfg, w.now))
    w.cycle = 1
    await w.minute()
    w.cycle = 30
    await w.run(60)
    return {"left at the crash": left, "starts": starts_of([t[0] for t in w.trace]), "proof kept": kept}


def part_restart():
    print("\n## A crash just before the next order, then a restart: what it costs")
    for n, downs in ((30, (15, 21, 26)), (60, (30, 44, 50)), (120, (60, 89, 95))):
        print(f"timer {n}:", {d: go(restart(n, d)) for d in downs})


HOUSES = ("mixed", "switch only", "mode and water", "mode only", "curve only", "no switch", "no room sensor", "no hot water",
          "zones", "valve fixed", "helper")


async def trail(kind, mode=MODE_AUTO, **kw):
    w = await World(house(kind, **kw), timer=120).up()
    if mode == MODE_OFF:
        await w.run(120)
        await OR.async_mode_change(w.hass, w.entry, w.c._config, MODE_AUTO, MODE_OFF)
        w.c._mode = MODE_OFF
    await w.run(1440 - w.m)
    states = [(e, w.hass.states.get(e).state) for e in sorted(w.hass.states.keys())]
    return len(w.calls), hashlib.sha256(repr((w.calls, states, [t[0] for t in w.trace])).encode()).hexdigest()[:12]


def part_null():
    print("\n## The null control: every call of a day, its value and its minute, the option unset")
    for kind in HOUSES:
        print(f"{kind:16}", go(trail(kind)))
    print(f"{'Off from 08:00':16}", go(trail("mixed", MODE_OFF)))
    print(f"{'helper, set':16}", go(trail("helper", **{OPT: 120})), "(the option on a helper does nothing)")


async def tank(kind, n=120, days=2):
    """The hot-water set-point a pump would find, were its switch to come on in a paused minute."""
    w = await World(house(kind, **{OPT: n}), days=days, timer=120, proof=n).up()
    seen = {}
    for _ in range(days * 1440):
        await w.minute()
        if not w.trace[-1][0]:
            value = w.hass.states.get("number.dhw_set").state
            seen[value] = seen.get(value, 0) + 1
    hold = (await OR._armed_record(w.hass, w.entry)).armed.get("pump_arbiter_dhw_setpoint")
    return {"everyday": None if hold is None else hold.before, "paused min at": seen,
            "writes a day": {k: sum(1 for c in w.calls if c[1] == k) / days for k in ("select.pump_mode", "number.water_set", "number.dhw_set")}}


async def left(kind, n=120, mild=None):
    """Every held device in the paused minutes of a day: what it stands on, the value before, for how many minutes."""
    w = await World(house(kind, **{OPT: n}), timer=120, proof=n).up()
    if mild is not None:
        w.c._weather_outdoor = lambda *a, **k: mild
    rows = {}
    for _ in range(1440):
        await w.minute()
        if w.trace[-1][0]:
            continue
        for key, hold in (await OR._armed_record(w.hass, w.entry)).armed.items():
            state = w.hass.states.get(hold.entity_id) or w.hass.states.get(f"mqtt:{hold.entity_id}")
            at = f"{getattr(state, 'state', None)} (before {hold.before})"
            rows.setdefault(key, {})[at] = rows.setdefault(key, {}).get(at, 0) + 1
    return rows


def part_left():
    print("\n## What each held device stands on in the 660 paused minutes")
    for label, n in (("option unset", None),) + ((("option", 120),) if TO else ()):
        for key, seen in sorted(go(left("space pump", n)).items()):
            print(f"{label:13} {key:28}", seen)


def part_tank():
    part_left()
    print("\n## The hot-water set-point in a pause, two days")
    for kind in ("mode and water", "mixed"):
        print(f"{kind} | option unset:", go(tank(kind, n=None)))
        if TO:
            print(f"{kind} | option:", go(tank(kind)))
            key = "pump_arbiter_dhw_setpoint"
            kept = OR.HOLDS[key]
            OR.HOLDS[key] = OR.Kind(kept.name, kept.exits - {OR.TIMED})
            try:
                print(f"{kind} | option, the tank not lent:", go(tank(kind)))
            finally:
                OR.HOLDS[key] = kept


def part_kinds():
    """The option set in every kind of house: what its relay does in a day, and what a crash leaves."""
    print("\n## Every kind of house with a 120 min relay: (off orders, starts) a day and paused minutes back to heat")
    for kind in HOUSES:
        row = []
        for n in (None, 120):
            w = go(_day(kind, n))
            off = [x for x in w.trace if not x[0]]
            row.append((w.n("turn_off"), starts_of([x[0] for x in w.trace]), f"{sum(1 for x in off if x[1])} of {len(off)}"))
        print(f"{kind:16} unset {row[0]}  set {row[1]}")


async def _day(kind, n):
    w = await World(house(kind, **{OPT: n}), timer=120, proof=n).up()
    await w.run(1440)
    return w


async def flip(lag, n=120):
    """07:15, between two cycles, the minute tick switches the pump on; the switch's reading comes ``lag`` loop turns late."""
    w = World(house("switch only", **{OPT: n}), timer=120, proof=n, lag=lag)
    w.plan = P._r11ar_plan("-" * 5 + "s" * 7 + "-" * 36)
    await w.up()
    await w.run(110)
    return {"orders from 07:10": [(m, s[5:]) for m, k, s, _ in w.calls if k == SW and 70 <= m < 110],
            "minutes on from 07:15 to 07:45": sum(1 for t in w.trace[75:105] if t[0])}


def part_flip():
    print("\n## The minute tick switches the pump on at 07:15 (minute 75)")
    for lag in (0, 60):
        print("the reading is", "late:" if lag else "at once:", go(flip(lag)))


PARTS = {k[5:]: v for k, v in list(globals().items()) if k.startswith("part_")}
if __name__ == "__main__":
    for part in sys.argv[1:] or [p for p in PARTS if p != "smoke"]:
        print(f"[{part}]", flush=True)
        PARTS[part]()
