"""Does v12.0.0 itself write a loss value other than 1 with count 0? Every re-anchoring of a store after an edited nameplate."""
import sys, itertools; sys.path[:0]=["tests/hastub","tests","custom_components"]
import logging; logging.disable(50)
from heatpump_optimizer import fabric_learning as F
bad=tot=0; ex=[]
for s,n,r,m,uu,ll in itertools.product((.8,1.,1.3,1.8),(0,1,5,30,200),(.7,1.,1.4),(0,1,5,30,200),(.06,.08,.12),(.05,.07,.11)):
    if (n==0 and s!=1) or (m==0 and r!=1): continue
    for void in (False,True):
        out=F.reanchor_zones((s,n),{"lower":(r,m)},(.15,(.08,.07)) if 0 else (.15,(.07,)),(uu+ll,(ll,)),void)
        if out is None: continue
        (a,an),z=out; b,bn=z["lower"]; tot+=1
        for name,v,c in (("house",a,an),("lower",b,bn)):
            if c==0 and abs(v-1)>1e-6: bad+=1; ex.append((round(abs(v-1),3),name,round(v,3),dict(before=(s,n,r,m),new=(uu,ll),void=void)))
print("re-anchored stores",tot,"| values other than 1 written with count 0:",bad); ex.sort(key=lambda x:-x[0]); [print(" ",e) for e in ex[:4]]
for nm in ("house","lower"): print(nm,sum(e[1]==nm and not e[3]["void"] for e in ex),"not void;",sum(e[1]==nm and e[3]["void"] for e in ex),"void")
