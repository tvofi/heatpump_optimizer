import sys; sys.path.insert(0, sys.argv[1])
from rig import *
from datetime import datetime
from homeassistant.helpers.storage import _reset_store_disk
async def main(spec):
    _reset_store_disk()
    hass, entry = make({})
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set("sensor.prices", FakeState("1", attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": (0.05 if 18 <= dt_util.as_local(now + timedelta(hours=h)).hour < 23 else 2.0)} for h in range(48)]}))
    await setup(hass, entry); await cycle(entry)
    r = await hass.services.async_call("heatpump_optimizer","apply_schedule",{"quiet_off_windows":spec})
    await reload(hass, entry); d=await cycle(entry)
    byday={}
    for row in d["schedule"]:
        t=dt_util.as_local(datetime.fromisoformat(row["time"]))
        if 18<=t.hour<23:
            k=t.strftime("%a"); byday.setdefault(k,[0,0]); byday[k][0]+=1; byday[k][1]+= row["power"]>0.01
    print(spec, r, "now", dt_util.now().strftime("%a %H:%M"), "steps 18-23 (n, on):", byday)
for s in ["weekend 18:00-23:00","weekdays 18:00-23:00","18:00-23:00",""]:
    asyncio.run(main(s))
