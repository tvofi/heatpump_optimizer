"""Two passes meet the arbiter record's first read. Metric second_saw_empty: 1 when the second goes on before the stored slots are in.
--null: the second comes after the read."""
from common import *
from heatpump_optimizer import arbiter_record as ar
async def main():
    held, hass = ar.ArbiterState(), so.FakeHass()
    class Store:
        bounded = ()
        async def async_load(self):
            await asyncio.sleep(0.05); return {"night_before": {"silent": True}, "written": {}, "dropped": {}, "log": []}
    first = asyncio.ensure_future(ar.load_record(held, Store, hass))
    await asyncio.sleep(0.1 if "--null" in sys.argv else 0.01)
    await ar.load_record(held, Store, hass); seen = dict(held.night_before); held.night_before["silent"] = False
    await first
    print(f"RESULT second_saw_empty={int(not seen)} seen={seen} after={held.night_before}")
asyncio.run(main())
