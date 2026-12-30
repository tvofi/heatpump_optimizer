import sys; sys.path[:0]=["tests","custom_components"]
import re, numpy as np, itertools
src=open("tests/features_surface.py").read()
a=src.index('import itertools as _nz_it'); b=src.index('_nz_kept = {k:'); body=src[a:b]
i=body.index('_NZ_KS = '); j=body.index('def _nz_groups'); k=body.index('def _zone_step')
w0=body.index('def _nz_weather'); w1=body.index('# The stiff house'); p0=body.index('def _nz_plant'); p1=body.index('_nz_bad, _nz_cells')
g={}; exec(body[:k]+body[w0:w1]+body[p0:p1], g)
import types
class R: pass
worst={}; n=0
G=g
for K,(v,w,by),l,rm in itertools.product(G["_NZ_KS"],(("none",None,False),("none","separate",False),("manual",None,False),("smart_write",None,True),("manual","separate",False),("manual","joined",False)),(0,1),(0,1)):
    m=G["_nz_plant"](K,v,w,by); N=6; vs=G["_nz_vs"]
    W=G["_nz_weather"](N,external_heat_kw=np.full(N,1.5 if w else 0.),room_heat_kw=np.tile([.2,.1],(N,1)) if rm else None,second_source=vs.SecondSource(capacity_kw=np.array([0.,3.,3.,0.,1.,9.]),design_spread_k=5.) if l else None)
    s0=G["_NzS"](wood_tank_temperature=55. if w else None); pw=np.random.default_rng(5).uniform(0,3,(9,N))
    B=m.simulate_trajectory_batch(s0,pw,W); T=m.simulate_trajectory(s0,pw[4],W); st=s0
    for i in range(N): st=m.simulate_step(st,pw[4,i],W.outdoor_temps[i],W.wind_speeds[i],W.precipitation[i],W.solar_radiation[i],external_heat_kw=float(W.external_heat_kw[i]),source=None if W.second_source is None else W.second_source.at(i),room_heat_kw=(.2,.1) if rm else None)
    d=dict(air=np.abs(B["zone_air"][4,:,-1]-np.array(st.zone_temperatures)).max(),slab=np.abs(B["zone_slab"][4,:,-1]-np.array(st.zone_slab_temperatures)).max(),buf=abs(B["buffer"][4,-1]-st.buffer_tank_temperature),alone_buf=abs(B["buffer"][4,-1]-T[4][-1]),alone_room=np.abs(B["room"][4]-T[0]).max(),room=abs(T[0][-1]-st.room_temperature),refused=np.abs(B["refused"][4]-T[5]).max())
    n+=any(d.values())
    if any(d.values()): print(K,v,w,by,l,rm,{q:float(z) for q,z in d.items() if z})
    for q,z in d.items():
        if z>worst.get(q,(0,))[0]: worst[q]=(float(z),(K,v,w,by,l,rm))
print("setups that differ",n,"of 192"); [print(q,z) for q,z in worst.items()]
