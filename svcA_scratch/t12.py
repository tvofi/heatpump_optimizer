import sys; sys.path.insert(0, sys.argv[1])
from rig import *
from homeassistant.helpers.storage import _reset_store_disk
from heatpump_optimizer.sensor import PredictionAccuracySensor
async def main():
    _reset_store_disk()
    hass, entry = make({"heat_pump_power_entity":"sensor.power"}, states={"sensor.power":FakeState("0.3", attributes={"unit_of_measurement":"kW"})})
    await setup(hass, entry)
    c=entry.runtime_data
    await cycle(entry)
    print("pending", {k:c._pending_prediction.get(k) for k in ("power","predicted_temp")}, "diag", c._pending_prediction.get("diag") and {k: (v if not hasattr(v,'__len__') or len(str(v))<200 else '...') for k,v in c._pending_prediction["diag"].items()})
    c._pending_prediction['when'] -= timedelta(minutes=30)
    hass.states.set("sensor.outdoor", FakeState("4.0"))
    await cycle(entry)
    print("record", c._last_interval_record and c._last_interval_record["realised"])
    r = await hass.services.async_call("heatpump_optimizer","diagnose_interval",{})
    print("resp", str(r)[:600])
asyncio.run(main())
