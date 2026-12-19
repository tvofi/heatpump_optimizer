"""setpoint_check.evaluate docstring names a count of issues; count the issue ids _evaluate raises or clears."""
import sys, os, re; sys.path.insert(0, os.path.dirname(__file__)); from _common import setup
a, root = setup()
from types import SimpleNamespace as NS
from custom_components.heatpump_optimizer import setpoint_check as s
from custom_components.heatpump_optimizer.thermal_model import ThermalParameters
ids = set()
s.set_issue = lambda hass, i, *x, **k: ids.add(i)
s.clear_issue = lambda hass, i: ids.add(i)
class St:
    def get(self, e): return None
s._evaluate(NS(hass=NS(states=St()), effective_config={}, thermal_params=ThermalParameters()), None)
words = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5}
m = re.search(r"raise or clear the (\w+) issues", s.evaluate.__doc__ or "")
stated = words.get(m.group(1), -1) if m else len(ids)
print(f"RESULT issues_touched={len(ids)}")
print(f"RESULT docstring_count={stated}")
print(f"RESULT mismatch={int(stated != len(ids))}")
