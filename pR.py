"""F2 as a house lives it: a first life that settles and saves, then Home Assistant starts again with the weather silent.
No thermometer. Also: a start with nothing ever known, and the start after that one. Truth -15 degC."""
from rig2 import *
from homeassistant.helpers import storage
T = -15.0
def see(co):
    st = co._ctx._current_state; p = co._pending_prediction or {}
    return f"state={st.outdoor_temperature} kWh12={kwh12(co)} sample={p.get('outdoor')}"
def newest(co): return [getattr(s, "outdoor_temp", None) if not isinstance(s, dict) else s.get("outdoor_temp") for s in list(co._accuracy.samples)[-2:]] if hasattr(co._accuracy, "samples") else None
async def life(tag, start, silent, cycles, entry):
    hass = LoopHass({}); co = None
    for k in range(cycles):
        now = start + timedelta(minutes=30 * k); sensors(hass, now); weather(hass, now, T, {"weather.home": {"forecast": [] if silent else rows_of(now, T)}}, available=not silent)
        if co is None:
            co = make(hass, entry, now, skip_first_solve=True); co.data = await co._async_update_data(); await settle(hass)  # as the entry's setup does
            print(f"{tag} setup   state={co._ctx._current_state.outdoor_temperature}", flush=True)
        dt_util.freeze(now); set_prices(co, prices(now)); co.data = await co._async_update_data(); await settle(hass)
        print(f"{tag} cycle {k} {see(co)} saved outdoors={newest(co)}", flush=True)
    for name in ("async_flush", ):
        pass
    await co._async_save_accuracy() if hasattr(co, "_async_save_accuracy") else await co._accuracy_store.async_save(co._accuracy.to_dict())
    return co
async def main():
    print("TREE", "head" if HEAD else "base")
    logs = Logs(); logging.getLogger().addHandler(logs)
    storage._reset_store_disk(); e = FakeEntry(data=dict(BASE), entry_id="aa")
    await life("first life, weather live   ", NOW, False, 3, e)
    await life("start again, weather silent", NOW + timedelta(hours=3), True, 2, e)
    storage._reset_store_disk(); e = FakeEntry(data=dict(BASE), entry_id="bb")
    await life("never known, weather silent", NOW, True, 3, e)
    await life("the start after that one   ", NOW + timedelta(hours=3), True, 2, e)
    await life("the weather is back        ", NOW + timedelta(hours=6), False, 2, e)
    for r in logs.rows: print("LOG", r[0], r[2][:200])
asyncio.run(main())
