#!/usr/bin/env python3
"""verify-D6-2, D6-s3-03 (own harness). Metric: of the real solver's calls of _tighten_buffer_caps that log, how many log a count
(refused steps) different from the caps actually lowered. Nothing mocked: golden.make scenarios with a throttling valve, solved whole.
Control: the finder's synthetic input (schedule above its own cap), and how often a real plan holds schedule > cap on a refused step.
Run from the tree root: PYTHONPATH=tests/hastub python3 $HOME/verify-D6-2/v_s3_03_caps.py [--wide]   Expected: REPORT.md. 4 processes.
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v, "1")
import inspect, itertools, multiprocessing as mp, sys, time
from concurrent.futures import ProcessPoolExecutor
sys.path[:0] = [".", "custom_components", "tests"]
import harness, golden, numpy as np  # noqa
if "--sig" in sys.argv: print(inspect.signature(golden.make)); print(inspect.getsource(golden.make)[:3500]); sys.exit()
MODES, VOLS = ("manual", "smart_read", "smart_write"), (40.0, 150.0, 500.0)
WIDE = "--wide" in sys.argv  # hot water and two zones on and off, an outside power cap, small stores, mild days
CELLS = [(m, v, p, w, z, d, k) for m, v, p, w, z, d, k in itertools.product(("manual", "smart_write"), (40.0, 100.0), ("winter_typical", "winter_extreme", "summer_negative"), ("winter_mild", "shoulder", "summer_cool"), (False, True), (False, True), (None, 2.5))] if WIDE else list(itertools.product(MODES, VOLS, ("winter_typical", "winter_extreme", "shoulder", "summer_negative"), ("winter_cold", "shoulder")))

def one(cell):
    mode, vol, price, weather = cell[:4]; z, d, k = cell[4:] or (False, False, None)
    b = golden.make(dhw=d, two_zone=z, price_profile=price, weather_profile=weather, param_overrides={"mixing_valve_mode": mode, "buffer_tank_volume": vol})
    opt, rec = b["optimizer"], []
    cls = next(c for c in type(opt).__mro__ if "_tighten_buffer_caps" in vars(c)); real = cls._tighten_buffer_caps
    def spy(self, w, s, r, caps, dt, **kw):
        was = caps.copy(); got = real(self, w, s, r, caps, dt, **kw); ref = kw["_refused"]
        if got:
            idx = ref[2] > 1e-9
            rec.append((int(idx.sum()), int((caps < was).sum()), int((np.asarray(ref[0])[idx] > was[idx] + 1e-9).sum())))
        return got
    cls._tighten_buffer_caps = spy
    try:
        opt.optimize(inputs=golden.solve_inputs(initial_state=b["state"], prices=b["prices"], outdoor_temps=b["outdoor"], wind_speeds=b["wind"],
            precipitation=b["rain"], solar_radiation=b["solar"], start_time=golden.START, power_caps_extra=None if k is None else np.full(len(b['prices']), k)))
    finally: cls._tighten_buffer_caps = real
    return cell, rec

if __name__ == "__main__":
    t = time.time(); print("cells", len(CELLS), flush=True)
    with ProcessPoolExecutor(4, mp_context=mp.get_context("fork")) as ex: got = list(ex.map(one, CELLS))
    calls = [(c, r) for c, rs in got for r in rs]
    off = [(c, r) for c, r in calls if r[0] != r[1]]
    for c, r in off[:12]: print("OVERSTATED", c, "logged", r[0], "lowered", r[1], "refused steps above cap", r[2])
    print(f"RESULT solves={len(got)} count\nRESULT logging_calls={len(calls)} count\nRESULT overstated_calls={len(off)} count\nRESULT solves_with_overstated_line={len({c for c, _ in off})} count")
    print(f"RESULT refused_steps_above_cap={sum(r[2] for _, r in calls)} count\nRESULT wall={time.time()-t:.0f} s\nRESULT load1={os.getloadavg()[0]:.2f} load")
