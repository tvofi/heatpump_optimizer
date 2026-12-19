"""room_history._step_pairs docstring says pairs hold the first row's calling share; feed a row with none."""
import sys, os, re; sys.path.insert(0, os.path.dirname(__file__)); from _common import setup
a, root = setup()
from custom_components.heatpump_optimizer import room_history as rh
h = rh.History(times=[0, 30], rooms={"sensor.r": {"t": [2000, 2010], "target": [2100, 2100], "call": [None, 5000]}},
               house={"outdoor": [0, 0], "return": [None, None], "power": [None, None], "space": [None, None]})
pairs = rh._step_pairs(h, h.rooms["sensor.r"]["t"])
bad = sum(1 for i, j in pairs if h.rooms["sensor.r"]["call"][i] is None)
claim = 1 if re.search(r"and the first row's calling share", rh._step_pairs.__doc__ or "") else 0
print(f"RESULT pairs_without_first_call={bad}")
print(f"RESULT docstring_claims_call_filter={claim}")
print(f"RESULT contradiction={bad * claim}")
