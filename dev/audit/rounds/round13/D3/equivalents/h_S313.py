import sys
from custom_components.heatpump_optimizer import pump_arbiter  # same tree
from plants import _PaCoord,_pa_run,_PaNS,FakeState,SEPARATE_TANK,with_config,_pa
from heatpump_optimizer import boost
LOW,MAXES=25,(60,70)
def go(mx,how,unit="flow",kw=1.0,lo=25):
    c=_PaCoord(["Heating","DHW","Heating + DHW"],duties="ss")
    c.hass.states.set("number.water_set",FakeState("20",attributes={"min":lo,"max":mx}))
    c._optimization_result.power_schedule=[kw,kw]
    c._thermal_params=_PaNS(dhw_setpoint=48.0,dhw_tank_setpoint=48.0,dhw_max_temp=48.0,dhw_cycle_temp=None,min_electrical_power=0.4,max_electrical_power=2.0,**SEPARATE_TANK)
    with_config(c,{"space_setpoint_unit":unit})
    if how: c._mode="boost"
    _pa_run(c,1)
    w=[v for d,_s,v in c.writes() if d=="number" and v!=48.0]
    r=_pa.state_for(c).last_pass
    return w, r and {k:getattr(r,k) for k in ("written_c","level_kw","heat_ceiling_c","floor_c","origin","duty") if hasattr(r,k)}
if __name__=="__main__":
    for mx in MAXES:
        for how in (0,1): print("entity max",mx,"boost",how,go(mx,how))
