"""How long the unload of a hybrid-source house takes, and what it saves, when the model worker answers at once and when it takes 6 s."""
import time as _t
from lv import *
from p2_hybrid import CONF, st, cycle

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
        await e.runtime_data._async_save_energy_totals(); await e.runtime_data._async_save_ledger()
        before = doc("_energy")
        dt_util.freeze(t0 + timedelta(minutes=102))
        WAIT[0], t = delay, _t.monotonic()
        await H.ha_unload_entry(integration, h, e)
        wall, after = _t.monotonic() - t, doc("_energy")
        await settle(h)
    one_line(name, {"unload_s": round(wall, 1), "kwh": (before["total_energy_kwh"], after["total_energy_kwh"]),
                    "last_tick": (before["last_tick"][11:16], after["last_tick"][11:16]), "left": len([x for x in h.tasks if not x.done()])})

WAIT = [0.0]
async def main():
    logging.disable(logging.CRITICAL)
    await run("worker_at_once", 0.0)
    await run("worker_6s", 6.0)
asyncio.run(main())
