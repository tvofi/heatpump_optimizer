import sys,time,types,importlib,numpy as np
def load(root):
    for k in [k for k in sys.modules if k.startswith(('heatpump_optimizer','homeassistant'))]: del sys.modules[k]
    sys.path[:0]=[root+'/custom_components',root+'/tests/hastub',root+'/tests']; m=importlib.import_module('heatpump_optimizer.tariff'); del sys.path[:3]; return m
A,B=load('ROOT/wt-c0'),load('ROOT/wt-c'); g=np.random.default_rng(5)
cases={}
base=g.uniform(1,5,12); x=np.tile(base,(97,1)); x[np.arange(1,49),np.arange(48)%12]+=2.5e-5; cases['day of 12, half probed',1]=x
base=np.full(12,4.0); x=np.tile(base,(97,1)); x[np.arange(1,49),np.arange(48)%12]+=2.5e-5; cases['day of 12, plateau',1]=x
x=np.tile([4.0,3.7],(97,1)); x[1:49,0]+=2.5e-5; cases['two days, k 2',2]=x
cases['unrelated plans',1]=g.uniform(0,5,(30,12))
for (n,k),x in cases.items():
    t={0:[],1:[]}; c=[]
    for i,M in enumerate((A,B)):
        r=M._logistic_weights; cnt=[0]
        def spy(*a,r=r,cnt=cnt): cnt[0]+=1; return r(*a)
        M._logistic_weights=spy; M._smooth_topk_sum_batch(x,k,.05); M._logistic_weights=r; c.append(cnt[0])
    for _ in range(400):
        for i,M in enumerate((A,B)): u=time.perf_counter(); M._smooth_topk_sum_batch(x,k,.05); t[i].append(time.perf_counter()-u)
    print(f'{n}: weight evaluations {c[0]} -> {c[1]}, min us {1e6*min(t[0]):.0f} -> {1e6*min(t[1]):.0f}')
