#!/usr/bin/env python3
"""verify-D6-2, D6-s3-01 second part (own harness): the legionella and the holiday sentence, whole paths.
Metric: (1) broken off patterns (free stretch of 1, 2, 4, 8 quarter-hours per hour/2 h) in which the real optimizer still plans a cycle;
(2) window specs the ordinary field accepts that the holiday field refuses or reads without day words.
Run from the tree root: PYTHONPATH=tests/hastub python3 $HOME/verify-D6-2/v_s3_01_more.py"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v, "1")
import sys; sys.path[:0] = [".", "custom_components", "tests"]
import harness, golden, numpy as np  # noqa
from heatpump_optimizer import const as c, thermal_model as t, dhw_schedule as d
for free, period in ((0, 4), (1, 4), (2, 4), (1, 8), (2, 8), (4, 8), (4, 4)):
    b = golden.make(dhw=True, state_overrides={"dhw_hours_since_legionella": 190.0}); off = np.array([i % period >= free for i in range(96)])
    r = b["optimizer"].optimize(inputs=golden.solve_inputs(initial_state=b["state"], prices=b["prices"], outdoor_temps=b["outdoor"], wind_speeds=b["wind"],
        precipitation=b["rain"], solar_radiation=b["solar"], start_time=golden.START, off_steps=off))
    rs = [k for k in dir(r) if "reason" in k and "dhw" in k]; rea = list(getattr(r, rs[0])) if rs else []
    print(f"free {free}/{period} steps: legionella steps {sum('legionella' == x for x in rea)}, hottest {float(np.max(r.dhw_temp_trajectory)):.1f} C, reasons from {rs[:1]}")
for x in ("06:00-08:00, 17:00-22:00", "weekdays 06:00-08:30, weekend 08:00-09:30", "mon-fri 06:00-08:00", "sat 08:00-10:00"):
    try: w = d.parse_weekly_windows(x)
    except Exception as e: w = repr(e)
    print("holiday", repr(x), "ordinary", "accepted" if w and not isinstance(w, str) else w, "| holiday", t._holiday_dhw_windows({c.CONF_HOLIDAY_DHW_WINDOWS: x}))
