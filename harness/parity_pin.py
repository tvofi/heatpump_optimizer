"""parity_pin.py <checkout>: the exact-parity pin's own comparison (tests/guard_pins.py) at its value 4.3 kW and at 2.8 kW."""
import sys; R=sys.argv[1]; sys.path[:0]=[R+"/custom_components",R+"/tests/hastub"]
import numpy as np
from heatpump_optimizer import valve_store as vs
src=vs.SourceStep(12.,None,5.)
for q in (4.3,2.8):
    ok=[]
    for v in (100.,300.):
        cb=v*4.186/3600.
        s,_=vs._step_series_lift([(q,21.)],38.,50.,21.,6.,.05,cb,.25,src,15.)
        b,_=vs._step_series_lift([(np.array([q,q]),np.array([21.,21.]))],np.array([38.,38.]),np.array([50.,25.]),np.array([21.,21.]),np.array([6.,0.]),np.array([.05,.05]),cb,.25,src,15.)
        ok.append(float(b[0][0])==float(s[0]))
    print(f"{q} kW: scalar equals batch at 100 and 300 L: {ok}")
