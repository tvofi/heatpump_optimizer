"""Judge: D6-s11-06. The stored result of each action, read by production's own overlap rule; then both gates always run.
Run from a tree root with PYTHONPATH=tests/hastub:tests:custom_components"""
import sys, os
sys.path.insert(0, "dev/audit/rounds/round12/D6/s11")
import f_off_overlap as X, probes_f as F
from heatpump_optimizer import quiet_windows as Q, services as S
A = ("set_thermal_parameters", "apply_schedule")
for spec in ("10:00-11:00", "09:00-13:00", "13:00-14:00"):
    n = [X.accepted(a, {"quiet_off_windows": "10:00-12:00"}, {"dhw_windows": spec}) for a in A]
    print(f"RESULT dhw={spec} accepted={n} overlap_rule={Q.overlap_problem('', '10:00-12:00', spec)}")
