"""Reviewer's harness: whole-entry store lifecycle. lifecycle.py write <file> | read <file> [--dump out] | faults
write: setup, 6 refreshes, unload, dump every document this tree wrote.
read: setup on another tree's documents; counts warnings, failed cycles and documents whose shape moved.
faults: missing, truncated, list root, a save-back that raises, a save-back killed, seeded load orders."""
import asyncio, json, sys, logging, random
from datetime import timedelta
sys.path[:0] = ["dev/audit/rounds/round12pre/D1-k2/A", "tests", "tests/hastub", "custom_components"]
import store_fuzz as f
from harness import FakeEntry, ha_setup_entry, ha_unload_entry
from homeassistant.helpers import storage
from homeassistant.util import dt as dt_util
import heatpump_optimizer.store as s
LOG = []
class H(logging.Handler):
    def emit(self, r):
        if r.levelno >= 30: LOG.append(r.getMessage()[:160])
_real = logging.Logger.callHandlers   # taken here: a root handler never sees the integration's records under the stub
def _spy(self, r):
    H().emit(r); return _real(self, r)
logging.Logger.callHandlers = _spy; logging.getLogger("heatpump_optimizer").setLevel(20)
CFG = {**f.CFG, "main_fuse_amperes": 25, "main_fuse_phases": 3}
def shape(v):
    if isinstance(v, dict): return {k: shape(x) for k, x in v.items()}
    if isinstance(v, list): return [shape(v[0])] if v else []
    return type(v).__name__ if not isinstance(v, (int, float)) or isinstance(v, bool) else "num"
async def boot(disk, versions, n=3, order=None):
    storage._reset_store_disk(); storage._DISK.update(disk); storage._VERSIONS.update(versions)
    for x in ("_UNREAD", "_NEWER_ON_DISK"): getattr(s, x, set()).clear()
    LOG.clear(); hass = f.LoopHass()
    for k, v in f.STATES.items(): hass.states.set(k, *v) if isinstance(v, tuple) else hass.states.set(k, v)
    entry = FakeEntry(data=CFG, options=f.OPTIONS)
    old = storage.Store.async_load
    if order is not None:
        rnd = random.Random(order)
        async def slow(self, _o=old):
            for _ in range(rnd.randrange(40)): await asyncio.sleep(0)
            return await _o(self)
        storage.Store.async_load = slow
    failed = 0
    try:
        try: await ha_setup_entry(f.integ, hass, entry)
        except Exception as e: return {"setup": repr(e)[:80]}, {}, {}
        await f._drain(hass, 60); coord = entry.runtime_data
        loaded = json.dumps(coord._ledger.as_dict(), sort_keys=True)
        for _ in range(n):
            await coord.async_refresh(); failed += not coord.last_update_success; await f._drain(hass, 60)
        await coord._async_save_ledger()
        await ha_unload_entry(f.integ, hass, entry); await f._drain(hass, 10)
    finally: storage.Store.async_load = old
    return {"setup": "ok", "failed": failed, "ledger": loaded}, dict(storage._DISK), dict(storage._VERSIONS)
def warn(): return [m for m in LOG if any(w in m for w in ("unread", "ahead", "not a mapping", "newer", "could not be read", "not persist"))]
cmd = sys.argv[1]
if cmd == "write":
    r, d, v = asyncio.run(boot({}, {}, 6)); json.dump([d, v], open(sys.argv[2], "w")); print("RESULT write", r["setup"], "failed", r["failed"], "stores", len(d), "warn", len(warn()))
elif cmd == "read":
    d, v = json.load(open(sys.argv[2])); r, d2, v2 = asyncio.run(boot(d, v))
    moved = [k.split("_", 3)[-1] for k in d if k in d2 and set(json.loads(d[k]) or {}) - set(json.loads(d2[k]) or {})]
    print("RESULT read", r["setup"], "failed", r.get("failed"), "stores", len(d), "version_moved", sum(v[k] != v2.get(k) for k in v), "root_keys_lost", moved, "store_warnings", len(warn()), warn()[:3])
else:
    d, v = json.load(open(sys.argv[2])); ok = lambda r: (r["setup"], r.get("failed"))
    part = sys.argv[3]
    if part == 'a':
        r0 = asyncio.run(boot(d, v))[0]; print("RESULT healthy", ok(r0), "warn", len(warn()))
        print("RESULT missing", ok(asyncio.run(boot({}, {}))[0]), "warn", len(warn()))
        res = {json.dumps(asyncio.run(boot(d, v, 0, order=i))[0], sort_keys=True) for i in range(12)}
        print("RESULT load_orders 12 seeds: distinct ledgers", len(res), "all ok", int(all('"failed": 0' in x for x in res)))
    if part in ('truncated', 'null_root'):
        for name, mk in [x for x in (("truncated", lambda t: t[: len(t) // 2]), ("list_root", lambda t: "[1]"), ("null_root", lambda t: "null")) if x[0] == part]:
            bad = 0; w = []
            for k in d:
                r = asyncio.run(boot({**d, k: mk(d[k])}, v, 1))[0]; bad += ok(r) != ("ok", 0); w.append(len(warn()))
            print(f"RESULT {name} each store alone: bad_setups={bad} of {len(d)} warnings={w}")
    if part == 'ahead':
        future = (dt_util.now() + timedelta(days=30)).isoformat()
        def ahead(t):
            import re; return re.sub(r'\d{4}-\d\d-\d\dT[\d:.]+(\+[\d:]+)?', future, t)
        da = {k: ahead(t) for k, t in d.items()}; save = storage.Store.async_save
        r, d1, v1 = asyncio.run(boot(da, v, 1)); print("RESULT ahead", ok(r), "docs_still_ahead", sum(future in t for t in d1.values()))
        async def boom(self, data): raise OSError(28, "ENOSPC")
        storage.Store.async_save = boom
        r, dk, _ = asyncio.run(boot(da, v, 1)); storage.Store.async_save = save
        print("RESULT ahead, every write fails (killed before the rename)", ok(r), "disk_unchanged", int(dk == da))
        r, d3, _ = asyncio.run(boot(dk, v, 1)); print("RESULT next boot after it", ok(r), "docs_still_ahead", sum(future in t for t in d3.values()))
