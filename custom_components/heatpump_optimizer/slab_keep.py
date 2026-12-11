"""The slab estimate kept across an unload and a setup (#4239).

With no accepted floor-return reading, the first cycle of every setup seeded
the slab at room + 1 K, on a restart and on a reload alike, whatever the
running install had estimated. One record per coordinator in a
``WeakKeyDictionary`` with its own ``QuarantiningStore`` (``room_record.py``'s
pattern): the last estimate and the instant it held, noted every cycle, saved
every :data:`SAVE_EVERY_H` and at unload, read by the first cycle that has no
better seed.

The restore (:func:`restored`) is pure. The offline interval is priced by the
model's own slab balance with no heat delivered: the slab relaxes toward the
zone it heats with ``tau = slab_thermal_mass / slab_heat_transfer``. A record
older than :data:`MAX_AGE_TAU` time constants, or stamped ahead of the clock
(its age is unknowable, never 0: #775), is refused, and the seed is taken.
"""
from __future__ import annotations

import logging
import math
from dataclasses import dataclass
from datetime import datetime
from typing import Any
from weakref import WeakKeyDictionary

from .const import DOMAIN, finite_float
from .drift import utc_elapsed_seconds
from .store import QuarantiningStore, save_held

__all__ = ["async_first_seed", "async_flush", "async_note_cycle", "restored"]

_LOGGER = logging.getLogger(__name__)

SLAB_STATE_STORE_VERSION = 1
#: Saved hourly and at unload: a restart or a reload writes it at unload, so
#: the hour bounds only a crash, inside the restore's age bound at the
#: default slab (6.25 h), for one small file a cycle in four at 15 minutes.
SAVE_EVERY_H = 1.0
#: The oldest record restored, in slab time constants. Home Assistant down
#: does not stop the pump, whose own controller heats on unmodelled; within one
#: ``tau`` the modelled relaxation still holds most of the saved excess over
#: the zone, past it that unmodelled heat has had the slab's whole response
#: time to move it, so the record bounds nothing the seed does not.
MAX_AGE_TAU = 1.0


@dataclass
class _Record:
    store: QuarantiningStore[dict[str, Any]]
    slab_c: float | None = None
    at: datetime | None = None
    saved_at: datetime | None = None


_RECORDS: WeakKeyDictionary[Any, _Record] = WeakKeyDictionary()


def _record_for(coord: Any) -> _Record:
    rec = _RECORDS.get(coord)
    if rec is None:
        rec = _RECORDS[coord] = _Record(QuarantiningStore(
            coord.hass, SLAB_STATE_STORE_VERSION, f"{DOMAIN}_{coord.entry.entry_id}_slab_state"))
    return rec


def restored(saved: Any, ahead: bool, now: datetime, state: Any, params: Any) -> float | None:
    """The slab ``saved`` advanced to ``now``, or None where it may not seed.

    ``ahead``: the store bounded the stamp to the clock. The zone is the lower
    floor on a two-zone model, the room otherwise, read from ``state``.
    """
    if ahead or not isinstance(saved, dict) or (slab_c := finite_float(saved.get("slab_c"))) is None:
        return None
    try:
        at = datetime.fromisoformat(saved["at"])
    except (KeyError, TypeError, ValueError):
        return None
    tau_h = params.slab_thermal_mass / params.slab_heat_transfer_floored
    age_h = utc_elapsed_seconds(now, at) / 3600.0
    if not (math.isfinite(tau_h) and tau_h > 0.0 and 0.0 <= age_h <= MAX_AGE_TAU * tau_h):
        return None
    zone_c = state.lower_floor_temperature if params.two_zone_enabled else state.room_temperature
    return zone_c + (slab_c - zone_c) * math.exp(-age_h / tau_h)


async def async_first_seed(coord: Any, now: datetime, state: Any, params: Any) -> float:
    """The slab for a setup's first unsensed cycle with no propagated seed.

    The saved estimate advanced to ``now`` (:func:`restored`); else, the last
    resort, the room + 1 K every setup took before the estimate was kept.
    """
    rec = _record_for(coord)
    try:
        raw = await rec.store.async_load()
    except Exception as err:  # noqa: BLE001 - an unreadable record restores nothing
        _LOGGER.debug("Could not load the slab estimate: %s", err)
        raw = None
    kept = restored(raw, "at" in rec.store.bounded, now, state, params)
    return state.room_temperature + 1.0 if kept is None else kept


async def _persist(rec: _Record) -> None:
    at, slab_c = rec.at, rec.slab_c
    if at is not None and slab_c is not None and await save_held(rec.store, "the slab estimate", lambda: rec.store.async_save(
            {"slab_c": round(slab_c, 3), "at": at.isoformat()})):
        rec.saved_at = at  # a failed save stays unsaved: saved on the next pass


async def async_note_cycle(coord: Any, slab_c: float, now: datetime) -> None:
    """This cycle's estimate, saved once :data:`SAVE_EVERY_H` has passed."""
    rec = _record_for(coord)
    rec.slab_c, rec.at = slab_c, now
    if rec.saved_at is None or not 0.0 <= utc_elapsed_seconds(now, rec.saved_at) < SAVE_EVERY_H * 3600.0:
        await _persist(rec)


async def async_flush(coord: Any) -> None:
    """Save the last noted estimate at unload, a Home Assistant stop included."""
    rec = _RECORDS.get(coord)
    if rec is not None and rec.at is not None and rec.saved_at != rec.at:
        await _persist(rec)
