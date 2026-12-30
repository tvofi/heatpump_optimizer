"""Reviewer's own reproduction for (51.2): a restore interrupted or raced, across two restarts, with a store that persists."""
import asyncio, copy, os, sys
sys.path[:0] = [os.path.join(os.getcwd(), p) for p in ("tests/hastub", "tests", "custom_components")]
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import const as C, off_restore as o, pump_arbiter as pa

DISK: dict = {}


class Store:
    def __init__(self, k): self.k = k
    async def async_load(self): return copy.deepcopy(DISK.get(self.k))
    async def async_save(self, d): DISK[self.k] = copy.deepcopy(d)


o._store = lambda hass, eid: Store(eid)
KEY_A, KEY_B = "rev_a", "rev_b"
LOG: list = []
HOOK: dict = {}


def reg(key, ent):
    async def write(hass, eid, v):
        if HOOK.get(key): await HOOK[key]()
        LOG.append((eid, v)); hass.states._states[eid] = FakeState(str(v), attributes={"min": 5.0, "max": 70.0})
        return True
    o.register_consumer(key, lambda cfg: o.Restorer(entity_id=ent, write=write, neutral=None,
                        baseline_of=lambda h, e: float(h.states.get(e).state)), write)


def fresh(states): return FakeHass({k: FakeState(str(v), attributes={"min": 5.0, "max": 70.0}) for k, v in states.items()}), FakeEntry(entry_id="rev", data={})


async def opt_write(hass, entry, key, ent, v):
    async with o.writing(hass, entry, key):
        ok = await o.async_arm(hass, entry, {}, key)
        if ok: hass.states._states[ent] = FakeState(str(v), attributes={"min": 5.0, "max": 70.0})
        return ok


def reset(): DISK.clear(); LOG.clear(); HOOK.clear()


def disk(): return DISK.get("rev", {}).get("armed")


async def raced():
    """B arms after the restore's snapshot; then a restart; then the person sets B to 50; then off again."""
    reset(); hass, entry = fresh({"number.a": 35, "number.b": 40})
    await o._armed_record(hass, entry)
    gate = asyncio.Event()
    async def slow():
        async with o.writing(hass, entry, KEY_A):
            await gate.wait()
            await opt_write(hass, entry, KEY_B, "number.b", 55)
    t = asyncio.create_task(slow()); await asyncio.sleep(0)
    async with o.writing(hass, entry, KEY_B):
        r = asyncio.create_task(o.async_restore(hass, entry, {}, "off")); await asyncio.sleep(0); await asyncio.sleep(0)
        gate.set(); await t
    await r
    print("raced: on disk after restore:", disk(), "log", LOG)
    n = len(LOG)
    hass2, entry2 = fresh({"number.a": 35, "number.b": 50})  # restart; the person has chosen 50 since
    await o.async_restore(hass2, entry2, {}, "off")
    print("raced: restart 1 writes:", LOG[n:], "B now", hass2.states.get("number.b").state, "(person's 50 must stand)")
    hass3, entry3 = fresh({"number.a": 35, "number.b": 50}); n = len(LOG)
    await o.async_restore(hass3, entry3, {}, "off"); print("raced: restart 2 writes:", LOG[n:])


async def cancelled():
    """The process dies (cancel) after key A's restore landed and before B's: A is restored, the disk still arms it."""
    reset(); hass, entry = fresh({"number.a": 35, "number.b": 40})
    await opt_write(hass, entry, KEY_A, "number.a", 55); await opt_write(hass, entry, KEY_B, "number.b", 55)
    hang = asyncio.Event()
    async def stuck(): await hang.wait()
    HOOK[KEY_B] = stuck
    r = asyncio.create_task(o.async_restore(hass, entry, {}, "off"))
    for _ in range(20): await asyncio.sleep(0)
    r.cancel()
    try: await r
    except asyncio.CancelledError: pass
    print("cancelled: log", LOG, "disk", disk(), "memory", dict(o._RECORDS[entry].armed))
    HOOK.clear(); n = len(LOG)
    hass2, entry2 = fresh({"number.a": 50, "number.b": 55})  # the person set A to 50 after the interrupted restore
    await o.async_restore(hass2, entry2, {}, "off")
    print("cancelled: restart 1 writes:", LOG[n:], "disk", disk(), "A now", hass2.states.get("number.a").state)
    n = len(LOG); hass3, entry3 = fresh({"number.a": 50, "number.b": 40})
    await o.async_restore(hass3, entry3, {}, "off"); print("cancelled: restart 2 writes:", LOG[n:])


async def failed():
    """B unavailable for the first two starts: its original must survive both."""
    reset(); hass, entry = fresh({"number.a": 35, "number.b": 40})
    await opt_write(hass, entry, KEY_A, "number.a", 55); await opt_write(hass, entry, KEY_B, "number.b", 55)
    hass.states._states["number.b"] = FakeState("unavailable")
    await o.async_restore(hass, entry, {}, "off"); print("failed: run 1 log", LOG, "disk", disk())
    for i in (2, 3):
        n = len(LOG); h, e = fresh({"number.a": 35, "number.b": 55})
        if i == 2: h.states._states["number.b"] = FakeState("unavailable")
        await o.async_restore(h, e, {}, "off"); print(f"failed: run {i} writes", LOG[n:], "disk", disk())


async def rearm_same():
    """A re-armed with the same value while B restores: net armed unchanged from the snapshot."""
    reset(); hass, entry = fresh({"number.a": 35, "number.b": 40})
    await opt_write(hass, entry, KEY_A, "number.a", 55); await opt_write(hass, entry, KEY_B, "number.b", 55)
    async def again():
        HOOK.clear(); print("rearm: arm accepted during B's restore:", await opt_write(hass, entry, KEY_A, "number.a", 55), "disk", disk())
    HOOK[KEY_B] = again
    await o.async_restore(hass, entry, {}, "off"); print("rearm: memory", dict(o._RECORDS[entry].armed), "disk", disk())


reg(KEY_A, "number.a"); reg(KEY_B, "number.b")
for f in (raced, cancelled, failed, rearm_same):
    try: asyncio.run(f())
    except Exception as e:  # noqa: BLE001
        import traceback; traceback.print_exc()
