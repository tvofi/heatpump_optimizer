"""One house that carries the four repaired situations, run from a tree root; prints one JSON object of all it shows.

house.py <scenario> <account> <out.json>
  scenario  day:<house>     a day with the space block pressed, two restarts whose store reads are parked while savers run, a reload
            notready:<house> a restart on an account with several other subscribed homes, the reads parked, then a retry
  house     two (radiators below, floor heating above, the loop sensor below) | mirror | z17 | z23 (form zones, first one's own target)
  account   live | none_live | none_live_live (homes in order, with or without a subscription)
"""
import hashlib
import json
import os
import re
import sys

SCENARIO, ACCOUNT, DEST = sys.argv[1:4]
sys.argv = sys.argv[:1]
OUT = os.environ["JOIN_OUT"]
sys.path.insert(0, OUT + "/f/D17-s3")
from rig import *  # noqa: E402,F401,F403
from rig import Rig, asyncio, cm, dt_util, fresh, storage, timedelta  # noqa: E402
from heatpump_optimizer import boost, price_model as PM, pump_arbiter, room_record  # noqa: E402
from heatpump_optimizer import zone_answers as za  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters  # noqa: E402
from homeassistant.helpers import issue_registry as ir  # noqa: E402

KIND, HOUSE_NAME = SCENARIO.split(":")
EV = {"wake": None, "free": None, "held": [], "gates": {}, "opened": []}
_plain = storage.Store.async_load


async def _gated(self):
    """A store read parked until its gate opens; the setup task's own reads pass."""
    if EV["wake"] is not None and not EV["wake"].is_set() and asyncio.current_task() is not EV["free"]:
        EV["held"].append(self._key)
        gate = EV["gates"].setdefault(self._key, asyncio.Event())
        await asyncio.wait({asyncio.ensure_future(gate.wait()), asyncio.ensure_future(EV["wake"].wait())},
                           return_when=asyncio.FIRST_COMPLETED)
    return await _plain(self)


def chain(task):
    """The coroutines a task stands in, outermost first."""
    out, co = [], task.get_coro()
    while co is not None and len(out) < 40:
        out.append(co); co = getattr(co, "cr_await", None)
    return out


def waits_for(task):
    """The store key the task stands on, through the session restore if it waits for that."""
    names = [getattr(c, "__qualname__", "") for c in chain(task)]
    if "session_restored" in names:
        for t in asyncio.all_tasks():
            if t is not task and any("restore_session" in getattr(c, "__qualname__", "") for c in chain(t)):
                return waits_for(t)
    for c in reversed(chain(task)):
        frame = getattr(c, "cr_frame", None)
        key = getattr(frame.f_locals.get("self"), "_key", None) if frame is not None else None
        if key:
            return key
    if "Lock.acquire" in names:  # another task holds the lock: whichever task in the same function stands on a read
        for t in asyncio.all_tasks():
            theirs = [getattr(c, "__qualname__", "") for c in chain(t)]
            if t is not task and set(theirs) & set(names) - {"FutureIter"} and "Lock.acquire" not in theirs:
                key = waits_for(t)
                if key:
                    return key
    return None


async def drive(coro, note):
    """Run ``coro`` while reads are parked; each time it stands still, let the one read it waits for land."""
    task = asyncio.ensure_future(coro)
    EV["free"] = EV["free"] or task
    last, same = None, 0
    while not task.done():
        await asyncio.sleep(0.02)
        here = " > ".join(getattr(c, "__qualname__", type(c).__name__) for c in chain(task)) if not task.done() else ""
        same = same + 1 if here == last else 0
        last = here
        if same >= 4:
            key = waits_for(task)
            if key is None or (key in EV["gates"] and EV["gates"][key].is_set()):
                if same < 250:
                    continue
                raise RuntimeError(f"{note} stands still on {key}: {here}")
            EV["gates"].setdefault(key, asyncio.Event()).set(); EV["opened"].append(f"{note}:{key.split('_e1_')[-1]}"); same = 0
    return task.result()


storage.Store.async_load = _gated


def homes(now):
    def rows(day):
        d = (now + timedelta(days=day)).replace(hour=0, minute=0, second=0, microsecond=0)
        return [{"total": round(0.6 + 0.5 * ((h + 5 * day) % 12) / 12, 4), "level": "NORMAL",
                 "startsAt": (d + timedelta(hours=h)).isoformat()} for h in range(24)]
    live = {"currentSubscription": {"priceInfo": {
        "current": {"total": 0.6, "startsAt": now.isoformat(), "level": "NORMAL", "currency": "SEK"},
        "today": rows(0), "tomorrow": rows(1)}}}
    return [live if part == "live" else {"currentSubscription": None} for part in account[0].split("_")]


account = [ACCOUNT]


async def _post(session, token, body):
    return 200, {"data": {"viewer": {"homes": homes(dt_util.now())}}}


PM._tibber_post = _post
cm.async_get_clientsession = lambda hass: None


class House(Rig):
    def _feed(self, c):
        super()._feed(c)
        del c._fetch_tibber_prices  # the real fetch, over the faked answer

    async def drain(self, limit=60):
        if EV["wake"] is not None and not EV["wake"].is_set():
            for _ in range(400):
                await asyncio.sleep(0)
            return
        await super().drain(limit)

    async def die(self, minutes):
        """Process death, as Rig.restart, without the boot that follows."""
        await self.drain()
        for cb in list(self.entry._on_unload):
            try:
                x = cb()
                if asyncio.iscoroutine(x):
                    x.close()
            except Exception:  # noqa: BLE001
                pass
        self.entry._on_unload.clear()
        if hasattr(self.entry, "runtime_data"):
            delattr(self.entry, "runtime_data")
        from homeassistant.config_entries import ConfigEntryState
        self.entry.state = ConfigEntryState.NOT_LOADED
        self.now += timedelta(minutes=minutes)

    async def held_boot(self, during):
        """Boot with every spawned store read parked, run ``during``, open the gate, let all of it end."""
        EV.update(wake=asyncio.Event(), free=None, held=[], gates={}, opened=[])
        try:
            await drive(self.start(), "boot")
            EV["free"] = None
            jobs = await during(self)
            EV["wake"].set()
            if jobs:
                done, left = await asyncio.wait(jobs, timeout=20)
                for t in done:
                    if t.exception():
                        self.errors.append("saver " + repr(t.exception()))
                if left:
                    self.errors.append(f"HUNG {len(left)}")
        finally:
            EV["wake"].set()
            await self.drain()
            EV.update(wake=None, free=None)
        return sorted(set(k.split("_e1_")[-1] for k in EV["held"])), list(EV["opened"])


ROWS = []


def stacks():
    out = []
    for t in asyncio.all_tasks():
        frames = t.get_stack(limit=12)
        co, names = t.get_coro(), []
        while co is not None and len(names) < 14:
            names.append(getattr(co, "__qualname__", type(co).__name__)); co = getattr(co, "cr_await", None)
        out.append(" > ".join(names) + f" @ {frames[-1].f_code.co_filename.rsplit('/', 1)[-1]}:{frames[-1].f_lineno}" if frames else " > ".join(names))
    return " || ".join(out)
HEX = re.compile(r"0x[0-9a-f]{6,}")


def leaves(x, path=""):
    if isinstance(x, dict):
        for k in sorted(x, key=str):
            yield from leaves(x[k], f"{path}.{k}")
        if not x:
            yield path, "{}"
    elif isinstance(x, (list, tuple)) or hasattr(x, "tolist"):
        x = x.tolist() if hasattr(x, "tolist") else list(x)
        s = HEX.sub("0x", json.dumps(x, default=str, sort_keys=True))
        yield path, s if len(s) < 160 else f"#{hashlib.sha1(s.encode()).hexdigest()[:10]} n={len(x)} {s[:70]}"
    elif x is None or isinstance(x, (bool, int, float)):
        yield path, x
    else:
        yield path, HEX.sub("0x", str(x))


def view(r, tag):
    c, sw = r.c, r.ents["switch.block_space"]
    held, state = boost.held_for(c), c._current_state
    got = {
        "payload": c.data or {}, "ok": c.last_update_success, "prices": c._prices,
        "state": {k: getattr(state, k) for k in ("room_temperature", "upper_floor_temperature", "lower_floor_temperature",
                                                "slab_temperature", "upper_slab_temperature", "dhw_temperature")},
        "block": {"on": sw.is_on, "attrs": dict(sw.extra_state_attributes or {}),
                  "held_off": {k: v[0] for k, v in held.held_off.items()}, "cool_off": held.cool_off,
                  "blocked": {k: v.isoformat() for k, v in held.blocked.items()},
                  "until": {k: v.isoformat() for k, v in held.until.items()}},
        "writes": r.writes(), "act": {k: v[0] for k, v in r.act.items()},
        "issues": sorted(str(k) + str(getattr(v, "translation_key", "")) for k, v in ir.async_get(r.hass).issues.items())
        if hasattr(ir.async_get(r.hass), "issues") else None,
        "errors": list(r.errors),
    }
    ROWS.append((tag, r.now.strftime("%d %H:%M"), dict(leaves(got))))


def disk(r, tag):
    docs = {k: json.loads(v) for k, v in storage._DISK.items()}
    ROWS.append((tag, r.now.strftime("%d %H:%M"), dict(leaves(docs))))


async def savers(r):
    """Each saver of the repair on the live entry while the reads are parked, then a cycle beside them."""
    c = r.c
    boost._schedule_persist(c)
    jobs = [boost.persist_room_source(c, c.effective_config, throttle=False), c._dhw_learner.async_save_profile(),
            c._dhw_learner.async_save_draws(), c._async_save_manual_plan(), c._async_save_snapshots(),
            pump_arbiter._persist(c), c._legionella.async_save()]
    if room_record.record_of(c) is not None:
        jobs.append(room_record.async_flush(c))
    tasks = [asyncio.ensure_future(j) for j in jobs]
    for _ in range(50):
        await asyncio.sleep(0)
    EV["opened"].append(f"[{sum(t.done() for t in tasks)} of {len(tasks)} savers ended before any read landed]")
    await drive(r.cycle(2), "cycle")
    EV["free"] = None
    return tasks


def config():
    wiz = json.load(open(OUT + "/cfg.json"))
    cfg = {"min_temperature": 19.0, "price_source": "tibber", "floor_return_temp_entity": "sensor.fr",
           "room_source_a_kind": "masonry", "room_source_a_surface_entity": "sensor.stove"}
    if HOUSE_NAME in wiz:
        keep = {k: v for k, v in wiz[HOUSE_NAME].items() if k not in ("price_source", "price_entity", "name")}
        return {**keep, **cfg}
    if HOUSE_NAME.startswith("both"):  # the two floors' settings and, stored beside them, zones of its own
        t = float(HOUSE_NAME[4:])
        keep = {k: v for k, v in wiz["two"].items() if k not in ("price_source", "price_entity", "name")}
        cfg = {**keep, **cfg}
        answers = (za.ZoneAnswer("First", emitter="direct", day_c=t, night_c=t, area_m2=70.),
                   za.ZoneAnswer("Living", emitter="slab", day_c=21., area_m2=70.))
        cfg["zone_groups"] = za.build_groups(answers, {**HOUSE, **cfg}, ThermalParameters.from_config({**HOUSE, **cfg}))
        return cfg
    t = {"z17": 17.0, "z23": 23.0}[HOUSE_NAME]
    answers = (za.ZoneAnswer("First", day_c=t, night_c=t), za.ZoneAnswer("Living", day_c=21., area_m2=60.))
    cfg["zone_groups"] = za.build_groups(answers, {**HOUSE, **cfg}, ThermalParameters())
    return cfg


def boxed():
    fresh()
    r = House(config(), t_out=-3.0)
    r.vals["sensor.fr"] = ("38", "°C")
    r.vals["sensor.stove"] = ("45", "°C")
    return r


async def day(stop=False):
    r = boxed()
    await r.start(); view(r, "01 boot")
    await r.cycle(30, 2); view(r, "02 +1 h")
    await r.ents["switch.block_space"].async_turn_on(); await r.settle(); view(r, "03 space block pressed")
    for n, (room, m) in enumerate(((18.5, 10), (17.5, 10), (16.0, 10), (15.2, 10), (17.5, 35), (18.7, 20)), 4):
        r.vals["sensor.indoor"] = (str(room), "°C"); await r.cycle(m); view(r, f"{n:02d} room {room}")
    disk(r, "10 disk before the restart")
    await r.die(3); parked, opened = await r.held_boot(savers)
    ROWS.append(("11 reads parked", "", {"keys": ", ".join(parked), "let_land_first": ", ".join(opened)}))
    disk(r, "12 disk after the parked boot"); view(r, "13 after the parked boot")
    await r.cycle(10); view(r, "14 +10")
    r.vals["sensor.indoor"] = ("20.4", "°C"); await r.cycle(40, 2); view(r, "15 block over")
    start = r.now + timedelta(hours=1)
    await r.call("apply_manual_plan", {"space_slots": [{"start": start.isoformat(), "end": (start + timedelta(hours=2)).isoformat()}],
                                       "expires_at": (r.now + timedelta(hours=9)).isoformat()})
    await r.settle(); await r.ents["switch.away"].async_turn_on(); await r.ents["switch.boost_dhw"].async_turn_on(); await r.settle()
    view(r, "16 fixed plan, away, hot-water boost")
    await r.ents["switch.block_space"].async_turn_on(); await r.settle(); view(r, "17 and the space block")
    disk(r, "18 disk before the second restart")
    await r.die(3); await r.held_boot(savers); disk(r, "19 disk after the second parked boot"); view(r, "20 after it")
    for n, room in enumerate((18.0, 16.4, 15.2), 21):
        r.vals["sensor.indoor"] = (str(room), "°C"); await r.cycle(12); view(r, f"{n:02d} away, room {room}")
    if stop:
        await r.die(0)
        json.dump({"now": r.now.isoformat(), "disk": dict(storage._DISK), "vals": {k: list(v) for k, v in r.vals.items()}}, open(f"{OUT}/h/at23-{HOUSE_NAME}.json", "w"))
        return
    await r.reload(); view(r, "24 reloaded")
    r.vals["sensor.indoor"] = ("19.5", "°C"); await r.cycle(30, 2); view(r, "25 +1 h"); disk(r, "26 disk at the end")


async def notready():
    from homeassistant.exceptions import ConfigEntryNotReady
    import time
    r = boxed()
    account[0] = "live"
    await r.start(); await r.cycle(30, 2); await r.ents["switch.block_space"].async_turn_on(); await r.settle()
    await r.ents["switch.away"].async_turn_on(); await r.settle(); r.vals["sensor.indoor"] = ("17.5", "°C"); await r.cycle(10)
    view(r, "01 running"); disk(r, "02 disk before")
    for n, free_first in enumerate((True, False)):
        account[0] = ACCOUNT
        await r.die(3)
        EV.update(wake=asyncio.Event(), free=None, held=[], gates={}, opened=[])
        said, t = None, time.time()
        try:
            await drive(r.start(), "boot")
        except ConfigEntryNotReady as err:
            said = f"{type(err).__name__}: {err} | key {getattr(err, 'translation_key', None)} {getattr(err, 'translation_placeholders', None)}"
        except Exception as err:  # noqa: BLE001
            said = f"OTHER {type(err).__name__}: {err}"
        parked = sorted(set(k.split("_e1_")[-1] for k in EV["held"] if not (k in EV["gates"] and EV["gates"][k].is_set())))
        if free_first:
            EV["wake"].set()  # the reads land as the failed setup ends
        r.now += timedelta(minutes=1)
        account[0] = "live"
        EV["free"] = None
        retry, hung = None, False
        try:
            if free_first:
                await asyncio.wait_for(_boot(r), 40)
            else:  # the reads stay parked until the failed setup has given up on them
                await asyncio.wait_for(drive(_boot(r), "retry"), 60)
        except Exception as err:  # noqa: BLE001
            hung = f"{type(err).__name__}: {err}"[:400]
        EV["wake"].set(); await r.drain(); EV.update(wake=None, free=None)
        ROWS.append((f"{n}3 setup", "", {"said": said, "parked_then": ", ".join(parked), "retry_failed": hung, "retry_opened": ", ".join(EV["opened"])}))
        print(f"  not ready {n}: {time.time() - t:.0f} s real", flush=True)
        disk(r, f"{n}4 disk after the retry"); view(r, f"{n}5 after the retry")
        await r.cycle(10); view(r, f"{n}6 +10"); disk(r, f"{n}7 disk +10")


async def to23():
    """The day up to step 23 on the tree this runs in; then the disk, the clock and the readings as its process death leaves them."""
    await day(stop=True)


async def on23():
    """The day's last steps of this tree from what ``to23`` left: one history for every tree."""
    from datetime import datetime
    r = boxed()
    was = json.load(open(f"{OUT}/h/at23-{HOUSE_NAME}.json"))
    storage._DISK.clear(); storage._DISK.update(was["disk"]); r.now = datetime.fromisoformat(was["now"]); r.vals.update({k: tuple(v) for k, v in was["vals"].items()})
    await r.start(); view(r, "24 booted")
    r.vals["sensor.indoor"] = ("19.5", "°C"); await r.cycle(30, 2); view(r, "25 +1 h"); disk(r, "26 disk at the end")


async def press():
    """The day's first half with every write in full: with the space block pressed (PRESS=1) and without (PRESS=0)."""
    r = boxed()
    def note(tag):
        st, held = pump_arbiter.state_for(r.c), boost.held_for(r.c)
        act = r.c.data.get("current_action") or {}
        ROWS.append((tag, r.now.strftime("%d %H:%M"), {
            "writes": json.dumps(r.writes(), default=str), "act": json.dumps({k: act.get(k) for k in ("mode", "power", "dhw_power", "setpoint", "space_reason", "dhw_reason")}),
            "held": {k: v.isoformat() for k, v in held.blocked.items()}, "off": {k: v[0] for k, v in held.held_off.items()},
            "arbiter": {k: str(getattr(st, k))[:160] for k in (getattr(type(st), "__slots__", None) or vars(st)) if not k.startswith("__") and any(w in k for w in ("duty", "why", "reason", "since", "lease", "step"))}}))
    await r.start(); await r.cycle(30, 2); note("02 +1 h")
    if os.environ.get("PRESS") == "1":
        await r.ents["switch.block_space"].async_turn_on(); await r.settle(); note("03 pressed")
    for n, (room, m) in enumerate(((18.5, 10), (17.5, 10), (16.0, 10), (15.2, 10), (17.5, 35), (18.7, 20)), 4):
        r.vals["sensor.indoor"] = (str(room), "°C"); await r.cycle(m); note(f"{n:02d} room {room}")
    await r.die(3); await r.held_boot(savers); note("13 after the parked boot")
    for n in (14, 15, 16): await r.cycle(10); note(f"{n} +10")


async def updfrom():
    """Three hours on the tree this runs in, a space block pressed for the last of them, then the disk as its process death leaves it."""
    r = boxed()
    await r.start(); await r.cycle(30, 4)
    r.vals["sensor.indoor"] = ("19.5", "°C"); await r.cycle(30); await r.ents["switch.block_space"].async_turn_on(); await r.settle()
    await r.ents["switch.boost_dhw"].async_turn_on(); await r.settle(); await r.cycle(10, 3); view(r, "01 before the update")
    await r.die(3); disk(r, "02 disk")
    json.dump({"now": r.now.isoformat(), "disk": dict(storage._DISK)}, open(f"{OUT}/h/from-{HOUSE_NAME}.json", "w"))


async def update():
    """The first hours of this tree on the documents ``updfrom`` left, the first boot with its store reads parked while savers run."""
    from datetime import datetime
    r = boxed()
    was = json.load(open(f"{OUT}/h/from-{HOUSE_NAME}.json"))
    storage._DISK.clear(); storage._DISK.update(was["disk"]); r.now = datetime.fromisoformat(was["now"])
    r.vals["sensor.indoor"] = ("19.5", "°C"); disk(r, "10 disk before the restart")
    parked, opened = await r.held_boot(savers)
    ROWS.append(("11 reads parked", "", {"keys": ", ".join(parked), "let_land_first": ", ".join(opened)}))
    disk(r, "12 disk after the parked boot"); view(r, "13 after the parked boot")
    for n, (room, m) in enumerate(((19.0, 10), (18.2, 10), (17.5, 10), (17.0, 10), (18.0, 30), (18.9, 30), (19.5, 30), (20.0, 30), (20.0, 30), (20.0, 30)), 14):
        r.vals["sensor.indoor"] = (str(room), "°C"); await r.cycle(m); view(r, f"{n:02d} room {room}")
    disk(r, "30 disk")


async def _boot(r):
    r.errors.clear()
    from homeassistant.config_entries import ConfigEntryState
    r.entry.state = ConfigEntryState.NOT_LOADED
    await r.start()


async def main():
    failed = None
    try:
        await asyncio.wait_for({"day": day, "notready": notready, "press": press, "to23": to23, "on23": on23, "updfrom": updfrom, "update": update}[KIND](), 1500)
    except BaseException as err:  # noqa: BLE001
        import traceback
        failed = "".join(traceback.format_exception(err))[-1500:]
    json.dump({"scenario": SCENARIO, "account": ACCOUNT, "failed": failed, "rows": ROWS}, open(DEST, "w"), default=str)
    print(SCENARIO, ACCOUNT, "steps", len(ROWS), "failed" if failed else "ok", (failed or "")[-600:])


asyncio.run(main())
