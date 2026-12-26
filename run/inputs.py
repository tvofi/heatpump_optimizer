"""Rows the note lists at 0 compared: today's plant against the zone engine over the list, both at 30 s, one schedule."""
import warnings; warnings.simplefilter("ignore")
import numpy as np, dataclasses
from heatpump_optimizer import thermal_model as TM
from engines import arm, Fine
n=96; k=np.arange(n)
base=dict(outdoor_temps=-5+5*np.sin(k/15),solar_radiation=np.maximum(0,300*np.sin(k/15-1)),wind_speeds=3+2*np.sin(k/7),precipitation=np.maximum(0,np.sin(k/9)))
print([f.name for f in dataclasses.fields(TM.WeatherSeries)])
P=np.where(k%16<8,1.5,0.)
S=lambda wood=None:TM.ThermalState(room_temperature=21.,slab_temperature=23.,upper_floor_temperature=21.,lower_floor_temperature=21.,buffer_tank_temperature=35.,wood_tank_temperature=wood)
extra={"none":{}, "room heat":{"room_heat_kw":np.stack([np.where(k%30<10,.8,0.),np.where(k%40<10,.3,0.)],1)},"external heat":{"external_heat_kw":np.where(k%24<8,2.,0.)}}
for z in (False,True):
  for mode in ("none","manual"):
    for ratio in ((1.0,1.3) if z else (1.0,)):
      for tag,e in extra.items():
        p=TM.ThermalParameters(two_zone_enabled=z,mixing_valve_mode=mode,lower_floor_loss_ratio=ratio)
        w=TM.WeatherSeries(**base,**e); h=[]
        for a in ("today","exact"):
            q=arm(p,a)
            if a=="exact" and z: q.zone_loss_ratios=(1.0,ratio)
            t=Fine(q).simulate_trajectory(S(),P,w,dt_hours=.25); h.append(t)
        d=[None if x is None or y is None else round(float(np.abs(np.asarray(x)-np.asarray(y)).max()),4) for x,y in zip(*h)]
        print("two" if z else "one",mode,"ratio",ratio,tag,dict(zip(("room","slab","upper","lower","buffer","refused","wood","source"),d)))
