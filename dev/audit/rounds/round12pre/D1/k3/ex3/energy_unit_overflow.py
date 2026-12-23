"""D1 k3 ex3: InputReader.read's finiteness guard runs before the unit conversion.

Metric: nonfinite_published = published coordinator fields (of 1: `measured_energy`)
that are non-finite after one real input-read cycle
(`_update_current_state` then `_build_data_dict`) with the energy entity
reporting the finite state "1e306" in MWh (x1000 to kWh overflows to inf).
Key: math.isfinite on the value `_build_data_dict()["measured_energy"]` delivers.
Instrumented symbols: heatpump_optimizer.inputs:InputReader.read and
heatpump_optimizer.inputs:_value_in_model_units (guard at inputs.py:956, before
normalize_energy_kwh's multiply).

Command (from the repository root):
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex3/energy_unit_overflow.py
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex3/energy_unit_overflow.py --perturb
Expected at baseline: RESULT nonfinite_published=1, RESULT control_nonfinite_published=0.
Under --perturb (the same isfinite check also applied to the converted value, so
it lands in read's not_numeric arm): RESULT nonfinite_published=0.
Null control: the same state "1e306" in kWh (no multiply): finite in both readings.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared Linux sandbox.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio  # noqa: E402
import logging  # noqa: E402
import math  # noqa: E402
import resource  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
from unittest import mock  # noqa: E402

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp(prefix="ex3_en_"))

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402

from heatpump_optimizer import const, inputs  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402

logging.disable(logging.CRITICAL)
PERTURB = "--perturb" in sys.argv
_real_convert = inputs._value_in_model_units


def _checked_convert(state, value, reading):
    out = _real_convert(state, value, reading)
    if not math.isfinite(out):
        raise ValueError(f"non-finite converted state {out!r}")
    return out


def published(unit: str) -> float:
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.4", unit="°C"))
    hass.states.set("sensor.outdoor", FakeState("-3.0", unit="°C"))
    hass.states.set("sensor.energy", FakeState("1e306", unit=unit))
    cfg = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
           const.CONF_ENERGY_ENTITY: "sensor.energy"}
    coord = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg, entry_id=f"ex3_en_{unit}"))
    asyncio.run(coord._update_current_state())
    value = coord._build_data_dict().get("measured_energy")
    print(f"  unit={unit}: measured_energy={value!r}")
    return value


def main() -> None:
    c0, th0 = time.process_time(), time.thread_time()
    patcher = mock.patch.object(inputs, "_value_in_model_units", _checked_convert) if PERTURB else None
    if patcher:
        patcher.start()
    try:
        hostile = published("MWh")
        control = published("kWh")
    finally:
        if patcher:
            patcher.stop()
    bad = lambda v: int(isinstance(v, float) and not math.isfinite(v))  # noqa: E731
    print(f"RESULT nonfinite_published={bad(hostile)} fields")
    print(f"RESULT control_nonfinite_published={bad(control)} fields")
    print(f"RESULT perturbed={int(PERTURB)}")
    print(f"RESULT thread_factor={(time.process_time() - c0) / max(time.thread_time() - th0, 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt}")


if __name__ == "__main__":
    main()
