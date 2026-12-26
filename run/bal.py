import numpy as np, engines as E
from heatpump_optimizer import zone_physics as ZP, zone_groups as ZG
z=ZG.zone_arrays(tuple(ZG.ZoneGroupSpec(f"r{k}",f"r{k}",thermal_mass_kwh_per_k=.01,emitter_kind="slab" if k%2 else "direct",slab_mass_kwh_per_k=.02 if k%2 else 0.,slab_transfer_kw_per_k=.5 if k%2 else 0.,adjacency=tuple((f"r{j}",5.) for j in range(k))) for k in range(32)))
u=np.full((1,32),.005); r=np.random.default_rng(3); a,s,q=(r.uniform(l,h,(64,32)) for l,h in((10.,30.),(15.,40.),(0.,.4))); f=r.uniform(0,.1,32)
for n,b,st in(("released",ZP.build_step_operators,ZP.step_air_slab),("exact",E.build_exact,E.step_exact)):
    a1,s1=st(b(z,u,.25),0,a,s,q,f,-10.); g=(z.c_air*(a1-a)).sum(1)+(z.c_slab*(s1-s)).sum(1)
    print(n,"balance residual kWh",float(np.abs(g-.25*(q+f-u[0]*(a1+10.)).sum(1)).max()))
