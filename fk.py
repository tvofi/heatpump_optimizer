import sys; sys.path[:0]=["tests/hastub","tests","custom_components"]
from heatpump_optimizer import config_flow as cf, mixing_valve as mv, zone_groups as zg, const as c
from heatpump_optimizer.thermal_model import ThermalParameters
g=zg.serialize_zone_groups((zg.ZoneGroupSpec("a","A"),zg.ZoneGroupSpec("b","B")))
base={"mixing_valve_mode":"smart_write","mixing_valve_write_entity":"number.valve"}
K=c.CONF_MIXING_VALVE_WRITE_TARGET_KIND
for name,more in (("one floor",{}),("two floors",{"two_zone_mode":"on"}),("one floor, two zone groups",{"zone_groups":g}),("two floors under groups",{"two_zone_mode":"on","zone_groups":g})):
    cur={**base,**more}; p=ThermalParameters.from_config(cur)
    print(f"{name:28}| form:",cf._prefill_errors({K:mv.WRITE_TARGET_FLOW},cur) or "accepted","| cycle:","refuses" if mv.flow_needs_two_zone(mv.WRITE_TARGET_FLOW,p.several_zones) else "writes the flow")
