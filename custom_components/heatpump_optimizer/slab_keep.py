"""The slab estimate kept across an unload and a setup (#4239): its record and store.

With no accepted floor-return reading, the first cycle of every setup seeded
the slab at room + 1 K, on a restart and on a reload alike, whatever the
running install had estimated. One :class:`SlabKeep` per coordinator holds the
last estimate and the instant it held, in its own ``QuarantiningStore``: glue
beside a pure rule, as ``room_record.py`` is. It is noted every cycle, saved
every :data:`SAVE_EVERY_H` and at unload, and read by the first cycle that has
no better seed. Whether a saved estimate may seed, and what it reads after the
offline interval, is :func:`slab_seed.kept`'s.
"""
from __future__ import annotations

import logging
from datetime import datetime
from typing import Any

from homeassistant.core import HomeAssistant

from .const import DOMAIN
from .drift import utc_elapsed_seconds
from .slab_seed import kept
from .store import QuarantiningStore, save_held

__all__ = ["SlabKeep"]

_LOGGER = logging.getLogger(__name__)

SLAB_STATE_STORE_VERSION = 1
#: Saved hourly and at unload. A restart or a reload writes it at unload, so
#: the hour bounds only a crash, inside the restore's age bound (6.25 h at the
#: default slab). The cost is one small file every fourth 15-minute cycle.
SAVE_EVERY_H = 1.0


class SlabKeep:
    """One coordinator's last slab estimate, its instant and its store."""

    def __init__(self, hass: HomeAssistant, entry_id: str) -> None:
        self.store: QuarantiningStore[dict[str, Any]] = QuarantiningStore(
            hass, SLAB_STATE_STORE_VERSION, f"{DOMAIN}_{entry_id}_slab_state")
        self.slab_c: float | None = None
        self.at: datetime | None = None  # None until this setup's first cycle noted one
        self.saved_at: datetime | None = None

    async def async_first_seed(self, now: datetime, state: Any, params: Any) -> float:
        """The slab for a setup's first unsensed cycle with no propagated seed.

        The saved estimate advanced to ``now`` (:func:`slab_seed.kept`); else, the
        last resort, the room + 1 K every setup took before the estimate was kept.
        """
        try:
            raw = await self.store.async_load()
        except Exception as err:  # noqa: BLE001 - an unreadable record restores nothing
            _LOGGER.debug("Could not load the slab estimate: %s", err)
            raw = None
        restored = kept(raw, "at" in self.store.bounded, now, state, params)
        return state.room_temperature + 1.0 if restored is None else restored

    async def _persist(self) -> None:
        at, slab_c = self.at, self.slab_c
        if at is not None and slab_c is not None and await save_held(self.store, "the slab estimate", lambda: (
                self.store.async_save({"slab_c": round(slab_c, 3), "at": at.isoformat()}))):
            self.saved_at = at  # a failed save stays unsaved: saved on the next pass

    async def async_note_cycle(self, slab_c: float, now: datetime) -> None:
        """This cycle's estimate, saved once :data:`SAVE_EVERY_H` has passed."""
        self.slab_c, self.at = slab_c, now
        if self.saved_at is None or not 0.0 <= utc_elapsed_seconds(now, self.saved_at) < SAVE_EVERY_H * 3600.0:
            await self._persist()

    async def async_flush(self) -> None:
        """Save the last noted estimate at unload, a Home Assistant stop included."""
        if self.at is not None and self.saved_at != self.at:
            await self._persist()
