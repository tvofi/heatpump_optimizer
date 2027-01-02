"""A pump that holds its run's own level whatever it is asked; a share of the window's asks are that level, told to the planner."""
import random,sys
sys.path[:0]=['custom_components','tests/hastub']
from heatpump_optimizer import draw_range as d
for share in (0.8,0.9,0.95,1.0):
    got={}
    for seed in range(200):
        r=random.Random(seed); w=d.DrawRange(); i=0
        while i<336:
            held=r.uniform(1.5,5.0)
            for k in range(8):
                ask=held if r.random()<share else r.uniform(0.9,min(3.0,held/1.15))
                w.observe(held*r.uniform(.97,1.03),ask,0.8,6.0,(40.0,55.0)); i+=1
        s=d.ask_evidence(w); got[s]=got.get(s,0)+1
    print(f"told {share:.0%}: {got}")
