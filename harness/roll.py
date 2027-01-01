"""Reviewer's own: the product's own rollback call after the update, with a snapshot the old release took."""
import asyncio, sys
src = open(__file__.replace("roll.py", "life.py")).read().rsplit("async def main", 1)[0]; exec(src)
from homeassistant.util import dt as dt_util
async def main():
    h, e = home(.5); c = await start(h, e, {"comfort": REC(.5)})
    pay = c._learner_snapshot_payloads(); pay["comfort"].pop("per_currency", None)  # as 12.0.0 writes it
    c._snapshot_ring.take(dt_util.now(), pay, {"temperature_bias": 0.1}, True)
    await c._async_save_snapshots()
    await cycle(c); print("update restates", w(e), force(c))
    e.options = {**e.options, "comfort_weight": .5}; c = await start(h, e); await c._async_load_snapshots() if hasattr(c, "_async_load_snapshots") else None
    await cycle(c); print("owner sets 0.5 again, new scale", w(e), force(c))
    print("restored:", await c.async_restore_learned_snapshot()); print("right after", w(e), force(c))
    await cycle(c); print("next cycle", w(e), force(c))
asyncio.run(main())
