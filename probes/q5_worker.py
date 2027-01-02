"""Real worker, real solve: a hybrid house reloaded while its solve runs, and idle. Wall time of the unload and kWh booked."""
import sys
from lv import *
REAL = C._await_off_loop
import q1_ends as Q
from q1_ends import *
C._await_off_loop = REAL
async def main():
    logging.disable(logging.CRITICAL); feed()
    for moment in ("idle", "solve"):
        storage._reset_store_disk(); dt_util.freeze(T0); h, e = House(st()), Entry(data=dict(HOUSES["hybrid"]))
        await H.ha_setup_entry(integration, h, e); await settle(h); c = e.runtime_data
        for m in (30, 60): await tick(h, c, m); await settle(h)
        dt_util.freeze(T0 + timedelta(minutes=72)); st(h)
        if moment == "solve":
            h.async_create_task(c.async_refresh()); await asyncio.sleep(0.8); dt_util.freeze(T0 + timedelta(minutes=77))
        t = time.monotonic(); await H.ha_unload_entry(integration, h, e)
        print("RESULT", moment, "unload_s", round(time.monotonic() - t, 2), "booked", kwh(), "escaped", h.escaped, flush=True); await settle(h)
asyncio.run(main())
