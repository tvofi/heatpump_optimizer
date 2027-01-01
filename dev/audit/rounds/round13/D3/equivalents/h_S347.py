"""Variance of a mean calling share near 1e-12: does the computed float ever equal the bound? And what follows."""
import numpy as np
from custom_components.heatpump_optimizer import room_history as rh, zone_learning as zl
hits=[]
for m,x in((14,50),(30,10)):
    for n in range(x,673,x):
        for base in range(0,40):
            j=n//x
            cols=[[base+(1 if i<j and c==0 else 0) for i in range(n)] for c in range(m)]
            g=zl._mean_of([rh.call_fractions(c) for c in cols])
            q=np.array([5000+(1000 if i<j else 0) for i in range(n)])/1e4
            h=np.ones(n); var=(g*g@h)/n-((g@h)/n)**2
            r=rh.correlations({"a":g,"b":q})[0,1]
            if var==1e-12: hits.append((m,n,base,None if np.isnan(r) else round(float(r),3)))
print("exact ties",len(hits),hits[:12])
