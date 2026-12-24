"""Reviewer-built, round 3, on the finder's m7lib and rv_open_seams' plant anchor (real package copy)."""
import sys
g=sys.argv[1]; sys.argv[1]="hub"
import rv_open_seams as R, m7lib as L
arms={"kwargs_control":f"import threading\nthreading.Thread(target=_m7_bump, kwargs={{'cfg': {R.CF}}}).start()",
"pool_kwds":f"import multiprocessing.pool\nmultiprocessing.pool.ThreadPool(1).apply_async(_m7_bump, kwds={{'cfg': {R.CF}}})",
"dunder_call":f"_m7_bump.__call__({R.CF})",
"pool_map_func_kw":f"import multiprocessing.pool\nmultiprocessing.pool.ThreadPool(1).map(func=_m7_bump, iterable=[{R.CF}])"}
L.run("hub_solve_writes",{g:R.hub(arms[g])})
