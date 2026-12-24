import json,sys
sys.path[:0]=["tests/hastub","custom_components"]
from heatpump_optimizer import topology
print(json.dumps(topology.describe_setup({"mixing_valve_mode":"manual","two_zone_mode":"on"})))
