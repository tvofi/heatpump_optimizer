"""D6 c_en_00 harness: en.json quick_setup wood_buffer_tank says "The optimizer only plans
with the two-tank model once a probe is assigned and a throttling mixing valve is set up
too". Does probe + throttling valve switch the two-tank model on?
Usage (from a tree root): PYTHONPATH=tests/hastub python3 h_twotank.py [ROOT]
Drives production thermal_model.ThermalParameters.from_config(...).two_tank_modelled.
Key: the two_tank_modelled the production seam delivers for the stated preconditions.
Arms: A = probe + manual (throttling) valve, one zone (the text's preconditions);
null control B = the same with two zones (where the text and code agree).
RESULT false_rows = en.json units stating the probe+valve gate, counted when arm A is False."""
import sys, os, json
root = sys.argv[1] if len(sys.argv) > 1 else '.'
sys.path.insert(0, os.path.join(root, 'tests/hastub')); sys.path.insert(0, root)
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters
base = {"wood_tank_top_entity": "sensor.wood_top", "mixing_valve_mode": "manual", "wood_furnace_enabled": True}
a = ThermalParameters.from_config(dict(base, two_zone_mode="off")).two_tank_modelled
b = ThermalParameters.from_config(dict(base, two_zone_mode="on")).two_tank_modelled
en = open(os.path.join(root, 'custom_components/heatpump_optimizer/translations/en.json')).read()
n = en.count('two-tank model once a probe is assigned and a throttling mixing valve is set up too')
print('armA_one_zone_probe_valve two_tank_modelled', a)
print('armB_two_zone_probe_valve two_tank_modelled', b, '(null control)')
print('claim_units', n)
print('RESULT false_rows=%d' % (n if not a else 0))
