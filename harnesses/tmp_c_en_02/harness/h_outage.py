"""Unit 2: 'the capacity charge is taken seriously from the first kW' in the recovery window. RESULT false_rows=<n>."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import setup
root, en, m = setup()
c, t = m("const"), m("tariff")
text = en["options"]["step"]["assistant"]["data_description"]["outage_recovery_enabled"]
src = open("custom_components/heatpump_optimizer/coordinator.py", encoding="utf-8").read().splitlines()
i = next(n for n, l in enumerate(src) if "_outage_recovery_active(now)" in l and l.strip().startswith("if ") and src[n + 1].strip() == "threshold = 0.0")
cond, body = src[i].strip()[3:].rstrip(":"), src[i + 1].strip()
def recovered(peaks):
    th = t.PeakTracker(peaks=list(peaks)).threshold_kw(t.CapacityTariff(enabled=True, price_per_kw=50.0))
    class S:
        def _outage_recovery_active(self, now): return True
    env = {"self": S(), "now": None, "np": np, "threshold": th}
    if eval(cond, env):
        exec(body, env)
    return th, env["threshold"]
fresh, mid = recovered([]), recovered([4.0, 3.5, 3.0])
claims = "from the first kW" in text
false = int(claims and mid[1] != 0.0)
null = fresh[1] == 0.0 and c.OUTAGE_RECOVERY_HOURS == 2.0 and c.OUTAGE_DHW_DELAY_MINUTES == 45.0
print(f"guard: {cond}")
print(f"month with peaks: threshold {mid[0]} -> {mid[1]} kW during recovery; fresh month: {fresh[0]} -> {fresh[1]} kW")
print(f"null control (fresh month from 0 kW, 2 h window, 45 min queue): {null}")
print(f"RESULT false_rows={false} null_control_ok={null}")
