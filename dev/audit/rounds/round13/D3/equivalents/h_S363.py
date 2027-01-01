import numpy as np
from custom_components.heatpump_optimizer import runs
q=np.full(96,0.55)   # a mild day: the relaxed plan holds half the floor all day
for b in runs.BANDS:
    m,ok=runs.commit(q,np.zeros(96),1.1,5.5,0.0,b,dt=.25,lengths=(1,1)); print(b,ok,"on steps",int(m.sum()),"kWh",float(m.sum()*1.1*.25),"asked",q.sum()*.25)
