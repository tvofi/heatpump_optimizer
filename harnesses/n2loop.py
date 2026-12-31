# closed loop: the pump runs what the plan's first step commands; both meters read the simulated truth. n2loop.py <fault> <amps|0>
import sys,os; sys.path.insert(0,os.path.dirname(__file__))
from n1 import *
from heatpump_optimizer import const as K
fault,amps=sys.argv[1],int(sys.argv[2]); hours=int(sys.argv[3]) if len(sys.argv)>3 else 24
phases=int(sys.argv[4]) if len(sys.argv)>4 else 1; OTHER=float(sys.argv[5]) if len(sys.argv)>5 else 1.0
def main():
    hass=FakeHass({})
    cfg={"weather_entity":"weather.home",K.CONF_PRICE_SOURCE:K.PRICE_SOURCE_ENTITY,K.CONF_PRICE_ENTITY:"sensor.price",K.CONF_INDOOR_TEMP_ENTITY:"sensor.in",K.CONF_OUTDOOR_TEMP_ENTITY:"sensor.out","optimization_interval":30,"optimization_horizon":12,K.CONF_POWER_ENTITY:"sensor.p",K.CONF_HOUSE_POWER_ENTITY:"sensor.h"}
    if amps: cfg.update({K.CONF_MAIN_FUSE_A:amps,K.CONF_MAIN_FUSE_PHASES:phases,K.CONF_FUSE_GUARD_ENABLED:True})
    async def fc(call): return {"weather.home":{"forecast":WX}}
    hass.services.async_register("weather","get_forecasts",fc)
    room,slab,pump=21.0,25.5,1.5; tr=[];kwh=0;over=0;peak=0
    async def go():
        nonlocal room,slab,pump,kwh,over,peak
        c=None
        for i in range(hours*2):
            du.freeze(T0+dt.timedelta(minutes=30*i+1))
            hass.states.set("sensor.price",FakeState("1.0",unit="SEK/kWh",attributes={"raw_today":PRICE[:24],"raw_tomorrow":PRICE[24:48],"unit_of_measurement":"SEK/kWh"}))
            hass.states.set("sensor.in",FakeState(str(round(room,2)),unit="°C")); hass.states.set("sensor.out",FakeState("-5.0",unit="°C"))
            hass.states.set("weather.home",FakeState("cloudy",attributes={"temperature":-5.0,"temperature_unit":"°C"}))
            v,u=pump*1000,"W"
            if fault=="unit" : u="kW"
            if fault=="glitch" and i%8==4: v=65535
            if fault=="gone": v="unavailable"
            hass.states.set("sensor.p",FakeState(str(v),unit=u)); hass.states.set("sensor.h",FakeState(str((OTHER+pump)*1000),unit="W"))
            if c is None: c=HeatPumpOptimizerCoordinator(hass,FakeEntry(data=cfg))
            await c._async_update_data()
            pump=float(c._current_action.get("power",0.0)); kwh+=pump/2; tot=OTHER+pump; peak=max(peak,tot)
            f=amps*phases*.23; over+=bool(amps and tot>f+1e-6)
            for _ in range(30):
                q=.8*(slab-room); slab+=(2.45*pump-q)/5/60; room+=(q-.15*(room+5))/10/60
            tr.append(room)
    asyncio.run(go())
    print(f"{fault:8s} {amps}A x{phases} other={OTHER}: room min {min(tr):.2f} mean {sum(tr)/len(tr):.2f} end {tr[-1]:.2f} | pump {kwh:.1f} kWh | half-hours over the fuse {over} | peak {peak:.2f} kW",flush=True)
main()
