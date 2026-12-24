"""lx_check.py <features_model.py> null|own|level <one|two> <derate>: one solve of that file's combi-flux check, with one planted fault.

own: the scored flux is derated at the hot water's own draw. level: delivered_heat_kw reads the level at derate 0.
Run in the head's root with PYTHONPATH=tests/hastub:tests:custom_components.
"""
import sys
from dataclasses import replace
from datetime import datetime as _pl_dt, timezone as _pl_tz
from unittest import mock

import harness  # noqa: F401 -- the stub paths
import numpy as np
from heatpump_optimizer import optimizer as _pl_opt, thermal_model as _hm_tm

path, fault, zones, derate = sys.argv[1:5]
src = open(path).read()
a = src.index("from profiles import solve_inputs as _lx_inputs")
text = src[a:src.index("R.check(", a)]
for old, new in (("for _tz_on in (False, True):\n", f"for _tz_on in ({zones == 'two'},):\n"),
                 ("for _d in (0.0, 0.3):\n", f"for _d in ({derate},):\n")):
    assert text.count(old) == 1, old
    text = text.replace(old, new)
if fault == "own":
    real = _pl_opt.combi_dhw_net_series
    _pl_opt.combi_dhw_net_series = lambda *x, **k: real(*x, **{**k, "level_kw": None})
if fault == "level":
    law = _hm_tm.delivered_heat_kw

    def planted(params, cop, power, level_kw=None, *, factor=None):
        if params.cop_partload_derate:
            return law(params, cop, power, level_kw, factor=factor)
        return cop * power * (1.0 - 0.01 * (power if level_kw is None else level_kw))
    _hm_tm.delivered_heat_kw = planted
g = globals()
exec(compile(text, "slice", "exec"), g)
print(fault, "steps with both legs:", int(np.sum((g["_lx_sp"] > 1e-6) & (g["_lx_dw"] > 1e-6))), g["_lx_got"])
