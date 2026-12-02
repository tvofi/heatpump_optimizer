"""Spike: the share of a priced-stop solve's CPU spent in its first _relaxed_plans call (the
descents the three arms of the fix could share), at the scan's cells."""
import sys, time
import numpy as np
import heatpump_optimizer.optimizer as om
import r11_honest_starts_runs as H
KEPT = om._relaxed_plans
for name, clamp, p_min in (i for i in H.INSTALLS if i[0] in (sys.argv[1:] or ["duty-cycle", "modulating clamped"])):
    first = total = 0.0; calls = []
    for out_mean in H.SCAN_DAYS:
        spent = []
        def timed(*a):
            t = time.process_time(); r = KEPT(*a); spent.append(time.process_time() - t); return r
        om._relaxed_plans = timed
        t = time.process_time()
        try:
            H._switch_solve(clamp, p_min, H.PAIR, "both", 30, out_mean)
        finally:
            om._relaxed_plans = KEPT
        total += time.process_time() - t; first += spent[0]; calls.append(len(spent))
    print(f"{name}: cpu s per solve {total/len(H.SCAN_DAYS):.2f}, first stage call's descents {first/len(H.SCAN_DAYS):.2f}"
          f" ({first/total:.0%}), stage calls per solve {sorted(set(calls))}", flush=True)
