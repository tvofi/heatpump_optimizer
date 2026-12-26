"""migration_check.py ROWS: what the entry migration makes of the D12 combi installs."""
import collections, json, sys
sys.path[:0] = ["tests", "tests/hastub", "custom_components"]
from heatpump_optimizer import thermal_model as TM
n = collections.Counter()
for r in json.load(open(sys.argv[1])):
    if r[0] == "install":
        c = TM.store_as_two_tanks(r[2]["config"]); p = TM.ThermalParameters.from_config(c)
        n[r[2]["config"].get("dhw_combi_tank_type"), c.get("combi_store"), p.dhw_charge_below, TM.store_as_two_tanks(c) == c] += 1
print("type before, answer after, share read, second run changes nothing: installs"); [print(k, v) for k, v in sorted(n.items(), key=str)]
