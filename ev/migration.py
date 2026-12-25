import sys,os,json,warnings; warnings.simplefilter("ignore")
tree,old=sys.argv[1],sys.argv[2]=="old"
os.chdir(tree); sys.path[:0]=["tests","tests/hastub","custom_components"]
from heatpump_optimizer import thermal_model as TM
out=[]
for s,name,w,*_ in json.load(open(os.environ["OUT"]+"/combi.json")):
    c=dict(w["config"]) if isinstance(w,dict) and "config" in w else None
    if c is None: out.append([s,name,None]); continue
    if old:
        p=TM.ThermalParameters.from_config(c); out.append([s,name,bool(p.combi_tank_active),bool(p.buffer_is_store),p.dhw_tank_volume,p.buffer_store_volume,TM.dhw_step_target_c(p,False),p.dhw_setpoint])
    else:
        k=dict(c)
        pre=TM_PRE.get(c.get("dhw_combi_tank_type","internal_coil")) if (TM_PRE:=__import__("heatpump_optimizer.const",fromlist=["x"]).COMBI_TANK_PRESETS) else None
        if pre: k.setdefault("combi_dhw_effectiveness",pre.effectiveness); k.setdefault("combi_potable_volume_l",pre.potable_volume_l)
        else: k.setdefault("combi_dhw_effectiveness",.85); k.setdefault("combi_potable_volume_l",30.)
        m=TM.store_as_two_tanks(k); p=TM.ThermalParameters.from_config(m)
        t={}
        for low in (20.,27.,35.,45.):
            import dataclasses; q=dataclasses.replace(p,dhw_inlet_current=p.dhw_feed_temp(10.,low)); t[low]=round(TM.dhw_step_target_c(q,False),1)
        out.append([s,name,m.get("combi_store"),bool(p.buffer_is_store),p.dhw_tank_volume,p.buffer_tank_volume,t,round(p.dhw_effectiveness,3),round(p.dhw_preheat_effectiveness,3)])
json.dump(out,open(os.environ["OUT"]+"/mig-%s.json"%sys.argv[2],"w"))
