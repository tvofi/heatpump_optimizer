"""Reviewer's demonstration (rev-4202) that survivors M10 and M12 change behaviour, at the head's valve_store.priced_source."""
import math
import numpy as np
from datetime import datetime, timezone
from heatpump_optimizer import valve_store as vs, optimizer as om
N = 24
src = vs.SecondSource(capacity_kw=np.full(N, 5.0), design_spread_k=5.0)
print("M10 head priced_source(cost=-1 every step) ->", vs.priced_source(src, np.full(N, -1.0), N))
mixed = vs.SecondSource(capacity_kw=np.where(np.arange(N) % 2 == 0, -3.0, 2.0), design_spread_k=5.0)
s, c = vs.priced_source(mixed, np.zeros(N), N)
print("M12 head capacity (input alternates -3/2):", s.capacity_kw[:4])
