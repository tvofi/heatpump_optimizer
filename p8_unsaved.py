"""What a hybrid-source house's unload leaves on disk, with nothing saved by hand before it: the model worker answers at once, or after 6 s."""
import json
import time as _t
from lv import *
from p2_hybrid import CONF, st, cycle

WAIT = [0.0]

def disk():
    d = next(v for k, v in vars(storage).items() if isinstance(v, dict) and "disk" in k.lower())
    return {k: json.dumps(v, sort_keys=True, default=str) for k, v in d.items()}

def pick(d):
    return None if not d else (d.get("total_energy_kwh"), str(d.get("last_tick"))[11:16])

async def run(name, delay):
    storage._reset_store_disk(); feed()
    async def worker(hass, fn, *a):
        await asyncio.sleep(WAIT[0])
        return fn(*a)
    C._await_off_loop = worker
    WAIT[0] = 0.0
    t0 = datetime(2026, 12, 10, 1, 0, 5, tzinfo=timezone.utc)
    dt_util.freeze(t0)
    h, e = Hass(st()), Entry(data=dict(CONF))
    with no_refresh():
        await H.ha_setup_entry(integration, h, e); await settle(h)
        for k in (1, 2, 3):
            await cycle(e.runtime_data, h, t0 + timedelta(minutes=30 * k))
        before, d0 = pick(doc("_energy")), disk()
        dt_util.freeze(t0 + timedelta(minutes=102))
        WAIT[0], t = delay, _t.monotonic()
        await H.ha_unload_entry(integration, h, e)
        wall = _t.monotonic() - t
        after, d1 = pick(doc("_energy")), disk()
        await settle(h)
    one_line(name, {"unload_s": round(wall, 1), "energy": (before, after), "stores_written_by_the_unload": sorted(k[-28:] for k in d1 if d1[k] != d0.get(k))})

async def main():
    logging.disable(logging.CRITICAL)
    await run("worker_at_once", 0.0)
    await run("worker_6s", 6.0)
asyncio.run(main())
