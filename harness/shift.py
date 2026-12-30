"""ValveCurveShift: what one outlet sample does to the plan's curve, one-zone and two-zone."""
import sys; R=sys.argv[1]; sys.path[:0]=[R+"/tests/hastub",R]
from custom_components.heatpump_optimizer import valve_store as V
print("limits",V.VALVE_SHIFT_MIN_K,V.VALVE_SHIFT_MAX_K,V.VALVE_SHIFT_MAX_AGE_H,V.VALVE_REGULATING_MARGIN_K)
import inspect; print(inspect.getsource(V.valve_sample_owner))
for outlet,tank,rooms,note in ((22.,50.,(20.,),"loop standing still, valve closed"),(30.,50.,(20.,),"5 K under curve"),(45.,50.,(20.,),"hot"),(49.5,50.,(20.,),"wide open"),(30.,50.,(None,),"no room"),(30.,50.,(22.,),"over target")):
    s=V.ValveCurveShift(); o=s.observe(outlet,tank,rooms,21.,35.,mode="manual",max_flow_c=70.,now_h=1.); print(note,o,s.shift_k,s.current(2.))
