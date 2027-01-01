"""The builder's _sc_loop (commit's tests/plants.py), with one unrelated stop: the meter reads 0 kW for the passes of one minute."""
import sys; from pathlib import Path
T=Path(sys.argv[1]); sys.path[:0]=[str(T/d) for d in("custom_components","tests/hastub","tests")]
import plants as P, math, ast
import os
src=(Path(sys.argv[2])/"tests/plants.py").read_text()
if os.environ.get("HYST")=="0": src=src.replace("hyst=True, lift","hyst=False, lift")
n=next(n for n in ast.parse(src).body if getattr(n,"name","")=="_sc_loop"); P.math=math
exec(compile(ast.Module([n],[]),"l","exec"),P.__dict__)
PA=P._fb_pa; O=PA._arbitrate; S=PA._feedback_stopped
from dataclasses import replace
from datetime import timedelta
def go(stopmin,nobar=False,**k):
    async def a(c,h,inp,d,now):
        m=int((now-P._FB_T0).total_seconds()//60)
        return await O(c,h,replace(inp,measured_power_kw=0.0) if m==stopmin else inp,d,now)
    def s(h,*x):
        r=S(h,*x)
        if nobar: h.stop_gap=None
        return r
    PA._arbitrate=a; PA._feedback_stopped=s
    return P._sc_loop(**k)
head='stop_gap' in open(PA.__file__).read()
for name,k in {"issue case stop_k=2":dict(plan=.5,load=8.,bias=.5,kw=.53),"stop_k=4":dict(plan=.5,load=8.,bias=.5,kw=.53,stop_k=4.),"cold 33":dict(plan=.5,supply=33.,kw=1.5,load=4.,bias=.5)}.items():
  for sm in (None,10,25,40):
    for nb in ((False,True) if head else (False,)):
      r=go(sm,nb,step=1.,hours=4.,**k); e=[x[1] for x in r['rows']]
      print(name,f"meter0@{sm}","NOBAR" if nb else "", "| 4h kWh",round(sum(e)/60,2),"last hour",round(sum(e[-60:])/60,2),"(plan 0.5) setmax",max(x[3] for x in r['rows']),"starts",round(r['starts']*4))
