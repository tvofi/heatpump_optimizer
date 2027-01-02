"""The clock is set back after a plan; every later solve fails. When is the plan called stale?"""
import os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[v] = "1"
root = sys.argv[1]
for p in ("tests", "tests/hastub", "custom_components"): sys.path.insert(0, f"{root}/{p}")
from datetime import datetime, timedelta, timezone
from harness import FakeEntry, FakeHass
from homeassistant.util import dt as dt_util
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
T0 = datetime(2026, 1, 15, 14, 0, tzinfo=timezone.utc)
dt_util.freeze(T0)
coord = HeatPumpOptimizerCoordinator(FakeHass({}), FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home"}))
coord._mode = "auto"; coord._pipeline.hub.hand_over(T0)
for back in (0, 1, 3, 12):
    first, shown = None, []
    for real in range(0, 60 * 24 + 1, 30):
        dt_util.freeze(T0 - timedelta(hours=back) + timedelta(minutes=real))
        if real in (30, 60): shown.append(coord._plan_age_minutes())
        if coord._plan_is_stale() and first is None: first = real
    dt_util.freeze(T0 - timedelta(hours=back) + timedelta(minutes=30))
    print(f"plan: set back {back:2d} h: called stale after {first} real minutes; age shown at +30/+60 {shown}; arbiter plan_stale at +30 {coord.arbiter_inputs().plan_stale}")
