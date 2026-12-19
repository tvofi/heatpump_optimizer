#!/usr/bin/env python3
"""Harness (sensor.py _AccumulatingSensor 'period'): accumulators whose period text promises
this_month_kwh / this_month_cost but which can never publish them (no _ledger_line).
Run from a tree root: PYTHONPATH=tests/hastub:. python3 <this> ; prints RESULT false_rows=<n>.
Null control: the accumulators that do book a ledger line read as true."""
import inspect, re
from custom_components.heatpump_optimizer import sensor as s

fget = s._AccumulatingSensor.__dict__["extra_state_attributes"].fget
fget = fget.__defaults__[0] if fget.__defaults__ else fget  # the entity base wraps fget in a finite-scrubber
src = inspect.getsource(fget)
m = re.search(r'"period": \((.*?)\),', src, re.S)
period = "".join(re.findall(r'"([^"]*)"', m.group(1))) if m else ""
promises = "this_month_kwh" in period
emits = 'attrs["this_month_kwh"]' in src and "if self._ledger_line:" in src
subs = [c for c in vars(s).values() if isinstance(c, type) and issubclass(c, s._AccumulatingSensor) and not c.__name__.startswith("_")]
bad = [c.__name__ for c in subs if promises and not (emits and c._ledger_line)]
good = [c.__name__ for c in subs if c not in bad and c.__name__ not in bad]
print(f"period promises month attrs={promises}; month attrs emitted only with a ledger line={emits}")
print(f"false: {bad}")
print(f"null control (true rows): {good}")
print(f"RESULT false_rows={len(bad)}")
