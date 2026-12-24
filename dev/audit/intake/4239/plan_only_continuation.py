"""Intake #4239, question 7: is a plan-only estimate worth restoring?

Run from the repository root:

    PYTHONPATH=tests/hastub:tests python3 dev/audit/intake/4239/plan_only_continuation.py

The reporter's install: no floor-return sensor, no power entity, so the
running estimate advances only by the plan's own predicted trajectory
(``_propagated_slab``'s open-loop arm). One install as in
``repro_slab_restart.py`` (five 15-minute cycles from T0), then two ways on:

  stayed   no restart: one more cycle at the instant the restarted one runs
  restart  unload, OFFLINE_MINUTES down, setup, its first cycle

Each prints the slab the next solve starts from, against the room + 1 K seed
every setup took before the fix. ``gap_kept`` is |restart - stayed| and
``gap_seed`` is |seed - stayed|. The restore is worth keeping where
gap_kept < gap_seed: the restarted install then starts nearer the estimate it
would have held running than the seed does. NULL CONTROL: OFFLINE_MINUTES
past one slab time constant (6.25 h at the defaults), where the restore is
refused, must read restart == seed (``restore=refused``).
"""
from __future__ import annotations

import asyncio
import importlib.util
import sys
from datetime import timedelta
from pathlib import Path

from harness import FakeEntry

import heatpump_optimizer as integration
from harness import ha_setup_entry, ha_unload_entry
from heatpump_optimizer.coordinator import _ctx_of
from homeassistant.helpers import storage
from homeassistant.util import dt as dt_util

_SPEC = importlib.util.spec_from_file_location("repro", Path(__file__).with_name("repro_slab_restart.py"))
repro = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(repro)


async def _run(offline_min: int, restart: bool) -> float:
    storage._reset_store_disk()
    dt_util.freeze(repro.T0)
    hass = repro._hass(False)
    entry = FakeEntry(data=repro._data(False), entry_id=f"q7_{offline_min}_{int(restart)}")
    assert await ha_setup_entry(integration, hass, entry)
    coord = entry.runtime_data
    for minute in repro.RUN_MINUTES:
        dt_util.freeze(repro.T0 + timedelta(minutes=minute))
        await coord.async_refresh()
    at = repro.T0 + timedelta(minutes=repro.RUN_MINUTES[-1] + offline_min)
    if restart:
        assert await ha_unload_entry(integration, hass, entry)
        dt_util.freeze(at)
        hass = repro._hass(False)
        entry = FakeEntry(data=repro._data(False), entry_id=entry.entry_id)
        assert await ha_setup_entry(integration, hass, entry)
        coord = entry.runtime_data
    else:
        dt_util.freeze(at)
        await coord.async_refresh()
    slab = _ctx_of(coord)._current_state.slab_temperature
    await ha_unload_entry(integration, hass, entry)
    return slab


def main() -> int:
    seed = repro.ROOM_C + 1.0
    try:
        for offline_min in (2, 60, 240, 380):
            stayed = asyncio.run(_run(offline_min, False))
            restarted = asyncio.run(_run(offline_min, True))
            refused = abs(restarted - seed) < 1e-9
            print(f"RESULT offline_min={offline_min} stayed={stayed:.3f} restart={restarted:.3f} seed={seed:.3f} "
                  f"gap_kept={abs(restarted - stayed):.3f} gap_seed={abs(seed - stayed):.3f} "
                  f"restore={'refused' if refused else 'kept'}")
    finally:
        dt_util.freeze(None)
    return 0


if __name__ == "__main__":
    sys.exit(main())
