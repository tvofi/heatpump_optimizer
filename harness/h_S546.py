"""Published wood view of a wood house on a day with cheaper hours, through wood_fuel_from_parts (the coordinator's one call)."""
import json
from datetime import datetime,timedelta,timezone
from types import SimpleNamespace as NS
from custom_components.heatpump_optimizer import wood_fuel as wf
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters
from custom_components.heatpump_optimizer.external_heat import ExternalHeatDetector
cfg={"wood_furnace_enabled":True,"wood_tank_top_entity":"sensor.wood_tank_top","external_heat_detection_enabled":True,
 "wood_type":"mixed","wood_packing":"packed","wood_price_sek_m3":1275.0,"wood_furnace_efficiency":75.0}
t0=datetime(2026,1,15,tzinfo=timezone.utc); n=24
res=NS(timestamps=[t0+timedelta(hours=i) for i in range(n)],prices=[4.0 if i in(6,7,17,18) else 1.0 for i in range(n)],
 space_cop=[3.0]*n,heat_pump_on_schedule=[True]*n,power_schedule=[2.0]*n,dhw_power_schedule=[0.0]*n)
v=wf.wood_fuel_from_parts(cfg,external_heat=ExternalHeatDetector(),opt_config=NS(dt_hours=1.0,min_temp=20.0),thermal_params=ThermalParameters(),
 current_state=NS(wood_tank_temperature=None),result=res,local_tz=timezone.utc)
print("ready",v["ready"],"cheaper",v["cheaper"],"hours",v["cheaper_hour_count"])
print("windows",json.dumps(v.get("cheaper_windows")),"lighting",v.get("lighting_start"),v.get("lighting_end"))
