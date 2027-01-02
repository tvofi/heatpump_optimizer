"""The finder's own harness of D2-s1-73 (h73_switchback_slab.py), run where the second verdict is gone. Arg: the tree.

The harness spies on ``slab_seed.judge`` and asserts the fault's shape (the seed on the old mode, the verdict on the new).
Where ``judge`` no longer exists it is stood in for by a stub nobody calls, and the two asserts are printed, not enforced.
Nothing that is measured is changed.
"""
import os
import re
import sys

R = os.getcwd()
sys.path[:0] = [R, os.path.join(R, "tests"), os.path.join(R, "custom_components")]
PATH = os.path.join(R, "dev/audit/rounds/round13/D2/s1-twin/h73_switchback_slab.py")
src = open(PATH).read()
from heatpump_optimizer import slab_seed  # noqa: E402

if not hasattr(slab_seed, "judge"):
    slab_seed.judge = lambda *a, **k: None
src = src.replace('"judge_t1": judge_modes[-1],', '"judge_t1": (judge_modes or [None])[-1],')
src = re.sub(r'assert base\["seed_mode_t1"\] == "DHW" and base\["judge_t1"\] == \("heat", True\), base',
             'print("   seed on", base["seed_mode_t1"], "judge", base["judge_t1"]) if combi == COMBI_TANKS[0] else None', src)
src = src.replace('assert base["p0"] == "DHW" and base["p1"] == "heat", (layout, combi, base)', 'assert base["p0"] == "DHW" and base["p1"] == "heat"')
exec(compile(src, PATH, "exec"), {"__name__": "__main__", "__file__": PATH})
