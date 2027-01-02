"""The three sensors the group rewrote, read with no data, empty data and wrong data: nodata.py <tree>."""
import sys
T=sys.argv[1]; sys.path[:0]=[T+"/tests/hastub",T+"/tests",T+"/custom_components",T]
from types import SimpleNamespace as N
from custom_components.heatpump_optimizer import sensor as S
for cls in (S.CurrentPriceSensor,S.CurrentSetpointSensor,S.CurrentPowerSensor):
    row=[]
    for d in (None,{}, {"current_action":None},{"current_action":{}},{"current_action":{"setpoint":"x"}},{"current_action":{"setpoint":21.5,"power_kw":2.0,"lower_floor_setpoint":20.0},"current_price":1.25,"price_day_rank":0.5}):
        e=object.__new__(cls); e.coordinator=N(data=d,currency="SEK"); e._entry=N(options={},data={})
        r=[]
        for a in ("native_value","extra_state_attributes"):
            try: r.append(getattr(e,a))
            except Exception as x: r.append(type(x).__name__+": "+str(x)[:60])
        row.append(tuple(r))
    print(cls.__name__,row)
