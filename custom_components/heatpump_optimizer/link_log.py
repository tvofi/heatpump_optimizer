"""What each source that is asked over the network answered last, for the help page.

The values a source left behind look the same whether it answered now or yesterday, so
the page proves a source by this record alone. In memory only, one short record per
source and config entry.
"""
from __future__ import annotations

from typing import Any, NamedTuple
from weakref import WeakKeyDictionary

from homeassistant.util import dt as dt_util


class Link(NamedTuple):
    """One source: its last answer, and the failures in a row since."""

    last: str | None = None
    fails: int = 0
    since: str | None = None  # the first of those failures
    error: str | None = None  # the newest one's class: a code, never the error's own text


_LINKS: WeakKeyDictionary[Any, dict[str, Link]] = WeakKeyDictionary()


def links(owner: Any) -> dict[str, Link]:
    """``owner``'s (a config entry's) sources asked since the start."""
    return _LINKS.get(owner, {})


def answered(owner: Any, source: str) -> None:
    """``source`` just gave data that can be used."""
    _LINKS.setdefault(owner, {})[source] = Link(dt_util.utcnow().isoformat())


def failed(owner: Any, source: str, error: str) -> None:
    """``source`` just did not answer, or with nothing that can be used; ``error`` is the failure's class."""
    before = links(owner).get(source, Link())
    since = before.since or dt_util.utcnow().isoformat()
    _LINKS.setdefault(owner, {})[source] = Link(before.last, before.fails + 1, since, error)


def adopt(owner: Any, source: str, last: str | None, fails: int) -> None:
    """A source that counts its own failures in a row, as it stands now."""
    before = links(owner).get(source, Link())
    since = (before.since or dt_util.utcnow().isoformat()) if fails else None
    _LINKS.setdefault(owner, {})[source] = Link(last, fails, since, "network" if fails else None)
