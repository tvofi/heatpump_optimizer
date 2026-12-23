"""D1 k3 ex3: one out-of-range PV-forecast stamp fails every solve.

Metric: plans_lost = number of arms (of the hostile arms run) in which one full
coordinator cycle (`HeatPumpOptimizerCoordinator._async_update_data`) ends with
`optimization_status != "optimal"` while the PV forecast sensor carries 48 good
`detailedForecast` rows plus ONE row whose `period_start` is a parseable ISO
stamp that cannot be converted to UTC (year 1 with a positive offset, year 9999
with a negative offset). Key: the status the coordinator publishes for the cycle.
Instrumented symbol: heatpump_optimizer.replay_doc:_pv_time (reached through
pv_forecast.read_forecast -> coordinator._pv_forecast -> async_run_optimization).

Command (from the repository root):
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex3/pv_forecast_overflow.py
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex3/pv_forecast_overflow.py --perturb
Expected at baseline: RESULT plans_lost=2 (of 2), RESULT control_lost=0.
Expected under --perturb (_pv_time also returns None on OverflowError, the
one-line fix): RESULT plans_lost=0, RESULT control_lost=0.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared Linux sandbox.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio  # noqa: E402
import logging  # noqa: E402
import resource  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402
from unittest import mock  # noqa: E402

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp(prefix="ex3_pv_"))

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dtu  # noqa: E402

import heatpump_optimizer as integ  # noqa: E402
from heatpump_optimizer import replay_doc  # noqa: E402

logging.disable(logging.CRITICAL)
PERTURB = "--perturb" in sys.argv
UTC = timezone.utc
START = datetime(2026, 6, 2, 6, 0, tzinfo=UTC)
CFG = {
    "price_source": "entity", "price_entity": "sensor.prices", "weather_entity": "weather.home",
    "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
    "dhw_tank_volume": 200.0, "pv_enabled": True, "pv_peak_kw": 5.0,
    "pv_forecast_entities": ["sensor.pvfc"],
}
GOOD = [
    {"period_start": (START + timedelta(hours=h)).isoformat(),
     "period_end": (START + timedelta(hours=h + 1)).isoformat(), "pv_estimate": 2.0}
    for h in range(48)
]
ARMS = {
    "control": [],
    "year1_plus05": [{"period_start": "0001-01-01T00:00:00+05:00", "pv_estimate": 1.0}],
    "year9999_minus05": [{"period_start": "9999-12-31T23:00:00-05:00", "pv_estimate": 1.0}],
}

_real_pv_time = replay_doc._pv_time


def _fixed_pv_time(raw):
    try:
        return _real_pv_time(raw)
    except OverflowError:
        return None


def run_arm(name: str) -> str:
    dtu.freeze(START + timedelta(minutes=5))
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.0", unit="°C"))
    hass.states.set("sensor.outdoor", FakeState("10.0", unit="°C"))
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (START + timedelta(hours=h)).isoformat(), "value": 0.5 + 0.1 * (h % 4)} for h in range(48)]}))
    hass.states.set("sensor.pvfc", FakeState("3.0", attributes={"detailedForecast": GOOD + ARMS[name]}))
    entry = FakeEntry(data=dict(CFG), entry_id="ex3_pv_" + name)
    asyncio.run(integ.async_setup_entry(hass, entry))
    coord = entry.runtime_data
    data = asyncio.run(coord._async_update_data())
    return str(data.get("optimization_status"))


def main() -> None:
    t0, c0, th0 = time.perf_counter(), time.process_time(), time.thread_time()
    patcher = mock.patch.object(replay_doc, "_pv_time", _fixed_pv_time) if PERTURB else None
    if patcher:
        patcher.start()
    try:
        status = {name: run_arm(name) for name in ARMS}
    finally:
        if patcher:
            patcher.stop()
    for name, s in status.items():
        print(f"  arm {name}: optimization_status={s}")
    lost = sum(1 for n, s in status.items() if n != "control" and s != "optimal")
    print(f"RESULT plans_lost={lost} arms")
    print(f"RESULT hostile_arms={len(ARMS) - 1} arms")
    print(f"RESULT control_lost={int(status['control'] != 'optimal')} arms")
    print(f"RESULT perturbed={int(PERTURB)}")
    cpu = time.process_time() - c0
    print(f"RESULT wall_s={time.perf_counter() - t0:.1f} s (provisional)")
    print(f"RESULT thread_factor={cpu / max(time.thread_time() - th0, 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt}")


if __name__ == "__main__":
    main()
