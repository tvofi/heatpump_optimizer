"""D14-s1: N-dead-input, dynamic arm for the keys static_seams.py finds no consumer name for.
Metric: inert = option keys whose changed value leaves every field of the coordinator's ThermalParameters unchanged.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s1/dead_input_dyn.py [--perturb]
Expected at 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894: inert=0; --perturb: 1 (exact). Hooked: coordinator's parameters built from the entry.
Perturbation: a planted key nothing reads joins the list. Machine: box B7. Counts only.
"""
import hdr, sys
from harness import FakeHass, FakeEntry
from heatpump_optimizer import coordinator as cm
base = {"tibber_token": "x", "weather_entity": "weather.home", "dhw_enabled": True, "dhw_tank_volume": 200.0}
def params(**k):
    p = cm.HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data={**base, **k}))._thermal_params
    return {f: repr(v) for f, v in vars(p).items() if " at 0x" not in repr(v)}
ref = params(); assert ref == params(), "not reproducible"; inert = 0
cases = {"greywater_recovery_effectiveness": 0.5, "heat_pump_cop_partload_derate": 0.1, "tank_room_temperature": 5.0}
if "--perturb" in sys.argv: cases["planted_unread_key"] = 1.0
for k, v in cases.items():
    ch = sorted(f for f, x in params(**{k: v}).items() if ref.get(f) != x); inert += not ch; print("SEAM", k, "moves", ch[:5])
print(f"RESULT inert={inert} keys"); hdr.tail()
