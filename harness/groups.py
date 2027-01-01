"""Houses in which one floor is told to take no heat, reached from valid settings (radiator_power_fraction at the slider's ends): what each triaged mutant publishes, and keeps over a restart."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import survivors as r
for house, share in (("two-zone radiators/radiators", 0.0), ("two-zone radiators/floor", 1.0)):
    p = r.params(house, radiator_power_fraction=share)
    print(f"\n## {house}, radiator_power_fraction {share}: start", [float(f"{s.start:.4g}") for s in r.el.zone_specs(p)])
    for k, m in r.M.items():
        if k != "moved:>=": print(f"  {k:15}", r.attempt(lambda: r.cycle(m, p)))
from heatpump_optimizer import thermal_model as tm
p = tm.ThermalParameters(mixing_valve_mode="manual", zone_groups=tuple(
    tm.ZoneGroupSpec(group_id=g, label=g, thermal_mass_kwh_per_k=4.0, ua_share=0.5, area_share=0.5, emitter_share=s) for g, s in (("a", 1.0), ("b", 0.0))))
print("\n## zone groups, b without an emitter (zone_answers.py:160): start", [float(f"{s.start:.4g}") for s in r.el.zone_specs(p)])
for k, m in r.M.items():
    if k != "moved:>=": print(f"  {k:15}", r.attempt(lambda: r.cycle(m, p)))
