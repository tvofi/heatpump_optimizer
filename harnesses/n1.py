# N1: a stored supply-off text that main ignores on weekdays now overlaps a hot-water window. usage: n1.py ; cwd = tree
import os,sys,asyncio,datetime as dt,logging
for k in("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS"):os.environ[k]="1"
sys.dont_write_bytecode=True
sys.path[:0]=[os.path.abspath(p) for p in("tests/hastub","tests","custom_components")]
sys.path.insert(0,os.environ["PRH"])
from zoneinfo import ZoneInfo
logging.disable(logging.CRITICAL)
from homeassistant.util import dt as du
TZ=ZoneInfo("Europe/Stockholm"); du.DEFAULT_TIME_ZONE=TZ
from harness import FakeHass,FakeState,FakeEntry
from heatpump_optimizer import const
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
T0=dt.datetime(2026,1,12,0,0,tzinfo=TZ)  # a Monday
PRICE=[{"start":(T0+dt.timedelta(hours=h)).isoformat(),"value":1.0+(0.5 if h%24 in(7,8,17,18) else 0)} for h in range(72)]
WX=[{"datetime":(T0+dt.timedelta(hours=h)).isoformat(),"temperature":-5.0,"wind_speed":3.0,"precipitation":0.0,"solar_irradiance":0.0} for h in range(96)]
def run(off=None,dhw="06:00-08:00",tank=48.0,extra=None):
    hass=FakeHass({})
    cfg={"weather_entity":"weather.home",const.CONF_PRICE_SOURCE:const.PRICE_SOURCE_ENTITY,const.CONF_PRICE_ENTITY:"sensor.price",const.CONF_INDOOR_TEMP_ENTITY:"sensor.in",const.CONF_OUTDOOR_TEMP_ENTITY:"sensor.out",const.CONF_DHW_TEMP_ENTITY:"sensor.dhw",const.CONF_DHW_TANK_VOLUME:200.0,const.CONF_DHW_ENABLED:True,const.CONF_DHW_SCHEDULE_ENABLED:True,const.CONF_DHW_WINDOWS:dhw,"optimization_interval":30,"optimization_horizon":24,**(extra or {})}
    if off: cfg[const.CONF_QUIET_OFF_WINDOWS]=off
    async def fc(call): return {"weather.home":{"forecast":WX}}
    hass.services.async_register("weather","get_forecasts",fc)
    hass.states.set("sensor.price",FakeState("1.0",unit="SEK/kWh",attributes={"raw_today":PRICE[:24],"raw_tomorrow":PRICE[24:48],"unit_of_measurement":"SEK/kWh"}))
    for e,v in(("sensor.in",21.0),("sensor.out",-5.0),("sensor.dhw",tank)): hass.states.set(e,FakeState(str(v),unit="°C"))
    hass.states.set("weather.home",FakeState("cloudy",attributes={"temperature":-5.0,"temperature_unit":"°C"}))
    async def go():
        du.freeze(T0+dt.timedelta(minutes=5))
        c=HeatPumpOptimizerCoordinator(hass,FakeEntry(data=cfg))
        await c._async_update_data(); return c
    c=asyncio.run(go()); r=c._optimization_result
    return c,r
def show(tag,c,r):
    d=c._opt_config.dt_hours; sp=list(r.power_schedule); hw=list(r.dhw_power_schedule or [0]*len(sp)); tk=list(getattr(r,"dhw_temp_trajectory",[]) or [])
    n=int(1/d); hr=lambda a,h:sum(a[h*n:(h+1)*n])*d
    offh=[h for h in range(24) if hr(sp,h)+hr(hw,h)<1e-6]
    sl=lambda a,b:[round(float(x),1) for x in tk[a*n:b*n+1]]
    rt=list(r.room_temp_trajectory)
    print(tag,r.status,"space",round(sum(sp)*d,2),"dhw",round(sum(hw)*d,2),"idle hours",offh,"| dhw by hour",{h:round(hr(hw,h),2) for h in range(24) if hr(hw,h)>1e-3})
    print("    tank 06-08:",sl(6,8)[::2],"room min",round(min(rt),2),"breach",(getattr(r,'predictive_info',None) or {}).get('dhw_floor_breach_c'),"mode_blocked",(getattr(r,'predictive_info',None) or {}).get('mode_blocked_dhw'))
    return sp+hw
if __name__=="__main__":
    A="05:00-09:00, weekend 22:00-23:00"; Bq="weekend 22:00-23:00, 05:00-09:00"
    for tank in (48.0,38.0):
        print("tank",tank)
        n=show(" none        ",*run(None,tank=tank)); a=show(" typed first ",*run(A,tank=tank)); b=show(" typed last  ",*run(Bq,tank=tank))
        print("  typed-first == typed-last:",a==b,"  typed-first == none:",a==n)
    L="05:00-23:00, weekend 22:00-23:00"; print("off 05-23 all day"); show(" long        ",*run(L)); show(" long ctrl   ",*run("weekend 22:00-23:00, 05:00-23:00"))
    print("dhw text too"); show(" dhw first",*run("05:00-09:00, weekend 22:00-23:00",dhw="06:00-08:00, weekend 09:00-10:00"))
    from heatpump_optimizer.quiet_windows import save_overlap
    import inspect; print(inspect.signature(save_overlap))
