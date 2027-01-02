"""p3_new_install in houses without some of the writers: the first cycle has no plan, then the tank, a restart, the exit."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p3_new_install as N
from rig import *
CURVE = {"heat_curve_displace_entity": "", "ecl110_displace_set_topic": "", "ecl110_command_topic": ""}
REST = {**CURVE, "heat_pump_switch_entity": "", "compressor_freq_entity": "", "mixing_valve_write_entity": "",
        "vvc_pump_entity": "", "space_circulation_pump_entity": "", "space_setpoint_entity": ""}
real = N.plant
for name, gone in (("no heat-curve entity", CURVE), ("the mode and the tank only", REST)):
    N.plant = lambda night=None, **over: real(night, **{**gone, **over})
    for options in ("full", "nospace"):
        for duty in "ds":
            one, left = run(N.first(duty, options, "off", False))
            print("  ", name, options, duty, "off", left)
