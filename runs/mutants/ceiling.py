import numpy as np
from heatpump_optimizer.dhw_planner import DhwPlanner as D
o = D._dhw_raise_fits
D._dhw_raise_fits = lambda self, c, b, ceiling, *a, **k: o(self, c, b, np.roll(ceiling, 1), *a, **k)
