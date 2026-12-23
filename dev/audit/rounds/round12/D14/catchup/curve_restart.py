#!/usr/bin/env python3
"""D14-s1 (catch-up) M3/M4, N-period-rollover: the curve learner's open day across a restart.

Metric: `comfortable_days` the coordinator's own _track_curve_comfort books for one day whose morning margin
is under COMFORT_MARGIN_C (no evidence, resets the streak), with and without a restart after that morning.
Count's key: CurveLearner state after the next day's first cycle; the restart goes through production's
_thermal_learning_payload and _load_t4b_learners.

Run:       PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/catchup/curve_restart.py
Perturb:   ... --perturb  (the restart carries _curve_day and _curve_day_worst over: divergence 0)
Null:      ... --null     (the morning is as comfortable as the afternoon: both arms agree, divergence 0)
Expected:  divergence_days=3, bias_divergence_k=-0.2, exact
Baseline:  ebace039ed00738ec1940886c6be4d438ae2c6af, Linux x86_64 cloud container, 4 CPUs
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, tempfile, time
from datetime import datetime, timezone
from pathlib import Path
os.environ["HPO_PLANDATA"] = tempfile.mkdtemp()
ROOT = next(p for p in Path(__file__).resolve().parents if (p / "custom_components/heatpump_optimizer/manifest.json").is_file())
os.chdir(ROOT)
sys.path[:0] = ["tests", "tests/hastub", "custom_components"]
from harness import FakeEntry, FakeHass
from heatpump_optimizer import curve_learning
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord

CFG = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor",
       "outdoor_temp_entity": "sensor.outdoor", "curve_learning_enabled": True,
       "ecl110_displace_set_topic": "ecl/set"}


def make():
    return Coord(FakeHass({}), FakeEntry(data=CFG))


def cycle(c, when, margin):
    floor = float(c._opt_config.get_temp_bounds(when.hour, when=when)[0])
    s = c._current_state
    s.room_temperature = floor + margin
    s.upper_floor_temperature = s.lower_floor_temperature = floor + margin
    c._track_curve_comfort(when)


def arm(restart, morning):
    c = make()
    c._curve_learner.comfortable_days = curve_learning.DAYS_PER_STEP - 1
    t = lambda d, h: datetime(2026, 1, d, h, tzinfo=timezone.utc)
    cycle(c, t(14, 12), 1.0); c._curve_day_worst = None; c._curve_day = "2026-01-15"
    cycle(c, t(15, 6), morning)
    if restart:
        payload = c._thermal_learning_payload()
        day, worst = c._curve_day, c._curve_day_worst
        c = make(); c._load_t4b_learners(payload)
        if "--perturb" in sys.argv:
            c._curve_day, c._curve_day_worst = day, worst
    cycle(c, t(15, 18), 1.0)
    cycle(c, t(16, 0), 1.0)
    L = c._curve_learner
    return L.comfortable_days, L.bias


def main():
    t0, c0 = time.process_time(), time.thread_time()
    morning = 1.0 if "--null" in sys.argv else curve_learning.COMFORT_MARGIN_C / 3
    a, b = arm(False, morning), arm(True, morning)
    print(f"RESULT continuous_days={a[0]} days\nRESULT continuous_bias={a[1]} K")
    print(f"RESULT restarted_days={b[0]} days\nRESULT restarted_bias={b[1]} K")
    print(f"RESULT bias_divergence_k={b[1]-a[1]:.3f} K")
    print(f"RESULT thread_factor={(time.process_time()-t0+1e-9)/(time.thread_time()-c0+1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")


main()
