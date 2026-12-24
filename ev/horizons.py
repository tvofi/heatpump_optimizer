"""Series lengths of real solves with cut-short prices, weather and horizons."""
import asyncio, os, sys, unittest.mock as mock
root=os.path.abspath(sys.argv[1]); sys.path[:0]=[root+"/tests/hastub",root+"/tests",root+"/custom_components"]; os.chdir(root)
from homeassistant.util import dt
import plants
from heatpump_optimizer import coordinator as cm
S=["power_schedule","optimal_setpoints","prices","room_temp_trajectory","upper_temp_trajectory","lower_temp_trajectory","solar_gain_trajectory","dhw_power_schedule","dhw_temp_trajectory","displace_schedule"]
for z in ("off","on"):
  for np_,nw in ((3,48),(6,48),(14,48),(26,48),(50,2),(50,12),(5,5)):
    dt.freeze(plants._R9F13_NOW); _,_,c=plants._r9f13_make(f"h{z}{np_}{nw}",{"dhw_enabled":True,"two_zone_mode":z})
    c._prices=c._prices[:np_]; c._weather_forecast=c._weather_forecast[:nw]
    with mock.patch.object(cm,"_await_optimize",plants._r9f13_inline): why=asyncio.run(c.async_run_optimization())
    r=c._optimization_result
    if r is None: print(z,np_,nw,"no plan",why); continue
    n=len(r.timestamps); L={k:len(getattr(r,k) or []) for k in S}
    bad={k:v for k,v in L.items() if v not in (0,n+(k.endswith("trajectory") and k!="solar_gain_trajectory"))}
    print(z,np_,nw,"n",n,"uneven",bad,"empty",[k for k,v in L.items() if not v],flush=True)
