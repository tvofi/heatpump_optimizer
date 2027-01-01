"""V2 of D12-s3-02. Whole 2 h boost (the default press), unmetered 5 kW pump. Run: python3 $HOME/verify-D12-3/v02_boost_kwh.py
Metric: kWh the published total gains over the 2 h / (2 h x 5 kW), and the kWh above it. `fix` arm caps the booking, not the
overlay. Null: no boost. Rig: the finder's ch.build/ch.solve only."""
import common, asyncio
from datetime import timedelta
from unittest import mock
import cycle_houses as ch
from harness import FakeState
from heatpump_optimizer import boost, coordinator as cm
from homeassistant.util import dt as dt_util
def run(chans,fix=False,pmax=5.0):
    cfg={"tibber_token":"x","weather_entity":"weather.home","indoor_temp_entity":"sensor.in","outdoor_temp_entity":"sensor.out","dhw_temp_entity":"sensor.tank",
         "dhw_enabled":True,"dhw_tank_volume":200.0,"heat_pump_max_power":pmax}
    dt_util.freeze(ch.T0); hass,_,c=ch.build(cfg,{}); marks=[]
    real=cm._planned_split
    def cap(p):
        s,d=real(p); return (min(s,max(0.0,pmax-d)),d)
    async def go():
        for k in range(6):
            n=ch.T0+timedelta(minutes=30*k); dt_util.freeze(n)
            for e,v in (("in",21.0),("out",-3.0),("tank",45.0)): hass.states.set("sensor."+e,FakeState(str(v),unit="°C",last_updated=n))
            if k==1:
                for x in chans: await boost.set_channel(c,x,True,refresh=False)
            await c._async_update_data(); marks.append(c._energy_totals["total_energy_kwh"])
    ps=[mock.patch.object(cm,"_await_optimize",ch.solve)]+([mock.patch.object(cm,"_planned_split",cap)] if fix else [])
    for p in ps: p.start()
    try: asyncio.run(go())
    finally:
        for p in ps: p.stop()
    return marks[5]-marks[1]
for ch_ in ((),("dhw",),("space",),("space","dhw")):
    a,b=run(ch_),run(ch_,True); print(f"RESULT channels={ch_} booked={a:.2f} kWh in 2 h, possible=10.00, ratio={a/10:.3f} above={max(0,a-10):.2f}; capped={b:.2f}",flush=True)
common.tail()
