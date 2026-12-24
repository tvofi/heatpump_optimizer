import sys
sys.path[:0]=["tests","tests/hastub","custom_components"]
import numpy as np
from heatpump_optimizer import tariff as T
src=open(T.__file__).read(); a="np.where(surplus(below) > 2e-6, below, -np.inf)"; assert src.count(a)==1
b="np.where(surplus(above) < -2e-6, above, np.inf)"; assert src.count(b)==1
one=T._smooth_topk_sum
for name,old,new in (("lower end unread",a,"below"),("upper end unread",b,"above")):
    exec(compile(src.replace(old,new),T.__file__,"exec"),vars(T))
    hit=[]
    for seed in range(400):
        x=np.random.default_rng(seed).uniform(0.,5.,(12,9))
        if T._smooth_topk_sum_batch(x,2,T._PEAK_SMOOTH_TAU).tobytes()!=np.array([one(r,2,T._PEAK_SMOOTH_TAU) for r in x]).tobytes(): hit.append(seed)
    two=np.random.default_rng(3).uniform(0.,5.,(12,9)); two=np.vstack([two[:1]+3.0,two]); 
    print(name,"seen by",len(hit),"of 400 random tables, first",hit[:5],"; with a high first row:",T._smooth_topk_sum_batch(two,2,T._PEAK_SMOOTH_TAU).tobytes()!=np.array([one(r,2,T._PEAK_SMOOTH_TAU) for r in two]).tobytes())
