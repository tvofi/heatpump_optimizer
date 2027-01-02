"""null.py <tree> <out>: plan flow, 24 h walk and one solve over kinds of house, zones, tanks, valve modes and hot water."""
import sys,os,json,itertools,hashlib
tree,out=sys.argv[1:]; os.chdir(tree); sys.path[:0]=[tree+"/tests",tree+"/tests/hastub",tree+"/custom_components"]
import numpy as np
from heatpump_optimizer.thermal_model import ThermalParameters as P, ThermalModel as M, ThermalState as S
from heatpump_optimizer import const as C, emitters as E
from heatpump_optimizer.zone_physics import *
import heatpump_optimizer.thermal_model as T
from heatpump_optimizer.valve_store import _valve_draw_circuits as V
import dataclasses
W=T.WeatherSeries if hasattr(T,"WeatherSeries") else None
from profiles import *
r={}
kinds=["radiators","floor","fan_convectors"]
houses=[("one",k,None) for k in kinds]+[("two",a,b) for a in kinds for b in kinds]
for (hz,a,b),tank,valve,dhw in itertools.product(houses,["none","35","750","wood"],["none","manual","smart_read","smart_write"],[False,True]):
    cfg={C.CONF_TWO_ZONE_MODE:"on" if hz=="two" else "off",C.CONF_MIXING_VALVE_MODE:valve,C.CONF_DHW_ENABLED:dhw,
         C.CONF_ZONE_EMITTERS:{"house":[{"kind":a}]} if hz=="one" else {"upper":[{"kind":a}],"lower":[{"kind":b}]}}
    for key_,k_ in ((C.CONF_UPPER_EMITTER,a if hz=="two" else None),(C.CONF_LOWER_EMITTER,b or a)):
        if k_ in ("floor","radiators"): cfg[key_]=k_
    if tank in("35","750"): cfg[C.CONF_BUFFER_TANK_VOLUME]=float(tank)
    if tank=="wood": cfg.update({C.CONF_BUFFER_TANK_VOLUME:500.,C.CONF_WOOD_FURNACE_ENABLED:True,C.CONF_WOOD_TANK_VOLUME:500.})
    key="/".join(map(str,(hz,a,b,tank,valve,"dhw" if dhw else "-")))
    try:
        p=P.from_config(cfg); m=M(p)
        st=S(room_temperature=20.,upper_floor_temperature=20.,lower_floor_temperature=20.,slab_temperature=22.,buffer_tank_temperature=40.,outdoor_temperature=-10.)
        if p.wood_tank_volume and hasattr(st,"wood_tank_temperature"): st=dataclasses.replace(st,wood_tank_temperature=60.) if tank=="wood" else st
        tr=[]
        for i in range(96):
            st=m.simulate_step(st,3.0,-10.,dt_hours=.25); tr.append([st.room_temperature,st.upper_floor_temperature,st.lower_floor_temperature,st.slab_temperature,st.buffer_tank_temperature])
        fl=m.flow_target_for_indoor if hasattr(m,"flow_target_for_indoor") else None
        r[key]=dict(h=hashlib.sha256(json.dumps(tr).encode()).hexdigest(),end=tr[-1],cold=[min(x[1] for x in tr),min(x[2] for x in tr),min(x[0] for x in tr)])
    except Exception as e: r[key]=dict(err=repr(e)[:150])
json.dump(r,open(out,"w")); print(len(r),sum("err" in v for v in r.values()),next((v for v in r.values() if "err" in v),None))
