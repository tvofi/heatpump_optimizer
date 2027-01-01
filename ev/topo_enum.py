"""Reviewer's: read_fields, modelled_slabs, slab_fields over topologies; run in both trees and diff."""
import sys,itertools
sys.path[:0]=["tests/hastub","tests","custom_components"]
from heatpump_optimizer import emitters as E
from heatpump_optimizer.thermal_model import ThermalParameters as P
G=lambda a:[{"emitter":k,"floor_area_m2":50} for i,k in enumerate(a)]
ks=("floor","radiators","fan_coils","fan_coil",None)
n=0
for two,u,l,ze in itertools.product(("on","off"),ks,ks,(None,"both","up","low")):
    c={"two_zone_mode":two}
    if u: c["upper_floor_emitter"]=u
    if l: c["lower_floor_emitter"]=l
    mix=[{"kind":"floor","size":50},{"kind":"radiators","size":5}]
    if ze: c["zone_emitters"]=({"house":mix} if two=="off" else {k:mix for k in (("upper","lower") if ze=="both" else ("upper",) if ze=="up" else ("lower",))})
    try: p=P.from_config(c)
    except Exception as x: print(two,u,l,ze,"ERR",type(x).__name__); continue
    n+=1; print(two,u,l,ze,[s.field for s in E.slabs(p)],"read",sorted(E.read_fields(p)),"fields",sorted(E.slab_fields(p)),"model",sorted(E.modelled_slabs(p,False)))
print("n",n)
