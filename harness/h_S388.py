import numpy as np
from custom_components.heatpump_optimizer import setup_check as sc
# five days at 15 min; a hot-water run each 6 h; the loop sensor was unavailable for ONE sample on the first morning
n=480; hw=np.zeros(n); 
for s in range(20,n,24): hw[s:s+4]=1
tank=np.where(hw==1,50.,45.); loop=np.full(n,30.)
loop[hw==1]=45.                      # the "loop return" sensor really sits in the pump's water: wrong entry
loop[3]=np.nan
e=sc.Evidence(c={"loop_return":loop,"hot_water":tank},entity={"loop_return":"sensor.l","hot_water":"sensor.t"},hot_water=hw,dhw=True,apart_return=True)
for v in sc.review(e):
    if v.rule=="hot_water_answer": print(v.rule,v.roles,v.state,v.why,v.value)
asked,_=sc.speak((),sc.review(e)); print("questions raised",[(v.rule,v.roles) for v in asked])
