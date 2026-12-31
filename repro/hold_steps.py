"""The steps a disinfection charge stays on beyond its own (dhw_charges.hold_steps), for a combi store and a separate tank, at a 15 min step."""
import sys; sys.path[:0]=['tests/hastub','tests','custom_components']
from guard_pins import *
from heatpump_optimizer import dhw_charges as d, thermal_model as tm
import dataclasses
b={"dhw_enabled":True,"dhw_tank_volume":200.0,"buffer_tank_volume":500.0,"mixing_valve_mode":"manual","combi_potable_volume_l":40.0}
c={**b,"dhw_combi_tank_enabled":True}
up=getattr(tm,'store_as_two_tanks',lambda x:x)
for n,cfg in (('separate',b),('combi',up(c))):
    p=ThermalParameters.from_config(cfg); s=p.dhw_store
    print(n,'field limited:',any(f.name=='limited' for f in dataclasses.fields(s)),'value',getattr(s,'limited','absent'),'one store',getattr(p,'one_store',getattr(p,'combi_tank_active',None)),'hold steps at 0.25 h',d.hold_steps(s,0.25),'at 1/12 h',d.hold_steps(s,1/12))
