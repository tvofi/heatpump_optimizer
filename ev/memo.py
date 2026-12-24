"""Each golden scenario solved with finished descents reused, then with every one run: the payloads must be equal."""
import sys,json,time
sys.path[:0]=["tests","tests/hastub","custom_components"]
import golden
from heatpump_optimizer import optimizer as O
reuse=O._run_once
calls=[0,0]
def fresh(minimize,batch,fun,x0,**k): calls[0]+=1; return minimize(fun,x0,**k)
def counted(minimize,batch,fun,x0,**k):
    calls[1]+=1
    def m(*a,**kk): calls[2]+=1; return minimize(*a,**kk)
    return reuse(m,batch,fun,x0,**k)
bad=[];tot=[0,0,0];t0=time.time()
for name,spec in golden.SCENARIOS.items():
    calls=[0,0,0]
    O._run_once=counted; a=json.dumps(golden.capture(name,spec),sort_keys=True,default=str)
    O._run_once=fresh; b=json.dumps(golden.capture(name,spec),sort_keys=True,default=str)
    if a!=b: bad.append(name)
    tot=[x+y for x,y in zip(tot,calls)]
    print(name,"fresh %d asked %d run %d %s"%(*calls,"DIFF" if a!=b else "same"),"%.0fs"%(time.time()-t0),flush=True)
print("scenarios",len(golden.SCENARIOS),"differ",bad,"descents fresh/asked/run",tot)
