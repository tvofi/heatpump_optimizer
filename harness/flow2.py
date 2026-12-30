"""flow.py <tree>: the valve's flow target per house, outdoor temperature and room target, printed as JSON. The same configs on every tree; base and main read valve_flow_set, head nzone_flow_set."""
import sys,json,os,itertools,dataclasses
EV=json.loads(sys.argv[2])
EV={k:tuple(map(tuple,v)) if isinstance(v,list) and v and isinstance(v[0],list) else (tuple(v) if isinstance(v,list) else v) for k,v in EV.items()}
tree=sys.argv[1]; os.chdir(tree); sys.path[:0]=['tests/hastub','tests','custom_components']
import numpy as np
from harness import FakeEntry
from heatpump_optimizer import thermal_model as tm, valve_store as vs, emitters as em, zone_groups as zg
B=dict(house_heat_loss_coefficient=.15,heat_pump_max_power=5.,mixing_valve_mode='smart_write',dhw_enabled=False,target_temperature=21.,min_temperature=19.,max_temperature=23.,buffer_tank_volume=300.)
TWO={**B,'two_zone_enabled':True,'lower_floor_temp_entity':'sensor.x','two_zone_mode':'on'}
E=lambda u,l:{'upper_floor_emitter':u,'lower_floor_emitter':l}
H={}
for u,l in itertools.product(('floor','radiators','fan_coils'),repeat=2):
    H[f'1z {l}']={**B,**E(l,l)}; H[f'2z {u}/{l}']={**TWO,**E(u,l)}
    H[f'2z direct {u}/{l}']={**TWO,**E(u,l),'topology_layout':'valve_upper_direct_slab'}
out={}
for n,c in H.items():
    try:
        p=tm.ThermalParameters.from_config(dict(FakeEntry(data=c).data)); p=dataclasses.replace(p,**EV); h=em.house_emitters(p)
        info=dict(two=p.two_zone_enabled,direct=p.slab_fed_direct,bend=float(h.bend))
        r=[]
        L=[p.heat_loss_coefficient] if not p.two_zone_enabled else [p.upper_floor_heat_loss,p.lower_floor_heat_loss]
        for o in(-15.,-5.,5.):
            for t in(20.,21.,23.):
                if hasattr(vs,'valve_flow_set'): f=vs.valve_flow_set(p,t,o,L[0],h.curve_ua,L[1] if len(L)>1 else 0.)
                else: f=vs.nzone_flow_set(p,np.array([L]),[o],[t])[0]
                r.append(float(f))
        out[n]=dict(info,flows=r)
    except Exception as e: out[n]={'error':f'{type(e).__name__} {str(e)[:120]}'}
print(json.dumps(out)); print([(f.name,str(f.type),str(f.default)) for f in dataclasses.fields(tm.ThermalParameters) if 'emitter' in f.name],file=sys.stderr)
