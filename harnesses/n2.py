import sys,os; sys.path.insert(0,os.path.dirname(__file__))
import n1; from n1 import *
import asyncio,numpy as np
from heatpump_optimizer import const as K
from heatpump_optimizer.inputs import InputReader
def drive(states,extra,cycles=3,bad_from=1,bad=None,dhw_on=True):
    """cycles updates 30 min apart; from bad_from the entities in bad replace states"""
    hass=FakeHass({})
    cfg={"weather_entity":"weather.home",K.CONF_PRICE_SOURCE:K.PRICE_SOURCE_ENTITY,K.CONF_PRICE_ENTITY:"sensor.price",K.CONF_INDOOR_TEMP_ENTITY:"sensor.in",K.CONF_OUTDOOR_TEMP_ENTITY:"sensor.out","optimization_interval":30,"optimization_horizon":24,**extra}
    async def fc(call): return {"weather.home":{"forecast":WX}}
    hass.services.async_register("weather","get_forecasts",fc)
    def put(i):
        hass.states.set("sensor.price",FakeState("1.0",unit="SEK/kWh",attributes={"raw_today":PRICE[:24],"raw_tomorrow":PRICE[24:48],"unit_of_measurement":"SEK/kWh"}))
        for e,v in(("sensor.in",20.4-0.1*i),("sensor.out",-5.0)): hass.states.set(e,FakeState(str(v),unit="°C"))
        hass.states.set("weather.home",FakeState("cloudy",attributes={"temperature":-5.0,"temperature_unit":"°C"}))
        for e,(v,u) in {**states,**((bad or {}) if i>=bad_from else {})}.items(): hass.states.set(e,FakeState(str(v),unit=u))
    async def go():
        du.freeze(T0+dt.timedelta(hours=8)); put(0)
        c=HeatPumpOptimizerCoordinator(hass,FakeEntry(data=cfg))
        for i in range(cycles):
            du.freeze(T0+dt.timedelta(hours=8,minutes=30*i)); put(i); await c._async_update_data()
        return c
    c=asyncio.run(go()); r=c._optimization_result
    h=c._power_headroom()
    return dict(pump=c._measured_power,house=c._measured_house_power,base=round(float(c._baseline_house_load(1)[0]),2),fuse=c._fuse_kw(),plan=round(sum(r.power_schedule)*c._opt_config.dt_hours,1),pmax=round(max(r.power_schedule),2),room=round(min(r.room_temp_trajectory),2),imm=c._immersion_active,kwh=round(c._energy_totals["total_energy_kwh"],1),head=(h.get("headroom_kw"),h.get("baseline_source")),slab=round(c._current_state.slab_temperature,1),probs=[(p.get("key"),p.get("problem")) if isinstance(p,dict) else str(p)[:60] for p in c._input_health.details()])
P={K.CONF_POWER_ENTITY:"sensor.p"}; H={K.CONF_HOUSE_POWER_ENTITY:"sensor.h"}
def arm(n,*a,**k): 
    try: print(n,drive(*a,**k))
    except Exception as e: print(n,"EXC",repr(e)[:300])
part=sys.argv[1]
if part=="fuse":
  for amps in (16,20):
    F={K.CONF_MAIN_FUSE_A:amps,K.CONF_MAIN_FUSE_PHASES:1 if amps==16 else 3,K.CONF_FUSE_GUARD_ENABLED:True}
    st={"sensor.p":(2000,"W"),"sensor.h":(3000,"W")}
    print("fuse A",amps)
    arm("  house+pump healthy  ",st,{**F,**P,**H})
    arm("  pump 65535 W        ",st,{**F,**P,**H},bad={"sensor.p":(65535,"W")})
    arm("  pump W declared kW  ",st,{**F,**P,**H},bad={"sensor.p":(2000,"kW")})
    arm("  pump unavailable    ",st,{**F,**P,**H},bad={"sensor.p":("unavailable","W")})
    arm("  pump only healthy   ",st,{**F,**P})
    arm("  pump only 65535     ",st,{**F,**P},bad={"sensor.p":(65535,"W")})
    arm("  house 65535 (null)  ",st,{**F,**P,**H},bad={"sensor.h":(65535,"W")})
if part=="real":
  # true readings of the largest set-ups the forms take (nameplate 20 kW electrical, 125 A)
  X={K.CONF_HEAT_PUMP_MAX_POWER:20.0,K.CONF_HEAT_PUMP_MIN_POWER:4.0,K.CONF_MAIN_FUSE_A:125,K.CONF_MAIN_FUSE_PHASES:3,K.CONF_FUSE_GUARD_ENABLED:True}
  arm("big pump 20+18 element, house 80 kW",{"sensor.p":(38,"kW"),"sensor.h":(80,"kW")},{**X,**P,**H})
  arm("same in W                          ",{"sensor.p":(38000,"W"),"sensor.h":(80000,"W")},{**X,**P,**H})
  T={K.CONF_THERMAL_POWER_ENTITY:"sensor.t"}
  for kw in (80,99.9,100.1,120): arm(f"thermal {kw} kW",{"sensor.p":(20,"kW"),"sensor.t":(kw,"kW")},{**X,**P,**T})
if part=="units":
  from heatpump_optimizer.const import FLOW_UNIT_TO_KG_S,POWER_UNIT_TO_KW
  def rd(key,v,u,how):
    r=InputReader(FakeHass({"sensor.x":FakeState(str(v),unit=u)}),{key:"sensor.x"}); g=getattr(r,how)(key); return g.value,g.problem
  tot=bad=0
  for u,f in FLOW_UNIT_TO_KG_S.items():
    for kg in (0.0,0.05,0.5,4.8,12.0,14.99): # 14.99 kg/s = 125 kW at 2 K
      for k in(K.CONF_FLOW_METER_ENTITY,K.CONF_HOUSE_FLOW_METER_ENTITY):
        v,p=rd(k,kg/f,u,"read_flow_kg_s"); tot+=1; ok=v is not None and abs(v-kg)<1e-6; bad+=not ok
        if not ok: print("REFUSED",u,kg,k,v,p)
    print(u,"16 kg/s ->",rd(K.CONF_FLOW_METER_ENTITY,16/f,u,"read_flow_kg_s"))
  print("flow true readings",tot,"refused",bad)
  tot=bad=0
  for u,f in POWER_UNIT_TO_KW.items():
    for key,vals in((K.CONF_POWER_ENTITY,(-1,0,5,20,38,59.9)),(K.CONF_THERMAL_POWER_ENTITY,(-3,0,20,80,99.9)),(K.CONF_ROOM_SOURCE_A_POWER_ENTITY,(0,50,59.9)),(K.CONF_HOUSE_POWER_ENTITY,(-30,86.25,150))):
      for kw in vals:
        v,p=rd(key,kw/f,u,"read_power_kw"); tot+=1; ok=v is not None and abs(v-kw)<1e-6; bad+=not ok
        if not ok: print("REFUSED",key,u,kw,v,p)
  print("power true readings",tot,"refused",bad)
  for u in("gal/min","BTU/h","ft³/min"): print(u,rd(K.CONF_FLOW_METER_ENTITY,5,u,"read_flow_kg_s"),rd(K.CONF_POWER_ENTITY,5,u,"read_power_kw"))
