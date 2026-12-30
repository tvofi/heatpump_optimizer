"""away60.py <tree>: 60 h away (rooms may fall to 16), then home at 21; the plan of 72 h, hour steps of 30 min. Null: the same house at home."""
import sys,os,dataclasses
os.chdir(sys.argv[1]); sys.path[:0]=['tests/hastub','tests','custom_components']
import numpy as np
from datetime import datetime,timedelta
from harness import FakeEntry
from profiles import solve_inputs
from heatpump_optimizer import thermal_model as tm
from heatpump_optimizer.optimizer import HeatPumpOptimizer,OptimizationConfig
B=dict(house_heat_loss_coefficient=.15,heat_pump_max_power=5.,mixing_valve_mode='smart_write',dhw_enabled=True,dhw_setpoint=50.,dhw_min_temperature=45.,target_temperature=21.,min_temperature=20.,max_temperature=23.)
H={'separate':dict(B,buffer_tank_volume=300.,dhw_tank_volume=200.),'combi':dict(B,dhw_combi_tank_enabled=True,dhw_combi_tank_type='internal_coil',buffer_tank_volume=500.,combi_potable_volume_l=20.),
 'radiators, no valve':{**B,'mixing_valve_mode':'none','buffer_tank_volume':200.,'dhw_tank_volume':200.,'upper_floor_emitter':'radiators','lower_floor_emitter':'radiators'}}
T0=datetime(2026,1,15); n=144; h=np.arange(n)/2; hd=h%24
pr=np.where(hd<6,.6,np.where(hd<10,2.,np.where(hd<15,.8,np.where(hd<21,1.8,1.2))))
for name,c in H.items():
    if hasattr(tm,'store_as_two_tanks'): c=tm.store_as_two_tanks(c)
    d=dict(FakeEntry(data=c).data); p=tm.ThermalParameters.from_config(d); z=np.zeros(n)
    for o in(-5.,3.):
        for away in(False,True):
            cfg=dataclasses.replace(OptimizationConfig.from_mapping(d),horizon_hours=72,time_step_minutes=30)
            if away: cfg=dataclasses.replace(cfg,away_until=T0+timedelta(hours=60),away_band=dict(target_temp=17.,min_temp=16.,comfort_temp_day=17.,comfort_temp_night=17.))
            s=tm.ThermalState(room_temperature=21.,slab_temperature=23.,upper_floor_temperature=21.,lower_floor_temperature=21.,outdoor_temperature=o,dhw_temperature=50.,buffer_tank_temperature=40.,dhw_hours_since_legionella=20.)
            r=HeatPumpOptimizer(tm.ThermalModel(p),cfg).optimize(inputs=solve_inputs(initial_state=s,prices=pr,outdoor_temps=np.full(n,o),wind_speeds=z,precipitation=z,solar_radiation=z,start_time=T0))
            R=np.array(r.room_temp_trajectory); after=R[120:]
            print(f"{name:20s} {o:+.0f} {'away 60 h' if away else 'home     '} | room lowest {R.min():.2f} at return {R[120]:.2f} after 3 h {R[126]:.2f} end {R[-1]:.2f} highest {R.max():.2f} | K.h under 20 after return {np.maximum(20-after,0).sum()/2:.2f} | space {sum(r.power_schedule)/2:.1f} hw {sum(r.dhw_power_schedule)/2:.1f} kWh {str(r.status)[:10]}",flush=True)
