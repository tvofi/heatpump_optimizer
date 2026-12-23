#!/usr/bin/env python3
"""D1 R12-pre k3 ex2: one failed store read, then a save, replaces the learned DHW state with defaults.

Metric: after (1) a learned DHW profile/draw record on disk, (2) a startup whose
first ``Store.async_load`` raises Home Assistant's read error
(``HomeAssistantError`` from an ``OSError``: what ``util.json.load_json`` raises
for an unreadable file, which ``Store._async_load_data`` re-raises), (3) one
ordinary save of each store (``async_save_profile``/``async_save_draws``, as the
learning path, a reset or a snapshot restore runs), and (4) a clean restart that
loads again -- the number of the 24 learned profile hours the restarted learner
no longer holds (|delta| > 1e-6), its restored cooling-sample count, and the
restored draw-event count. Count key: the values the real
``DhwProfileLearner.async_load_profile`` / ``async_load_draws`` install after
the restart, read off the learner, not off the disk.

Arms:
  fault  -- the first read of each store raises (transient), later reads work
  null   -- no read fault (the effect must vanish)

Command:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex2/failed_read_then_save.py [--perturb]
Expected (baseline):  fault: hours_lost=24 samples_kept=0 draw_events_kept=0; null: 0 / 40 / 3 (exact)
Expected (--perturb): fault: 0 / 40 / 3;  null: 0 / 40 / 3
  --perturb: ``store._DOWNGRADE = (HomeAssistantError,)`` -- one-line edit of
  store.py:81 so a read that raised for ANY reason is kept unsaved like a newer
  release's document (``_NEWER_ON_DISK``), the shape of the fix (a failed read
  must not license a save of the in-memory defaults).
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674
Machine: shared audit sandbox, Linux x86_64 (counts are contention-immune).
"""
import os
for _threads in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                 "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_threads, "1")

import asyncio
import logging
import resource
import sys
import tempfile
import time

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
os.environ.setdefault("TMPDIR", tempfile.mkdtemp(prefix="ex2_readfault_"))
logging.disable(logging.CRITICAL)

from homeassistant.exceptions import HomeAssistantError  # noqa: E402
from homeassistant.helpers import storage as ha_storage  # noqa: E402
from harness import FakeHass  # noqa: E402
from heatpump_optimizer import store as hpo_store  # noqa: E402
from heatpump_optimizer.dhw_learning import DhwProfileLearner  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters  # noqa: E402

PERTURB = "--perturb" in sys.argv
ENTRY = "ex2entry"
PARAMS = ThermalParameters()


def learner(hass):
    holder = {"p": PARAMS}

    def publish(**fields):
        from dataclasses import replace
        holder["p"] = replace(holder["p"], **fields)

    return DhwProfileLearner(
        hass, ENTRY, lambda: holder["p"], publish=publish,
        frozen=lambda *a, **k: None, heating_active=lambda: False,
        external_heat_active=lambda: False)


async def arm(fault: bool):
    ha_storage._DISK.clear()
    ha_storage._VERSIONS.clear()
    hpo_store._NEWER_ON_DISK.clear()
    hass = FakeHass()
    # A learned household: morning and evening peaks, a learned cooling rate.
    seed = learner(hass)
    raw = [0.3] * 24
    raw[6], raw[7], raw[19], raw[20] = 3.0, 3.0, 2.5, 2.0
    seed.hourly_profile = seed.normalize_profile(raw)
    seed.profile_weekday = list(seed.hourly_profile)
    seed.profile_weekend = list(seed.hourly_profile)
    seed.standby.rate, seed.standby.samples = 0.9, 40
    seed.draw_stats.reservoirs["06:00-08:00"] = [4.0, 5.0, 6.0]
    await seed.async_save_profile()
    await seed.async_save_draws()
    learned = list(seed.hourly_profile)

    real_load = ha_storage.Store.async_load
    failed: set[str] = set()

    async def flaky_load(self):
        if fault and self._key not in failed:
            failed.add(self._key)
            err = OSError(5, "Input/output error")
            raise HomeAssistantError(f"Error while loading {self._key}: {err}") from err
        return await real_load(self)

    ha_storage.Store.async_load = flaky_load
    saved_downgrade = hpo_store._DOWNGRADE
    if PERTURB:
        hpo_store._DOWNGRADE = (HomeAssistantError,)
    try:
        boot = learner(hass)
        await boot.async_load_profile()
        await boot.async_load_draws()
        await boot.async_save_profile()
        await boot.async_save_draws()
        hpo_store._NEWER_ON_DISK.clear()  # a restart: the process-wide set starts empty
        again = learner(hass)
        await again.async_load_profile()
        await again.async_load_draws()
    finally:
        ha_storage.Store.async_load = real_load
        hpo_store._DOWNGRADE = saved_downgrade
    lost = sum(1 for a, b in zip(learned, again.hourly_profile) if abs(a - b) > 1e-6)
    events = sum(len(v) for v in again.draw_stats.reservoirs.values())
    return lost, again.standby.samples, events


def main():
    c0, t0 = time.process_time(), time.thread_time()
    res = {"fault": asyncio.run(arm(True)), "null": asyncio.run(arm(False))}
    c1, t1 = time.process_time(), time.thread_time()
    print(f"# perturb={PERTURB}")
    for k, (lost, samples, events) in res.items():
        print(f"RESULT hours_lost_{k}={lost} hours")
        print(f"RESULT samples_kept_{k}={samples} samples")
        print(f"RESULT draw_events_kept_{k}={events} events")
    print(f"RESULT thread_factor={(c1 - c0) / max(t1 - t0, 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_nswap}")


if __name__ == "__main__":
    main()
