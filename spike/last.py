import sys,json,asyncio,os
from pathlib import Path
from collections import Counter,defaultdict
sys.path.insert(0,str(Path(__file__).parent)); import house as H,gen
rows=json.load(open(sys.argv[1]))["every accepted plant whole"]; R=[json.loads(l) for l in open(sys.argv[2])]; axes,_,spec=H.M.load_population()
sat=[r["i"] for r in R if (r["kwh"] or 0)>=135]; zero=[r["i"] for r in R if (r["kwh"] or 0)+(r["dhw_kwh"] or 0)<1e-6]; nosp=[r["i"] for r in R if (r["kwh"] or 0)<1e-6]
print("no heat at all",len(zero),"no space heat",len(nosp),"pump at its highest all the time",len(sat),"of size max",sum(rows[i]["house_size"]=="max" for i in sat),"neither",164-len(set(nosp)|set(sat)))
print("house size of rows",Counter(r["house_size"] for r in rows)); hs=next(e for e in spec["population"] if e.get("axis")=="house_size"); print(json.dumps(hs)[:400])
def has(**w): return sum(all(r.get(k)==v for k,v in w.items()) for r in rows)
P=[k for k in axes if k.startswith("CONF_")]; f=lambda s:[k for k in P if s in k]; print({s:f(s) for s in ("IMMERSION","BOOST","BACKUP","PV","HYBRID","ROOM","DHW_TEMP","SWITCH_ENTITY","MODE_ENTITY","DEFROST")})
asks={"return unit + on/off":dict(space_setpoint_unit="return",compressor_modulation="on_off"),"duty control + on/off":dict(pump_duty_mode="control",compressor_modulation="on_off"),"backup heater + on/off":dict(CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY="present",compressor_modulation="on_off"),
 "combi + switch":dict(hot_water="combi",CONF_HEAT_PUMP_SWITCH_ENTITY="present"),"combi coil + switch":dict(hot_water="combi",combi_tank="internal_coil",CONF_HEAT_PUMP_SWITCH_ENTITY="present"),"combi coil + mode select":dict(hot_water="combi",combi_tank="internal_coil",CONF_HEAT_PUMP_MODE_ENTITY="present"),"combi coil + own solar":dict(hot_water="combi",combi_tank="internal_coil",day="own solar"),
 "switch + own solar":dict(CONF_HEAT_PUMP_SWITCH_ENTITY="present",day="own solar"),"radiators + own solar":dict(emitter="radiators",day="own solar"),"hybrid + radiators":dict(emitter="radiators",CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY="present"),"combi + hybrid":dict(hot_water="combi",CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY="present"),"large tank + buffer probe":dict(tank_volume="max",hot_water="tank",CONF_BUFFER_TANK_TEMP_ENTITY="present"),"large tank + own solar":dict(tank_volume="max",hot_water="tank",day="own solar")}
print("known installs:",{k:has(**v) for k,v in asks.items()})
print("days x plants",Counter((r["day"]) for r in rows)); 
# files a house executes
base=str(Path.cwd()/"custom_components/heatpump_optimizer"); mon=sys.monitoring; reach={}
for i in (3,9,10,14,26,36,56,58,68,72):
    got=set(); mon.use_tool_id(3,"reach"); mon.register_callback(3,mon.events.PY_START,lambda c,o:(got.add((os.path.basename(c.co_filename),c.co_qualname)) if c.co_filename.startswith(base) else None,mon.DISABLE)[1]); mon.set_events(3,mon.events.PY_START); mon.restart_events()
    r=rows[i]; H.one((i,r,gen.config(r,spec))); mon.set_events(3,0); mon.free_tool_id(3); reach[i]=got
allf=set().union(*reach.values()); common=set.intersection(*reach.values()); print("functions any of ten houses runs",len(allf),"all ten run",len(common),"files",len({f for f,_ in allf}),"files all run",len(set.intersection(*[{f for f,_ in g} for g in reach.values()])))
c=Counter(f for g in reach.values() for f in g); print("functions run by one to five of ten",sum(1 for v in c.values() if v<=5))
