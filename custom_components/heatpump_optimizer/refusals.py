"""What the program's actions refused since the start, for the help page. In memory only.

A refusal is told to whoever called. An automation tells nobody, so the page keeps the
last ones: which action, when, and the refusal's own key and values.
"""
from __future__ import annotations

from collections import deque
from collections.abc import Mapping
from functools import partial
from typing import Any, NamedTuple
from weakref import WeakKeyDictionary

from homeassistant.exceptions import HomeAssistantError
from homeassistant.util import dt as dt_util

#: How many are kept.
KEPT = 32


class Refusal(NamedTuple):
    at: str
    action: str
    entry_id: str | None  # the home it was for; None: every one
    key: str | None  # of the ``exceptions`` texts; None where the refusal has none
    given: dict[str, str]


_REFUSED: WeakKeyDictionary[Any, deque[Refusal]] = WeakKeyDictionary()


def of(hass: Any, entry_id: str) -> tuple[Refusal, ...]:
    """The refusals that concern ``entry_id``, oldest first."""
    return tuple(r for r in _REFUSED.get(hass, ()) if r.entry_id in (None, entry_id))


class kept(partial[Any]):  # noqa: N801 - reads as the partial it is at each registration
    """An action's handler bound to its ``hass``, whose refusals are kept and raised on unchanged.

    Still a ``functools.partial``, which is how Home Assistant finds out that the handler is a coroutine.
    """

    async def __call__(self, call: Any) -> Any:  # type: ignore[override]
        try:
            return await self.func(*self.args, call)
        except HomeAssistantError as err:
            given: Mapping[str, str] = getattr(err, "translation_placeholders", None) or {}
            _REFUSED.setdefault(self.args[0], deque(maxlen=KEPT)).append(Refusal(
                dt_util.utcnow().isoformat(), call.service, call.data.get("entry_id"),
                getattr(err, "translation_key", None), dict(given)))
            raise
