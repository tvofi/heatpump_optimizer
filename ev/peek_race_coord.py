"""Reviewer's harness: the real entry setup and first solves, with the ledger file's read failing late.
Arms: late = the read raises once the fuse advisor's peek has joined it; early = it raises before any solve
(control); ok = it lands. The upstream Store's shared load future is modelled on the stub.
RESULT <arm>.months_kept = the stored month survives the next ledger save; blocked = key in _UNREAD.
Run from a worktree root: PYTHONPATH=tests/hastub:custom_components python3 peek_race_coord.py [--fixed]"""
import asyncio, json, sys, time, logging
sys.path[:0] = ["dev/audit/rounds/round12pre/D1-k2/A", "tests", "tests/hastub", "custom_components"]
import store_fuzz as f
from harness import FakeEntry, ha_setup_entry, ha_stop
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import storage
import heatpump_optimizer.store as s
import heatpump_optimizer.coordinator as c
logging.disable(logging.CRITICAL)
base = storage.Store.async_load
T = {}
def is_ledger(st): return st._key.endswith("_ledger")
async def load(self):
    if not is_ledger(self) or T["arm"] == "off": return await base(self)
    fut = getattr(self, "_lf", None)
    if fut is not None:
        T["joined"] = time.monotonic() - T["t0"]; T["gate"].set()   # a second reader parks on the first
        return await fut
    self._lf = fut = asyncio.get_running_loop().create_future()
    T["reads"] = T.get("reads", 0) + 1
    try:
        if T["arm"] == "late" and T["reads"] == 1: await asyncio.wait_for(T["gate"].wait(), 60)
        if T["arm"] != "ok" and T["reads"] == 1: raise HomeAssistantError("Error reading") from OSError(5, "EIO")
        r = await base(self)
    except BaseException as e:
        fut.set_exception(e); fut.exception(); raise
    else: fut.set_result(r); return r
    finally: self._lf = None
storage.Store.async_load = load
if "--fixed" in sys.argv:
    orig = s.peek
    async def peek(store):
        if hasattr(store, "async_wait_for_read"): await store.async_wait_for_read()
        return await orig(store)
    c.peek = s.peek = peek
CFG = {**f.CFG, "main_fuse_amperes": 25, "main_fuse_phases": 3}
async def run(arm):
    s._UNREAD.clear(); storage._reset_store_disk()
    T.clear(); T.update(arm=arm, gate=asyncio.Event(), t0=time.monotonic())
    hass = f.LoopHass()
    for k, v in f.STATES.items():
        hass.states.set(k, *v) if isinstance(v, tuple) else hass.states.set(k, v)
    entry = FakeEntry(data=CFG, options=f.OPTIONS)
    key = f"heatpump_optimizer_{entry.entry_id}_ledger"
    # learn the real key and version from a throwaway construction's own store
    T["seedkey"] = key
    month = {"ledger": {"months": {"2025-11": {"lines": {"space": {"kwh": 900.0, "sek": 1800.0}}, "meta": {}}}}}
    init = s.LedgerStore.__init__
    def seed(self, h, v, k, *a, **kw):
        init(self, h, v, k, *a, **kw)
        if k not in storage._DISK: storage._DISK[k] = json.dumps(month); storage._VERSIONS[k] = v
        T["key"] = k
    s.LedgerStore.__init__ = seed
    try: await ha_setup_entry(f.integ, hass, entry)
    finally: s.LedgerStore.__init__ = init
    coord = entry.runtime_data
    for _ in range(2):
        await coord.async_refresh()
    await f._drain(hass, 60)
    await coord._async_save_ledger()
    months = json.loads(storage._DISK[T["key"]])["ledger"]["months"]
    print(f"RESULT {arm}.months_kept={int('2025-11' in months)} blocked={int(T['key'] in s._UNREAD)} "
          f"reads={T.get('reads')} joined_after_s={T.get('joined') and round(T['joined'],2)}", flush=True)
    ha_stop(hass); await f._drain(hass, 5.0)
for arm in ("late", "early", "ok"): asyncio.run(run(arm))
