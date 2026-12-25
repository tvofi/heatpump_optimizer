"""Credit falls in a step the old plan leaves idle; the same plan's next step says disinfection. What does the guard do?"""
import asyncio, os, sys
from datetime import datetime, timedelta, timezone
T=sys.argv[1]; os.chdir(T); sys.path[:0]=['tests','tests/hastub','custom_components']
from harness import FakeHass
from homeassistant.util import dt as du
from heatpump_optimizer import thermal_model as TM
from heatpump_optimizer.disinfection import DisinfectionSwitch
from heatpump_optimizer.legionella import LegionellaGuard
c={"mixing_valve_mode":"manual","dhw_enabled":True,"dhw_combi_tank_enabled":True,"dhw_legionella_enabled":True,"dhw_temp_entity":"sensor.tank","buffer_tank_volume":300.0}
p=TM.ThermalParameters.from_config(c); a={"dhw_reason":"idle"}
g=LegionellaGuard(FakeHass(),"x",lambda:p,c,action=lambda:a,disinfect=DisinfectionSwitch({},lambda *x,**k:None,lambda e:None),dhw_blocked=lambda:False)
async def n(): pass
g.async_save=n
t=datetime(2026,1,15,tzinfo=timezone.utc); g.last_cycle=t-timedelta(hours=160)
def at(m,reason,tank):
    du.freeze(t+timedelta(minutes=m)); a["dhw_reason"]=reason
    asyncio.run(g.async_observe(tank,None)); asyncio.run(g.follower.async_follow())
    print(f"{m:4d} min {reason:14s} tank {tank}  boost {g.boost_active}  holding {getattr(g,'holding','no such word')}  hours since {g.hours_since()}")
at(0,"legionella",50.0); at(15,"legionella",56.0); at(30,"idle_coasting",61.0); at(45,"legionella",59.0)
for h in (1,2,6,12): at(45+60*h,"idle_coasting",55.0)
at(45+60*12+15,"idle_coasting",55.0)
