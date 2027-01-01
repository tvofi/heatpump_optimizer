import sys,pickle,random,itertools
sys.path[:0]=['tests/hastub','tests','custom_components','.']
import numpy as np
from heatpump_optimizer import thermal_model as tm, sysid, valve_store as vs, zone_groups as zg, const as c, emitters as em
if len(sys.argv)>2:
    _sr=vs.slab_at_rest; f=lambda *a:_sr(*a)*(1+4e-16); vs.slab_at_rest=f; sysid.slab_at_rest=f
out={}; n={'top':0,'top_none':0,'held_mixed':0,'held_err':0,'top_err':0}
S=lambda s:repr([getattr(s,k) for k in('zone_temperatures','zone_slab_temperatures','room_temperature','slab_temperature','upper_floor_temperature','lower_floor_temperature','upper_slab_temperature','buffer_tank_temperature')])
kinds=['radiators','floor','fan_coils','both','radiators_and_floor']
import heatpump_optimizer.presets as pr
K=['floor','radiators','fan_convectors']; print('kinds',K)
for i,(u,l,mode,vol) in enumerate(itertools.product(K,K,['manual','smart_read','smart_write'],[100.,750.])):
    for rep in range(4):
        R=random.Random(1000*i+rep)
        cfg={c.CONF_TWO_ZONE_MODE:'on',c.CONF_UPPER_EMITTER:u,c.CONF_LOWER_EMITTER:l,c.CONF_MIXING_VALVE_MODE:mode,c.CONF_BUFFER_TANK_VOLUME:vol}
        if rep>=2: cfg[c.CONF_ZONE_EMITTERS]={z:[{'kind':k1,'size':1.0},{'kind':k2,'size':.5}] for z,k1,k2 in (('upper',u,l),('lower',l,'radiators' if l=='floor' else 'floor'))}
        try: p=tm.ThermalParameters.from_config(cfg)
        except Exception as e: n['held_err']+=1; continue
        m=tm.ThermalModel(p); h=em.house_emitters(p); o=R.uniform(-20,10)
        if bool(h.bend) or not h.alone: n['held_mixed']+=1
        try: s,q=sysid._held_groups(m,R.uniform(19,23),o); out[i,rep,'h']=(S(s),repr(q))
        except Exception as e: n['held_err']+=1; out[i,rep,'h']=repr(e)
        st=tm.ThermalState(buffer_tank_temperature=45.0,room_temperature=20.,upper_floor_temperature=20.,lower_floor_temperature=19.5)
        try:
            r=vs.valve_top_equilibrium(m,st,o,1.0,0.0,0.1); out[i,rep,'t']=None if r is None else S(r); n['top' if r else 'top_none']+=1
        except Exception as e: n['top_err']+=1; out[i,rep,'t']=repr(e)
for i in range(600):
    R=random.Random(i); k=R.randint(2,8); sh=[R.random()+.1 for _ in range(k)]; t=sum(sh)
    g=[]
    for z in range(k):
        slab=R.random()<.5
        g.append(zg.ZoneGroupSpec(f'g{z}',f'z{z}',thermal_mass_kwh_per_k=R.uniform(1,5),ua_share=sh[z]/t,emitter_kind='slab' if slab else 'radiator',**({'slab_mass_kwh_per_k':R.uniform(1,6),'slab_transfer_kw_per_k':R.uniform(.1,1)} if slab else {})))
    p=tm.replace(tm.ThermalParameters(mixing_valve_mode='manual'),zone_groups=tuple(g)) if hasattr(tm,'replace') else __import__('dataclasses').replace(tm.ThermalParameters(mixing_valve_mode='manual'),zone_groups=tuple(g))
    m=tm.ThermalModel(p); st=tm.ThermalState(zone_temperatures=tuple(R.uniform(17,23) for _ in g),zone_slab_temperatures=tuple(R.uniform(19,26) for _ in g))
    dc=[vs.DrawingCircuit(R.uniform(.05,.4),R.uniform(30,60),20.0,R.choice([0.0,0.0,.3])) for _ in g]
    r=vs._nzone_top_equilibrium(m,st,dc,R.uniform(-15,5),np.array([R.uniform(.02,.1) for _ in g]),R.choice([0.,.3])); out['z',i]=None if r is None else S(r); n['top' if r else 'top_none']+=1
    a,b=vs._settled_groups(m,st,(-5.,1.,0.,0.),dc,R.uniform(35,60)); out['s',i]=(S(a),repr(b))
    a,b=sysid._held_groups(m,21.0,R.uniform(-15,5)); out['hz',i]=(S(a),repr(b))
print(n,len(out)); pickle.dump(out,open(sys.argv[1],'wb'))
