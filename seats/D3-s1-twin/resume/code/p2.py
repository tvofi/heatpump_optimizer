import sys
sys.path.insert(0,"tests"); sys.path.insert(0,"custom_components")
import heatpump_optimizer.valve_store as V
for k,v in vars(V).items():
    if isinstance(v,list): print(k,v)
    if isinstance(v,type) and v.__module__==V.__name__:
        for a,b in vars(v).items():
            if isinstance(b,list): print(k,a,b)
