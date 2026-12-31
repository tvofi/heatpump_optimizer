"""The held signal as a truth table on the real functions: what is held, what the next resolve reads."""
import asyncio, sys
from datetime import datetime, timedelta, timezone
from dataclasses import replace
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as C
from heatpump_optimizer.thermal_model import ThermalState
T=datetime(2026,5,14,12,tzinfo=timezone.utc)
def mk(cal=None):
    dt_util.freeze(T); h=FakeHass({"calendar.trip":cal or FakeState("off",attributes={})})
    return h,C(h,FakeEntry(data={"away_presence_entity":"calendar.trip","dhw_enabled":True,"dhw_tank_volume":300.0,"heat_pump_max_power":1.5}))
def step(c,at,tank):
    dt_util.freeze(at); c._current_state=ThermalState(room_temperature=24.,slab_temperature=24.,outdoor_temperature=15.,dhw_temperature=tank); asyncio.run(c._resolve_away()); s=c._away_state
    return s.active,s.dhw_recovery_active,s.return_time and round((s.return_time-T).total_seconds()/3600,1)
H=lambda x:T+timedelta(hours=x)
def go(name,second,at=1.0,tank=47.0):
    h,c=mk(); asyncio.run(c.async_set_away(True,H(2).isoformat(),refresh=False)); a=step(c,T,22.); second(h,c); print("RESULT",name,"on:",a,"then:",step(c,H(at),tank))
S=lambda **k:(lambda h,c:asyncio.run(c.async_set_away(refresh=False,**k)))
go("unchanged, tank warm",lambda h,c:None)
go("moved 9 h later, tank warm",S(active=True,return_time=H(11).isoformat()))
go("moved 9 h later, tank half warm",S(active=True,return_time=H(11).isoformat()),tank=35.)
go("moved earlier, tank warm",S(active=True,return_time=H(1.5).isoformat()))
go("moved to the past",S(active=True,return_time=H(-3).isoformat()))
go("cleared",S(active=True,return_time=None))
go("ended by hand",S(active=False))
def offon(h,c): S(active=False)(h,c); step(c,H(.5),47.); S(active=True,return_time=H(2).isoformat())(h,c)
go("ended by hand, resolved, switched on with the same return",offon)
def fastoffon(h,c): S(active=False)(h,c); S(active=True,return_time=H(2).isoformat())(h,c)
go("ended and switched on again before a resolve",fastoffon)
go("return passed",lambda h,c:None,at=2.5)
# a calendar left on after its own end
h,c=mk(FakeState("on",attributes={"end_time":H(2).isoformat()})); a=step(c,T,22.); print("RESULT calendar left on:",a,step(c,H(1.9),47.),"after the end, tank warm:",step(c,H(3),47.),"after, tank cold:",step(c,H(9),22.))
# one bad reading of the tank, far from the return
for far in (2.2,3.0,5.0):
    h,c=mk(FakeState("on",attributes={"end_time":H(far).isoformat()})); print("RESULT warm tank, one reading of 0 C,",far,"h ahead:",step(c,T,47.),step(c,H(.1),0.),step(c,H(.2),47.))
