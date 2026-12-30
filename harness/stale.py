"""stale.py <checkout>: the real InputReader; a pump off, or a house flow meter at 0, for N minutes; also 'unavailable'."""
import sys,os; R=sys.argv[1]; os.chdir(R); sys.path[:0]=[R+"/tests",R+"/tests/hastub",R+"/custom_components"]
from datetime import datetime,timedelta,timezone
from harness import FakeHass,FakeState
from heatpump_optimizer import inputs,const as K,slab_seed,valve_store as V,circulation as C
from heatpump_optimizer.thermal_model import ThermalModel,ThermalParameters,ThermalState
now=datetime.now(timezone.utc); cfg={K.CONF_SPACE_PUMP_ENTITY:"switch.p",K.CONF_HOUSE_FLOW_METER_ENTITY:"sensor.f",K.CONF_VALVE_OUTLET_TEMP_ENTITY:"sensor.o",K.CONF_BUFFER_TANK_TEMP_ENTITY:"sensor.t",K.CONF_INDOOR_TEMP_ENTITY:"sensor.r",K.CONF_BUFFER_TANK_VOLUME:500.,"mixing_valve_mode":"manual"}
p=ThermalParameters(mixing_valve_mode="manual",buffer_tank_volume=500.); m=ThermalModel(p); st=ThermalState(room_temperature=20.6,outdoor_temperature=3.)
for lab,pump,flow in (("pump off","off",None),("meter 0","on","0"),("meter 0, no pump",None,"0"),("both run","on","15"),("pump unavailable","unavailable",None),("no sensor",None,None)):
  for age in (1,45,600):
    h=FakeHass(); old=now-timedelta(minutes=age)
    S=lambda e,v,u,t: h.states.set(e,FakeState(v,last_updated=t,unit=u))
    S("sensor.o","22","°C",now);S("sensor.t","45","°C",now);S("sensor.r","20.6","°C",now)
    c=dict(cfg)
    if pump: S("switch.p",pump,None,old)
    else: c.pop(K.CONF_SPACE_PUMP_ENTITY)
    if flow: S("sensor.f",flow,"L/min",old)
    else: c.pop(K.CONF_HOUSE_FLOW_METER_ENTITY)
    r=inputs.InputReader(h,c); sh=V.ValveCurveShift()
    f=C._Flow(); out=[]
    for i in range(6):
        f=C._flow(h,c,p,f)
        kw={"loop_still":f.told is not None}
        try: out.append(V.observe_valve_shift(sh,r,m,st,1+i*.5,**kw))
        except TypeError: out.append(V.observe_valve_shift(sh,r,m,st,1+i*.5))
    print(f"{lab:18s} age {age:4d} min: loop_stopped {slab_seed.loop_stopped(r)}; shift per 30 min cycle",[round(x,1) for x in out])
