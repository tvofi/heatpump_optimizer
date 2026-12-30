"""The new check of tests/features_plan.py alone, on whichever tree is the current directory."""
import os, sys
sys.path[:0] = [os.path.abspath(p) for p in ("tests", "tests/hastub", "custom_components")]
import numpy as np
from unittest import mock as _sa_mk
from heatpump_optimizer import optimizer as _dsp_om
class R:
    check = staticmethod(lambda name, ok, why="": print("ok  " if ok else "FAIL", name[:80], "" if ok else why[:400]))
src = open(sys.argv[1]).read(); a = src.index("def _nz_eased_ends("); exec(src[a:src.index("_nz_lit3 = {zone")])
