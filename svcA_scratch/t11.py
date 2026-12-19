import sys; sys.path.insert(0, sys.argv[1])
from rig import *
from homeassistant.helpers.storage import _reset_store_disk
from heatpump_optimizer.sensor import PredictionAccuracySensor
async def main():
    _reset_store_disk()
    hass, entry = make({})
    await setup(hass, entry)
    c=entry.runtime_data
    for i in range(3):
        if c._pending_prediction: c._pending_prediction['when'] -= timedelta(minutes=30)
        await cycle(entry)
        print("cycle",i,"record", c._last_interval_record is not None, "mae", (c.data.get("accuracy") or {}).get("temperature_mae"))
    r = await hass.services.async_call("heatpump_optimizer","diagnose_interval",{})
    print("resp", str(r)[:300])
    s = PredictionAccuracySensor(c, entry)
    print("sensor available", s.available, "attr last_diagnosis", str(s.extra_state_attributes.get("last_diagnosis"))[:200])
asyncio.run(main())
