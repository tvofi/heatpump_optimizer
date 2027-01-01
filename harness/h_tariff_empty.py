import numpy as np
from custom_components.heatpump_optimizer import tariff as T
b=T.PeakBilling(1.0,2.0,60,.25,3)
for f,x in ((T.peak_cost_batch,np.zeros((2,0))),(T.peak_cost_smooth,np.zeros(0)),(T.peak_cost,np.zeros(0))):
    try: print(f.__name__,f(x,np.zeros(0),b))
    except Exception as e: print(f.__name__,type(e).__name__,e)
