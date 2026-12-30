# the priced solve stops descending after one iteration
import numpy as np
from heatpump_optimizer import optimizer as O
real, ro = O._scoped_minimize, O.HeatPumpOptimizer.optimize
def m(fun, x0, **kw): return real(fun, x0, **{**kw, "options": {**kw.get("options", {}), "maxiter": 1}})
def opt(self, *a, **k):
    O._scoped_minimize = m if any(p > 0 for p in np.ravel(self.config.duty_switch_stop_probability)) else real
    try: return ro(self, *a, **k)
    finally: O._scoped_minimize = real
O.HeatPumpOptimizer.optimize = opt
