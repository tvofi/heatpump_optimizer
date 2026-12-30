"""Run dev/audit/harnesses/r12_slow_device_cycles.py on a tree that lost the two names its plant reads.

usage (from the tree under test): PYTHONPATH=tests/hastub python3 play_shim.py <the harness's own arguments>
Builder: the reviewer. Without the shim every `play` row is an AttributeError at 36b9541907 and at 5f85c2f174.
`one_store` is the store that makes the hot water (`combi_tank_active`); `two_zone_uas` is copied from 019f403f, valve_store.py:770.
"""
import os
import sys
TREE = os.getcwd()
sys.path[:0] = [os.path.join(TREE, "custom_components"), os.path.join(TREE, "tests", "hastub")]
from heatpump_optimizer import thermal_model as TM, valve_store as V


def two_zone_uas(p):
    design = p.max_electrical_power * p.cop_nominal_floored / p.emitter_design_delta_t_floored
    return p.radiator_power_fraction * design, (1.0 - p.radiator_power_fraction) * design


V.two_zone_uas = two_zone_uas
if not hasattr(TM.ThermalParameters, "one_store"):
    TM.ThermalParameters.one_store = property(lambda p: p.combi_tank_active)
H = os.path.join(TREE, "dev/audit/harnesses/r12_slow_device_cycles.py")
sys.argv[0] = H
exec(compile(open(H, encoding="utf-8").read(), H, "exec"), {"__name__": "__main__", "__file__": H})
