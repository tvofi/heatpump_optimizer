"""bent.py <tree>: 20,000 random houses through _bent_curve, saved for comparison"""
import sys,os
os.chdir(sys.argv[1]); sys.path[:0]=['tests/hastub','tests','custom_components']
import numpy as np
from heatpump_optimizer import valve_store as vs
g=np.random.default_rng(5); r=[]
for i in range(20000):
    n=g.integers(1,5); cs=[(int(g.integers(0,2)),float(g.choice([0.,.1,.3,.5])),float(g.uniform(.01,.6))) for _ in range(n)]
    if not any(b for _,b,_ in cs): cs[0]=(0,.3,.2)
    if not any(z==0 for z,_,_ in cs): cs.append((0,.3,.2))
    if not any(z==1 for z,_,_ in cs): cs.append((1,0.,.2))
    r.append(vs._bent_curve(max(b for _,b,_ in cs),cs,float(g.uniform(18,24)),float(g.uniform(-25,18)),(float(g.uniform(.03,.3)),float(g.uniform(.03,.3))),(float(g.uniform(0,1)),float(g.uniform(0,1))),float(g.uniform(.2,.8)),float(g.uniform(0,.5))))
np.save(sys.argv[2],r)
