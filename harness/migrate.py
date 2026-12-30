"""Upgrade of stored settings from v11.3.5: what the migration makes of them, and that running it again changes nothing. cwd = head tree"""
import sys
sys.path[:0]=['tests/hastub','tests','custom_components']
from heatpump_optimizer import thermal_model as tm, const as c
B={'mixing_valve_mode':'smart_write','dhw_enabled':True,'dhw_setpoint':50.,'dhw_min_temp':45.,'dhw_tank_volume':200.}
cases={
 'flag absent':{}, 'flag off, 500 L':{'dhw_combi_tank_enabled':False,'buffer_tank_volume':500.},
 'coil 500 L':{'dhw_combi_tank_enabled':True,'dhw_combi_tank_type':'internal_coil','buffer_tank_volume':500.,'combi_potable_volume_l':20.},
 'station, unset type':{'dhw_combi_tank_enabled':True,'buffer_tank_volume':500.},
 'tank in tank 500+200':{'dhw_combi_tank_enabled':True,'dhw_combi_tank_type':'tank_in_tank','buffer_tank_volume':500.,'combi_potable_volume_l':200.},
 'small 120 L':{'dhw_combi_tank_enabled':True,'buffer_tank_volume':120.},
 'on, no valve':{'dhw_combi_tank_enabled':True,'buffer_tank_volume':500.,'mixing_valve_mode':'none'},
 'on, hot water off':{'dhw_combi_tank_enabled':True,'buffer_tank_volume':500.,'dhw_enabled':False},
 'on, 35 L default':{'dhw_combi_tank_enabled':True},
 'on, eff .6':{'dhw_combi_tank_enabled':True,'buffer_tank_volume':500.,'combi_dhw_effectiveness':.6},
 'on, eff .6, max 55':{'dhw_combi_tank_enabled':True,'buffer_tank_volume':500.,'combi_dhw_effectiveness':.6,'buffer_max_temperature':55.},
 'on, outlet 48':{'dhw_combi_tank_enabled':True,'buffer_tank_volume':500.,'heat_pump_max_outlet_temp':48.},
 'on, cooling rate stored':{'dhw_combi_tank_enabled':True,'buffer_tank_volume':500.,'buffer_cooling_rate':.3},
}
for n,x in cases.items():
    cfg={**B,**x}; new=tm.store_as_two_tanks(cfg); p=tm.ThermalParameters.from_config(new); old=tm.ThermalParameters.from_config({k:v for k,v in cfg.items() if k!='dhw_combi_tank_enabled'})
    s=p.dhw_store; tap=s.tap_temp_for_store(p.dhw_tank_setpoint)
    left=sorted(k for k in new if 'dhw_combi_tank' in k)
    print(f"{n:26s} store={new.get('combi_store')} active={p.one_store} V={p.buffer_tank_volume:.0f}+{p.dhw_tank_volume:.0f} UA {1000*p.buffer_tank_heat_loss_coefficient:.2f}+{1000*p.dhw_tank_heat_loss_coefficient:.2f} W/K (whole before {1000*old.buffer_tank_heat_loss_coefficient:.2f}) eff={p.dhw_effectiveness} tank held at {p.dhw_tank_setpoint:.1f}, tap there {tap:.1f} (min 45) cycle {p.dhw_cycle_temp} again-same={tm.store_as_two_tanks(new)==new} left={left}")
