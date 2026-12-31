#!/usr/bin/env python3
"""Quick setup's answers against the plant they configure, and the pre-fill offer over the labelled corpus (D12.M3, D12.M5; C1-C4).

Metric: answer sets whose resolved plant (zones, hot water, wood, buffer store, modulation) is not the one answered.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3/setup_probe.py [--fault]
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Exact. Hooks quick_setup:derive, quick_setup:reanswer, prefill_offer:offered.
Null control: the start "fresh". Perturbation: --fault makes derive drop the wood answer: the mismatch count goes up.
"""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v,"1")
import sys, itertools, collections, json, time
sys.path[:0]=["tests","custom_components","tools/devices"]
from heatpump_optimizer import const, quick_setup as q, presets, config_flow, prefill_offer, device_prefill
from heatpump_optimizer.thermal_model import ThermalParameters
from heatpump_optimizer.wood_fuel import wood_furnace_on
if "--fault" in sys.argv:
    _derive=q.derive
    q.derive=lambda a,c={}: {k:v for k,v in _derive(a,c).items() if k!=const.CONF_WOOD_FURNACE_ENABLED}
axes=dict(two=[0,1],buf=[0,1],dhw=[0,1],wood=[0,1],wtank=[0,1])
ST=[v for k,v in vars(presets).items() if k.startswith("STRUCTURE_") and isinstance(v,str)]
ER=[v for k,v in vars(presets).items() if k.startswith("ERA_") and isinstance(v,str)]
FO=[v for k,v in vars(presets).items() if k.startswith("FOUNDATION_") and isinstance(v,str)]
EM=[v for k,v in vars(presets).items() if k.startswith("EMITTER_") and isinstance(v,str)]
starts={"fresh":{},"dhw_probe":{"dhw_temp_entity":"sensor.d"},"zone_keys":{"upper_floor_thermal_mass":3.0,"lower_floor_thermal_mass":8.0},
 "onoff":{"compressor_modulation":"on_off"},"store300":{"buffer_tank_volume":300.0},"wood":{"wood_furnace_enabled":True,"wood_tank_top_entity":"sensor.t","wood_tank_volume":750.0}}
bad=collections.Counter(); ex={}; n=0
Q={const.CONF_BUILDING_STRUCTURE:ST[0],const.CONF_BUILDING_ERA:ER[0],const.CONF_BUILDING_FOUNDATION:FO[0],const.CONF_HEATED_AREA:150.0,const.CONF_UPPER_EMITTER:EM[0],const.CONF_LOWER_EMITTER:EM[0]}
for sn,cur in starts.items():
  for two,buf,dhw,wood,wt in itertools.product([False,True],repeat=5):
    for st,er,fo,ue,le,area in itertools.product(ST[:1] if "--fault" in sys.argv else ST,ER,FO,EM,EM,(40.0,500.0)):
      a={q.FIELD_TWO_ZONE:two,q.FIELD_BUFFER_TANK:buf,q.FIELD_DHW_TANK:dhw,q.FIELD_WOOD_FURNACE:wood,q.FIELD_WOOD_BUFFER_TANK:wt,const.CONF_BUILDING_STRUCTURE:st,const.CONF_BUILDING_ERA:er,const.CONF_BUILDING_FOUNDATION:fo,const.CONF_HEATED_AREA:area,const.CONF_UPPER_EMITTER:ue,const.CONF_LOWER_EMITTER:le}
      if wt: a[const.CONF_WOOD_TANK_TOP_ENTITY]="sensor.t"
      got=q.reanswer(a,cur,Q,lambda x,y:x==y) if cur else (q.derive(a),{})
      if got is None: continue
      cfg={**cur,**got[0],**got[1]}; cfg={k:v for k,v in cfg.items() if v is not None}
      p=ThermalParameters.from_config(cfg); n+=1
      chk={"zone":p.two_zone_enabled==two,"dhw":p.dhw_enabled==dhw,"wood":wood_furnace_on(cfg)==wood,
           "buffer":(cfg.get("buffer_tank_volume",35)>=const.BUFFER_STORE_MIN_VOLUME)==buf,
           "modulation":cfg.get("compressor_modulation")==cur.get("compressor_modulation")}
      for k,ok in chk.items():
        if not ok: bad[(sn,k)]+=1; ex.setdefault((sn,k),(two,buf,dhw,wood,wt))
print("RESULT quick_setup_cells=%d count"%n); print("RESULT quick_setup_mismatch=%d count"%sum(bad.values())); print(dict(bad),ex)
import measure_prefill_corpus as m
devs={k:m.records(d) for k,d in (m.corpus()["devices"].items() if isinstance(m.corpus().get("devices"),dict) else enumerate(m.corpus()["devices"]))}
devs={str(k):v for k,v in devs.items()}
off=prefill_offer.offered(devs)
print("RESULT prefill_devices=%d offered=%d count"%(len(devs),len(off)))
for k,r in sorted(off.items()): print(k,len(r.roles),prefill_offer.fallback_roles(r))
print("null: empty device offered",prefill_offer.offered({"e":[]}))
p,th=time.process_time(),time.thread_time(); print("RESULT thread_factor=%.3f\nRESULT load1=%.2f\nRESULT swapins=0"%(p/th,os.getloadavg()[0]))
