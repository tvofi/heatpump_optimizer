"""V2/V3 of D12-s3-71. Run: python3 $HOME/verify-D12-3/v71_freq.py
Metric: (a) kW of solver ceiling lost by the stood-down control, against the same entry on 'observe'; (b) how many of the two
options-page saves accept the combination. Null: modulating + control."""
import common
from types import SimpleNamespace as NS
from custom_components.heatpump_optimizer import const as C, draw_range as dr, freq_control as fc, thermal_model as tm
base={C.CONF_COMPRESSOR_FREQ_ENTITY:"number.f",C.CONF_POWER_ENTITY:"sensor.p",C.CONF_SPACE_SETPOINT_ENTITY:"number.s",C.CONF_SPACE_SETPOINT_UNIT:"flow",C.CONF_PUMP_DUTY_MODE:C.PUMP_DUTY_MODES[2]}
now=1.7e9
def top(cfg):
    d=dr.DrawRange(config=(1.0,6.0)); d.ceiling.extend((now-600*i,4.2) for i in range(8,0,-1))
    b=dr.solve_band(d,NS(min_electrical_power=1.0,max_electrical_power=6.0),tm.probe_install(cfg),now,applies_floor=True); return b.solve_max_kw,b.reason
M,F=C.CONF_COMPRESSOR_MODULATION,C.CONF_FREQ_CONTROL_MODE
for name,x in (("on_off",{M:C.COMPRESSOR_MODULATION_ON_OFF}),("legacy_clamp",{C.CONF_CLAMP_PLANNED_LEVELS:True}),("modulating(null)",{M:C.COMPRESSOR_MODULATION_MODULATING})):
    con,obs={**base,**x,F:"control"},{**base,**x,F:"observe"}
    print(f"RESULT {name}: in_force={fc.mode_in_force(con,False)} solver_top control={top(con)} observe={top(obs)} lost={top(con)[0]-top(obs)[0]:.2f} kW flow_driven={tm.flow_setpoint_driven(con)}/{tm.flow_setpoint_driven(obs)}")
on={**base,M:C.COMPRESSOR_MODULATION_ON_OFF}; ctl={**base,F:"control"}
print("RESULT metering page (control onto on/off):",fc.mode_errors({F:"control"},on)); print("RESULT metering page (control onto legacy clamp):",fc.mode_errors({F:"control"},{**base,C.CONF_CLAMP_PLANNED_LEVELS:True}))
print("RESULT thermal page (on/off onto control):",fc.modulation_errors({M:C.COMPRESSOR_MODULATION_ON_OFF},ctl)); common.tail()
