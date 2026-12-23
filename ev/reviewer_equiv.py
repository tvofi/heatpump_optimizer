"""Old readers (helper of d256b6c3, wave-1 parent) against the merged ones: wood volume in setup_topology and in the plant part."""
import sys, json
root=sys.argv[1]; sys.path[:0]=[root+"/tests/hastub", root+"/custom_components"]
from heatpump_optimizer import topology as t, const as c
vals=[None,"",0,0.0,"0",-0.0,-5,1,30,"750",750.0,"750,5","abc",float("nan"),float("inf"),"nan",True,False,[],{},1e9]
base={c.CONF_WOOD_FURNACE_ENABLED:True,c.CONF_TWO_ZONE_MODE:"on",c.CONF_MIXING_VALVE_MODE:"manual",c.CONF_BUFFER_TANK_VOLUME:500.0,c.CONF_DHW_ENABLED:True,"wood_tank_top_entity":"sensor.w"}
out=[]
for v in ["<absent>"]+vals:
    cfg=dict(base); 
    if v!="<absent>": cfg[c.CONF_WOOD_TANK_VOLUME]=v
    try:
        d=t.describe_setup(cfg); part=[p.get("volume_l") for p in d["plant"]["parts"] if p["id"]=="wood_tank"]
        out.append([repr(v),d["wood"]["volume_l"],part])
    except Exception as e: out.append([repr(v),type(e).__name__,str(e)[:80]])
for o in out: print(json.dumps(o))
