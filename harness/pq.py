"""What the frozen idle tank reaches: figures the product shows or prices from the tank of a house without a valve."""
import numpy as np
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries
from heatpump_optimizer import battery
W=WeatherSeries(outdoor_temps=np.full(192,-5.0))
def ledger(name,f,kw=1.0):
    p=ThermalParameters(**f); m=ThermalModel(p)
    s=ThermalState(room_temperature=21.,slab_temperature=24.,upper_floor_temperature=21.,lower_floor_temperature=21.,buffer_tank_temperature=45.,outdoor_temperature=-5.)
    c=p.buffer_tank_heat_loss_coefficient; from heatpump_optimizer.emitters import buffer_capacity
    b=m.simulate_trajectory_batch(s,np.full((1,192),kw),W)["buffer"][0]
    want=20+25*np.exp(-c/buffer_capacity(p)*48)
    print(f"{name:26s} tank after 48 h {b[-1]:7.3f}  closed form {want:7.3f}  heat kept that a real tank loses {buffer_capacity(p)*(b[-1]-want):6.3f} kWh; store in battery view: {p.buffer_is_store}")
ledger("one zone",{}); ledger("two zones",dict(two_zone_enabled=True)); ledger("two zones, 750 l",dict(two_zone_enabled=True,buffer_tank_volume=750.))
