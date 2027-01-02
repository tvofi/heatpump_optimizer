"""Three kinds no production code knows, each laid on the record as one row: a pause, a room's or the house's wish, hot water by a time.

Run from the root of a tree with the prototype and the finder's D17/s3 rig: PYTHONPATH=tests/hastub python3 spike/kinds.py [pause] [room] [hot] [ends] [away]
Added here: three rows of ``wishes.KINDS`` and each kind's reader (what it means for the plan, or what ends it early). No line of the
code that ends, times, stores or loads a wish is replaced. Off chosen by hand is the pause's control.
"""
import json
import sys
sys.path.insert(0, "dev/audit/rounds/round13/D17/s3")
from rig import *  # noqa: E402,F403
from homeassistant.helpers.update_coordinator import UpdateFailed  # noqa: E402
from heatpump_optimizer import boost, coordinator as cmod, off_restore, optimizer as opt, wishes as w  # noqa: E402

from dataclasses import replace as _r  # noqa: E402
from heatpump_optimizer import work  # noqa: E402


async def quick(_hass, optimizer, inputs, *_a, **_k):  # who writes when, not how good a plan is
    return opt.optimize_in_process(optimizer, _r(inputs, limits=_r(inputs.limits, work_budget=work.LEAST_UNITS / 4)))

cmod._await_optimize = quick
M, H = timedelta(minutes=1), timedelta(hours=1)
w.ON_PLAN = "plan"
w.KINDS["pause"] = w.Kind(w.ON_HOUSE, mode="off", waits=())
w.KINDS["room"] = w.Kind(w.ON_PLAN, endless=True, waits=(w.OFF, w.PAUSE, w.AWAY, w.BLOCK, w.BOOST), figures=("value",))
w.KINDS["hot_water_by"] = w.Kind(w.ON_PLAN, wakes=H, waits=(w.OFF, w.PAUSE, w.BLOCK), figures=("value",))
COORD, TOLD = [], []
# its reader of the record: a target's own wish, which is newer than the house's (``put``), else the house's
w.Wishes.asked = lambda self, kind, target: self.get(kind, target) or self.get(kind, w.HOUSE)

# the room wish's reader: the plan's target and floor, per step, while it lasts
_target, _bounds = opt.OptimizationConfig.get_comfort_temp, opt.OptimizationConfig.get_temp_bounds


def _asked(when):
    if not COORD or when is None:
        return None
    wish = w.book_of(COORD[-1]).asked("room", "zone:lower")
    if wish is None or wish.ended(when) or w.book_of(COORD[-1]).waits_for(wish, when, COORD[-1].standing()) is not None:
        return None
    return wish.value


def target(self, hour, when=None):
    base, asked = _target(self, hour, when), _asked(when)
    return base if asked is None else max(base, asked)


def bounds(self, hour, when=None, *a, **k):
    lo, hi = _bounds(self, hour, when, *a, **k)
    asked = _asked(when)
    return (lo if asked is None else min(hi, max(lo, asked - 0.5))), hi


opt.OptimizationConfig.get_comfort_temp, opt.OptimizationConfig.get_temp_bounds = target, bounds
# the cycle's start: a hot-water wish met ends early; one that ran out unmet is told
_begin = boost.begin_cycle


def begin(coord, now):
    held, tank = boost.held_for(coord), coord._ctx._current_state.dhw_temperature
    wish = held.book.get("hot_water_by", "dhw")
    if wish is not None and now >= wish.until - H and tank >= wish.value - 0.5:
        held.finish("hot_water_by", "dhw", now)
    over = _begin(coord, now)
    TOLD.extend((x.kind, x.value, tank) for x in over if x.kind in ("hot_water_by",))
    return over


boost.begin_cycle = begin
BORN = {}


def secs(d):
    return float(d.total_seconds() if hasattr(d, "total_seconds") else d)


async def step(r, minutes, cycle=30, each=None):
    for _ in range(minutes):
        for t in list(getattr(r.hass, "timers", [])):
            BORN.setdefault(id(t), (r.now, t))
        r.now += M
        r.touch()
        hit = False
        for t in list(getattr(r.hass, "timers", [])):
            born = BORN.setdefault(id(t), (r.now, t))[0]
            if getattr(t[1], "__name__", "") == "_due" and r.now >= born + timedelta(seconds=secs(t[0])):
                r.hass.timers.remove(t)
                t[1](r.now)
                hit = True
        if hit:
            await r.drain()
        r.k = getattr(r, "k", 0) + 1
        if not r.k % cycle:
            await r.c.async_refresh()
            await r.drain()
        if each:
            each(r)


async def up(**k):
    fresh()
    BORN.clear()
    TOLD.clear()
    r = Rig(drop=("heat_pump_power_entity",), price=lambda t: 1.0, **k)
    await r.start()
    COORD[:] = [r.c]
    await r.cycle(30, 2)
    r.k = 0
    r.writes()
    return r


def see(r):
    d = r.c.data or {}
    a = d.get("current_action") or {}
    return dict(chosen=r.c.mode, in_force=r.c.plan_mode, a=a.get("mode"), set=a.get("setpoint"), kw=round(a.get("power") or 0, 2), pump={k: v[0] for k, v in r.act.items()},
                holds=sorted(off_restore.diagnostics(r.entry).get("armed", [])))


async def ask(r, wish):
    """What every press of a kind does: the newest ask, the store, the mode, a cycle."""
    old = w.book_of(r.c).put(wish)
    await boost.persist(r.c)
    await r.c._mode_moved()
    await r.c.async_request_refresh()
    await r.settle()
    return [(x.kind, x.target, x.value) for x in old]


def row(*a):
    print("RESULT", *a, flush=True)


def W(r):
    return [(d, s, x.get("value", x.get("option"))) for d, s, x in r.writes()]


async def pause():
    for chosen in ("auto", "economy", "comfort", "boost"):
        for boosted in (False, True):
            got = {}
            for how in ("off", "pause"):
                r = await up()
                await r.call("set_mode", {"mode": chosen}); await r.settle(); r.writes()
                if how == "off":
                    await r.call("set_mode", {"mode": "off"}); await r.settle()
                else:
                    await ask(r, w.Wish("pause", "house", None, r.now + 2 * H))
                entry = W(r)
                if boosted:
                    await r.call("set_boost", {"channel": "space", "duration": 60}); await r.drain()
                e0 = r.c.data["total_energy_kwh"]
                await step(r, 119)
                s = see(r); s.pop("chosen")
                got[how] = dict(s, entry=len(entry), during=len(W(r)), kwh=round(r.c.data["total_energy_kwh"] - e0, 2))
                if how == "pause":
                    await step(r, 1)
                    back = see(r)
            row("pause", chosen, "boost pressed" if boosted else "", "same as Off:", got["off"] == got["pause"] or got, "| at its minute:", back["chosen"], back["in_force"], back["a"], back["kw"], r.errors[:1])
    r = await up()
    await ask(r, w.Wish("pause", "house", None, r.now + 2 * H))
    disk = dict(storage._DISK); t = r.now
    row("pause stored", [json.loads(v).get("wishes", json.loads(v).get("data", {}).get("wishes")) for k, v in disk.items() if k.endswith("_boost")])
    for h in (1, 3):
        storage._DISK.clear(); storage._DISK.update(disk)
        r = Rig(t0=t + h * H, drop=("heat_pump_power_entity",), price=lambda t: 1.0); await r.start(); COORD[:] = [r.c]; await r.cycle(5)
        row("pause, start", h, "h after the press:", see(r), r.errors[:1])
    for by_person in (True, False):
        for mode in ("economy", "off"):
            r = await up()
            await ask(r, w.Wish("pause", "house", None, r.now + 2 * H))
            if by_person:
                boost.held_for(r.c).finish("pause", "house", r.now)
            await r.call("set_mode", {"mode": mode}); await r.settle()
            a = see(r)
            await step(r, 121)
            row("mode", mode, "chosen by", "a person" if by_person else "an automation", "in a pause: in force", a["in_force"], "after its end", r.c.plan_mode)


async def outage(kind, solver):
    """The end falls where no price covers now, or where every solve fails."""
    r = await up()
    wish = {"pause": w.Wish("pause", "house", None, r.now + 50 * M), "away": w.Wish("away", "house", None, r.now + 50 * M), "room": w.Wish("room", "house", None, r.now + 50 * M, 23.0)}[kind]
    await ask(r, wish); await step(r, 20); r.writes()
    if solver:
        async def fail(*a, **k):
            raise RuntimeError("solver")
        cmod._await_optimize, keep = fail, cmod._await_optimize
    else:
        async def none():
            r.c._prices = []
            raise UpdateFailed("no price covers now")
        r.c._fetch_tibber_prices = none
    rows = []
    await step(r, 40, each=lambda r: rows.extend(W(r)))
    s = see(r)
    row(kind, "ends while", "every solve fails" if solver else "no price covers now", "| in the book", [x.kind for x in w.book_of(r.c).held.values()], "in force", s["in_force"], "| plan let go", cmod._plan_let_go(r.c), "| writes", rows[:5], len(rows), "| pump", s["pump"], "holds", s["holds"], r.errors[:1])
    if solver:
        cmod._await_optimize = keep


async def ends():
    for solver in (False, True):
        for kind in ("away", "pause", "room"):
            await outage(kind, solver)
    # another press, and a tick, between an end and its cycle
    for kind, value in (("pause", None), ("room", 23.0), ("hot_water_by", 58.0), ("away", None)):
        r = await up()
        await ask(r, w.Wish(kind, "dhw" if kind == "hot_water_by" else "house", None, r.now + 60 * M, value)); r.writes()
        r.now += 61 * M; r.touch()
        r.c._refresh_task = asyncio.current_task()  # a cycle is running: the press is laid by its follower
        await r.call("set_boost", {"channel": "space", "duration": 30}); await r.drain()
        r.c._refresh_task = None
        left = [x.kind for x in w.book_of(r.c).held.values()]
        mid = W(r)
        await r.settle()
        row(kind, "ended a minute ago, a boost pressed before the cycle: book", left, "writes before the cycle", mid, "| after it", [x.kind for x in w.book_of(r.c).held.values()], "told", TOLD)


async def room():
    r = await up()
    book = w.book_of(r.c)
    row("room a", "replaced", await ask(r, w.Wish("room", "zone:lower", None, r.now + 6 * H, 22.5)), "warmest target", r.c.data.get("target_temperature"))
    row("room b", "replaced", await ask(r, w.Wish("room", "zone:bath", None, None, 24.0)))
    row("the same room again", "replaced", await ask(r, w.Wish("room", "zone:lower", None, r.now + 3 * H, 22.0)), "book", sorted(k[1] for k in book.held))
    def rooms_ahead():
        res = r.c._optimization_result
        return {f"+{m} min": round(float(x), 2) for t, x in zip(res.timestamps, res.room_temp_trajectory) for m in [round((t - r.now).total_seconds() / 60)] if 0 <= m <= 480 and m % 60 < 15}
    row("house turned", "replaced and told", await ask(r, w.Wish("room", "house", None, r.now + 2 * H, 23.0)), "book", [(k[1], x.value) for k, x in book.held.items()], "| asked of a room", book.asked("room", "zone:bath").value)
    row("then one room", await ask(r, w.Wish("room", "zone:bath", None, None, 20.0)), "| bath", book.asked("room", "zone:bath").value, "another", book.asked("room", "zone:lower").value)
    await ask(r, w.Wish("room", "house", None, r.now + 4 * H, 23.0))
    warm = rooms_ahead()
    for k in list(book.held):
        boost.held_for(r.c).finish(*k, r.now)
    await r.settle()
    row("the plan's room with 23 C for four hours", warm, "| and without", rooms_ahead())
    # why it waits
    one = w.Wish("room", "house", None, None, 23.0)
    await ask(r, one)
    words = [("nothing", book.waits_for(one, r.now, r.c.standing()))]
    await r.call("set_boost", {"channel": "space", "duration": 60}); await r.drain(); words.append(("boost", book.waits_for(one, r.now, r.c.standing())))
    await r.call("set_boost", {"channel": "space", "block": True}); await r.drain(); words.append(("block", book.waits_for(one, r.now, r.c.standing())))
    await r.call("set_boost", {"channel": "space", "block": True, "active": False}); await r.drain()
    await r.call("set_away", {"active": True}); await r.settle(); words.append(("away", book.waits_for(one, r.now, r.c.standing())))
    hot = w.Wish("hot_water_by", "dhw", None, r.now + 5 * H, 50.0)
    words.append(("away, hot water", book.waits_for(hot, r.now, r.c.standing())))
    await ask(r, w.Wish("pause", "house", None, r.now + 2 * H)); words.append(("pause", book.waits_for(one, r.now, r.c.standing())))
    await r.call("set_mode", {"mode": "off"}); await r.settle(); words.append(("off", book.waits_for(one, r.now, r.c.standing())))
    row("what a room's wish waits for", words)
    # stored and read: an end, no end, an end lost, no figure, a kind of a later release
    await boost.persist(r.c)
    key = next(k for k in storage._DISK if k.endswith("_boost")); doc = json.loads(storage._DISK[key])
    inner = doc.get("data", doc)
    row("stored", json.dumps(inner.get("wishes")))
    later = (r.now + 9 * H).isoformat()
    inner["wishes"] = {"room": {"a": {"until": later, "value": 22.0}, "b": {"until": None, "value": 21.5}, "c": {"until": "13:99", "value": 21.0}, "d": {"value": 21.0}, "e": {"until": None},
                                "f": {"until": (r.now - H).isoformat(), "value": 20.0}}, "pause": {"house": {"until": None}}, "later": {"x": {"until": None}}, "away": {"house": {"until": 5}}}
    await r.call("set_mode", {"mode": "auto"}); await r.drain()
    storage._DISK[key] = json.dumps(doc)
    r2 = Rig(t0=r.now + 5 * M, drop=("heat_pump_power_entity",), price=lambda t: 1.0); await r2.start(solve=False); COORD[:] = [r2.c]
    row("read: an end, none, unreadable, missing, no figure, over; endless pause; unknown kind; away's lost end ->", [(k, x.until and x.until.isoformat()[11:16], x.value) for k, x in w.book_of(r2.c).held.items()], r2.errors[:1])
    await r2.cycle(5)
    row("after the first cycle", sorted(w.book_of(r2.c).held))


async def hot():
    for name, tank, press in (("cold tank", "44", False), ("cold tank, a boost of the rooms pressed in its last minute", "44", True), ("warm tank", "53", False)):
        r = await up()
        r.vals["sensor.tank"] = ("44", "°C"); r.touch()
        due = r.now + 2 * H
        await ask(r, w.Wish("hot_water_by", "dhw", None, due + H, 52.0))
        cycles, at = [], []
        keep = r.c._async_update_data

        async def count():
            cycles.append(r.now)
            return await keep()
        r.c._async_update_data = count
        r.vals["sensor.tank"] = (tank, "°C")
        await step(r, 119, cycle=45)
        before = w.book_of(r.c).get("hot_water_by", "dhw") is not None
        await step(r, 1, cycle=45); at.append(cycles[-1] == due)
        after = w.book_of(r.c).get("hot_water_by", "dhw") is not None
        await step(r, 58, cycle=45)
        if press:
            await r.call("set_boost", {"channel": "space", "duration": 30}); await r.drain()
        await step(r, 3, cycle=45)
        row("hot water by", name, "| held before it is due", before, "| a cycle on the due minute", at[0], "| held after it", after, "| an hour later", w.book_of(r.c).get("hot_water_by", "dhw") is not None, "| told", TOLD)
    r = await up()
    r.vals["sensor.tank"] = ("44", "°C"); r.touch()
    await ask(r, w.Wish("hot_water_by", "dhw", None, r.now + 2 * H, 52.0))
    TOLD.clear()
    await r.restart(200); COORD[:] = [r.c]; await r.cycle(5)
    row("hot water by, over while down: told", TOLD, "left", sorted(w.book_of(r.c).held))


async def away():
    """Comfort and Boost with Away: who is told the mode in force."""
    for chosen in ("auto", "comfort", "boost"):
        r = await up()
        await r.call("set_mode", {"mode": chosen}); await r.settle()
        await r.call("set_away", {"active": True}); await r.settle(); await r.cycle(30, 9)
        d = r.c.data
        row("away in", chosen, "| learners rest:", d.get("learning_frozen_reason", d.get("learning_frozen")), "| mode", d.get("mode"), d.get("mode_in_force"), "| learner's reason", boost.space_learning_frozen(r.c, r.now))


async def main():
    for f in (pause, ends, room, hot, away):
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
            try:
                await f()
            except Exception:
                import traceback
                traceback.print_exc()
asyncio.run(main())
