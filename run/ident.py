import sys,dataclasses,random
from heatpump_optimizer import thermal_model as TM
from heatpump_optimizer.zone_groups import legacy_zone_groups
r=random.Random(1); bad={k:0 for k in("loss","base","house","mass")}; mx=dict(bad); N=4000; bydef=None
for i in range(N+1):
    kw={} if i==0 else dict(upper_floor_heat_loss=round(r.uniform(.03,.3),3),lower_floor_heat_loss=round(r.uniform(.03,.3),3),lower_floor_loss_ratio=round(r.uniform(.6,1.6),4),upper_floor_thermal_mass=round(r.uniform(1,20),2),lower_floor_thermal_mass=round(r.uniform(1,20),2),slab_thermal_mass=round(r.uniform(2,30),2))
    p=TM.ThermalParameters(two_zone_enabled=True,**kw); g=legacy_zone_groups(p)
    house=p.upper_floor_heat_loss+p.lower_floor_heat_loss; s=sum(z.ua_share for z in g)
    nb=tuple(house*z.ua_share/s for z in g); nl=tuple(b*q for b,q in zip(nb,(1.0,p.lower_floor_loss_ratio)))
    ol=(p.upper_floor_heat_loss,p.lower_floor_heat_loss_learned)
    tm=sum(z.thermal_mass_kwh_per_k for z in g)+sum(z.slab_mass_kwh_per_k for z in g)
    pairs={"loss":(ol,nl),"house":((p.house_heat_loss_base,),(sum(nl),)),"mass":((p.envelope_thermal_mass,),(tm,))}
    for k,(a,b) in pairs.items():
        if a!=b: bad[k]+=1; mx[k]=max(mx[k],max(abs(x-y)/abs(x) for x,y in zip(a,b)))
        if i==0: print("default house",k,a,b,a==b)
print("of",N+1,"differ:",bad,"max rel",mx)
