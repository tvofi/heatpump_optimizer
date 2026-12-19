"""D1 k3 ex3: a GCHV night-mode number reading "inf" raises out of the arbiter's hold pass.

Metric: hold_escapes = exceptions leaving `pump_arbiter.hold(coord, now)` (of 1
call per arm) when a night-mode slot the arbiter wrote 5 min ago is read back
from its number entity. Key: an exception escaping hold(). hold() runs in
`_arbitrate` before `_command` and `_write_night_schedule`
(pump_arbiter.py:1903-1910), so an escape ends the arbiter pass before the
step's commands; the coordinator's `_best_effort_cycle_step` fence catches it.
Instrumented symbols: heatpump_optimizer.pump_arbiter:_observed (narrow
`except (TypeError, ValueError)` at pump_arbiter.py:1515 around
`int(round(float(raw)))`, which raises OverflowError for "inf"),
heatpump_optimizer.pump_arbiter:hold.

Command (from the repository root):
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex3/night_number_inf.py
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex3/night_number_inf.py --perturb
Expected at baseline: RESULT hold_escapes_inf=1, hold_escapes_neg_inf=1,
RESULT control_escapes=0 (states "22" and "nan").
Under --perturb (_observed also treats OverflowError as no reading, the
one-token fix): RESULT hold_escapes_inf=0, hold_escapes_neg_inf=0.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared Linux sandbox.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import logging  # noqa: E402
import resource  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402
from unittest import mock  # noqa: E402

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp(prefix="ex3_night_"))

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402

from heatpump_optimizer import const, pump_arbiter  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402

logging.disable(logging.CRITICAL)
PERTURB = "--perturb" in sys.argv
FLAG = "binary_sensor.gchv_night_mode_frequency_reduction_active"
NOW = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)
_real_observed = pump_arbiter._observed


def _fixed_observed(inp, slot):
    try:
        return _real_observed(inp, slot)
    except OverflowError:
        return None


def escapes(raw: str) -> int:
    hass = FakeHass()
    hass.states.set(FLAG, FakeState("off"))
    cfg = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
           const.CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: FLAG}
    coord = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg, entry_id=f"ex3_night_{raw}"))
    slot = pump_arbiter._NIGHT_SLOTS[0]
    entity = pump_arbiter._slot_entity(coord.arbiter_inputs().config, slot)
    hass.states.set(entity, FakeState(raw))
    pump_arbiter.state_for(coord).written[slot] = (22, NOW - timedelta(minutes=5))
    try:
        pump_arbiter.hold(coord, NOW)
    except Exception as err:  # noqa: BLE001 - the escape is what is counted
        print(f"  {entity}={raw!r}: hold raised {type(err).__name__}: {err}")
        return 1
    print(f"  {entity}={raw!r}: hold returned")
    return 0


def main() -> None:
    c0, th0 = time.process_time(), time.thread_time()
    patcher = mock.patch.object(pump_arbiter, "_observed", _fixed_observed) if PERTURB else None
    if patcher:
        patcher.start()
    try:
        inf, ninf = escapes("inf"), escapes("-inf")
        control = escapes("22") + escapes("nan")
    finally:
        if patcher:
            patcher.stop()
    print(f"RESULT hold_escapes_inf={inf} calls")
    print(f"RESULT hold_escapes_neg_inf={ninf} calls")
    print(f"RESULT control_escapes={control} calls")
    print(f"RESULT perturbed={int(PERTURB)}")
    print(f"RESULT thread_factor={(time.process_time() - c0) / max(time.thread_time() - th0, 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt}")


if __name__ == "__main__":
    main()
