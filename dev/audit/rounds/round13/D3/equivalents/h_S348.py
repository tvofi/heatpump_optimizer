"""Room report: two rooms whose calling shares have exactly three half hours in common."""
import json, random
from custom_components.heatpump_optimizer import room_history as rh
def run(common):
    n=400; r=random.Random(1); t=[i*30 for i in range(n)]
    a=[10000 if r.random()<.5 else 0 for _ in t]; a[-3:]=[0,10000,0]
    room_t=[2000+r.randrange(50) for _ in t]; no=[None]*n
    b=[None]*(n-common)+a[n-common:]
    h=rh.History(t,{"climate.a":{"t":room_t,"target":no[:],"call":a},"climate.b":{"t":[2000]*n,"target":no[:],"call":b}},
      {"outdoor":[r.randrange(-500,500) for _ in t],"return":no[:],"power":no[:],"space":no[:]})
    h=rh.loaded(json.loads(json.dumps(rh.stored(h))))
    print("common",common,json.dumps(rh.identifiability_report(h)["rooms"]))
run(3); run(4)
