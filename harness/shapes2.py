"""Round 2: shapes of B1/B2 round 1 did not use, on the builder's plant (head's tests/plants.py). usage: <tree> <head tree>"""
import sys,ast; from pathlib import Path
T=Path(sys.argv[1]); sys.path[:0]=[str(T/d) for d in("custom_components","tests/hastub","tests")]
import plants as P, math
import os
src=(Path(sys.argv[2])/"tests/plants.py").read_text()
if os.environ.get("HYST")=="0": src=src.replace("hyst=True, lift","hyst=False, lift"); P.math=math
n=next(n for n in ast.parse(src).body if getattr(n,"name","")=="_sc_loop"); exec(compile(ast.Module([n],[]),"l","exec"),P.__dict__)
PA=P._fb_pa; O=PA._arbitrate
def go(restart=(),**k):
    async def a(c,h,inp,d,now):
        m=int((now-P._FB_T0).total_seconds()//60)
        if m in restart and now.second==0:  # a restart: only what is persisted survives
            h.feedback=None; h.offset_k=0.0
            if hasattr(h,"coarse"): h.coarse=type(h.coarse)()
        return await O(c,h,inp,d,now)
    PA._arbitrate=a; return P._sc_loop(hours=4.,step=k.pop("step",1.),**k)
I=dict(plan=.5,load=8.,bias=.5,kw=.53)
C={"meter 0 twice, 3 min apart":dict(I,dark=(20,23)),"meter 0 every 20 min":dict(I,dark=tuple(range(10,240,20))),"meter 0 for 8 min":dict(I,dark=tuple(range(30,38))),
 "restart every 30 min":dict(I,restart=range(30,240,30)),"restart + meter 0":dict(I,restart=(30,),dark=(31,)),"2 K step, meter 0 twice":dict(I,step=2.,dark=(20,23)),
 "stop .5, meter 0":dict(I,stop_k=.5,start_k=.5,dark=(20,)),"stop .5 small water":dict(plan=.5,load=4.,stop_k=.5,start_k=.5,cap=.3),"stop .5 large water":dict(plan=.5,load=4.,stop_k=.5,start_k=.5,cap=3.),
 "stop .5 k4":dict(plan=.5,load=4.,stop_k=.5,start_k=.5,k=4.),"stop .5 2 K step":dict(plan=.5,load=4.,stop_k=.5,start_k=.5,step=2.),"stop .5 bias -.5":dict(plan=.5,load=4.,stop_k=.5,start_k=.5,bias=-.5),
 "stop .5 bias .5 load 4":dict(plan=.5,load=4.,stop_k=.5,start_k=.5,bias=.5),"stop .5 plan 1":dict(plan=1.,load=6.,stop_k=.5,start_k=.5,bias=.5)}
for name,k in C.items():
    k=dict(k); r=go(**k); print(T.name,name,"| kWh",round(sum(x[1] for x in r["rows"])/60,2),"of",4*k["plan"],"setmax",max(x[3] for x in r["rows"]),"starts",round(r["starts"]*4))
