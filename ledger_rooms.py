"""Twenty room thermostats in the hold ledger as it stands, and with one row for the family.

Metric: rooms given back (their thermostat reads the value found, 21.0) after each way out, out of 20, and rooms left at
ours (22.5). Wanted by the approved design, C11: Off, a stale plan, cooling, an unload after its grace, a removal and a room
no longer selected give back; Home Assistant's stop gives back nothing. Then the cost: saves of the store, and rooms still at
ours when the integration is removed, by the time one thermostat takes to answer (the calls go one after another).
Run from the root of a tree with the ledger: PYTHONPATH=tests/hastub python3 ledger_rooms.py
"""
import asyncio
import logging
import os
import sys

sys.path[:0] = [os.path.join(os.getcwd(), "tests"), os.path.join(os.getcwd(), "custom_components")]
logging.disable(logging.CRITICAL)
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from heatpump_optimizer import inputs, off_restore as L  # noqa: E402

N, FOUND, OURS = 20, 21.0, 22.5
IDS = [f"room{i:02d}" for i in range(N)]
FAMILY = "room_thermostat"
PLAIN = (L._restorer, L._exits, dict(L._FACTORIES))


def climate(r):
    return f"climate.{r}"


def reading(hass, entity):
    return hass.states.get(entity).attributes["temperature"]


def restorer(r, cfg):
    return L.Restorer(climate(r) if r in cfg.get("rooms", IDS) else "", inputs.write_setpoint, baseline_of=reading,
                      ours=r not in cfg.get("unselected", ()))


def as_it_stands():
    """One key a room, registered when the rooms are known; no row in HOLDS, which is a table of fixed keys."""
    L._restorer, L._exits = PLAIN[0], PLAIN[1]
    L._FACTORIES.clear()
    L._FACTORIES.update(PLAIN[2])
    for r in IDS:
        L.register_consumer(f"{FAMILY}/{r}", lambda cfg, r=r: restorer(r, cfg))


def family():
    """The change tried: a key may be 'row/member'; its row says the exits, its factory gets the member."""
    L._FACTORIES.clear()
    L._FACTORIES.update(PLAIN[2])
    L.HOLDS[FAMILY] = L._given_on("a room's thermostat", L.STALE, L.COOLING, L.GRACE)
    L._exits = lambda key: L.HOLDS.get(key.partition("/")[0], L._PLAIN).exits

    def made(key, config):
        row, _, member = key.partition("/")
        return restorer(member, config) if row == FAMILY else PLAIN[0](key, config)
    L._restorer = made


async def start(delay=0.0, rooms=IDS):
    hass = FakeHass({climate(r): FakeState("heat", attributes={"temperature": FOUND, "target_temp_step": 0.5, "min_temp": 5, "max_temp": 30}) for r in IDS})
    real = hass.services.async_call

    async def device(domain, service, data=None, **kw):
        if delay:
            await asyncio.sleep(delay)
        out = await real(domain, service, data, **kw)
        if service == "set_temperature":
            hass.states.get(data["entity_id"]).attributes["temperature"] = float(data["temperature"])
        return out
    entry = FakeEntry(entry_id="e")
    cfg = {"rooms": list(rooms)}
    await L.async_setup(hass, entry, cfg)
    saves = []
    real_save = L._save

    async def counted(held):
        saves.append(len(str({k: h.as_row() for k, h in held.armed.items()})))
        await real_save(held)
    L._save = counted
    for r in rooms:
        key = f"{FAMILY}/{r}"
        async with L.writing(hass, entry, key):
            assert await L.async_arm(hass, entry, cfg, key)
            assert await inputs.write_setpoint(hass, climate(r), OURS)
            hass.states.get(climate(r)).attributes["temperature"] = OURS
            await L.landed(entry, key, OURS)
    L._save = real_save
    hass.services.async_call = device
    return hass, entry, cfg, saves


def back(hass):
    return sum(reading(hass, climate(r)) == FOUND for r in IDS)


async def ways():
    out = {}
    hass, entry, cfg, saves = await start()
    await L.async_restore(hass, entry, cfg, L.OFF)
    out["Off"] = back(hass)
    for name, kw in (("stale plan", dict(stale=True)), ("cooling", dict(stale=False, cooling=True))):
        hass, entry, cfg, _ = await start()
        await L.async_cycle(hass, entry, cfg, False, **kw)
        out[name] = back(hass)
    hass, entry, cfg, _ = await start()
    await L.async_unload(hass, entry, cfg, final=False)
    out["reload, at once"] = back(hass)
    hass, entry, cfg, _ = await start()
    await L.async_cycle(hass, entry, {**cfg, "unselected": IDS[:5]}, False, False)
    out["5 unselected"] = back(hass)
    hass, entry, cfg, _ = await start()
    for r in IDS[:5]:  # a restart after the group was deleted: nobody registers its key any more
        L._FACTORIES.pop(f"{FAMILY}/{r}", None)
    await L.async_setup(hass, entry, {"rooms": IDS[5:]})
    out["5 deleted, restart"] = back(hass)
    MODES[mode]()
    hass, entry, cfg, _ = await start()
    await L.async_let_go(hass, entry, cfg, L.STOP)
    out["stop"] = back(hass)
    hass, entry, cfg, _ = await start()
    await L.async_let_go(hass, entry, cfg, L.REMOVE)
    out["removal"] = back(hass)
    return out, saves


MODES = {"as it stands": as_it_stands, "one row for the family": family}
WANTED = {"Off": 20, "stale plan": 20, "cooling": 20, "reload, at once": 0, "5 unselected": 5, "5 deleted, restart": 5, "stop": 0, "removal": 20}
rows = {}
for mode, make in MODES.items():
    make()
    rows[mode], saves = asyncio.run(ways())
print(f"{'way out: rooms given back of 20':34s}{'wanted':>8s}" + "".join(f"{m:>26s}" for m in MODES))
for way, want in WANTED.items():
    print(f"{way:34s}{want:8d}" + "".join(f"{rows[m][way]:20d}{'' if rows[m][way] == want else ' WRONG':6s}" for m in MODES))
print(f"saves of the store for one write to each of {N} rooms: {len(saves)}; the record's size at the end {saves[-1]} characters")
as_it_stands()


class Clock(asyncio.SelectorEventLoop):
    """A loop whose clock jumps to the next timer: a wait costs no time, and a busy machine changes no figure."""

    now = 0.0

    def time(self):
        return self.now

    def _run_once(self):
        if not self._ready and self._scheduled:
            self.now = max(self.now, self._scheduled[0].when())
        super()._run_once()


def on_clock(coro):
    with asyncio.Runner(loop_factory=Clock) as runner:
        return runner.run(coro)


print("removal, one call after another: rooms still at ours, by seconds a thermostat takes to answer")
for s in (0.1, 0.25, 0.5, 1.0, 2.0, 5.0):
    async def gone():
        hass, entry, cfg, _ = await start(delay=s)
        await L.async_let_go(hass, entry, cfg, L.REMOVE)
        return N - back(hass)
    print(f"  {s:5.2f} s: {on_clock(gone())}")


async def together(hass, entry, config, reason, *, only=None, still=lambda: True):
    held = await L._armed_record(hass, entry)
    keys = [k for k in held.armed.keys() | held.writing.keys() if (reason in L._exits(k) if only is None else k in only)]
    return sum(await asyncio.gather(*(L._restore_one(hass, entry, config, held, k, None, reason) for k in keys)))
L.async_restore = together
print("the same, all calls at once")
for s in (1.0, 5.0):
    print(f"  {s:5.2f} s: {on_clock(gone())}")
print("a thermostat that states no step: the lower bound of C3 (wanted + 0.5) as it is sent, nearest and up")
for wanted in (19.0, 20.0, 20.5, 21.0, 22.0):
    hass = FakeHass({"climate.a": FakeState("heat", attributes={"temperature": FOUND, "min_temp": 5, "max_temp": 30})})
    print(f"  {wanted + .5:4.1f}:", *(inputs.quantise_setpoint_c(hass, "climate.a", wanted + .5, rounding=r) for r in ("nearest", "up")))
