import sys,os,random,logging,json,itertools,time
R=os.getcwd(); sys.path[:0]=[R+"/custom_components"]
from heatpump_optimizer import zone_groups as z, entry_config as ec, const as c, store
from heatpump_optimizer.thermal_model import ThermalParameters as TP
rnd=random.Random(3); bad=0
for i in range(20000):
    kw=dict(room_thermal_mass=rnd.uniform(.1,90),slab_thermal_mass=rnd.choice([0,rnd.uniform(0,90)]),upper_floor_thermal_mass=rnd.uniform(.1,60),lower_floor_thermal_mass=rnd.uniform(.1,60),two_zone_enabled=i%2==0)
    p=TP(**kw); old=((p.upper_floor_thermal_mass+p.lower_floor_thermal_mass) if p.two_zone_enabled else p.room_thermal_mass)+p.slab_thermal_mass
    bad+= old!=p.envelope_thermal_mass
print("envelope mismatches",bad)
p=TP(two_zone_enabled=True); t=time.perf_counter(); [p.envelope_thermal_mass for _ in range(5000)]; print("us/call",(time.perf_counter()-t)/5000*1e6)
n=[];h=logging.Handler();h.emit=lambda r:n.append(1);ec._LOGGER.addHandler(h);ec._LOGGER.propagate=False
for _ in range(50): ec.EntryConfig.from_mapping({"zone_groups":[{"group_id":"X"}]})
print("warnings for 50 parses",len(n))
# non-ValueError escapes
base={"group_id":"a","label":"A","rooms":["sensor.a"],"adjacency":[["b",.1]],"actuation_slot":{"control_mode":"valve"},"sensor_entity":"sensor.q","emitter_kind":"direct","bypasses_valve":False,"comfort_day_c":21,"ua_share":1}
junk=[None,True,0,-1,1.5,float("nan"),10**400,"","x",[],{}, [[]],[{}],{"a":1},{1:2},b"x",(),[None],{"rooms":None},object()]
esc=[];adm=[]
for k in list(z.ZoneGroupSpec.__dataclass_fields__)+[7,None]:
  for j in junk:
    for wrap in (0,1):
      g={**base,k:j} if not wrap else {**base,"actuation_slot":{k:j}}
      try:
        out=z.deserialize_zone_groups([g,{"group_id":"b","label":""}]); back=z.serialize_zone_groups(out)
        if z.deserialize_zone_groups(json.loads(json.dumps(back)))!=out: esc.append(("notlossless",k,j))
        adm.append((k,repr(j)[:20],wrap))
      except ValueError: pass
      except Exception as e: esc.append((wrap,k,repr(j)[:20],type(e).__name__,str(e)[:60]))
for j in junk:
  try: ec.EntryConfig.from_mapping({"zone_groups":j})
  except Exception as e: esc.append(("entry",repr(j)[:20],repr(e)[:80]))
print("escapes",len(esc)); [print("  ",e) for e in esc[:20]]
print("admitted",adm)
# legacy storable at extremes
for kw in (dict(upper_floor_area_ratio=1.0),dict(upper_floor_area_ratio=0.0),dict(slab_thermal_mass=0.0),dict(slab_heat_transfer=0.0),dict(radiator_power_fraction=1.0),dict(radiator_power_fraction=0.0),dict(inter_zone_transfer=0.0),dict(solar_upper_fraction=1.0)):
  for tz in (True,False):
    try: z.deserialize_zone_groups(z.serialize_zone_groups(z.legacy_zone_groups(TP(two_zone_enabled=tz,**kw)))); r="ok"
    except ValueError as e: r=str(e)
    print(kw,"two" if tz else "one",r)
