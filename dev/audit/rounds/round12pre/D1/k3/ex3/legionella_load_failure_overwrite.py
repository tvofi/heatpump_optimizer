"""D1 k3 ex3: a failed read of the legionella store overwrites the persisted record.

Metric: records_overwritten = persisted legionella documents (of 1) whose
`last_cycle` or `disinfection_owned` no longer match what was on disk before a
restart whose `Store.async_load` raised once (Home Assistant's
`HomeAssistantError("Error reading ...")`, which upstream `load_json` raises for
an OSError). Key: the bytes the store holds after `LegionellaGuard.async_load`
returns, decoded. Also printed: the persisted last-cycle age in days (seeded 6.0)
and the owned-switch list (seeded ["switch.legionella_boost"]).
Instrumented symbol: heatpump_optimizer.legionella:LegionellaGuard.async_load
(its broad `except Exception` at legionella.py:264 falls through to
`self.last_cycle = dt_util.now(); await self.async_save()`).

Command (from the repository root):
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex3/legionella_load_failure_overwrite.py
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex3/legionella_load_failure_overwrite.py --perturb
Expected at baseline: RESULT records_overwritten=1, persisted_age_days=0.0,
RESULT control_records_overwritten=0.
Under --perturb (the except path returns after defaulting last_cycle in memory,
without the save: a one-line edit): RESULT records_overwritten=0, persisted_age_days=6.0.
Null control: the same restart with a read that succeeds: 0 in both readings.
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
from datetime import datetime, timedelta, timezone  # noqa: E402
from unittest import mock  # noqa: E402

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp(prefix="ex3_leg_"))

from harness import FakeHass  # noqa: E402
from homeassistant.exceptions import HomeAssistantError  # noqa: E402
from homeassistant.helpers import storage as hastorage  # noqa: E402
from homeassistant.util import dt as dtu  # noqa: E402

from heatpump_optimizer import legionella as legionella_mod  # noqa: E402
from heatpump_optimizer.disinfection import DisinfectionSwitch  # noqa: E402
from heatpump_optimizer.legionella import LegionellaGuard  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters  # noqa: E402

logging.disable(logging.CRITICAL)
PERTURB = "--perturb" in sys.argv
NOW = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)
SEED_AGE = timedelta(days=6)
OWNED = ["switch.legionella_boost"]


def guard(entry_id: str) -> LegionellaGuard:
    return LegionellaGuard(
        FakeHass(), entry_id, lambda _p=ThermalParameters(): _p, {},
        action=lambda: {}, disinfect=DisinfectionSwitch({}, lambda *a, **k: None, lambda e: None),
        dhw_blocked=lambda: False,
    )


async def _perturbed_load(self) -> None:
    """async_load with the except path returning before the save (the one-line fix)."""
    try:
        stored = await self.store.async_load()
    except Exception:  # noqa: BLE001
        self.last_cycle = dtu.now()
        return
    # A readable store takes the production path unchanged.
    real_store_load = self.store.async_load

    async def _replay():
        return stored
    self.store.async_load = _replay
    try:
        await _REAL_LOAD(self)
    finally:
        self.store.async_load = real_store_load


_REAL_LOAD = LegionellaGuard.async_load


def run(read_fails: bool) -> tuple[int, float, list]:
    entry_id = f"ex3_leg_{read_fails}"
    dtu.freeze(NOW)
    first = guard(entry_id)
    first.last_cycle = NOW - SEED_AGE
    first.disinfect.owned = list(OWNED)
    asyncio.run(first.async_save())
    key = first.store._key
    before = json.loads(hastorage._DISK[key])

    second = guard(entry_id)  # the restart
    real = hastorage.Store.async_load
    calls = {"n": 0}

    async def flaky(self):
        calls["n"] += 1
        if read_fails and calls["n"] == 1:
            raise HomeAssistantError(f"Error reading {self._key}")
        return await real(self)

    with mock.patch.object(hastorage.Store, "async_load", flaky):
        if PERTURB:
            with mock.patch.object(LegionellaGuard, "async_load", _perturbed_load):
                asyncio.run(second.async_load())
        else:
            asyncio.run(second.async_load())
    after = json.loads(hastorage._DISK[key])
    age = (NOW - datetime.fromisoformat(after["last_cycle"])).total_seconds() / 86400.0
    changed = int(after.get("last_cycle") != before.get("last_cycle")
                  or after.get("disinfection_owned") != before.get("disinfection_owned"))
    print(f"  read_fails={read_fails}: before={before} after={after}")
    return changed, age, after.get("disinfection_owned") or []


def main() -> None:
    c0, th0 = time.process_time(), time.thread_time()
    changed, age, owned = run(read_fails=True)
    control, control_age, _ = run(read_fails=False)
    print(f"RESULT records_overwritten={changed} documents")
    print(f"RESULT persisted_age_days={age:.1f} days")
    print(f"RESULT persisted_owned_switches={len(owned)} switches")
    print(f"RESULT control_records_overwritten={control} documents")
    print(f"RESULT control_persisted_age_days={control_age:.1f} days")
    print(f"RESULT perturbed={int(PERTURB)}")
    print(f"RESULT thread_factor={(time.process_time() - c0) / max(time.thread_time() - th0, 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt}")


if __name__ == "__main__":
    main()
