#!/usr/bin/env python3
"""verify-D6-2, D6-s3-03 second harness. Metric: random refusals given to the real _tighten_buffer_caps (real model, weather and plan) whose
logged count differs from the caps lowered, (a) with every step at or under its cap, as a solved plan has it, (b) with steps above their cap, the
finder's state. Run from the tree root: PYTHONPATH=tests/hastub python3 $HOME/verify-D6-2/v_s3_03_property.py   Expected: REPORT.md (seed 13)."""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v, "1")
import logging, sys; sys.path[:0] = [".", "custom_components", "tests"]
import harness, golden, numpy as np  # noqa
from heatpump_optimizer import optimizer as o
b = golden.make(dhw=False, price_profile="winter_typical", weather_profile="shoulder", param_overrides={"mixing_valve_mode": "manual", "buffer_tank_volume": 40.0})
opt, got, held = b["optimizer"], [], {}; cls = next(c for c in type(opt).__mro__ if "_tighten_buffer_caps" in vars(c)); real = cls._tighten_buffer_caps
def spy(self, w, s, r, caps, dt, **k): held.setdefault("w", w); return real(self, w, s, r, caps, dt, **k)
cls._tighten_buffer_caps = spy
res = opt.optimize(inputs=golden.solve_inputs(initial_state=b["state"], prices=b["prices"], outdoor_temps=b["outdoor"], wind_speeds=b["wind"], precipitation=b["rain"], solar_radiation=b["solar"], start_time=golden.START))
cls._tighten_buffer_caps = real; w = held["w"]; n = 96
h = logging.Handler(); h.emit = lambda r: got.append(r.args[0]) if "Buffer cap tightened" in str(r.msg) else None
o._LOGGER.addHandler(h); o._LOGGER.setLevel(10); o._LOGGER.propagate = False; rng = np.random.default_rng(13)
for name, over in (("at_or_under_cap", 1.0), ("above_cap", 0.5)):
    off = logs = 0
    for _ in range(1500):
        sched = rng.uniform(0.0, 5.0, n) * (rng.random(n) < .5); caps = np.maximum(sched, rng.uniform(0.0, 5.0, n)) * over
        ref = np.where((sched > 0) & (rng.random(n) < .1), rng.uniform(1e-8, 1.0, n) * sched, 0.0); was = caps.copy(); got.clear()
        opt._tighten_buffer_caps(w, b["state"], res, caps, 0.25, _refused=(sched, np.zeros(n), ref))
        if got: logs += 1; off += got[0] != int((caps < was).sum())
    print(f"RESULT {name}_misstated={off} of {logs} logged calls")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
