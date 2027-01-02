"""Live review: a one-zone house without a valve and with a room source, a schedule stepped (simulate_trajectory) against its batch twin. argv: tree"""
import sys
t=sys.argv[1]; sys.path[:0]=[t+"/tests/hastub",t+"/tests",t+"/custom_components"]
exec(compile(open("fuzz.py").read().split("r=np.random")[0],"f","exec"))
for on in (True,False):
    r=np.random.default_rng(5); n=d=0;mx=0.
    for _ in range(80):
        m=mk({"mixing_valve_mode":"none"},two_zone_enabled=False,heat_loss_coefficient=float(r.uniform(.08,.3)),room_thermal_mass=float(r.uniform(3,12))); s=st(r,m); N=24
        ex=np.column_stack([r.uniform(.2,3,N),np.zeros(N)]) ; pw=r.uniform(0,3,N)
        w=WeatherSeries(outdoor_temps=r.uniform(-15,8,N),solar_radiation=r.uniform(0,300,N),room_heat_kw=ex if on else None)
        b=m.simulate_trajectory_batch(s,pw[None],w,dt_hours=.25)
        x=s
        for i in range(N): x=m.simulate_step(x,float(pw[i]),float(w.outdoor_temps[i]),0.,0.,float(w.solar_radiation[i]),.25,room_heat_kw=tuple(ex[i]) if on else None)
        dd=abs(float(b["room"][0,-1])-x.room_temperature); n+=1; d+=dd>0; mx=max(mx,dd)
    print("room source",on,"differing",d,"of",n,"most",mx)
