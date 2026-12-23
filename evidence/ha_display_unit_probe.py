# reviewer's probe: the unit the recorder returns rows in (live state's unit) vs the unit _extract_series reads (metadata)
from homeassistant.components.recorder.statistics import _get_statistic_to_display_unit_converter as g
for cls,meta,state,v in (("temperature","°C","°F",0.0),("temperature","°F","°C",32.0),("energy","Wh","kWh",1500.0),("power","kW","W",1.5),("temperature","°C","°C",0.0)):
    c=g(cls,meta,state,None); print(cls,"metadata",meta,"state",state,"stored",v,"returned",c(v) if c else v)
