"""judge_same.py OLD NEW: running_cycle.judge before and after limits_c, over every mix of its arguments: verdicts must be equal."""
import itertools, json, subprocess, sys
R = r'''
import sys, inspect, itertools; sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
from heatpump_optimizer.running_cycle import judge
new = "limits_c" in inspect.signature(judge).parameters
for peak, why, cause, un, probe, pend, ap, mk, o, s in itertools.product((None, 44., 55., 59.5, 61.), (None, "timeout"), (None, "stopped"), (False, True), (False, True), (False, True), (None, 50.), (0., 2.), (None, 55., 65.), (None, 50., 70.)):
    kw = {"limits_c": (o, s)} if new else {"outlet_limit_c": o, "store_max_c": s}
    try: r = repr(judge(peak=peak, target=60., why=why, cause=cause, unhonoured=un, probe=probe, pending=pend, attempt_peak=ap, margin_k=mk, **kw))
    except Exception as e: r = "raise " + type(e).__name__
    print(r)
'''
a, b = (subprocess.run([sys.executable, "-c", R], cwd=t, capture_output=True, text=True).stdout.splitlines() for t in sys.argv[1:3])
print("cases", len(a), len(b), "different", sum(x != y for x, y in zip(a, b)), "distinct verdicts", len(set(a)), "raised", sum(x[:5] == "raise" for x in a))
