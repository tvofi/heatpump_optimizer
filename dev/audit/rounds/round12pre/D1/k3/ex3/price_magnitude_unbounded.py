"""D1 k3 ex3: a finite but absurd external price row is planned and published as measured.

Metric: absurd_published = published scalar cost fields of one full coordinator
cycle (`_async_update_data`) whose magnitude exceeds 1e12 (currency units),
with the price entity carrying 48 ordinary hourly rows plus one row for hour 2
whose value is 1e300 (finite; `finite_float` and `apply_price_adjustments`
accept it). Key: |value| of every float field of the published data dict whose
name contains "cost". Also printed: the plan's price for that hour.
Instrumented symbols: heatpump_optimizer.price_model:prices_from_entity_attributes,
heatpump_optimizer.price_model:apply_price_adjustments (price_model.py:841).

Command (from the repository root):
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex3/price_magnitude_unbounded.py
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex3/price_magnitude_unbounded.py --perturb
Expected at baseline: RESULT absurd_published>=1 (baseline_cost ~5e300), control 0.
Under --perturb (apply_price_adjustments also drops a row whose |total| exceeds
1e4 per kWh, a one-line bound): RESULT absurd_published=0.
Null control: the same 48 rows without the 1e300 row: 0 in both readings.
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
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp(prefix="ex3_px_"))

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dtu  # noqa: E402

import heatpump_optimizer as integ  # noqa: E402
from heatpump_optimizer import price_model  # noqa: E402

logging.disable(logging.CRITICAL)
PERTURB = "--perturb" in sys.argv
UTC = timezone.utc
START = datetime(2026, 3, 2, 6, 0, tzinfo=UTC)
CFG = {"price_source": "entity", "price_entity": "sensor.prices", "weather_entity": "weather.home",
       "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor", "dhw_tank_volume": 200.0}
_real_adjust = price_model.apply_price_adjustments


def _bounded_adjust(entries, vat, surcharge):
    return [e for e in _real_adjust(entries, vat, surcharge) if abs(e["total"]) <= 1e4]


def run(hostile: bool) -> int:
    dtu.freeze(START + timedelta(minutes=5))
    rows = [{"start": (START + timedelta(hours=h)).isoformat(), "value": round(0.5 + 0.1 * (h % 4), 3)}
            for h in range(48)]
    if hostile:
        rows[2] = {"start": rows[2]["start"], "value": 1e300}
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.0", unit="°C"))
    hass.states.set("sensor.outdoor", FakeState("-3.0", unit="°C"))
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": rows}))
    entry = FakeEntry(data=dict(CFG), entry_id=f"ex3_px_{hostile}")
    asyncio.run(integ.async_setup_entry(hass, entry))
    coord = entry.runtime_data
    data = asyncio.run(coord._async_update_data())
    costs = {k: v for k, v in data.items() if "cost" in k and isinstance(v, float)}
    absurd = {k: v for k, v in costs.items() if abs(v) > 1e12}
    prices = getattr(coord._optimization_result, "prices", None)
    print(f"  hostile={hostile}: status={data.get('optimization_status')} plan price step 8="
          f"{None if prices is None else float(prices[8])} absurd={absurd}")
    return len(absurd)


def main() -> None:
    c0, th0 = time.process_time(), time.thread_time()
    patcher = mock.patch.object(price_model, "apply_price_adjustments", _bounded_adjust) if PERTURB else None
    if patcher:
        patcher.start()
    try:
        absurd = run(True)
        control = run(False)
    finally:
        if patcher:
            patcher.stop()
    print(f"RESULT absurd_published={absurd} fields")
    print(f"RESULT control_absurd_published={control} fields")
    print(f"RESULT perturbed={int(PERTURB)}")
    print(f"RESULT thread_factor={(time.process_time() - c0) / max(time.thread_time() - th0, 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt}")


if __name__ == "__main__":
    main()
