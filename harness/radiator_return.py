"""A one-zone radiator house with a return sensor (#4929): does the reading reach the model, and what is it worth?
Run in a tree, PYTHONPATH=tests/hastub."""
import sys,os,asyncio; sys.path[:0]=[os.path.abspath("tests"),os.path.abspath("custom_components")]
from harness import FakeEntry,FakeHass,FakeState
from heatpump_optimizer import config_flow as cf
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as C
from heatpump_optimizer.thermal_model import WeatherSeries
import numpy as np, dataclasses
for em in ("radiators","floor"):
  for ret in (30.0,38.0):
    d=asyncio.run(cf._preset_save(None,"",{"building_preset_enabled":True,"heated_area_m2":150.0,"lower_floor_emitter":em},{}))[1]
    h=FakeHass(); h.bus.async_fire=lambda *a,**k:None
    for e,v,u in (("sensor.i","21.0","°C"),("sensor.r",str(ret),"°C"),("select.m","Heating",None)): h.states.set(e,FakeState(v,unit=u) if u else FakeState(v))
    c=C(h,FakeEntry(data={"indoor_temp_entity":"sensor.i","floor_return_temp_entity":"sensor.r","heat_pump_mode_entity":"select.m",**d},entry_id=em+str(ret)))
    asyncio.run(c._update_current_state()); s=c._current_state; m=c._thermal_model; s=dataclasses.replace(s,outdoor_temperature=0.0)
    n=8; w=WeatherSeries(outdoor_temps=np.zeros(n)); z=np.zeros(n)
    T=m.simulate_trajectory_with_dhw(s,z,z,w,step_hours=np.arange(n)/4)[0]
    print(f"{em:9s} return {ret}: emitter node {s.slab_temperature:.1f} C, mass {m.params.slab_thermal_mass:.2f} kWh/K, stored over room {m.params.slab_thermal_mass*(s.slab_temperature-21):.2f} kWh; room after 1 h and 2 h off at 0 C: {float(T[3]):.2f} {float(T[7]):.2f}")
