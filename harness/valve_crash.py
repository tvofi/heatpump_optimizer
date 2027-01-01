import sys
sys.path[:0]=['tests/hastub','tests','custom_components','.']
from heatpump_optimizer import thermal_model as tm, const as c, valve_store as vs
cfg={c.CONF_TWO_ZONE_MODE:'on',c.CONF_MIXING_VALVE_MODE:'manual',c.CONF_ZONE_EMITTERS:{'upper':[{'kind':'floor','size':1.0},{'kind':'radiators','size':.5}],'lower':[{'kind':'floor','size':1.0}]}}
for k in (cfg,{**cfg,c.CONF_ZONE_EMITTERS:{}}):
    m=tm.ThermalModel(tm.ThermalParameters.from_config(k)); s=tm.ThermalState(); w=(-5.,1.,0.,0.)
    d=vs._valve_draw_circuits(m,s,*w[:3])
    try: vs._settled_groups(m,s,w,d,45.0); print(len(d),'circuits: solves')
    except Exception as e: print(len(d),'circuits:',type(e).__name__,e)
