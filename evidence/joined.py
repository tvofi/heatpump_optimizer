"""Joined tanks, buffer above the pump's outlet: where does one step's pump heat go? Run in a tree root."""
import sys; sys.path[:0]=["tests/hastub","custom_components","tests"]
import numpy as np
from dataclasses import replace
from heatpump_optimizer import thermal_model as T, const as c, battery as B
import plant_cells as pc
p=T.ThermalParameters.from_config({c.CONF_HEAT_PUMP_MAX_OUTLET_TEMP:55.,c.CONF_MIXING_VALVE_MODE:"manual",c.CONF_BUFFER_TANK_VOLUME:300.})
for k,v in dict(two_zone_enabled=True,topology_layout_override="two_tank_4way",wood_tank_configured=True,wood_tank_volume=500.,tank_coupling="joined",pump_inlet="joining_pipe",coupling_phi=.3,buffer_max_temp=70.,charge_offset_space_k=5.).items(): setattr(p,k,v)
S=lambda b,w:T.ThermalState(room_temperature=21.,slab_temperature=24.,upper_floor_temperature=21.,lower_floor_temperature=21.,buffer_tank_temperature=b,dhw_temperature=b,wood_tank_temperature=w,outdoor_temperature=0.)
bad=0
for b in (54.,55.5,58.,60.,65.):
    for w in (30.,40.,50.):
        r=[]
        for kw in (0.,6.):
            m=T.ThermalModel(p); o=m.simulate_step(S(b,w),kw/3,0.,dt_hours=.25,measured_heat_kw=kw)
            r.append((o.buffer_tank_temperature,o.wood_tank_temperature,m._step_buffer_refused))
        db=(r[1][0]-r[0][0])*p.buffer_tank_thermal_mass; dw=(r[1][1]-r[0][1])*p.wood_tank_thermal_mass
        flag="  <- running the pump cools the buffer" if db<-1e-6 else ""; bad+=bool(flag)
        print(f"buffer {b} wood {w}: 1.5 kWh pumped -> buffer {db:+.3f} wood {dw:+.3f} refused {r[1][2]*.25:.3f}{flag}")
print("starts where the pump cools the buffer:",bad,"of 15")
q=T.ThermalParameters.from_config({**pc.TWO_TANK,**{c.CONF_DHW_WOOD_COIL_ENABLED:True,c.CONF_WOOD_TANK_VOLUME:100.}})
s=S(45.,55.); l=T.ThermalModel(q).apply_dhw_coil(s,15.,55.,1.); print("D2-s1-04: active",q.dhw_coil_active,"kWh from nothing %.4f"%((15-l)-(55-s.wood_tank_temperature)*q.wood_tank_thermal_mass))
s1=T.ThermalParameters.from_config({c.CONF_HEAT_PUMP_MAX_OUTLET_TEMP:55.,c.CONF_MIXING_VALVE_MODE:"manual",c.CONF_BUFFER_TANK_VOLUME:300.})
x=next(k for k in B.build(s1,S(65.,None),comfort_min=20.,comfort_max=23.,dhw_min=40.,dhw_max=60.,cop=3.).components if k.name=="buffer_tank"); print("published buffer at 65 C: max",x.max_temperature,"stored %.1f usable %.1f"%(x.stored_kwh,x.usable_kwh))
