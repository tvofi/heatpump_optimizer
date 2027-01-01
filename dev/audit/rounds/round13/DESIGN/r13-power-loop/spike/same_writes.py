"""Old loop against the moved one on one closed loop grid: sequences of every written value must be equal."""
import sys,json,itertools,pathlib,random
tree=sys.argv[1]; sys.path[:0]=[tree+'/'+d for d in ('custom_components','tests/hastub','tests')]
import math,plants
plants.__dict__.setdefault('math',math)
out={}
BEFORE={"heat":{},"hot":{"hot":15},"kill":{"kill":20},"reboot":{"reboot":20},"d1":{"dark":(20,)},"d6":{"dark":tuple(range(20,26))}}
C=[(s,r,b,k,m,p,n) for s,r,b,k,m,p,n in itertools.product((0.1,0.5,1.0,2.0),(0.1,1.0),(-0.5,0.0,0.8),(0.5,2.0,4.0,8.0),(0.5,1.0),(0.0,0.5,1.5,3.0),BEFORE)]
random.Random(7).shuffle(C)
for c in C[:int(sys.argv[3])]:
    s,r,b,k,m,p,n=c
    got=plants._sc_loop(step=s,sensor=r,bias=b,stop_k=k,start_k=min(k,2.0),low=m,pmin=m,plan=p,load=6.0,kw=max(m,1.0),hours=2.0,top=4.0,**BEFORE[n])
    out[str(c)]=[repr(x) for x in got['rows']]
json.dump(out,open(sys.argv[2],'w')); print(len(out), sum(map(len,out.values())))
