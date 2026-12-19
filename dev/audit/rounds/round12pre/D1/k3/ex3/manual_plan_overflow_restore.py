"""D1 k3 ex3: a stored manual-plan expiry that cannot reach UTC fails every restore.

Metric: restore_escapes = restarts (of 2) in which
`HeatPumpOptimizerCoordinator._async_load_manual_plan` raises instead of
returning, with the manual-plan store holding `expires_at`
"0001-01-01T00:00:00+14:00" (parses; `astimezone(utc)` overflows). Key: an
exception leaving the loader coroutine (the spawned setup task's failure).
Also printed: whether the stored document survived (a quarantined document is
cleared to {} by the loader's own discard path).
Instrumented symbols: heatpump_optimizer.manual_plan:ManualOverride.from_dict
(its narrow handlers at manual_plan.py:276/288 accept the stamp) and
ManualOverride.is_expired, called by the loader outside its except tuple.

Command (from the repository root):
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex3/manual_plan_overflow_restore.py
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex3/manual_plan_overflow_restore.py --perturb
Expected at baseline: RESULT restore_escapes=2, RESULT doc_kept=1, RESULT control_escapes=0.
Under --perturb (from_dict refuses an expiry utc_instant cannot convert, raising
ManualPlanError: a one-line check): RESULT restore_escapes=0, RESULT doc_kept=0.
Null control: a stored, already-expired expiry "2026-12-19T10:00:00+00:00": 0 escapes in both.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared Linux sandbox.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio  # noqa: E402
import json  # noqa: E402
import logging  # noqa: E402
import resource  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
from datetime import datetime, timezone  # noqa: E402
from unittest import mock  # noqa: E402

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp(prefix="ex3_mp_"))

from harness import FakeEntry, FakeHass  # noqa: E402
from homeassistant.helpers import storage as hastorage  # noqa: E402
from homeassistant.util import dt as dtu  # noqa: E402

from heatpump_optimizer import const, manual_plan  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
from heatpump_optimizer.drift import utc_instant  # noqa: E402

logging.disable(logging.CRITICAL)
PERTURB = "--perturb" in sys.argv
CFG = {const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor"}
_real_from_dict = manual_plan.ManualOverride.from_dict.__func__


def _checked_from_dict(cls, data):
    override = _real_from_dict(cls, data)
    try:
        utc_instant(override.expires_at)
    except OverflowError as err:
        raise manual_plan.ManualPlanError("stored expiry out of range", reason="invalid_datetime",
                                          value=str(data.get("expires_at"))) from err
    return override


def restarts(expiry: str, n: int = 2) -> tuple[int, int]:
    escapes, entry_id = 0, f"ex3_mp_{abs(hash(expiry))}"
    seeded = False
    for _ in range(n):
        coord = HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data=CFG, entry_id=entry_id))
        store = coord._manual_plan_store
        if not seeded:
            hastorage._DISK[store._key] = json.dumps({"expires_at": expiry, "space_slots": [], "dhw_slots": None})
            hastorage._VERSIONS[store._key] = store._version
            seeded = True
        try:
            asyncio.run(coord._async_load_manual_plan())
        except Exception as err:  # noqa: BLE001 - the escape is what is counted
            escapes += 1
            print(f"  {expiry}: loader raised {type(err).__name__}: {err}")
    kept = json.loads(hastorage._DISK.get(store._key, "{}"))
    return escapes, int(bool(kept))


def main() -> None:
    c0, th0 = time.process_time(), time.thread_time()
    dtu.freeze(datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc))
    patcher = mock.patch.object(manual_plan.ManualOverride, "from_dict", classmethod(_checked_from_dict)) if PERTURB else None
    if patcher:
        patcher.start()
    try:
        escapes, kept = restarts("0001-01-01T00:00:00+14:00")
        control, _ = restarts("2026-12-19T10:00:00+00:00")
    finally:
        if patcher:
            patcher.stop()
    print(f"RESULT restore_escapes={escapes} restarts")
    print("RESULT restarts=2")
    print(f"RESULT doc_kept={kept} documents")
    print(f"RESULT control_escapes={control} restarts")
    print(f"RESULT perturbed={int(PERTURB)}")
    print(f"RESULT thread_factor={(time.process_time() - c0) / max(time.thread_time() - th0, 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt}")


if __name__ == "__main__":
    main()
