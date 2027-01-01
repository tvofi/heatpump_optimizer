"""Round 3 shapes on the head's own plant in every tree. usage: extra.py <tree> <plant tree>; (kWh in all, starts, set max after hot water)"""
import sys,ast,math; from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
T=Path(sys.argv[1]); sys.path[:0]=[str(T/d) for d in("custom_components","tests/hastub","tests")]
import plants as P
P.math=math; n=next(n for n in ast.parse((Path(sys.argv[2])/"tests/plants.py").read_text()).body if getattr(n,"name","")=="_sc_loop")
exec(compile(ast.Module([n],[]),"l","exec"),P.__dict__)
V={}
for st in(.5,1.,2.):
    # A: the start hysteresis read is larger than the one the pump stops at
    for a,b in((4.,1.),(4.,2.),(6.,1.),(6.,2.),(3.,.5)):
        for bias in(0.,.5): V[f"A step{st} start{a} stop{b} bias{bias}"]=dict(step=st,start_k=a,stop_k=b,bias=bias,load=6.,hours=4.,kw=1.)
    # B: the sensor reads off the pump's own either way, hysteresis read
    for bias in(-1.4,-.8,.8,1.,1.4): V[f"B step{st} bias{bias}"]=dict(step=st,bias=bias,load=8.,kw=.53,hours=3.)
    # C: after 30 min of hot water, read and unread, and a restart in it
    for h in(True,False):
        for plan in(.5,1.5): V[f"C step{st} hot30 reboot29 read{h} plan{plan}"]=dict(step=st,hot=30,reboot=29,hyst=h,plan=plan,hours=3.)
    # D: no hysteresis read, a pump that stops early, six hours
    for sk in(.5,.8): V[f"D step{st} unread stop{sk} 6h"]=dict(step=st,hyst=False,stop_k=sk,start_k=sk,load=4.,hours=6.)
def f(k):
    c=V[k]; r=P._sc_loop(**c); return k,(round(r["kw"]*c["hours"],2),round(r["starts"]*c["hours"]),max(x[3] for x in r["rows"][c.get("hot",0):]),round(r["writes"]*c["hours"]),round(r["rows"][-1][4],2))
if __name__=="__main__":
    with ProcessPoolExecutor(2) as ex:
        for k,v in ex.map(f,V): print(k,"|",*v,flush=True)
