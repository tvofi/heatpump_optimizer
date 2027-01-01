"""What the small pump's kWh not bought are: per chained day, thermostat kWh, plan kWh for rooms and for hot water, room at the end, pump limit."""
import os, sys, logging
sys.path[:0]=["tests","custom_components","tests/hastub"]
from dataclasses import replace
logging.disable(logging.CRITICAL)
from heatpump_optimizer import optimizer as O
import golden as G
from split_plans import carried
C=O.HeatPumpOptimizer; orig=C.optimize; n="direct_flow_carnot"
def opt(self,*,inputs):
    first=None
    for d in range(1,27):
        r=orig(self,inputs=inputs); first=first or r; dt=self.config.dt_hours; s=r.settlement_schedule
        b=[x["baseline_kw"] for x in s]; rooms=list(map(float,r.power_schedule)); dhw=list(map(float,r.dhw_power_schedule))
        if d in (1,5,25,26):
            print(f"day {d}: thermostat {sum(b)*dt:.2f} kWh (max {max(b):.2f} kW), plan rooms {sum(rooms)*dt:.2f} + hot water {sum(dhw)*dt:.2f} = {(sum(rooms)+sum(dhw))*dt:.2f} (max {max(x+y for x,y in zip(rooms,dhw)):.2f} kW); pump limit {self.model.params.heat_pump_max_power if hasattr(self.model.params,'heat_pump_max_power') else getattr(self.config,'heat_pump_max_power',None)}; target {self.target}; room {float(r.room_temp_trajectory[0]):.1f} -> {float(r.room_temp_trajectory[-1]):.1f}; base parts {getattr(r,'baseline_dhw_cost',None)}",flush=True)
        inputs=replace(inputs,state=carried(inputs.state,r))
    return first
C.optimize=opt
try: G.capture(n,G.SCENARIOS[n])
except (SystemExit,Exception) as e: print(repr(e)[:150])
