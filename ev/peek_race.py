"""Reviewer's harness (not the finder's): store.peek beside the owner's failing read, one store instance.
Home Assistant's Store parks a second async_load on the first one's future; the stub has no such future, so
both forms run here: `shared` (upstream's _load_future) and `separate` (each load reads for itself).
RESULT <form>.<order> kept=1 when the document on disk survives the owner's next save of its defaults.
Run from a worktree root: PYTHONPATH=tests/hastub:custom_components python3 peek_race.py [--fixed]"""
import asyncio, sys, json, logging
sys.path[:0] = ["tests", "tests/hastub", "custom_components"]
logging.disable(logging.CRITICAL)
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import storage
from heatpump_optimizer import store as s

base_load = storage.Store.async_load
GATE = {}
async def read(self):
    fail = GATE["fail"]            # decided when the read starts
    await GATE["ev"].wait()
    if fail: raise HomeAssistantError("Error reading") from OSError(5, "EIO")
    return await base_load(self)
async def shared(self):
    f = getattr(self, "_lf", None)
    if f is not None: return await f
    self._lf = f = asyncio.get_running_loop().create_future()
    try: r = await read(self)
    except BaseException as e:
        f.set_exception(e); f.exception(); raise
    else: f.set_result(r); return r
    finally: self._lf = None

if "--fixed" in sys.argv:
    # the block is the owner's: a peek puts back only what its own read changed (here: it never touches the set)
    async def peek(store):
        key = store._store_key; reading = getattr(store, "_reading", None)
        if reading is not None: await store.async_wait_for_read()
        unread = key in s._UNREAD
        try: return await store.async_load()
        finally: (s._UNREAD.add if unread else s._UNREAD.discard)(key)
    s.peek = peek

async def arm(form, order):
    storage.Store.async_load = shared if form == "shared" else read
    s._UNREAD.clear(); storage._reset_store_disk()
    key = "heatpump_optimizer_x_ledger"
    st = s.LedgerStore(HomeAssistant(), 2, key)
    real = {"ledger": {"months": {"2025-12": {"lines": {"space": {"kwh": 900.0, "sek": 1800.0}}, "meta": {}}}}}
    storage._DISK[key] = json.dumps(real); storage._VERSIONS[key] = 2
    GATE.update(ev=asyncio.Event(), fail=order != "healthy")
    owner = asyncio.create_task(s.load_mapping(st, "ledger"))
    await asyncio.sleep(0)
    if order == "owner_first":     # control: the owner's failed read is over before the peek starts
        GATE["ev"].set(); await owner
    async def adv():
        try: return await s.peek(st)
        except Exception: return None
    p = asyncio.create_task(adv())
    for _ in range(3): await asyncio.sleep(0)
    GATE["ev"].set()
    got = await owner; await p
    if order != "healthy": assert got is None
    await st.async_save({"ledger": {"months": {}}})   # what the owner's defaults would write
    kept = int(json.loads(storage._DISK[key]) == real)
    print(f"RESULT {form}.{order} kept={kept} blocked={int(key in s._UNREAD)}")
for form in ("shared", "separate"):
    for order in ("overlap", "owner_first", "healthy"):
        asyncio.run(arm(form, order))
