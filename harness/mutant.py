"""The shift with the one-line repair (no sample while the loop stands): same readings, both states of the pump."""
import sys,types; R=sys.argv[1]; sys.path[:0]=[R+"/tests/hastub",R]
from custom_components.heatpump_optimizer import valve_store as V, slab_seed as S, const as K
from custom_components.heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
class Rd:
    def __init__(s,pump): s.p=pump
    def read(s,k):
        v={K.CONF_VALVE_OUTLET_TEMP_ENTITY:22.,K.CONF_BUFFER_TANK_TEMP_ENTITY:45.,K.CONF_INDOOR_TEMP_ENTITY:20.6}.get(k)
        return types.SimpleNamespace(ok=v is not None,ok_value=v,problem=None if v is not None else "not_configured")
    def read_bool(s,k): return types.SimpleNamespace(ok=s.p is not None and k==K.CONF_SPACE_PUMP_ENTITY,flag=s.p)
m=ThermalModel(ThermalParameters(mixing_valve_mode="manual",buffer_tank_volume=500.)); st=ThermalState(room_temperature=20.6,outdoor_temperature=3.)
rep=lambda r: 0. if S.loop_stopped(r) else V.observe_valve_shift(V.ValveCurveShift(),r,m,st,1.)
for lab,p in (("pump on",True),("pump off",False),("no pump entity",None)): print(f"{lab:15s} main {V.observe_valve_shift(V.ValveCurveShift(),Rd(p),m,st,1.):+.1f} K, with the check {rep(Rd(p)):+.1f} K")
