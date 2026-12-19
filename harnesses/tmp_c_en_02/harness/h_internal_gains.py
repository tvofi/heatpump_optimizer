"""Unit 19: 'gently tethered to the configured value' -- does an hour profile get pulled back toward g0? RESULT false_rows=<n>."""
import os, sys
from datetime import datetime, timezone
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import setup
root, en, m = setup()
fl, tm, c = m("fabric_learning"), m("thermal_model"), m("const")
text = en["options"]["step"]["assistant"]["data_description"]["internal_gains_learning_enabled"]
p = tm.ThermalParameters(); g0 = float(p.internal_gains)
t = datetime(2026, 1, 1, 3, tzinfo=timezone.utc)
prof = [2 * g0] * 24
for _ in range(50):
    prof = fl.fold_internal_gains(prof, p, t, 0.0, 0.5)   # zero residual: only a tether can move it
pulled = prof[3] < 2 * g0 - 1e-9
walk = [g0] * 24
for _ in range(400):
    walk = fl.fold_internal_gains(walk, p, t, 0.05, 0.5)
cap_ok = walk[3] <= c.INTERNAL_GAINS_MAX_FACTOR * g0 + 1e-9
claims_tether = "tethered to the configured value" in text
false = int(claims_tether and not pulled)
print(f"g0={g0}; after 50 zero-residual folds an hour at 2*g0 reads {prof[3]:.4f} (pulled toward g0: {pulled})")
print(f"null control: a steady residual stops at the clip {walk[3]:.4f} <= {c.INTERNAL_GAINS_MAX_FACTOR}*g0: {cap_ok}")
print(f"RESULT false_rows={false} null_control_ok={cap_ok}")
