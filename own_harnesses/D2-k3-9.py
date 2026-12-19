"""Own harness, D2-k3-9 (lens 2). From repo root:
OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub:tests:custom_components python3 SCR/own/D2-k3-9.py [--ongrid]
Metric: for rules text R accepted by grid_fee.spec_problem (None), over a week of 15-min local steps,
fee_vector(step_starts) vs the 1-minute time-mean of GridFeeSchedule.current_fee over each step;
report steps off, max |dev|, and relative error of the week's fee energy at constant 1 kW
(sum(step fee) / sum(time-mean) - 1). Two rule sets: A "Mon-Fri 06:40-07:20 = 0.50" (edges off grid),
B "Mon-Fri 17:05-17:10 = 1.00" (window wholly inside one step).
--ongrid: A -> "Mon-Fri 06:45-07:15 = 0.50", B -> "Mon-Fri 17:00-17:15 = 1.00".
"""
import sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import numpy as np
from heatpump_optimizer.grid_fee import GridFeeSchedule, parse_rules, spec_problem, MODE_RULES
TZ = ZoneInfo("Europe/Stockholm")
ON = "--ongrid" in sys.argv
sets = {"A": "Mon-Fri 06:45-07:15 = 0.50" if ON else "Mon-Fri 06:40-07:20 = 0.50",
        "B": "Mon-Fri 17:00-17:15 = 1.00" if ON else "Mon-Fri 17:05-17:10 = 1.00"}
MON = datetime(2026, 3, 2, tzinfo=TZ)
starts = [MON + timedelta(minutes=15 * i) for i in range(7 * 96)]
for k, spec in sets.items():
    s = GridFeeSchedule(mode=MODE_RULES, fixed=0.0, rules=parse_rules(spec))
    vec = s.fee_vector(starts)
    mean = np.array([np.mean([s.current_fee(t + timedelta(minutes=m)) for m in range(15)]) for t in starts])
    dev = vec - mean
    rel = vec.sum() / mean.sum() - 1 if mean.sum() else float("nan")
    print(f"RESULT set={k} spec='{spec}' spec_problem={spec_problem(spec)} steps_off={int(np.sum(np.abs(dev)>1e-12))} "
          f"max_dev={np.abs(dev).max():.4f} week_fee_energy_rel_err={rel:+.4f}")
