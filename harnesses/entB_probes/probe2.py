import sys,os,time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
hass, entry, coord = make()
t=time.time(); d = run(cycle(coord)); print("t",time.time()-t)
print(d["schedule"][0]); print(type(d["space_plan"]), str(d["space_plan"])[:300]); print(str(d["dhw_plan"])[:300]); print(d["mode"], d["current_action"], d["optimization_status"])
print(hass.services.calls[:10])
