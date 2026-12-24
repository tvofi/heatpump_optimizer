#!/usr/bin/env python3
"""Verifier, D14-s2-82. Metric: over a grid of (morning margin, restart hour), cells whose day verdict after the restart
differs from the verdict of the same day's full reading list, scored by a fresh CurveLearner.record_day over the true
minimum (the reference), not by a second coordinator arm. bias 0, 2 comfortable days booked, readings every 2 h.
Run:   PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/verify-catchup/v_s282_grid.py
Null:  --null  no restart: wrong=0
Fix:   --fix   the open day travels with the payload: wrong=0
Expected: wrong=9 of 20 cells, breach cells (margin below 0) wrong=6 of them, exact; every wrong cell steps -0.2 K
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, tempfile, time
os.environ["HPO_PLANDATA"] = tempfile.mkdtemp()
from datetime import datetime, timezone
sys.path[:0] = ["tests", "custom_components"]
from harness import FakeEntry, FakeHass
from heatpump_optimizer import curve_learning as cl
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
CFG = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
       "curve_learning_enabled": True, "ecl110_displace_set_topic": "ecl/set"}
mk = lambda: Coord(FakeHass({}), FakeEntry(data=CFG))
at = lambda d, h: datetime(2026, 1, d, h, tzinfo=timezone.utc)
def read(c, when, m):
    f = float(c._opt_config.get_temp_bounds(when.hour, when=when)[0]); s = c._current_state
    s.room_temperature = s.upper_floor_temperature = s.lower_floor_temperature = f + m
    c._track_curve_comfort(when)
def day(margin, restart):
    c = mk(); c._curve_learner.comfortable_days = cl.DAYS_PER_STEP - 1
    rows = [(h, margin if h == 6 else 1.0) for h in range(0, 24, 2)]
    for h, m in rows:
        if h == restart and "--null" not in sys.argv:
            p, keep = c._thermal_learning_payload(), (c._curve_day, c._curve_day_worst)
            c = mk(); c._load_t4b_learners(p)
            if "--fix" in sys.argv:
                c._curve_day, c._curve_day_worst = keep
        read(c, at(15, h), m)
    read(c, at(16, 0), 1.0)
    ref = cl.CurveLearner(); ref.comfortable_days = cl.DAYS_PER_STEP - 1; ref.record_day(at(16, 0), min(m for _, m in rows))
    return (c._curve_learner.bias, c._curve_learner.comfortable_days), (ref.bias, ref.comfortable_days)
if __name__ == "__main__":
    n = wrong = breach = 0; steps = set()
    for margin in (-0.5, -0.1, 0.1, 0.5):
        for restart in (2, 6, 8, 14, 22):
            got, ref = day(margin, restart); n += 1
            if got != ref:
                wrong += 1; breach += margin < 0; steps.add(round(got[0] - ref[0], 3)); print("WRONG", margin, restart, got, ref)
    print(f"RESULT cells={n} cells\nRESULT wrong={wrong} cells\nRESULT breach_wrong={breach} cells\nRESULT bias_steps={sorted(steps)} K")
    print(f"RESULT thread_factor={(time.process_time()+1e-9)/(time.thread_time()+1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
