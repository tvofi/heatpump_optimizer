"""V2 of D12-s3-01. The pump's OWN tank thermostat (on below 46 C, off at 52 C; 0.5 K/h loss + morning/evening draws)
charges; no scripted charge instants. Run from the tree: python3 $HOME/verify-D12-3/v01_thermostat_tank.py OUTDOOR [fix]
Metric: kWh of charge-only intervals (the meter reads the charge alone) published as space heat / all such kWh, one day.
`fix`: booked_dhw_share alone treats an idle split like a space split. Rig: the finder's ch.build/ch.solve only."""
import common, asyncio, sys
from datetime import timedelta
from unittest import mock
import cycle_houses as ch
from harness import FakeState
from heatpump_optimizer import heat_energy as he, coordinator as cm
from homeassistant.util import dt as dt_util
out=float(sys.argv[1]); fix="fix" in sys.argv
cfg={"tibber_token":"x","weather_entity":"weather.home","indoor_temp_entity":"sensor.in","outdoor_temp_entity":"sensor.out","dhw_enabled":True,
     "dhw_tank_volume":200.0,"heat_pump_power_entity":"sensor.p","dhw_temp_entity":"sensor.tank"}
dt_util.freeze(ch.T0); hass,entry,c=ch.build(cfg,{})
c._weather_forecast=[{**w,"temperature":out} for w in c._weather_forecast]
rows=[]; tank=50.0; on=False
def put(kw):
    n=dt_util.now()
    for e,v,u in (("in",21.5,"°C"),("out",out,"°C"),("tank",round(tank,1),"°C"),("p",kw,"kW")): hass.states.set("sensor."+e,FakeState(str(v),unit=u,last_updated=n))
orig=he.HeatEnergyMeter.booked_dhw_share
def patched(self,split,cap=None):
    a=self.attribution(split)
    if not a.observed and a.space<=0 and a.dhw<=0: return orig(self,(1.0,0.0),cap)
    return orig(self,split,cap)
async def go():
    global tank,on
    put(0.0); await c._async_update_data()
    for k in range(1,49):
        split=(c._pending_prediction or {}).get("split") or (0,0); b=dict(c._energy_totals)
        hour=(6+k/2)%24
        tank-=0.25+(3.5 if hour in (7.0,7.5,19.0,20.0) else 0)
        if tank<46: on=True
        ran=on
        if on: tank+=7.0; on=tank<52
        dt_util.freeze(ch.T0+timedelta(minutes=30*k)); put(2.0 if ran else 0.0); await c._async_update_data()
        if ran: rows.append((k,tuple(round(x,2) for x in split),round(c._energy_totals["space_energy_kwh"]-b["space_energy_kwh"],3),round(c._energy_totals["dhw_energy_kwh"]-b["dhw_energy_kwh"],3)))
ps=[mock.patch.object(cm,"_await_optimize",ch.solve)]+([mock.patch.object(he.HeatEnergyMeter,"booked_dhw_share",patched)] if fix else [])
for p in ps: p.start()
asyncio.run(go()); s=sum(r[2] for r in rows); d=sum(r[3] for r in rows); i=sum(r[2] for r in rows if sum(r[1])<=0)
print(rows); print(f"RESULT outdoor={out} fix={fix} charges={len(rows)} space_booked={s:.3f} idle_space_booked={i:.3f} charge_total={s+d:.3f} kWh share={s/(s+d):.3f}"); common.tail()
