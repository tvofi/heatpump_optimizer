"""Published wood view while the detector sees a fire, through wood_fuel_from_parts (the coordinator's one call)."""
import json
from datetime import datetime,timedelta,timezone
from types import SimpleNamespace as NS
from custom_components.heatpump_optimizer import wood_fuel as wf, external_heat as eh
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters
cfg={"wood_furnace_enabled":True,"wood_tank_top_entity":"sensor.wood_tank_top","external_heat_detection_enabled":True,
 "wood_type":"mixed","wood_packing":"packed","wood_price_sek_m3":1275.0,"wood_furnace_efficiency":75.0}
t0=datetime(2026,1,15,tzinfo=timezone.utc); n=24
det=eh.ExternalHeatDetector(eh.ExternalHeatConfig(enabled=True))
det.update(eh.ExternalHeatObservation(now=t0,override=True,outlet_temp=45.0,hp_tank_temp=35.0,wood_top=70.0,wood_bottom=60.0,space_demand_kw=5.0))
print("suppressing",det.suppressing,"free kW",round(det.state.free_heat_kw,3))
res=NS(timestamps=[t0+timedelta(hours=i) for i in range(n)],prices=[1.0]*n,
 space_cop=[3.0]*n,heat_pump_on_schedule=[True]*n,power_schedule=[2.0]*n,dhw_power_schedule=[0.0]*n)
v=wf.wood_fuel_from_parts(cfg,external_heat=det,opt_config=NS(dt_hours=1.0,min_temp=20.0),thermal_params=ThermalParameters(),
 current_state=NS(wood_tank_temperature=70.0),result=res,local_tz=timezone.utc)
print("detected slots",json.dumps(v["slots"]))
