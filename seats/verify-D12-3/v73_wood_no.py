"""V2 of D12-s3-73. Run: python3 $HOME/verify-D12-3/v73_wood_no.py
Metric: over the 2x2 of (furnace, tank) answers, each with both probes picked: does the real thermal model run a wood tank
(wood_tank_configured / two-tank layout) after derive, and does the page read 'tank: yes' back. Valve throttling, two zones."""
import common
from custom_components.heatpump_optimizer import const as C, quick_setup as Q, thermal_model as tm
def go(furn,tank,probes=True,cur={}):
    a={Q.FIELD_TWO_ZONE:True,Q.FIELD_BUFFER_TANK:True,Q.FIELD_DHW_TANK:True,Q.FIELD_WOOD_FURNACE:furn,Q.FIELD_WOOD_BUFFER_TANK:tank}
    if probes: a|={k:"sensor."+k for k in Q.WOOD_PROBES}
    d={**cur,**Q.derive(a,cur)}; cfg={**d,"mixing_valve_type":"throttling","mixing_valve_mode":"throttling"}
    p=tm.ThermalParameters.from_config(cfg) if hasattr(tm.ThermalParameters,"from_config") else tm.params_from_config(cfg)
    return bool(d.get(C.CONF_WOOD_TANK_TOP_ENTITY)),Q.stored_answers(d).get(Q.FIELD_WOOD_BUFFER_TANK),p.wood_tank_configured,getattr(p,"topology_layout",None)
for f in (False,True):
    for t in (False,True):
        for pr in (False,True): print(f"RESULT furnace={f} tank={t} probes={pr}: (probe stored, reads back, model wood tank, layout)={go(f,t,pr)}")
print("RESULT switch a stored tank yes->no:",go(True,False,True,{**{k:"sensor."+k for k in Q.WOOD_PROBES}})); common.tail()
