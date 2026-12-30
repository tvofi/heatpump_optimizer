"""The reference-opening check of tests/features_plan.py alone (its failing pair), on the tree that is the current directory."""
import os, sys
sys.path[:0] = [os.path.abspath(p) for p in ("tests", "tests/hastub", "custom_components")]
from datetime import datetime, timezone
import numpy as np
from heatpump_optimizer import optimizer as _dsp_om
UTC, _DspOpt = timezone.utc, _dsp_om.HeatPumpOptimizer
class R:
    check = staticmethod(lambda name, ok, why="": print("ok  " if ok else "FAIL", name[-60:], why))
s = open("tests/features_plan.py").read()
a, b, c, d = s.index("def _tkc_case("), s.index("_tkc_spread = np.r_"), s.index("def _tkc_two_floor("), s.index('_tkc_opt, _tkc_in = _tkc_case(True, "none", _tkc_spread)')
exec(s[a:b]); exec(s[b:s.index("\n", b)]); exec(s[c:d])
print("starts equal:", _tkc_s0[0] == _tkc_s1[0])
