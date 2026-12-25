from e1common import *
async def drive(k, preload=True, entry_id=""):
    """first write of a fresh install in flight; Off's restore starts after k event-loop turns; store and services suspend"""
    c = _PaCoord(_PA_TUYA, duties="s" * 16)
    c.entry = FakeEntry(entry_id=f"e1a10_{k}_{preload}{entry_id}")
    await off_restore.async_armed_entry(c.hass, c.entry, pa.CONSUMER) if preload else None
    held = await off_restore._armed_record(c.hass, c.entry) if preload else None
    async def turns():
        for _ in range(5): await asyncio.sleep(0)
    async def slow(fn, *a, **kw):
        await turns(); return await fn(*a, **kw)
    real_call = c.hass.services.async_call
    async def call(domain, service, data=None, **kw):
        await turns()
        out = await real_call(domain, service, data, **kw)
        v = data.get("option", data.get("value"))
        if v is not None: c.device(data["entity_id"], str(v))
        return out
    c.hass.services.async_call = call
    if held is not None:
        save = held.store.async_save
        held.store.async_save = lambda d: slow(save, d)
    original = state(c, "number.water_set")
    task = asyncio.ensure_future(pa.apply(c, at(0)))
    for _ in range(k): 
        if task.done(): break
        await asyncio.sleep(0)
    inflight = sorted(off_restore._RECORDS[c.entry].writing) if c.entry in off_restore._RECORDS else []
    armed_now = sorted(off_restore._RECORDS[c.entry].armed) if c.entry in off_restore._RECORDS else []
    unarmed = [x for x in inflight if x not in armed_now]
    c._mode = "off"
    await off_restore.async_restore(c.hass, c.entry, c._config, "mode_off")
    await task
    left = {e: state(c, e) for e in ("number.water_set", "number.dhw_set", "select.pump_mode")}
    return unarmed, (tuple(left.values()), tuple(off_restore.diagnostics(c.entry)["armed"])), task.done()
async def main():
    for preload in (True, False):
        res = [await drive(k, preload) for k in range(0, 120)]
        print(f"TARGET record preloaded={preload}: k with a key in flight but unarmed = {[ (k, r[0]) for k, r in enumerate(res) if r[0]]}")
        outcomes = {}
        for k, r in enumerate(res): outcomes.setdefault(r[1], []).append(k)
        for o, ks in outcomes.items(): print(f"   left(water,dhw,mode),armed={o} for k={ks[0]}..{ks[-1]} n={len(ks)}")
def ordinary():
    c = _PaCoord(_PA_TUYA, duties="s" * 16); c.entry = FakeEntry(entry_id="e1a10_ord"); run(c, 0)
    print("ORDINARY Off after the write landed:", off(c), state(c, "number.water_set"))
asyncio.run(main())
ordinary()
