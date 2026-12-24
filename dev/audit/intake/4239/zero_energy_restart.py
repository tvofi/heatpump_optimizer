"""Intake #4239, the reporter's "sometimes from 0": the same defect, a cold room.

Run from the repository root:

    PYTHONPATH=tests/hastub:tests python3 dev/audit/intake/4239/zero_energy_restart.py

``repro_slab_restart.py``'s two unsensed arms (restart, reload), with the room
at ROOM_C below the comfort minimum (``DEFAULT_MIN_TEMP``, 19.0 C). The
published thermal-battery energy sums each modelled store above its minimum
(``battery.py``; the slab's is the comfort minimum), so room + 1 K still sits
at or below it and the sensor reads 0 kWh after the restart, while the
running install had stored heat in the slab.

EXPECTED at the base (defect present): kwh_before > 0 and kwh_after == 0 on
both arms, ``VERDICT zero_energy=reproduced``. A tree that keeps the estimate
reads kwh_after > 0, ``VERDICT zero_energy=gone``. The null control is the
finder's: ``null_control_scale`` kept on every arm, else exit 1.
"""
from __future__ import annotations

import asyncio
import importlib.util
import sys
from pathlib import Path

from homeassistant.util import dt as dt_util

_SPEC = importlib.util.spec_from_file_location("repro", Path(__file__).with_name("repro_slab_restart.py"))
repro = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(repro)

ROOM_C = 18.0  # below the 19.0 C comfort minimum: room + 1 K sits at it


def _cold_hass(sensed: bool):
    """repro's hass; its stub bus takes the event a room below the minimum fires."""
    hass = _base_hass(sensed)
    hass.bus.async_fire = lambda *args, **kwargs: None  # tests/hastub's FakeBus has no async_fire
    return hass


_base_hass = repro._hass


def main() -> int:
    repro.ROOM_C = ROOM_C  # _hass reads the module's room at call time
    repro._hass = _cold_hass
    try:
        rows = [asyncio.run(repro._arm(path, False)) for path in ("restart", "reload")]
    finally:
        dt_util.freeze(None)
    for row in rows:
        print("RESULT room=%.1f " % ROOM_C + " ".join(f"{k}={v}" for k, v in row.items()))
    zero = all(r["kwh_before"] > 0 and r["kwh_after"] == 0 for r in rows)
    control = all(r["scale_after"] == repro.LEARNED_SCALE == r["scale_before"] for r in rows)
    print(f"VERDICT zero_energy={'reproduced' if zero else 'gone'} null_control_scale={'kept' if control else 'LOST'}")
    return 0 if control else 1


if __name__ == "__main__":
    sys.exit(main())
