"""Reviewer's probe: every memo hit of optimizer._descend is re-descended and compared bit for bit. argv: script [args]"""
import sys, runpy, atexit
sys.path[:0] = ["custom_components", "tests"]
import numpy as np
import harness  # noqa
from heatpump_optimizer import optimizer as o
real = o._descend; n = dict(calls=0, hits=0, bad=0, exo_dicts=0)
def probe(opt, scope, starts, dhw, descent, memo):
    n["calls"] += 1
    before = None if memo is None else len(memo)
    res = real(opt, scope, starts, dhw, descent, memo)
    if memo is not None and len(memo) == before:
        n["hits"] += 1
        again = real(opt, scope, starts, dhw, descent, None)
        if not (np.array_equal(res.x, again.x) and res.fun == again.fun): n["bad"] += 1
    return res
o._descend = probe
atexit.register(lambda: print("RESULT memo_check", *(f"{k}={v}" for k, v in n.items()), flush=True))
sys.argv = sys.argv[1:]
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
runpy.run_path(sys.argv[0], run_name="__main__")
