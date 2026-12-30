"""What the arbiter writes on a combi store in the combined tree (repair 33 over the big batch)."""
import dataclasses, os, sys
sys.path[:0] = [os.path.join(os.getcwd(), p) for p in ("tests/hastub", "tests", "custom_components")]
from heatpump_optimizer import pump_arbiter as pa
from heatpump_optimizer.thermal_model import ThermalParameters as TP
print("params hold:", {n: hasattr(TP, n) for n in ("combi_store_limited", "pump_heat_stop_c", "dhw_everyday_max_c", "one_store", "_one_store_limit")})
kw = dict(dhw_enabled=True, mixing_valve_mode="manual", buffer_tank_volume=500.0, dhw_setpoint=45.0, dhw_min_temp=35.0)
names = {f.name for f in dataclasses.fields(TP)}
kw |= {"one_store": True} if "one_store" in names else {"dhw_combi_tank_enabled": True}
if "dhw_combi_tank_enabled" in names: kw["dhw_combi_tank_enabled"] = True
p = TP(**kw)
from types import SimpleNamespace as NS
print("tank setpoint", getattr(p, "dhw_tank_setpoint", p.dhw_setpoint), "| arbiter's combi stop:", pa._combi_heat_stop_c(NS(params=p, state=None, config={}, thermal=NS(curve_flow_temp=lambda t: None))))
