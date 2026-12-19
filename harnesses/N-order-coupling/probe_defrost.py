"""Probe: is defrost.DefrostWindow.peek's answer independent of whether _accrue ran first (the detector's
defrost candidate)? Prints RESULT order_dependent=<0|1>.
Command: PYTHONPATH=tests/hastub python3 harnesses/N-order-coupling/probe_defrost.py --repo ."""
import argparse, os, sys
ap = argparse.ArgumentParser(); ap.add_argument("--repo", default="."); a = ap.parse_args()
os.chdir(a.repo); sys.path.insert(0, "tests")
import harness  # noqa
from datetime import datetime, timedelta, timezone
from heatpump_optimizer.defrost import DefrostWindow
t0 = datetime(2026, 1, 10, 12, 0, tzinfo=timezone.utc)
def run(accrue_first):
    w = DefrostWindow()
    w.observe(t0, False); w.observe(t0 + timedelta(minutes=5), True)
    t1 = t0 + timedelta(minutes=17)
    if accrue_first:
        w._accrue(t1)
    return w.peek(t1)
x, y = run(False), run(True)
print(f"peek_only={x} accrue_then_peek={y}")
print(f"RESULT order_dependent={int(x != y)}")
