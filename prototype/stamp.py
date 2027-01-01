import sys; tree=sys.argv[1]; sys.argv=["x",tree,"-"]; sys.path.insert(0,__file__.rsplit("/",1)[0]); import solve,timeit,copy,dataclasses
from heatpump_optimizer import zone_physics as zp
for case in("valve_storage","everything_on"):
    b=solve.build(case); m=b["optimizer"].model; p=m.params; st=b["state"]
    m.simulate_step(st,2.0,-3.0,dt_hours=.25); pl=m._prepared_plant
    t=lambda f,n=4000:min(timeit.repeat(f,number=n,repeat=5))/n*1e6
    print(case,"fields",len(dataclasses.fields(p)),"step us",round(t(lambda:m.simulate_step(st,2.0,-3.0,dt_hours=.25),800),1))
    names=tuple(f.name for f in dataclasses.fields(p) if f.compare)
    from operator import attrgetter
    g=attrgetter(*names); own=g(pl.params); print("   tuple of fields ==",round(t(lambda:g(p)==own),2))
