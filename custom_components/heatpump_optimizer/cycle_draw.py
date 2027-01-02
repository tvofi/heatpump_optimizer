"""The pump's mean metered draw over one coordinator cycle, and who may ask for it.

The power meter says what the pump draws now; the cycle's readers need what it
drew since the last cycle. One reading taken at the cycle's end and applied to
the whole half hour books a run that has just ended as nothing, and one that
has just begun as a full half hour. This module owns the mean for one
coordinator, from its construction (:func:`attach`) to its release
(:func:`detach`), and decides nothing on it.

**The mean** is time-weighted: a reading holds until the meter's next change.
While the meter reads nothing the time is a gap, in neither the hours nor the
mean, so a cycle with a gap reads the mean of what was metered.

**A cycle** runs from one read of the inputs to the next
(:meth:`CycleDraw.close`), the window the interval learners replay. A cycle
whose closing read fails keeps the mean of what was metered, where that is at
least half of it (:data:`METERED_SHARE`), and has none otherwise. A meter that
fell silent, with no change to say when, is not metered since its last one.
The closing reading stands for the cycle where nothing was metered before it,
and where it is not the reading in force: a change went unheard, so when the
draw moved is not known.

**Its readers** (:func:`mean_kw`) are the slab estimate, the interval power the
fabric learners replay and the settled interval's energy and cost. What asks
for the draw at an instant (the immersion latch, the live headroom, the running
levels ``draw_range`` learns) reads the meter itself.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Callable, Final
from weakref import WeakKeyDictionary

from homeassistant.core import callback
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.util import dt as dt_util

from .const import CONF_POWER_ENTITY
from .drift import utc_elapsed_seconds
from .entry_config import EntryConfig
from .inputs import entry_reader


#: The least part of a cycle the meter must have read for its mean to stand for
#: one whose closing read fails: the larger part, so the mean is mostly measured.
METERED_SHARE: Final = 0.5


@dataclass
class CycleDraw:
    """One pump's open cycle: the reading in force, and the mean of those before it."""

    #: The reading in force since ``_at``, kW; ``None`` while the meter reads nothing.
    _kw: float | None = None
    _at: datetime | None = None
    _mean_kw: float = 0.0
    _metered_s: float = 0.0
    _opened: datetime | None = None
    #: The last closed cycle's mean, kW.
    closed: float | None = None
    unsub: Callable[[], None] | None = None

    def note(self, at: datetime, kw: float | None) -> None:
        """One reading: the one before it held until ``at``."""
        if self._kw is not None and self._at is not None:
            held_s = utc_elapsed_seconds(at, self._at)
            if held_s > 0.0:
                self._metered_s += held_s
                # Moved towards the reading by its share, never summed and divided:
                # a constant reading leaves its own mean bit for bit.
                self._mean_kw += (self._kw - self._mean_kw) * (held_s / self._metered_s)
        self._at, self._kw = at, kw

    def close(self, at: datetime, kw: float | None) -> None:
        """End the cycle at its closing read ``kw`` and open the next."""
        heard = kw is not None and kw == self._kw
        if kw is None:
            self._kw = None  # refused with no change heard: since when it was silent is not known
        self.note(at, kw)
        if kw is None and self._opened is not None:
            heard = self._metered_s >= METERED_SHARE * utc_elapsed_seconds(at, self._opened)
        self.closed = self._mean_kw if heard and self._metered_s > 0.0 else kw
        self._mean_kw, self._metered_s, self._opened = 0.0, 0.0, at


_DRAWS: WeakKeyDictionary[Any, CycleDraw] = WeakKeyDictionary()


def draw_of(coord: Any) -> CycleDraw:
    """The pump's cycle, made on first use; one config entry is one pump."""
    return _DRAWS.get(coord) or _DRAWS.setdefault(coord, CycleDraw())


def mean_kw(coord: Any, reading_kw: float | None) -> float | None:
    """The mean draw of the last closed cycle; with none, ``reading_kw``."""
    mean = draw_of(coord).closed
    return reading_kw if mean is None else mean


def attach(coord: Any, hass: Any, config: EntryConfig) -> None:
    """Hear the power meter's changes; idempotent, and a no-op without a meter."""
    draw = draw_of(coord)
    if draw.unsub is not None or not config.heat_pump_power_entity:
        return

    @callback
    def _changed(_event: Any) -> None:
        reading = entry_reader(hass, config, now=dt_util.utcnow).read_power_kw(CONF_POWER_ENTITY)
        draw.note(dt_util.now(), reading.ok_value)

    draw.unsub = async_track_state_change_event(hass, [config.heat_pump_power_entity], _changed)


def detach(coord: Any) -> None:
    """Stop hearing the meter; idempotent."""
    draw = draw_of(coord)
    if draw.unsub is not None:
        draw.unsub()
    draw.unsub = None
