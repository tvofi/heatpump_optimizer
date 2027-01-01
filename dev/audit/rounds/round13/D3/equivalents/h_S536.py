# A mild evening, the valve (manual, outlet probe) at its curve to the decimal, then the box's clock is set back 12 minutes.
from types import SimpleNamespace as NS
from custom_components.heatpump_optimizer import valve_store as vs, const as C
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters, ThermalModel, ThermalState
p=ThermalParameters(); p.mixing_valve_mode="manual"; p.mixing_valve_target=21.0
m=ThermalModel(p); print("curve",m.flow_target_for_indoor(21.0,20.0))
class R:
    def __init__(s,out,tank,room): s.v={C.CONF_VALVE_OUTLET_TEMP_ENTITY:out,C.CONF_BUFFER_TANK_TEMP_ENTITY:tank,C.CONF_INDOOR_TEMP_ENTITY:room}
    def read(s,k):
        v=s.v.get(k); return NS(problem=None if v is not None else "not_configured",ok=v is not None,ok_value=v,value=v)
    def read_bool(s,k): return NS(ok=False,flag=None)
    def read_flow_kg_s(s,k): return NS(ok=False,ok_value=None,value=None)
sh=vs.ValveCurveShift(); c=m.flow_target_for_indoor(21.0,20.0)
def cycle(label,h,out,tank,room):
    st=ThermalState(room_temperature=room,outdoor_temperature=20.0)
    print(label,"shift",vs.observe_valve_shift(sh,R(out,tank,room),m,st,h),"held",sh.shift_k,sh.updated_at_h)
cycle("t=0 valve runs 4 K hot",100.0,c+4,40.0,20.5)
cycle("t=1h05 tank drained, outlet on the curve",101+5/60,c,c+1,20.9)
cycle("clock set back 12 min, room at target",101-7/60+.01,c,c+1,21.0)
