"""Usage: python3 round_probe.py <checkout>. The hot-water target written for a layered combi store whose tap needs more than the limit."""
import sys
R=sys.argv[1]; sys.dont_write_bytecode=True
for d in ('/custom_components','/tests/hastub','/tests'): sys.path.insert(0,R+d)
import harness  # noqa: F401
from heatpump_optimizer import inputs
from heatpump_optimizer.thermal_model import ThermalParameters, dhw_step_target_c
base=dict(dhw_enabled=True,mixing_valve_mode="smart_write",dhw_effectiveness=0.85,buffer_tank_volume=270.0,dhw_tank_volume=270.0,combi_potable_volume_l=40.0)
for one,lim,tap in ((True,50,45),(True,50,50),(True,58,45),(False,50,45)):
    p=ThermalParameters(**base,one_store=one,dhw_setpoint=lim,dhw_min_temp=tap,dhw_legionella_enabled=False)
    for step,hi in ((.5,None),(1.,None),(5.,None),(5.,52.)):
        g=inputs.SetpointGrid("°C",step,None,hi)
        w=dhw_step_target_c(p,False,g)
        print(f"combi={one} limit={lim} tap={tap} plan_target={p.dhw_tank_setpoint:.2f} max={p.dhw_max_temp:.2f} step={step} entity_max={hi} written={w} short_by={p.dhw_tank_setpoint-w:.2f}")
