"""D6 README Known-limitations 'step-response experiment will not run on a typical slab house'.

Run from a worktree root:  PYTHONPATH=tests/hastub python3 <this> 
Key: sysid.SystemIdentification.arm(plant=default slab ThermalParameters) return value,
and sysid.adoption_decision on a completed fit with a tight UA interval (no residual-noise input exists).
RESULT slab_house_armed=1 means the README's 'refuses to arm on such a house' is false.
"""
import sys, datetime as dt, re
sys.path.insert(0, "custom_components")
from heatpump_optimizer import sysid
from heatpump_optimizer.thermal_model import ThermalParameters
p = ThermalParameters()
print("slab C_s", p.slab_thermal_mass, "k_s", p.slab_heat_transfer, "C_r", p.room_thermal_mass,
      "slab tau h", round(p.slab_thermal_mass / max(p.slab_heat_transfer, 1e-9), 1))
s = sysid.SystemIdentification()
armed = s.arm(dt.datetime(2026, 1, 15, 22, 0, tzinfo=dt.timezone.utc), plant=p, learner_samples=0)
print("arm reason:", s.result.reason if s.result else None)
readme = open("README.md", encoding="utf-8").read()
claims_refusal = int("refuses to arm the experiment on such a house" in readme)
claims_noise = int(bool(re.search(r"residual noise staying under ~0\.02", readme)))
# does the adoption gate take any residual-noise input at all?
noise_gate = int(any("residual" in f for f in sysid.SysIdResult.__dataclass_fields__))
print(f"RESULT slab_house_armed={int(bool(armed))} readme_claims_refusal={claims_refusal} "
      f"readme_claims_residual_gate={claims_noise} code_residual_gate_fields={noise_gate} "
      f"adoption_bar_pct={round((2.718281828**sysid.UA_ADOPTION_HALFWIDTH_BAR-1)*100,1)}")
