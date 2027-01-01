import sys,warnings; warnings.simplefilter("ignore")
t=sys.argv[1]; sys.path[:0]=[t+"/tests/hastub",t+"/tests",t+"/custom_components"]
src=open("fuzz.py").read().split("r=np.random")[0]; exec(compile(src,"f","exec"))
n=b=0
for nm,m in houses("manual").items():
    r=np.random.default_rng(3)
    for i in range(40):
        s=st(r,m); s0=vs.SourceStep(0.0,None,5.0)
        x=m.simulate_step(s,2.0,0.0,dt_hours=.25,source=s0); y=m.simulate_step(s,2.0,0.0,dt_hours=.25)
        n+=1; bad=not np.isfinite(x.buffer_tank_temperature); b+=bad
        if bad and b<4: print(nm,s.buffer_tank_temperature)
print("steps",n,"not finite",b)
