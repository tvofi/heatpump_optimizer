"""settle.py <tree> <days> <set>: no solver. A thermostat runs the real house (the head's physics in every tree); production's replay and folds learn. Where do the loss and the lower floor's ratio settle?"""
import sys,os,json
tree,days,which=sys.argv[1],int(sys.argv[2]),sys.argv[3]; sys.argv=["x",tree]
import loop as T
from loop import *
em=importlib.import_module("heatpump_optimizer.emitters")
def go(j):
    p=params(TM,j); two=p.two_zone_enabled; ids=("upper","lower") if two else ("house",); tr=j["truth"]; n=len(j["kind"].split("/")[0].split("+"))
    rp=params(RM,j,house_heat_loss_scale=j.get("leak",1.),**(dict(emitters_rated=True) if tr=="rated" else dict(emitter_output=() if n>1 else tuple((i,1.0 if tr=="first" else float(tr)) for i in ids))))
    real=RM.ThermalModel(rp); rs=RM.ThermalState(room_temperature=20.,upper_floor_temperature=20.,lower_floor_temperature=20.,slab_temperature=22.,buffer_tank_temperature=36.,outdoor_temperature=j["out"])
    bal=j.get("probe",1) and tree=="head" and not j.get("nobal") and em.starts_apart(p) and not(p.two_tank_modelled or p.one_store or p.second_source or p.slab_fed_direct)
    step=j.get("step",0.); q=lambda x: round(x/step)*step if step else x
    sc,ns,ra,nr=1.,0,1.,0; kept=rs.buffer_tank_temperature; old=q(kept); bl,bs,bu=rs.lower_floor_temperature,rs.slab_temperature,None; low=j.get("low",1); out=[]; A=[]
    for i in range(days*96):
        h=i*.25; o=j["out"]+3*np.cos((h%24-15)*np.pi/12); rs.outdoor_temperature=o
        mean=rs.room_temperature if not two else (rs.upper_floor_temperature+rs.lower_floor_temperature)/2
        pw=float(np.clip(j["loss"]*j.get("leak",1.)*(20-o)/3.2*(1+.8*(19.5-mean))*(1.7 if h%3<1.5 else .3),0,j["kw"])); pw=0. if rs.buffer_tank_temperature>54 else pw
        new=real.simulate_step(rs,pw,o,dt_hours=.25); pm=replace(p,house_heat_loss_scale=sc,lower_floor_loss_ratio=ra)
        op=fit(TM.ThermalState,rs); op.buffer_tank_temperature=old if j.get("probe",1) else kept; op.slab_temperature=bs; op.upper_slab_temperature=bu
        if two and not low: op.lower_floor_temperature=bl
        nq=q(new.buffer_tank_temperature); m=TM.ThermalModel(pm)
        seen=TL.replay_step(m,op,pw,o,(0.,0.),.25,h%24,None,*((None,None,None,nq) if bal else ()))
        if not 8<=h%24<16:
            z=(lambda s:s.upper_floor_temperature) if two else (lambda s:s.room_temperature); res=z(new)-z(seen); was=sc
            tr_=lambda k,*b:(FL.loss_trust(k,.25,*b),) if hasattr(FL,"loss_trust") else ()
            if abs(res)<=1 and (f:=FL.fold_house_heat_loss(sc,pm,res,z(rs)-o,.25,*tr_(ns))): sc,ns=float(np.clip(f[1],.3,3.)),ns+1
            if two and low and abs(rl:=new.lower_floor_temperature-seen.lower_floor_temperature)<=1:
                g=FL.learner_newton_step(ra,p.lower_floor_heat_loss*was,p.lower_floor_thermal_mass,rl,rs.lower_floor_temperature-o,.25,trust_region=(tr_(nr,.99) or (FL.LEARNER_TRUST_REGION,))[0],alpha=FL.HOUSE_LOSS_ALPHA)
                if g: ra,nr=float(np.clip(g[1],.3,3.)),nr+1
        if not j.get("probe",1): kept=float(seen.buffer_tank_temperature)
        bl,bs,bu=seen.lower_floor_temperature,seen.slab_temperature,getattr(seen,"upper_slab_temperature",None)
        old=nq; rs=new
        if i%96==95 and (i//96+1) in(1,3,5,10,20,30): out.append((i//96+1,round(sc,2),round(ra,2)))
    return out
K1=["radiators","fan_convectors","floor","radiators+floor"]; K2=["radiators/floor","radiators/radiators","floor/radiators","fan_convectors/floor","floor/floor"]
b=lambda **k:{"kw":5,"loss":0.15,"valve":"manual","out":-4,**k}
S={"two":[b(kind=k,truth=t,low=l) for k in K2 for t in("rated","first") for l in(1,0)],
"one":[b(kind=k,truth=t,probe=pr) for k in K1 for t in("rated","first") for pr in(1,0)],
"noprobe":[b(kind=k,truth="rated",probe=0,kw=kw,loss=l,low=1) for k in K1[:3]+K2[:3] for kw,l in((5,.15),(3,.2),(5,.3),(8,.1))]+[b(kind="radiators",truth=t,probe=0) for t in(2,4)],
"noise":[b(kind="radiators",truth=t,step=s,tank=k) for t in("rated","first") for s,k in((.5,500),(1.,500),(1.,1000),(.5,1000),(.5,35))]}
if __name__=="__main__":
    for j in S[which]: print(tree,which,j["kind"],j["truth"],{k:v for k,v in j.items() if k in("low","probe","step","tank","kw","loss")},"day,loss,ratio:",go(j),flush=True)
